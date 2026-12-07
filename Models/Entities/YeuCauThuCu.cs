using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;

namespace PhoneStore.Models.Entities;

/// <summary>Yêu cầu thu cũ đổi mới — khách gửi, admin xác nhận giá.</summary>
[Table("YeuCauThuCu")]
public class YeuCauThuCu
{
    [Key]
    public int MaYC { get; set; }

    public int MaKH { get; set; }

    /// <summary>Dòng máy / model khách mô tả (vd: iPhone 13 128GB).</summary>
    [Required, MaxLength(200)]
    public string TenMayCu { get; set; } = "";

    /// <summary>Hãng gợi ý để tính giá demo: Apple, Samsung, Khác.</summary>
    [Required, MaxLength(40)]
    public string HangMay { get; set; } = "Khác";

    /// <summary>Tình trạình chung: Tốt / Trung bình / Kém.</summary>
    [Required, MaxLength(40)]
    public string TinhTrang { get; set; } = "Trung bình";

    [MaxLength(1000)]
    public string? MoTaThem { get; set; }

    public DateTime NgayGuiUtc { get; set; } = DateTime.UtcNow;

    /// <summary>Chờ xác nhận | Đã duyệt | Từ chối</summary>
    [Required, MaxLength(40)]
    public string TrangThai { get; set; } = "Chờ xác nhận";

    /// <summary>Giá hệ thống ước tính ngay khi gửi (demo).</summary>
    [Column(TypeName = "decimal(18,2)")]
    public decimal GiaUocTinhTam { get; set; }

    /// <summary>Giá thu sau khi cửa hàng xác nhận (null nếu chưa duyệt).</summary>
    [Column(TypeName = "decimal(18,2)")]
    public decimal? GiaThuXacNhan { get; set; }

    [MaxLength(500)]
    public string? GhiChuAdmin { get; set; }

    public DateTime? NgayXuLyUtc { get; set; }

    [ForeignKey(nameof(MaKH))]
    public KhachHang KhachHang { get; set; } = null!;
}
