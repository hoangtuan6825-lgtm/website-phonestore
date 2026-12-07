using PhoneStore.DAL;
using PhoneStore.Models.Entities;

namespace PhoneStore.BLL;

public class CartBLL
{
    private readonly CartDAL _dal;
    private readonly ProductDAL _productDal;

    public CartBLL(CartDAL dal, ProductDAL productDal)
    {
        _dal = dal;
        _productDal = productDal;
    }

    public List<GioHang> GetCartByUser(int maKh) => _dal.GetByKhachHang(maKh);

    public void AddToCart(int maKh, int maSp, int qty)
    {
        if (qty <= 0) return;
        var sp = _productDal.GetById(maSp) ?? throw new InvalidOperationException("Sản phẩm không tồn tại.");
        if (!sp.HienThi)
            throw new InvalidOperationException("Sản phẩm không còn được bày bán.");
        var existing = _dal.FindLine(maKh, maSp);
        var newQty = (existing?.SoLuong ?? 0) + qty;
        if (newQty > sp.SoLuong)
            throw new InvalidOperationException("Số lượng vượt quá tồn kho.");
        _dal.AddOrUpdate(maKh, maSp, newQty);
    }

    public void UpdateQuantity(int maKh, int maSp, int qty)
    {
        if (qty <= 0)
        {
            RemoveItem(maKh, maSp);
            return;
        }

        var sp = _productDal.GetById(maSp) ?? throw new InvalidOperationException("Sản phẩm không tồn tại.");
        if (!sp.HienThi)
            throw new InvalidOperationException("Sản phẩm không còn được bày bán.");
        if (qty > sp.SoLuong)
            throw new InvalidOperationException("Số lượng vượt quá tồn kho.");
        _dal.AddOrUpdate(maKh, maSp, qty);
    }

    public void RemoveItem(int maKh, int maSp) => _dal.RemoveLine(maKh, maSp);

    public void ClearCart(int maKh) => _dal.Clear(maKh);
}
