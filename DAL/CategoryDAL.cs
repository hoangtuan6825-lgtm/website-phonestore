using PhoneStore.Models.Entities;

namespace PhoneStore.DAL;

public class CategoryDAL
{
    private readonly PhoneStoreDbContext _db;

    public CategoryDAL(PhoneStoreDbContext db) => _db = db;

    public List<DanhMuc> GetAll() => _db.DanhMucs.OrderBy(x => x.TenDM).ToList();

    public DanhMuc? GetById(int id) => _db.DanhMucs.Find(id);

    public DanhMuc? FindByTenDm(string tenDm)
    {
        if (string.IsNullOrWhiteSpace(tenDm))
            return null;
        var t = tenDm.Trim();
        return _db.DanhMucs.AsEnumerable()
            .FirstOrDefault(x =>
                x.TenDM != null &&
                string.Equals(x.TenDM.Trim(), t, StringComparison.OrdinalIgnoreCase));
    }

    public void Insert(DanhMuc e)
    {
        _db.DanhMucs.Add(e);
        _db.SaveChanges();
    }

    public void Update(DanhMuc e)
    {
        _db.DanhMucs.Update(e);
        _db.SaveChanges();
    }

    public void Delete(int id)
    {
        var e = _db.DanhMucs.Find(id);
        if (e != null)
        {
            _db.DanhMucs.Remove(e);
            _db.SaveChanges();
        }
    }
}
