namespace PhoneStore.Infrastructure;

public static class SessionKeys
{
    public const string Username = "Username";
    public const string Role = "Role";
    public const string MaTK = "MaTK";
    public const string MaKH = "MaKH";

    /// <summary>JSON <see cref="PhoneStore.Models.DTOs.PendingCheckoutDto"/> khi chờ QR.</summary>
    public const string PendingCheckoutJson = "PendingCheckoutJson";

    /// <summary>HS / SV / GV sau khi nhập đúng mã HS123 · SV123 · GV123.</summary>
    public const string EduDiscountVerified = "EduDiscountVerified";
}
