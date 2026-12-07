using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;

namespace PhoneStore.Models.Entities;

[Table("BaiViet")]
public class BaiViet
{
    [Key]
    public int MaBV { get; set; }

    public int MaDMBV { get; set; }

    [ForeignKey(nameof(MaDMBV))]
    public DanhMucBaiViet? DanhMucBaiViet { get; set; }

    [Required]
    [MaxLength(300)]
    public string TieuDe { get; set; } = "";

    [Required]
    [MaxLength(200)]
    public string Slug { get; set; } = "";

    [MaxLength(500)]
    public string? TomTat { get; set; }

    [Required]
    public string NoiDung { get; set; } = "";

    /// <summary>Đăng · Nháp</summary>
    [Required]
    [MaxLength(40)]
    public string TrangThai { get; set; } = "Nháp";

    public DateTime NgayTaoUtc { get; set; } = DateTime.UtcNow;

    public DateTime? NgayXuatBanUtc { get; set; }
}
