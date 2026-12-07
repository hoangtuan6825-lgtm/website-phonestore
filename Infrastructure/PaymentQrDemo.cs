namespace PhoneStore.Infrastructure;

/// <summary>Nội dung / ảnh QR thanh toán demo (Bank / VNPay / MoMo).</summary>
public static class PaymentQrDemo
{
    /// <summary>Ảnh VietQR Techcombank dùng chung cho chuyển khoản ngân hàng, VNPay và MoMo demo.</summary>
    public const string StaticVietQrImagePath = "/images/payments/vietqr-techcombank.jpg";

    public const string BankName = "Techcombank";
    public const string AccountHolder = "HOANG VAN TUAN";
    public const string AccountNumber = "5225 6868 6868 68";

    public static string BuildPayload(Guid reference, string paymentMethodCode, decimal tongVnd, string hoTen)
    {
        var mt = CheckoutShipping.Payments.Label(paymentMethodCode);
        return
            $"PHONESTORE\n" +
            $"{mt}\n" +
            $"Ngan hang: {BankName}\n" +
            $"Chu TK: {AccountHolder}\n" +
            $"So TK: {AccountNumber}\n" +
            $"Ma giao dich: {reference:N}\n" +
            $"So tien: {tongVnd:N0} VND\n" +
            $"Nguoi chi tra: {hoTen}\n" +
            $"Noi dung CK: PS-{reference:N}";
    }

    /// <summary>Luôn dùng ảnh QR tĩnh VietQR (Techcombank) cho demo Bank / VNPay / MoMo.</summary>
    public static string ToQrServerImageUrl(string payload) => StaticVietQrImagePath;

    public static string StaticQrImageUrl => StaticVietQrImagePath;
}
