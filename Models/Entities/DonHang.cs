using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;

namespace PhoneStore.Models.Entities;

[Table("DonHang")]
public class DonHang
{
    [Key]
    public int MaDH { get; set; }

    public int MaKH { get; set; }
    public DateTime NgayDat { get; set; } = DateTime.UtcNow;

    [Column(TypeName = "decimal(18,2)")]
    public decimal TongTien { get; set; }

    /// <summary>Phí vận chuyển (đã cộng vào TongTien).</summary>
    [Column(TypeName = "decimal(18,2)")]
    public decimal PhiVanChuyen { get; set; }

    [MaxLength(50)]
    public string PhuongThucThanhToan { get; set; } = "COD";

    [MaxLength(50)]
    public string TrangThai { get; set; } = "Chờ xác nhận";

    [MaxLength(100)]
    public string? HoTenNhan { get; set; }

    [MaxLength(255)]
    public string? DiaChiNhan { get; set; }

    [MaxLength(15)]
    public string? SDTNhan { get; set; }

    [MaxLength(500)]
    public string? GhiChu { get; set; }

    public int? MaGG { get; set; }

    /// <summary>Số tiền giảm áp vào tạm tính hàng (chưa tính ship).</summary>
    [Column(TypeName = "decimal(18,2)")]
    public decimal TienGiamGia { get; set; }

    [MaxLength(40)]
    public string? MaCodeGiamGia { get; set; }

    [ForeignKey(nameof(MaGG))]
    public MaGiamGia? MaGiamGia { get; set; }

    [ForeignKey(nameof(MaKH))]
    public KhachHang KhachHang { get; set; } = null!;

    public ICollection<ChiTietDonHang> ChiTietDonHangs { get; set; } = new List<ChiTietDonHang>();
}
