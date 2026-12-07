using PhoneStore.DAL;
using PhoneStore.Models.Entities;

namespace PhoneStore.BLL;

public class VoucherBLL
{
    private readonly VoucherDAL _dal;

    public VoucherBLL(VoucherDAL dal) => _dal = dal;

    public List<MaGiamGia> GetAll() => _dal.GetAll();

    public IReadOnlyList<MaGiamGia> GetActiveVouchersForCheckoutUtc(DateTime utcNow) =>
        _dal.ListActiveForCustomerUtc(utcNow);

    public void Save(MaGiamGia model) => _dal.Save(model);

    public void Delete(int id) => _dal.Delete(id);

    public void ToggleActive(int id) => _dal.ToggleActive(id);

    /// <summary>Tính giảm giá cho hiển thị / validate trước khi tạo đơn.</summary>
    public decimal PreviewDiscount(string? voucherCode, decimal tamTinhHang) =>
        _dal.TryComputeDiscount(voucherCode, tamTinhHang, DateTime.UtcNow, out _, out _);

    public (decimal discount, int? maGg, string? codeSnap) ResolveForOrder(string? voucherCode, decimal tamTinhHang)
    {
        var d = _dal.TryComputeDiscount(voucherCode, tamTinhHang, DateTime.UtcNow, out var maGg, out var snap);
        return (d, maGg, snap);
    }
}
