using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;

namespace PhoneStore.Models.Entities;

[Table("KhachHang")]
public class KhachHang
{
    [Key]
    public int MaKH { get; set; }

    [MaxLength(100)]
    public string? HoTen { get; set; }

    [MaxLength(15)]
    public string? SDT { get; set; }

    [MaxLength(100)]
    public string? Email { get; set; }

    [MaxLength(255)]
    public string? DiaChi { get; set; }

    public int? MaTK { get; set; }

    [ForeignKey(nameof(MaTK))]
    public TaiKhoan? TaiKhoan { get; set; }

    public ICollection<GioHang> GioHangs { get; set; } = new List<GioHang>();
    public ICollection<DonHang> DonHangs { get; set; } = new List<DonHang>();
    public ICollection<DanhGia> DanhGias { get; set; } = new List<DanhGia>();
    public ICollection<YeuCauThuCu> YeuCauThuCus { get; set; } = new List<YeuCauThuCu>();
}
