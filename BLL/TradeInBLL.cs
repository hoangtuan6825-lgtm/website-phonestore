using PhoneStore.DAL;
using PhoneStore.Infrastructure;
using PhoneStore.Models.Entities;

namespace PhoneStore.BLL;

public class TradeInBLL
{
    private readonly TradeInDAL _dal;

    public TradeInBLL(TradeInDAL dal) => _dal = dal;

    public List<YeuCauThuCu> GetByKhachHang(int maKh) => _dal.GetByKhachHang(maKh);

    public List<YeuCauThuCu> GetAllForAdmin() => _dal.GetAllForAdmin();

    /// <summary>Gửi yêu cầu và trả về bản ghi đã lưu (có giá ước tính tạm).</summary>
    public YeuCauThuCu Submit(int maKh, string tenMayCu, string hangMay, string tinhTrang, string? moTaThem)
    {
        tenMayCu = tenMayCu?.Trim() ?? "";
        hangMay = string.IsNullOrWhiteSpace(hangMay) ? "Khác" : hangMay.Trim();
        tinhTrang = string.IsNullOrWhiteSpace(tinhTrang) ? "Trung bình" : tinhTrang.Trim();

        if (tenMayCu.Length < 3)
            throw new ArgumentException("Vui lòng mô tả dòng máy rõ hơn (ít nhất 3 ký tự).");

        if (!TradeInPricing.HangOptions.Contains(hangMay))
            hangMay = "Khác";
        if (!TradeInPricing.TinhTrangOptions.Contains(tinhTrang))
            tinhTrang = "Trung bình";

        var tam = TradeInPricing.Estimate(hangMay, tinhTrang, tenMayCu);

        var entity = new YeuCauThuCu
        {
            MaKH = maKh,
            TenMayCu = tenMayCu,
            HangMay = hangMay,
            TinhTrang = tinhTrang,
            MoTaThem = string.IsNullOrWhiteSpace(moTaThem) ? null : moTaThem.Trim(),
            NgayGuiUtc = DateTime.UtcNow,
            TrangThai = "Chờ xác nhận",
            GiaUocTinhTam = tam
        };

        _dal.Insert(entity);
        return entity;
    }

    public bool Approve(int maYc, decimal giaThu, string? ghiChuAdmin, out string? error) =>
        _dal.TryApprove(maYc, giaThu, ghiChuAdmin, out error);

    public bool Reject(int maYc, string? lyDo, out string? error) =>
        _dal.TryReject(maYc, lyDo, out error);
}
