namespace PhoneStore.Models.DTOs;

/// <summary>Doanh thu đơn Hoàn thành theo kỳ tháng/năm.</summary>
public class MonthlyRevenueRow
{
    public int Nam { get; set; }
    public int Thang { get; set; }
    public decimal DoanhThu { get; set; }
    public int SoDon { get; set; }

    public string PeriodLabel => $"{Thang:D2}/{Nam}";
}

/// <summary>Chỉ số hiển thị trên dashboard admin/staff.</summary>
public class DashboardStatsDto
{
    public int DonCho { get; set; }
    public int DonDangGiao { get; set; }
    public int DonHoanThanh { get; set; }
    public decimal TongDoanhThuThang { get; set; }
    public decimal TongDoanhThuNam { get; set; }
    public int TongSanPham { get; set; }
    public int TongDanhMuc { get; set; }
    public int TongHangSx { get; set; }
    public int TongKhachHang { get; set; }
}
