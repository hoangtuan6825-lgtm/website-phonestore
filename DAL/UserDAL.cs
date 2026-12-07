using Microsoft.EntityFrameworkCore;
using PhoneStore.Models.Entities;

namespace PhoneStore.DAL;

public class UserDAL
{
    private readonly PhoneStoreDbContext _db;

    public UserDAL(PhoneStoreDbContext db) => _db = db;

    public TaiKhoan? GetByUsername(string username) =>
        _db.TaiKhoans.AsNoTracking().FirstOrDefault(t => t.Username == username);

    public TaiKhoan? GetById(int maTk) =>
        _db.TaiKhoans.Include(t => t.NhanVien).FirstOrDefault(t => t.MaTK == maTk);

    public List<TaiKhoan> GetAll() =>
        _db.TaiKhoans
            .Include(t => t.KhachHang)
            .Include(t => t.NhanVien)
            .OrderByDescending(t => t.NgayTao)
            .ToList();

    public void InsertTaiKhoan(TaiKhoan tk)
    {
        _db.TaiKhoans.Add(tk);
        _db.SaveChanges();
    }

    public void UpdateTaiKhoan(TaiKhoan tk)
    {
        _db.TaiKhoans.Update(tk);
        _db.SaveChanges();
    }

    public KhachHang? GetKhachHangByTaiKhoan(int maTk) =>
        _db.KhachHangs.FirstOrDefault(k => k.MaTK == maTk);

    public KhachHang? GetKhachHangByMaKh(int maKh) =>
        _db.KhachHangs.AsNoTracking().FirstOrDefault(k => k.MaKH == maKh);

    public List<KhachHang> ListKhachHangForDropdown() =>
        _db.KhachHangs.AsNoTracking().OrderBy(k => k.HoTen).ThenBy(k => k.MaKH).Take(800).ToList();

    public void InsertKhachHang(KhachHang kh)
    {
        _db.KhachHangs.Add(kh);
        _db.SaveChanges();
    }

    public void UpdateKhachHang(KhachHang kh)
    {
        _db.KhachHangs.Update(kh);
        _db.SaveChanges();
    }

    public NhanVien? GetNhanVienByMaTk(int maTk) =>
        _db.NhanViens.FirstOrDefault(n => n.MaTK == maTk);

    public void InsertNhanVien(NhanVien nv)
    {
        _db.NhanViens.Add(nv);
        _db.SaveChanges();
    }

    public void UpdateNhanVien(NhanVien nv)
    {
        _db.NhanViens.Update(nv);
        _db.SaveChanges();
    }

    /// <summary>Xóa tài khoản nhân viên và hồ sơ NhanVien liên kết.</summary>
    public void DeleteStaffTaiKhoan(int maTk)
    {
        var u = _db.TaiKhoans.Include(t => t.NhanVien).FirstOrDefault(t => t.MaTK == maTk);
        if (u == null)
            return;
        if (u.NhanVien != null)
            _db.NhanViens.Remove(u.NhanVien);
        _db.TaiKhoans.Remove(u);
        _db.SaveChanges();
    }
}
