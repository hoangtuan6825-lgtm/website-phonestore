using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;

namespace PhoneStore.Models.Entities;

[Table("NhanVien")]
public class NhanVien
{
    [Key]
    public int MaNV { get; set; }

    [MaxLength(100)]
    public string? HoTen { get; set; }

    [MaxLength(15)]
    public string? SDT { get; set; }

    [MaxLength(50)]
    public string? ChucVu { get; set; }

    [Column(TypeName = "decimal(18,2)")]
    public decimal? Luong { get; set; }

    public int? MaTK { get; set; }

    [ForeignKey(nameof(MaTK))]
    public TaiKhoan? TaiKhoan { get; set; }
}
