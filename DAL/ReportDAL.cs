using Microsoft.EntityFrameworkCore;
using PhoneStore.Models.DTOs;

namespace PhoneStore.DAL;

public class ReportDAL
{
    private readonly PhoneStoreDbContext _db;

    public ReportDAL(PhoneStoreDbContext db) => _db = db;

    public List<MonthlyRevenueRow> GetMonthlyRevenueCompleted()
    {
        return _db.DonHangs.AsNoTracking()
            .Where(d => d.TrangThai == "Hoàn thành")
            .GroupBy(d => new { d.NgayDat.Year, d.NgayDat.Month })
            .Select(g => new MonthlyRevenueRow
            {
                Nam = g.Key.Year,
                Thang = g.Key.Month,
                DoanhThu = g.Sum(x => x.TongTien),
                SoDon = g.Count()
            })
            .OrderByDescending(x => x.Nam)
            .ThenByDescending(x => x.Thang)
            .ToList();
    }

    public DashboardStatsDto GetDashboardStats()
    {
        var now = DateTime.UtcNow;
        var month = now.Month;
        var year = now.Year;

        var donCho = _db.DonHangs.Count(d => d.TrangThai == "Chờ xác nhận" || d.TrangThai == "Chờ thanh toán");
        var donGiao = _db.DonHangs.Count(d => d.TrangThai == "Đang giao");
        var donHt = _db.DonHangs.Count(d => d.TrangThai == "Hoàn thành");
        var doanhThuThang = _db.DonHangs.AsNoTracking()
            .Where(d => d.TrangThai == "Hoàn thành" && d.NgayDat.Year == year && d.NgayDat.Month == month)
            .Sum(d => (decimal?)d.TongTien) ?? 0;

        var doanhThuNam = _db.DonHangs.AsNoTracking()
            .Where(d => d.TrangThai == "Hoàn thành" && d.NgayDat.Year == year)
            .Sum(d => (decimal?)d.TongTien) ?? 0;

        return new DashboardStatsDto
        {
            DonCho = donCho,
            DonDangGiao = donGiao,
            DonHoanThanh = donHt,
            TongDoanhThuThang = doanhThuThang,
            TongDoanhThuNam = doanhThuNam,
            TongSanPham = _db.SanPhams.Count(),
            TongDanhMuc = _db.DanhMucs.Count(),
            TongHangSx = _db.HangSanXuats.Count(),
            TongKhachHang = _db.KhachHangs.Count()
        };
    }
}
