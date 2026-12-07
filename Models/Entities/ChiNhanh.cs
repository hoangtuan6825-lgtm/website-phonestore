using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;

namespace PhoneStore.Models.Entities;

[Table("ChiNhanh")]
public class ChiNhanh
{
    [Key]
    public int MaCN { get; set; }

    [Required]
    [MaxLength(40)]
    public string MaChiNhanh { get; set; } = "";

    [Required]
    [MaxLength(200)]
    public string TenChiNhanh { get; set; } = "";

    [MaxLength(120)]
    public string? KhuVuc { get; set; }

    public bool HoatDong { get; set; } = true;
}
