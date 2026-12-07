using PhoneStore.DAL;
using PhoneStore.Models.Entities;

namespace PhoneStore.BLL;

public class CategoryBLL
{
    private readonly CategoryDAL _dal;

    public CategoryBLL(CategoryDAL dal) => _dal = dal;

    public List<DanhMuc> GetAll() => _dal.GetAll();

    public DanhMuc? GetById(int id) => _dal.GetById(id);

    public DanhMuc? GetByTenDm(string tenDm) => _dal.FindByTenDm(tenDm);

    public void Save(DanhMuc model)
    {
        if (model.MaDM == 0)
            _dal.Insert(model);
        else
            _dal.Update(model);
    }

    public void Delete(int id) => _dal.Delete(id);
}
