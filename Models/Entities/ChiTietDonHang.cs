using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;

namespace PhoneStore.Models.Entities;

[Table("ChiTietDonHang")]
public class ChiTietDonHang
{
    [Key]
    public int MaCTDH { get; set; }

    public int MaDH { get; set; }
    public int MaSP { get; set; }
    public int SoLuong { get; set; }

    [Column(TypeName = "decimal(18,2)")]
    public decimal DonGia { get; set; }

    [ForeignKey(nameof(MaDH))]
    public DonHang DonHang { get; set; } = null!;

    [ForeignKey(nameof(MaSP))]
    public SanPham SanPham { get; set; } = null!;
}
