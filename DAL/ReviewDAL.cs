using Microsoft.EntityFrameworkCore;
using PhoneStore.Models.Entities;

namespace PhoneStore.DAL;

public class ReviewDAL
{
    private readonly PhoneStoreDbContext _db;

    public ReviewDAL(PhoneStoreDbContext db) => _db = db;

    public List<DanhGia> GetByProduct(int maSp) =>
        _db.DanhGias
            .Include(d => d.KhachHang)
            .Where(d => d.MaSP == maSp)
            .OrderByDescending(d => d.NgayDG)
            .ToList();

    public (double AverageStars, int Count) GetRatingSummary(int maSp)
    {
        var q = _db.DanhGias.Where(d => d.MaSP == maSp);
        if (!q.Any())
            return (0, 0);
        return (Math.Round(q.Average(d => (double)d.SoSao), 1), q.Count());
    }

    public void Insert(DanhGia dg)
    {
        _db.DanhGias.Add(dg);
        _db.SaveChanges();
    }
}
