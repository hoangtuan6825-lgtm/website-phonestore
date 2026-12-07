using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;

namespace PhoneStore.Models.Entities;

/// <summary>Mã khuyến mãi (phần trăm hoặc số tiền cố định) áp vào giá trị hàng trong giỏ.</summary>
[Table("MaGiamGia")]
public class MaGiamGia
{
    [Key]
    public int MaGG { get; set; }

    [Required]
    [MaxLength(40)]
    public string MaCode { get; set; } = "";

    /// <summary>True: <see cref="GiaTri"/> là phần trăm (0–100); false: số tiền VND.</summary>
    public bool LaPhanTram { get; set; }

    [Column(TypeName = "decimal(18,2)")]
    public decimal GiaTri { get; set; }

    [Column(TypeName = "decimal(18,2)")]
    public decimal DonToiThieu { get; set; }

    public DateTime NgayBatDauUtc { get; set; }
    public DateTime NgayKetThucUtc { get; set; }

    /// <summary>null = không giới hạn tổng lượt dùng</summary>
    public int? SoLanToiDa { get; set; }

    public int SoLanDaDung { get; set; }

    public bool HoatDong { get; set; } = true;

    [MaxLength(200)]
    public string? GhiChu { get; set; }
}
