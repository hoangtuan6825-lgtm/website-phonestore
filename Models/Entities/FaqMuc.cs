using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;

namespace PhoneStore.Models.Entities;

[Table("FAQ")]
public class FaqMuc
{
    [Key]
    public int MaFAQ { get; set; }

    [Required]
    [MaxLength(500)]
    public string CauHoi { get; set; } = "";

    [Required]
    public string TraLoi { get; set; } = "";

    public bool HienThi { get; set; } = true;

    public int ThuTu { get; set; }
}
