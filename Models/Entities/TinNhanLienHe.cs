using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;

namespace PhoneStore.Models.Entities;

[Table("TinNhanLienHe")]
public class TinNhanLienHe
{
    [Key]
    public int MaTN { get; set; }

    [Required]
    [MaxLength(120)]
    public string HoTen { get; set; } = "";

    [Required]
    [MaxLength(200)]
    public string Email { get; set; } = "";

    [Required]
    [MaxLength(300)]
    public string TieuDe { get; set; } = "";

    [Required]
    public string NoiDung { get; set; } = "";

    public DateTime NgayGuiUtc { get; set; } = DateTime.UtcNow;

    /// <summary>Chưa đọc · Đang xử lý · Đã xử lý</summary>
    [Required]
    [MaxLength(40)]
    public string TrangThai { get; set; } = "Chưa đọc";
}
