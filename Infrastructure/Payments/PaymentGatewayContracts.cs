namespace PhoneStore.Infrastructure.Payments;

public sealed record PaymentInitRequest(
    string OrderReference,
    decimal AmountVnd,
    string Description,
    string ReturnUrl,
    string IpnUrl,
    string ClientIp);

public sealed record PaymentInitResult(bool Success, string? RedirectUrl, string? ErrorMessage);

public sealed record PaymentVerifyResult(
    bool SignatureValid,
    bool Paid,
    string? OrderReference,
    decimal AmountVnd,
    string? GatewayMessage);

public sealed class PaymentGatewayOptions
{
    public const string SectionName = "PaymentGateway";

    /// <summary>
    /// true: trang thanh toán VNPay/MoMo ngay trên PhoneStore (chạy được localhost, không cần mã merchant).
    /// false: gọi sandbox VNPay/MoMo thật — cần TmnCode/HashSecret và PartnerCode/AccessKey/SecretKey do cổng cấp.
    /// </summary>
    public bool UseHostedDemo { get; set; } = true;

    public string DemoSigningKey { get; set; } = "PhoneStore-hosted-demo-signing-key";

    public VnPayOptions VnPay { get; set; } = new();
    public MoMoOptions MoMo { get; set; } = new();
}

public sealed class VnPayOptions
{
    public string TmnCode { get; set; } = "";
    public string HashSecret { get; set; } = "";
    public string PaymentUrl { get; set; } = "https://sandbox.vnpayment.vn/paymentv2/vpcpay.html";

    public bool IsConfigured =>
        !string.IsNullOrWhiteSpace(TmnCode) && !string.IsNullOrWhiteSpace(HashSecret);
}

public sealed class MoMoOptions
{
    public string PartnerCode { get; set; } = "";
    public string AccessKey { get; set; } = "";
    public string SecretKey { get; set; } = "";
    public string CreateUrl { get; set; } = "https://test-payment.momo.vn/v2/gateway/api/create";

    public bool IsConfigured =>
        !string.IsNullOrWhiteSpace(PartnerCode)
        && !string.IsNullOrWhiteSpace(AccessKey)
        && !string.IsNullOrWhiteSpace(SecretKey);
}
