using PhoneStore.Models.Entities;

namespace PhoneStore.DAL;

public class BrandDAL
{
    private readonly PhoneStoreDbContext _db;

    public BrandDAL(PhoneStoreDbContext db) => _db = db;

    public List<HangSanXuat> GetAll() => _db.HangSanXuats.OrderBy(x => x.TenHang).ToList();

    public HangSanXuat? GetById(int id) => _db.HangSanXuats.Find(id);

    public void Insert(HangSanXuat e)
    {
        _db.HangSanXuats.Add(e);
        _db.SaveChanges();
    }

    public void Update(HangSanXuat e)
    {
        _db.HangSanXuats.Update(e);
        _db.SaveChanges();
    }

    public void Delete(int id)
    {
        var e = _db.HangSanXuats.Find(id);
        if (e != null)
        {
            _db.HangSanXuats.Remove(e);
            _db.SaveChanges();
        }
    }
}
