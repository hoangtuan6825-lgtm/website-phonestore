namespace PhoneStore.Infrastructure;

public static class CheckoutShipping
{
    public static class Zones
    {
        public const string Urban = "Urban";
        public const string Nationwide = "Nationwide";

        public static bool IsValid(string? z) =>
            z is Urban or Nationwide;

        public static string Label(string z) => z switch
        {
            Nationwide => "Toàn quốc (ngoại thành / tỉnh khác)",
            _ => "Nội thành TP.HCM / Hà Nội"
        };
    }

    public static class Payments
    {
        public const string Cod = "COD";
        public const string BankTransfer = "BankTransfer";
        public const string EWallet = "EWallet";
        public const string VnPay = "VnPay";
        public const string MoMo = "MoMo";

        public static readonly string[] All = { Cod, BankTransfer, VnPay, MoMo };

        public static bool IsValid(string? p) =>
            p != null && All.Contains(p, StringComparer.Ordinal);

        public static string Label(string p) => p switch
        {
            Cod => "Thanh toán khi nhận hàng (COD)",
            BankTransfer => "Chuyển khoản ngân hàng (QR / Internet Banking)",
            EWallet => "Ví điện tử",
            VnPay => "VNPay (thẻ ATM / QR / Internet Banking)",
            MoMo => "Ví MoMo",
            _ => p
        };

        public static string ShortHint(string p) => p switch
        {
            Cod => "Thanh toán bằng tiền mặt cho shipper khi nhận máy.",
            BankTransfer => "Chuyển khoản theo thông tin đơn hàng; đơn được xử lý sau khi shop ghi nhận.",
            EWallet => "Thanh toán qua ví điện tử.",
            VnPay => "Chuyển tới trang thanh toán VNPay. Đơn ghi nhận sau khi bạn xác nhận thành công.",
            MoMo => "Chuyển tới trang thanh toán MoMo. Đơn ghi nhận sau khi bạn xác nhận thành công.",
            _ => ""
        };

        /// <summary>Gợi ý hiển thị trên trang cảm ơn / chi tiết sau khi đã tạo đơn.</summary>
        public static string ConfirmedHint(string p, bool unpaidGateway) => unpaidGateway
            ? ShortHint(p)
            : p switch
            {
                Cod => ShortHint(Cod),
                BankTransfer => "Bạn đã xác nhận chuyển khoản QR. Shop sẽ kiểm tra giao dịch rồi liên hệ giao hàng.",
                VnPay => "Đã thanh toán qua VNPay. Shop sẽ xác nhận và tiến hành giao hàng.",
                MoMo => "Đã thanh toán qua MoMo. Shop sẽ xác nhận và tiến hành giao hàng.",
                EWallet => "Đã thanh toán qua ví điện tử. Shop sẽ xử lý đơn của bạn.",
                _ => ShortHint(p)
            };
    }

    public const decimal UrbanShippingFee = 29_000m;
    public const decimal UrbanFreeShippingFrom = 300_000m;
    public const decimal NationwideShippingFee = 39_000m;
    public const decimal NationwideFreeShippingFrom = 500_000m;

    public static decimal ComputeShippingFee(decimal tamTinhHang, string shippingZone)
    {
        return shippingZone switch
        {
            Zones.Nationwide => tamTinhHang >= NationwideFreeShippingFrom ? 0 : NationwideShippingFee,
            _ => tamTinhHang >= UrbanFreeShippingFrom ? 0 : UrbanShippingFee
        };
    }

    public static bool IsBankQrPayment(string? p) =>
        string.Equals(p, Payments.BankTransfer, StringComparison.Ordinal)
        || string.Equals(p, Payments.EWallet, StringComparison.Ordinal);

    public static bool IsGatewayPayment(string? p) =>
        string.Equals(p, Payments.VnPay, StringComparison.Ordinal)
        || string.Equals(p, Payments.MoMo, StringComparison.Ordinal);

    public static bool IsOnlinePayment(string? p) =>
        IsBankQrPayment(p) || IsGatewayPayment(p);
}
