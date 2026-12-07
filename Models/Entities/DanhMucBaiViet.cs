using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;

namespace PhoneStore.Models.Entities;

[Table("DanhMucBaiViet")]
public class DanhMucBaiViet
{
    [Key]
    public int MaDMBV { get; set; }

    [Required]
    [MaxLength(120)]
    public string TenDanhMuc { get; set; } = "";

    [MaxLength(160)]
    public string? Slug { get; set; }

    public int ThuTu { get; set; }

    public ICollection<BaiViet> BaiViets { get; set; } = new List<BaiViet>();
}
