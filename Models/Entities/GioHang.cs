using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;

namespace PhoneStore.Models.Entities;

[Table("GioHang")]
public class GioHang
{
    [Key]
    public int MaGH { get; set; }

    public int MaKH { get; set; }
    public int MaSP { get; set; }
    public int SoLuong { get; set; }

    [ForeignKey(nameof(MaKH))]
    public KhachHang KhachHang { get; set; } = null!;

    [ForeignKey(nameof(MaSP))]
    public SanPham SanPham { get; set; } = null!;
}
