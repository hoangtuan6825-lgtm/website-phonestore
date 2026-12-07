using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;

namespace PhoneStore.Models.Entities;

[Table("DanhMuc")]
public class DanhMuc
{
    [Key]
    public int MaDM { get; set; }

    [MaxLength(100)]
    public string? TenDM { get; set; }

    public ICollection<SanPham> SanPhams { get; set; } = new List<SanPham>();
}
