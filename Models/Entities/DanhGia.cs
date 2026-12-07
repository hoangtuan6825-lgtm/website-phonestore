using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;

namespace PhoneStore.Models.Entities;

[Table("DanhGia")]
public class DanhGia
{
    [Key]
    public int MaDG { get; set; }

    public int MaKH { get; set; }
    public int MaSP { get; set; }

    [Range(1, 5)]
    public int SoSao { get; set; }

    [MaxLength(500)]
    public string? NoiDung { get; set; }

    public DateTime NgayDG { get; set; } = DateTime.UtcNow;

    [ForeignKey(nameof(MaKH))]
    public KhachHang KhachHang { get; set; } = null!;

    [ForeignKey(nameof(MaSP))]
    public SanPham SanPham { get; set; } = null!;
}
