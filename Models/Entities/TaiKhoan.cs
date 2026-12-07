using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;

namespace PhoneStore.Models.Entities;

[Table("TaiKhoan")]
public class TaiKhoan
{
    [Key]
    public int MaTK { get; set; }

    [Required, MaxLength(50)]
    public string Username { get; set; } = string.Empty;

    [Required, MaxLength(255)]
    public string PasswordHash { get; set; } = string.Empty;

    [Required, MaxLength(20)]
    public string Role { get; set; } = "Customer";

    public bool TrangThai { get; set; } = true;

    public DateTime NgayTao { get; set; } = DateTime.UtcNow;

    public KhachHang? KhachHang { get; set; }
    public NhanVien? NhanVien { get; set; }
}
