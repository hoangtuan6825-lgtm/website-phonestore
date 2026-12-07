using System.Net;
using System.Text;
using Microsoft.Extensions.Options;

namespace PhoneStore.Infrastructure.Payments;

public sealed class VnPayPaymentClient
{
    private readonly VnPayOptions _opt;

    public VnPayPaymentClient(IOptions<PaymentGatewayOptions> options) =>
        _opt = options.Value.VnPay;

    public bool IsConfigured => _opt.IsConfigured;

    public PaymentInitResult CreatePayment(PaymentInitRequest request)
    {
        if (!_opt.IsConfigured)
            return new PaymentInitResult(false, null, "Chưa cấu hình VNPay (TmnCode / HashSecret).");

        var amount = ToVnpAmount(request.AmountVnd);
        if (amount <= 0)
            return new PaymentInitResult(false, null, "Số tiền VNPay không hợp lệ.");

        var data = new SortedList<string, string>(new PaymentCrypto.OrdinalKeyComparer())
        {
            ["vnp_Version"] = "2.1.0",
            ["vnp_Command"] = "pay",
            ["vnp_TmnCode"] = _opt.TmnCode.Trim(),
            ["vnp_Amount"] = amount.ToString(),
            ["vnp_CreateDate"] = DateTime.Now.ToString("yyyyMMddHHmmss"),
            ["vnp_CurrCode"] = "VND",
            ["vnp_IpAddr"] = string.IsNullOrWhiteSpace(request.ClientIp) ? "127.0.0.1" : request.ClientIp,
            ["vnp_Locale"] = "vn",
            ["vnp_OrderInfo"] = Truncate(request.Description, 255),
            ["vnp_OrderType"] = "other",
            ["vnp_ReturnUrl"] = request.ReturnUrl,
            ["vnp_TxnRef"] = request.OrderReference
        };

        var query = new StringBuilder();
        foreach (var (key, value) in data)
        {
            if (string.IsNullOrEmpty(value))
                continue;
            query.Append(WebUtility.UrlEncode(key));
            query.Append('=');
            query.Append(WebUtility.UrlEncode(value));
            query.Append('&');
        }

        var signData = query.ToString().TrimEnd('&');
        var hash = PaymentCrypto.HmacSha512Hex(_opt.HashSecret.Trim(), signData);
        var url = $"{_opt.PaymentUrl.Trim()}?{signData}&vnp_SecureHash={hash}";
        return new PaymentInitResult(true, url, null);
    }

    public PaymentVerifyResult Verify(IQueryCollection query)
    {
        var dict = new SortedList<string, string>(new PaymentCrypto.OrdinalKeyComparer());
        foreach (var kv in query)
        {
            if (string.IsNullOrEmpty(kv.Key) || !kv.Key.StartsWith("vnp_", StringComparison.Ordinal))
                continue;
            dict[kv.Key] = kv.Value.ToString();
        }

        if (!dict.TryGetValue("vnp_SecureHash", out var secureHash) || string.IsNullOrEmpty(secureHash))
            return new PaymentVerifyResult(false, false, null, 0, "Thiếu chữ ký VNPay.");

        dict.Remove("vnp_SecureHash");
        dict.Remove("vnp_SecureHashType");

        var sign = new StringBuilder();
        foreach (var (key, value) in dict)
        {
            if (string.IsNullOrEmpty(value))
                continue;
            sign.Append(WebUtility.UrlEncode(key));
            sign.Append('=');
            sign.Append(WebUtility.UrlEncode(value));
            sign.Append('&');
        }

        var signData = sign.ToString().TrimEnd('&');
        var check = PaymentCrypto.HmacSha512Hex(_opt.HashSecret.Trim(), signData);
        if (!PaymentCrypto.FixedEquals(check, secureHash))
            return new PaymentVerifyResult(false, false, dict.GetValueOrDefault("vnp_TxnRef"), 0, "Sai chữ ký VNPay.");

        dict.TryGetValue("vnp_TxnRef", out var txn);
        dict.TryGetValue("vnp_ResponseCode", out var rsp);
        dict.TryGetValue("vnp_TransactionStatus", out var st);
        dict.TryGetValue("vnp_Amount", out var amtRaw);
        _ = long.TryParse(amtRaw, out var amt);
        var paid = rsp == "00" && (string.IsNullOrEmpty(st) || st == "00");
        return new PaymentVerifyResult(true, paid, txn, amt / 100m, paid ? "Thanh toán thành công." : $"VNPay từ chối (mã {rsp}).");
    }

    public static long ToVnpAmount(decimal vnd) =>
        (long)Math.Round(vnd, 0, MidpointRounding.AwayFromZero) * 100L;

    private static string Truncate(string s, int max) =>
        string.IsNullOrEmpty(s) ? "PhoneStore" : (s.Length <= max ? s : s[..max]);
}
