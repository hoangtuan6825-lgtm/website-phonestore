using System.Net.Http.Json;
using System.Text.Json;
using System.Text.Json.Serialization;
using Microsoft.Extensions.Options;

namespace PhoneStore.Infrastructure.Payments;

public sealed class MoMoPaymentClient
{
    private static readonly JsonSerializerOptions JsonOpts = new()
    {
        PropertyNameCaseInsensitive = true,
        DefaultIgnoreCondition = JsonIgnoreCondition.WhenWritingNull
    };

    private readonly MoMoOptions _opt;
    private readonly IHttpClientFactory _http;

    public MoMoPaymentClient(IOptions<PaymentGatewayOptions> options, IHttpClientFactory http)
    {
        _opt = options.Value.MoMo;
        _http = http;
    }

    public bool IsConfigured => _opt.IsConfigured;

    public async Task<PaymentInitResult> CreatePaymentAsync(PaymentInitRequest request, CancellationToken ct = default)
    {
        if (!_opt.IsConfigured)
            return new PaymentInitResult(false, null, "Chưa cấu hình MoMo (PartnerCode / AccessKey / SecretKey).");

        var amount = ToAmount(request.AmountVnd);
        if (amount <= 0)
            return new PaymentInitResult(false, null, "Số tiền MoMo không hợp lệ.");

        var partnerCode = _opt.PartnerCode.Trim();
        var accessKey = _opt.AccessKey.Trim();
        var requestId = Guid.NewGuid().ToString("N");
        var extraData = "";
        const string requestType = "captureWallet";
        var orderInfo = Truncate(request.Description, 255);

        var raw =
            $"accessKey={accessKey}&amount={amount}&extraData={extraData}&ipnUrl={request.IpnUrl}&orderId={request.OrderReference}&orderInfo={orderInfo}&partnerCode={partnerCode}&redirectUrl={request.ReturnUrl}&requestId={requestId}&requestType={requestType}";
        var signature = PaymentCrypto.HmacSha256Hex(_opt.SecretKey.Trim(), raw);

        var body = new Dictionary<string, object?>
        {
            ["partnerCode"] = partnerCode,
            ["partnerName"] = "PhoneStore",
            ["storeId"] = "PhoneStore",
            ["requestId"] = requestId,
            ["amount"] = amount,
            ["orderId"] = request.OrderReference,
            ["orderInfo"] = orderInfo,
            ["redirectUrl"] = request.ReturnUrl,
            ["ipnUrl"] = request.IpnUrl,
            ["lang"] = "vi",
            ["autoCapture"] = true,
            ["extraData"] = extraData,
            ["requestType"] = requestType,
            ["signature"] = signature
        };

        try
        {
            var client = _http.CreateClient(nameof(MoMoPaymentClient));
            using var res = await client.PostAsJsonAsync(_opt.CreateUrl.Trim(), body, JsonOpts, ct);
            var json = await res.Content.ReadAsStringAsync(ct);
            var parsed = JsonSerializer.Deserialize<MoMoCreateResponse>(json, JsonOpts);
            if (parsed == null)
                return new PaymentInitResult(false, null, "MoMo không trả về dữ liệu.");
            if (parsed.ResultCode != 0 || string.IsNullOrWhiteSpace(parsed.PayUrl))
                return new PaymentInitResult(false, null, parsed.Message ?? $"MoMo lỗi {parsed.ResultCode}.");
            return new PaymentInitResult(true, parsed.PayUrl, null);
        }
        catch (Exception ex)
        {
            return new PaymentInitResult(false, null, "Không gọi được MoMo: " + ex.Message);
        }
    }

    public PaymentVerifyResult Verify(IReadOnlyDictionary<string, string> fields)
    {
        static string G(IReadOnlyDictionary<string, string> d, string k) =>
            d.TryGetValue(k, out var v) ? v ?? "" : "";

        var partnerCode = G(fields, "partnerCode");
        var accessKey = _opt.AccessKey.Trim();
        var requestId = G(fields, "requestId");
        var amount = G(fields, "amount");
        var orderId = G(fields, "orderId");
        var orderInfo = G(fields, "orderInfo");
        var orderType = G(fields, "orderType");
        var transId = G(fields, "transId");
        var resultCode = G(fields, "resultCode");
        var message = G(fields, "message");
        var payType = G(fields, "payType");
        var responseTime = G(fields, "responseTime");
        var extraData = G(fields, "extraData");
        var incoming = G(fields, "signature");

        var raw =
            $"accessKey={accessKey}&amount={amount}&extraData={extraData}&message={message}&orderId={orderId}&orderInfo={orderInfo}&orderType={orderType}&partnerCode={partnerCode}&payType={payType}&requestId={requestId}&responseTime={responseTime}&resultCode={resultCode}&transId={transId}";
        var check = PaymentCrypto.HmacSha256Hex(_opt.SecretKey.Trim(), raw);
        if (string.IsNullOrEmpty(incoming) || !PaymentCrypto.FixedEquals(check, incoming))
            return new PaymentVerifyResult(false, false, orderId, 0, "Sai chữ ký MoMo.");

        _ = long.TryParse(amount, out var amt);
        var paid = resultCode == "0";
        return new PaymentVerifyResult(true, paid, orderId, amt, paid ? "Thanh toán thành công." : (message ?? $"MoMo từ chối (mã {resultCode})."));
    }

    public static long ToAmount(decimal vnd) =>
        (long)Math.Round(vnd, 0, MidpointRounding.AwayFromZero);

    private static string Truncate(string s, int max) =>
        string.IsNullOrEmpty(s) ? "Thanh toan PhoneStore" : (s.Length <= max ? s : s[..max]);

    private sealed class MoMoCreateResponse
    {
        public int ResultCode { get; set; }
        public string? Message { get; set; }
        public string? PayUrl { get; set; }
    }
}
