using PhoneStore.DAL;
using PhoneStore.Models.Entities;

namespace PhoneStore.BLL;

public class OrderBLL
{
    private readonly OrderDAL _dal;

    public OrderBLL(OrderDAL dal) => _dal = dal;

    public int CreateOrder(
        int maKh,
        string hoTenNhan,
        string diaChi,
        string sdt,
        string? ghiChu,
        string phuongThucThanhToan,
        decimal phiVanChuyen,
        string? maGiamGia) =>
        _dal.CreateOrderFromCart(maKh, hoTenNhan, diaChi, sdt, ghiChu, phuongThucThanhToan, phiVanChuyen, maGiamGia);

    public int CreateOrder(
        int maKh,
        string hoTenNhan,
        string diaChi,
        string sdt,
        string? ghiChu,
        string phuongThucThanhToan,
        decimal phiVanChuyen,
        string? maGiamGia,
        string trangThai) =>
        _dal.CreateOrderFromCart(maKh, hoTenNhan, diaChi, sdt, ghiChu, phuongThucThanhToan, phiVanChuyen, maGiamGia, trangThai);

    public List<DonHang> GetOrders() => _dal.GetAll();

    public List<DonHang> GetOrdersByCustomer(int maKh) => _dal.GetByKhachHang(maKh);

    public DonHang? GetOrder(int id) => _dal.GetById(id);

    public void UpdateOrderStatus(int maDh, string status) => _dal.UpdateStatus(maDh, status);

    public bool TryCustomerCancelOrder(int maDh, int maKh) => _dal.TryCustomerCancelOrder(maDh, maKh);

    public bool TryCompleteGatewayPayment(int maDh, decimal amountVnd, bool paid, out string code, out string message) =>
        _dal.TryCompleteGatewayPayment(maDh, amountVnd, paid, out code, out message);

    public int CreateManualOrder(
        int maKh,
        IReadOnlyList<(int MaSP, int SoLuong)> lines,
        decimal phiVanChuyen,
        string phuongThucThanhToan,
        string hoTenNhan,
        string diaChiNhan,
        string sdtNhan,
        string? ghiChu,
        string? maGiamGia) =>
        _dal.CreateManualOrder(maKh, lines, phiVanChuyen, phuongThucThanhToan, hoTenNhan, diaChiNhan, sdtNhan, ghiChu, maGiamGia);

    public bool TryStaffUpdatePendingOrder(
        int maDh,
        IReadOnlyList<(int MaSP, int SoLuong)> lines,
        decimal phiVanChuyen,
        string phuongThucThanhToan,
        string hoTenNhan,
        string diaChiNhan,
        string sdtNhan,
        string? ghiChu,
        string? maGiamGia,
        out string? error) =>
        _dal.TryStaffUpdatePendingOrder(maDh, lines, phiVanChuyen, phuongThucThanhToan, hoTenNhan, diaChiNhan, sdtNhan, ghiChu, maGiamGia, out error);

    public bool TryStaffDeleteOrder(int maDh, out string? error) =>
        _dal.TryStaffDeleteOrder(maDh, out error);
}
