using Microsoft.EntityFrameworkCore;
using PhoneStore.Models.Entities;

namespace PhoneStore.DAL;

public class CartDAL
{
    private readonly PhoneStoreDbContext _db;

    public CartDAL(PhoneStoreDbContext db) => _db = db;

    public List<GioHang> GetByKhachHang(int maKh) =>
        _db.GioHangs
            .Include(g => g.SanPham)
            .Where(g => g.MaKH == maKh)
            .ToList();

    public GioHang? FindLine(int maKh, int maSp) =>
        _db.GioHangs.FirstOrDefault(g => g.MaKH == maKh && g.MaSP == maSp);

    public void AddOrUpdate(int maKh, int maSp, int qty)
    {
        var line = FindLine(maKh, maSp);
        if (line == null)
        {
            _db.GioHangs.Add(new GioHang { MaKH = maKh, MaSP = maSp, SoLuong = qty });
        }
        else
        {
            line.SoLuong = qty;
            _db.GioHangs.Update(line);
        }

        _db.SaveChanges();
    }

    public void RemoveLine(int maKh, int maSp)
    {
        var line = FindLine(maKh, maSp);
        if (line != null)
        {
            _db.GioHangs.Remove(line);
            _db.SaveChanges();
        }
    }

    public void Clear(int maKh)
    {
        var items = _db.GioHangs.Where(g => g.MaKH == maKh);
        _db.GioHangs.RemoveRange(items);
        _db.SaveChanges();
    }
}
