using PhoneStore.DAL;
using PhoneStore.Models.Entities;

namespace PhoneStore.BLL;

public class BrandBLL
{
    private readonly BrandDAL _dal;

    public BrandBLL(BrandDAL dal) => _dal = dal;

    public List<HangSanXuat> GetAll() => _dal.GetAll();

    public HangSanXuat? GetById(int id) => _dal.GetById(id);

    public void Save(HangSanXuat model)
    {
        if (model.MaHang == 0)
            _dal.Insert(model);
        else
            _dal.Update(model);
    }

    public void Delete(int id) => _dal.Delete(id);
}
