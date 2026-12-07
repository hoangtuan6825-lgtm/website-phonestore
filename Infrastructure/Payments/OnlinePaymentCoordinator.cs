using Microsoft.Extensions.Options;
using PhoneStore.BLL;
using PhoneStore.Models.Entities;

namespace PhoneStore.Infrastructure.Payments;

public sealed class OnlinePaymentCoordinator
{
    private readonly OrderBLL _orders;
    private readonly VnPayPaymentClient _vnPay;
    private readonly MoMoPaymentClient _moMo;
    private readonly PaymentGatewayOptions _opt;

    public OnlinePaymentCoordinator(
        OrderBLL orders,
        VnPayPaymentClient vnPay,
        MoMoPaymentClient moMo,
        IOptions<PaymentGatewayOptions> options)
    {
        _orders = orders;
        _vnPay = vnPay;
        _moMo = moMo;
        _opt = options.Value;
    }

    public bool UseHostedDemo => _opt.UseHostedDemo;

    public bool IsConfigured(string paymentMethod)
    {
        if (_opt.UseHostedDemo)
            return CheckoutShipping.IsGatewayPayment(paymentMethod);
        return paymentMethod switch
        {
            CheckoutShipping.Payments.VnPay => _vnPay.IsConfigured,
            CheckoutShipping.Payments.MoMo => _moMo.IsConfigured,
            _ => false
        };
    }

    public string? MissingConfigMessage(string paymentMethod)
    {
        if (_opt.UseHostedDemo)
            return null;
        return paymentMethod switch
        {
            CheckoutShipping.Payments.VnPay when !_vnPay.IsConfigured =>
                "Chưa cấu hình VNPay. Điền TmnCode và HashSecret do VNPay cấp (sandbox.vnpayment.vn/devreg), rồi đặt UseHostedDemo=false.",
            CheckoutShipping.Payments.MoMo when !_moMo.IsConfigured =>
                "Chưa cấu hình MoMo. Điền PartnerCode/AccessKey/SecretKey từ test-business.momo.vn, rồi đặt UseHostedDemo=false.",
            _ => null
        };
    }

    public async Task<PaymentInitResult> StartAsync(DonHang don, HttpRequest http, CancellationToken ct = default)
    {
        var baseUrl = $"{http.Scheme}://{http.Host}{http.PathBase}".TrimEnd('/');
        var txn = GatewayTxnRef.Create(don.MaDH);
        var info = $"Thanh toan don hang #{don.MaDH}";
        var ip = ClientIp(http.HttpContext);
        var amount = don.TongTien;

        if (_opt.UseHostedDemo)
            return CreateHostedDemo(baseUrl, don.PhuongThucThanhToan, txn, amount);

        if (string.Equals(don.PhuongThucThanhToan, CheckoutShipping.Payments.VnPay, StringComparison.Ordinal))
        {
            return _vnPay.CreatePayment(new PaymentInitRequest(
                txn, amount, info,
                $"{baseUrl}/Payment/VnPayReturn",
                $"{baseUrl}/Payment/VnPayIpn",
                ip));
        }

        if (string.Equals(don.PhuongThucThanhToan, CheckoutShipping.Payments.MoMo, StringComparison.Ordinal))
        {
            return await _moMo.CreatePaymentAsync(new PaymentInitRequest(
                txn, amount, info,
                $"{baseUrl}/Payment/MoMoReturn",
                $"{baseUrl}/Payment/MoMoIpn",
                ip), ct);
        }

        return new PaymentInitResult(false, null, "Phương thức không phải cổng VNPay/MoMo.");
    }

    public PaymentInitResult CreateHostedDemo(string baseUrl, string provider, string txn, decimal amount)
    {
        var exp = DateTimeOffset.UtcNow.AddMinutes(30).ToUnixTimeSeconds();
        var sig = HostedDemoTicket.Sign(_opt.DemoSigningKey, provider, txn, amount, exp);
        var url =
            $"{baseUrl}/Payment/Demo?provider={Uri.EscapeDataString(provider)}" +
            $"&orderRef={Uri.EscapeDataString(txn)}" +
            $"&amount={Uri.EscapeDataString(amount.ToString("0.##", System.Globalization.CultureInfo.InvariantCulture))}" +
            $"&exp={exp}" +
            $"&sig={Uri.EscapeDataString(sig)}";
        return new PaymentInitResult(true, url, null);
    }

    public bool TryReadHostedDemo(
        string? provider,
        string? orderRef,
        string? amountRaw,
        string? expRaw,
        string? sig,
        out decimal amount) =>
        HostedDemoTicket.TryValidate(_opt.DemoSigningKey, provider, orderRef, amountRaw, expRaw, sig, out amount);

    public GatewayApplyResult ApplyVerifiedPayment(PaymentVerifyResult verify)
    {
        if (!verify.SignatureValid)
            return GatewayApplyResult.BadSignature(verify.GatewayMessage);

        if (!GatewayTxnRef.TryParseOrderId(verify.OrderReference, out var maDh))
            return GatewayApplyResult.OrderNotFound();

        return _orders.TryCompleteGatewayPayment(maDh, verify.AmountVnd, verify.Paid, out var code, out var message)
            ? new GatewayApplyResult(code, message, maDh, verify.Paid)
            : new GatewayApplyResult(code, message, maDh, false);
    }

    public static string ClientIp(HttpContext ctx)
    {
        var ip = ctx.Connection.RemoteIpAddress;
        if (ip is null)
            return "127.0.0.1";
        if (ip.IsIPv4MappedToIPv6)
            ip = ip.MapToIPv4();
        return System.Net.IPAddress.IsLoopback(ip) ? "127.0.0.1" : ip.ToString();
    }
}

public sealed record GatewayApplyResult(string Code, string Message, int? MaDh, bool Paid)
{
    public static GatewayApplyResult BadSignature(string? msg) =>
        new("97", msg ?? "Sai chữ ký.", null, false);

    public static GatewayApplyResult OrderNotFound() =>
        new("01", "Không tìm thấy đơn hàng.", null, false);
}
