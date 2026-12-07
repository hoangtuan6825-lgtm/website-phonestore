using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;

namespace PhoneStore.Models.Entities;

[Table("SanPham")]
public class SanPham
{
    [Key]
    public int MaSP { get; set; }

    [MaxLength(255)]
    public string? TenSP { get; set; }

    [Column(TypeName = "decimal(18,2)")]
    public decimal Gia { get; set; }

    /// <summary>Giá niêm yết / trước khuyến mãi (hiển thị gạch ngang khi &gt; Gia).</summary>
    [Column(TypeName = "decimal(18,2)")]
    public decimal? GiaGoc { get; set; }

    public int SoLuong { get; set; }

    [MaxLength(20)]
    public string? RAM { get; set; }

    [MaxLength(20)]
    public string? ROM { get; set; }

    [MaxLength(50)]
    public string? Pin { get; set; }

    [MaxLength(255)]
    public string? Camera { get; set; }

    [MaxLength(100)]
    public string? ManHinh { get; set; }

    [MaxLength(100)]
    public string? CPU { get; set; }

    [MaxLength(100)]
    public string? MauSac { get; set; }

    /// <summary>Mã SKU hiển thị trong admin (tùy chọn).</summary>
    [MaxLength(80)]
    public string? Sku { get; set; }

    /// <summary>Hiển thị trên cửa hàng (catalog, giỏ, đặt hàng).</summary>
    public bool HienThi { get; set; } = true;

    [MaxLength(255)]
    public string? HinhAnh { get; set; }

    public string? MoTa { get; set; }

    public int? MaDM { get; set; }
    public int? MaHang { get; set; }

    [ForeignKey(nameof(MaDM))]
    public DanhMuc? DanhMuc { get; set; }

    [ForeignKey(nameof(MaHang))]
    public HangSanXuat? HangSanXuat { get; set; }

    public ICollection<GioHang> GioHangs { get; set; } = new List<GioHang>();
    public ICollection<ChiTietDonHang> ChiTietDonHangs { get; set; } = new List<ChiTietDonHang>();
    public ICollection<DanhGia> DanhGias { get; set; } = new List<DanhGia>();
}
