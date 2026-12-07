using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;

namespace PhoneStore.Models.Entities;

[Table("CauHinhSite")]
public class CauHinhSite
{
    [Key]
    public int MaCH { get; set; }

    [MaxLength(200)]
    public string TenHienThi { get; set; } = "PhoneStore";

    [MaxLength(40)]
    public string? Hotline { get; set; }

    [MaxLength(200)]
    public string? EmailLienHe { get; set; }

    [MaxLength(500)]
    public string? LogoUrl { get; set; }

    public bool CheDoBaoTri { get; set; }

    [MaxLength(1000)]
    public string? ThongBaoBanner { get; set; }

    public DateTime NgayCapNhatUtc { get; set; } = DateTime.UtcNow;
}
