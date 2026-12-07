using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;

namespace PhoneStore.Models.Entities;

[Table("TapTinMedia")]
public class TapTinMedia
{
    [Key]
    public int MaTapTin { get; set; }

    [MaxLength(260)]
    public string TenFile { get; set; } = "";

    [MaxLength(1000)]
    public string DuongDan { get; set; } = "";

    [MaxLength(120)]
    public string? LoaiMime { get; set; }

    public long KichThuocByte { get; set; }

    public DateTime NgayTaiUtc { get; set; } = DateTime.UtcNow;
}
