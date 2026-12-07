using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;

namespace PhoneStore.Models.Entities;

/// <summary>Banner quảng cáo / hero website.</summary>
[Table("BannerQC")]
public class BannerQC
{
    [Key]
    public int MaBanner { get; set; }

    [Required]
    [MaxLength(40)]
    public string ViTri { get; set; } = "HOME_TOP";

    [Required]
    [MaxLength(300)]
    public string TieuDe { get; set; } = "";

    /// <summary>Đang chạy · Nháp · Tắt</summary>
    [Required]
    [MaxLength(40)]
    public string TrangThai { get; set; } = "Nháp";

    public DateTime? TuNgayUtc { get; set; }

    public DateTime? DenNgayUtc { get; set; }

    [MaxLength(500)]
    public string? UrlAnh { get; set; }

    [MaxLength(500)]
    public string? UrlLienKet { get; set; }

    public int ThuTu { get; set; }
}
