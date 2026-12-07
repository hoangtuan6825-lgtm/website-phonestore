using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;

namespace PhoneStore.Models.Entities;

[Table("HangSanXuat")]
public class HangSanXuat
{
    [Key]
    public int MaHang { get; set; }

    [MaxLength(100)]
    public string? TenHang { get; set; }

    [MaxLength(100)]
    public string? QuocGia { get; set; }

    public ICollection<SanPham> SanPhams { get; set; } = new List<SanPham>();
}
