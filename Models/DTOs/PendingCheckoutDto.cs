namespace PhoneStore.Models.DTOs;

/// <summary>Lưu session giữa bước checkout và xác nhận QR thanh toán online.</summary>
public class PendingCheckoutDto
{
    public string HoTen { get; set; } = string.Empty;
    public string SDT { get; set; } = string.Empty;
    public string DiaChi { get; set; } = string.Empty;
    public string? GhiChu { get; set; }
    public string ShippingZone { get; set; } = string.Empty;
    public string PaymentMethod { get; set; } = string.Empty;
    public Guid PaymentReference { get; set; }

    /// <summary>Mã giảm giá đã nhập ở checkout (tùy chọn).</summary>
    public string? MaGiamGia { get; set; }
}
