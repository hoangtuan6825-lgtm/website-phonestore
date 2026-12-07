using Microsoft.EntityFrameworkCore;
using PhoneStore.Models.Entities;

namespace PhoneStore.DAL;

public class TradeInDAL
{
    private readonly PhoneStoreDbContext _db;

    public TradeInDAL(PhoneStoreDbContext db) => _db = db;

    public List<YeuCauThuCu> GetByKhachHang(int maKh) =>
        _db.YeuCauThuCus.AsNoTracking()
            .Where(x => x.MaKH == maKh)
            .OrderByDescending(x => x.NgayGuiUtc)
            .ToList();

    public List<YeuCauThuCu> GetAllForAdmin() =>
        _db.YeuCauThuCus.AsNoTracking()
            .Include(x => x.KhachHang)
            .OrderByDescending(x => x.NgayGuiUtc)
            .ToList();

    public YeuCauThuCu? GetById(int maYc) =>
        _db.YeuCauThuCus
            .Include(x => x.KhachHang)
            .FirstOrDefault(x => x.MaYC == maYc);

    public void Insert(YeuCauThuCu entity)
    {
        _db.YeuCauThuCus.Add(entity);
        _db.SaveChanges();
    }

    public bool TryApprove(int maYc, decimal giaThu, string? ghiChuAdmin, out string? error)
    {
        error = null;
        var x = _db.YeuCauThuCus.FirstOrDefault(e => e.MaYC == maYc);
        if (x == null)
        {
            error = "Không tìm thấy yêu cầu.";
            return false;
        }

        if (!string.Equals(x.TrangThai, "Chờ xác nhận", StringComparison.OrdinalIgnoreCase))
        {
            error = "Yêu cầu đã được xử lý.";
            return false;
        }

        if (giaThu < 0)
        {
            error = "Giá thu không hợp lệ.";
            return false;
        }

        x.TrangThai = "Đã duyệt";
        x.GiaThuXacNhan = giaThu;
        x.GhiChuAdmin = string.IsNullOrWhiteSpace(ghiChuAdmin) ? null : ghiChuAdmin.Trim();
        x.NgayXuLyUtc = DateTime.UtcNow;
        _db.SaveChanges();
        return true;
    }

    public bool TryReject(int maYc, string? lyDo, out string? error)
    {
        error = null;
        var x = _db.YeuCauThuCus.FirstOrDefault(e => e.MaYC == maYc);
        if (x == null)
        {
            error = "Không tìm thấy yêu cầu.";
            return false;
        }

        if (!string.Equals(x.TrangThai, "Chờ xác nhận", StringComparison.OrdinalIgnoreCase))
        {
            error = "Yêu cầu đã được xử lý.";
            return false;
        }

        x.TrangThai = "Từ chối";
        x.GiaThuXacNhan = null;
        x.GhiChuAdmin = string.IsNullOrWhiteSpace(lyDo) ? "Không đạt điều kiện thu theo đánh giá tại cửa hàng." : lyDo.Trim();
        x.NgayXuLyUtc = DateTime.UtcNow;
        _db.SaveChanges();
        return true;
    }
}
