using Microsoft.EntityFrameworkCore;
using PhoneStore.Infrastructure;
using PhoneStore.Models.Entities;

namespace PhoneStore.DAL;

public class OrderDAL
{
    private readonly PhoneStoreDbContext _db;
    private readonly VoucherDAL _vouchers;

    public OrderDAL(PhoneStoreDbContext db, VoucherDAL vouchers)
    {
        _db = db;
        _vouchers = vouchers;
    }

    public List<DonHang> GetAll() =>
        _db.DonHangs
            .Include(d => d.KhachHang)
            .Include(d => d.ChiTietDonHangs).ThenInclude(c => c.SanPham)
            .OrderByDescending(d => d.NgayDat)
            .ToList();

    public List<DonHang> GetByKhachHang(int maKh) =>
        _db.DonHangs
            .Include(d => d.ChiTietDonHangs).ThenInclude(c => c.SanPham)
            .Where(d => d.MaKH == maKh)
            .OrderByDescending(d => d.NgayDat)
            .ToList();

    public DonHang? GetById(int maDh) =>
        _db.DonHangs
            .Include(d => d.KhachHang)
            .Include(d => d.ChiTietDonHangs).ThenInclude(c => c.SanPham)
            .FirstOrDefault(d => d.MaDH == maDh);

    public void UpdateStatus(int maDh, string status)
    {
        using var tx = _db.Database.BeginTransaction();
        try
        {
            var dh = _db.DonHangs
                .Include(d => d.ChiTietDonHangs)
                .FirstOrDefault(d => d.MaDH == maDh);
            if (dh == null)
                return;

            var oldStatus = dh.TrangThai;
            if (ShouldUndoInventoryAndVoucher(oldStatus, status))
                RestoreStockAndUndoVoucherForOrder(dh);

            dh.TrangThai = status;
            _db.SaveChanges();
            tx.Commit();
        }
        catch
        {
            tx.Rollback();
            throw;
        }
    }

    /// <summary>Khách hủy khi đơn còn Chờ xác nhận — hoàn tồn kho một lần.</summary>
    public bool TryCustomerCancelOrder(int maDh, int maKh)
    {
        using var tx = _db.Database.BeginTransaction();
        try
        {
            var dh = _db.DonHangs
                .Include(d => d.ChiTietDonHangs)
                .FirstOrDefault(d => d.MaDH == maDh);
            if (dh == null || dh.MaKH != maKh)
                return false;
            if (!OrderWorkflow.CustomerCanCancel(dh.TrangThai))
                return false;

            RestoreStockAndUndoVoucherForOrder(dh);
            dh.TrangThai = "Đã hủý";
            _db.SaveChanges();
            tx.Commit();
            return true;
        }
        catch
        {
            tx.Rollback();
            throw;
        }
    }

    private static bool ShouldUndoInventoryAndVoucher(string oldStatus, string newStatus)
    {
        if (!string.Equals(newStatus, "Đã hủý", StringComparison.OrdinalIgnoreCase))
            return false;
        if (string.Equals(oldStatus, "Đã hủý", StringComparison.OrdinalIgnoreCase))
            return false;
        if (string.Equals(oldStatus, "Hoàn thành", StringComparison.OrdinalIgnoreCase))
            return false;
        return string.Equals(oldStatus, OrderWorkflow.AwaitingConfirm, StringComparison.OrdinalIgnoreCase)
            || string.Equals(oldStatus, OrderWorkflow.AwaitingPayment, StringComparison.OrdinalIgnoreCase)
            || string.Equals(oldStatus, OrderWorkflow.Shipping, StringComparison.OrdinalIgnoreCase);
    }

    private void RestoreStockAndUndoVoucherForOrder(DonHang dh)
    {
        RestoreStockForOrder(dh);
        UndoVoucherUseIfApplied(dh);
    }

    private void UndoVoucherUseIfApplied(DonHang dh)
    {
        if (!dh.MaGG.HasValue || dh.TienGiamGia <= 0)
            return;
        var vv = _db.MaGiamGias.FirstOrDefault(x => x.MaGG == dh.MaGG.Value);
        if (vv != null && vv.SoLanDaDung > 0)
            vv.SoLanDaDung--;
    }

    private void RestoreStockForOrder(DonHang dh)
    {
        foreach (var line in dh.ChiTietDonHangs)
        {
            var sp = _db.SanPhams.FirstOrDefault(s => s.MaSP == line.MaSP);
            if (sp != null)
                sp.SoLuong += line.SoLuong;
        }
    }

    /// <summary>Tạo đơn từ giỏ: chi tiết đơn, trừ tồn kho, xóa giỏ — trong một transaction.</summary>
    public int CreateOrderFromCart(
        int maKh,
        string hoTenNhan,
        string diaChiNhan,
        string sdtNhan,
        string? ghiChu,
        string phuongThucThanhToan,
        decimal phiVanChuyen,
        string? maGiamGia,
        string? trangThai = null)
    {
        using var tx = _db.Database.BeginTransaction();
        try
        {
            var utc = DateTime.UtcNow;
            var lines = _db.GioHangs
                .Include(g => g.SanPham)
                .Where(g => g.MaKH == maKh)
                .ToList();

            if (lines.Count == 0)
                throw new InvalidOperationException("Giỏ hàng trống.");

            decimal tamTinh = 0;
            foreach (var line in lines)
            {
                if (line.SanPham == null)
                    throw new InvalidOperationException("Sản phẩm không tồn tại.");
                if (line.SanPham.SoLuong < line.SoLuong)
                    throw new InvalidOperationException($"Không đủ tồn kho: {line.SanPham.TenSP}");
                tamTinh += line.SanPham.Gia * line.SoLuong;
            }

            var tienGiam = _vouchers.TryComputeDiscount(maGiamGia, tamTinh, utc, out var maGgFk, out var codeSnap);

            var tongThanhToan = tamTinh - tienGiam + phiVanChuyen;
            if (tongThanhToan < 0)
                throw new InvalidOperationException("Tổng thanh toán không hợp lệ.");

            var don = new DonHang
            {
                MaKH = maKh,
                NgayDat = utc,
                TongTien = tongThanhToan,
                PhiVanChuyen = phiVanChuyen,
                PhuongThucThanhToan = phuongThucThanhToan,
                TrangThai = string.IsNullOrWhiteSpace(trangThai) ? OrderWorkflow.AwaitingConfirm : trangThai,
                HoTenNhan = hoTenNhan,
                DiaChiNhan = diaChiNhan,
                SDTNhan = sdtNhan,
                GhiChu = ghiChu,
                MaGG = maGgFk,
                TienGiamGia = tienGiam,
                MaCodeGiamGia = codeSnap
            };
            _db.DonHangs.Add(don);
            _db.SaveChanges();

            if (maGgFk.HasValue)
            {
                var vv = _db.MaGiamGias.First(x => x.MaGG == maGgFk.Value);
                var recheck = _vouchers.TryComputeDiscount(codeSnap, tamTinh, utc, out var chkId, out _);
                if (recheck != tienGiam || chkId != maGgFk || !VoucherDAL.IsUsable(vv, utc))
                    throw new InvalidOperationException("Không áp dụng được mã giảm giá (hết lượt hoặc không còn hiệu lực).");

                vv.SoLanDaDung++;
            }

            foreach (var line in lines)
            {
                var sp = _db.SanPhams.First(s => s.MaSP == line.MaSP);
                _db.ChiTietDonHangs.Add(new ChiTietDonHang
                {
                    MaDH = don.MaDH,
                    MaSP = sp.MaSP,
                    SoLuong = line.SoLuong,
                    DonGia = sp.Gia
                });
                sp.SoLuong -= line.SoLuong;
            }

            _db.GioHangs.RemoveRange(lines);
            _db.SaveChanges();
            tx.Commit();
            return don.MaDH;
        }
        catch
        {
            tx.Rollback();
            throw;
        }
    }

    /// <summary>Xác nhận thanh toán cổng (VNPay/MoMo). Idempotent nếu đơn đã qua bước chờ thanh toán.</summary>
    public bool TryCompleteGatewayPayment(int maDh, decimal amountVnd, bool paid, out string code, out string message)
    {
        code = "99";
        message = "Không xử lý được.";
        using var tx = _db.Database.BeginTransaction();
        try
        {
            var dh = _db.DonHangs.FirstOrDefault(d => d.MaDH == maDh);
            if (dh == null)
            {
                code = "01";
                message = "Không tìm thấy đơn hàng.";
                tx.Rollback();
                return false;
            }

            var expected = decimal.Truncate(dh.TongTien);
            var incoming = decimal.Truncate(amountVnd);
            if (incoming != expected)
            {
                code = "04";
                message = "Số tiền không khớp đơn hàng.";
                tx.Rollback();
                return false;
            }

            if (string.Equals(dh.TrangThai, OrderWorkflow.Cancelled, StringComparison.OrdinalIgnoreCase))
            {
                code = "02";
                message = "Đơn đã hủy.";
                tx.Rollback();
                return false;
            }

            if (!OrderWorkflow.IsUnpaidGateway(dh.TrangThai))
            {
                code = "02";
                message = "Đơn đã được xác nhận thanh toán.";
                tx.Commit();
                return true;
            }

            if (!paid)
            {
                code = "00";
                message = "Giao dịch chưa thành công.";
                tx.Commit();
                return true;
            }

            dh.TrangThai = OrderWorkflow.AwaitingConfirm;
            _db.SaveChanges();
            tx.Commit();
            code = "00";
            message = "Xác nhận thanh toán thành công.";
            return true;
        }
        catch (Exception ex)
        {
            tx.Rollback();
            code = "99";
            message = ex.Message;
            return false;
        }
    }

    private static List<(int MaSP, int SoLuong)> NormalizeManualLines(IReadOnlyList<(int MaSP, int SoLuong)> lines) =>
        lines
            .Where(l => l.MaSP > 0 && l.SoLuong > 0)
            .GroupBy(l => l.MaSP)
            .Select(g => (g.Key, g.Sum(x => x.SoLuong)))
            .ToList();

    /// <summary>Tạo đơn thủ công (nhân viên): không đụng giỏ hàng.</summary>
    public int CreateManualOrder(
        int maKh,
        IReadOnlyList<(int MaSP, int SoLuong)> lines,
        decimal phiVanChuyen,
        string phuongThucThanhToan,
        string hoTenNhan,
        string diaChiNhan,
        string sdtNhan,
        string? ghiChu,
        string? maGiamGia)
    {
        using var tx = _db.Database.BeginTransaction();
        try
        {
            var utc = DateTime.UtcNow;
            if (!_db.KhachHangs.Any(k => k.MaKH == maKh))
                throw new InvalidOperationException("Khách hàng không tồn tại.");

            var normalized = NormalizeManualLines(lines);
            if (normalized.Count == 0)
                throw new InvalidOperationException("Đơn phải có ít nhất một dòng hàng (sản phẩm và số lượng).");

            decimal tamTinh = 0;
            foreach (var (maSp, qty) in normalized)
            {
                var sp = _db.SanPhams.FirstOrDefault(s => s.MaSP == maSp);
                if (sp == null)
                    throw new InvalidOperationException($"Sản phẩm #{maSp} không tồn tại.");
                if (sp.SoLuong < qty)
                    throw new InvalidOperationException($"Không đủ tồn kho: {sp.TenSP}");
                tamTinh += sp.Gia * qty;
            }

            var tienGiam = _vouchers.TryComputeDiscount(maGiamGia, tamTinh, utc, out var maGgFk, out var codeSnap);

            var tongThanhToan = tamTinh - tienGiam + phiVanChuyen;
            if (tongThanhToan < 0)
                throw new InvalidOperationException("Tổng thanh toán không hợp lệ.");

            var don = new DonHang
            {
                MaKH = maKh,
                NgayDat = utc,
                TongTien = tongThanhToan,
                PhiVanChuyen = phiVanChuyen,
                PhuongThucThanhToan = phuongThucThanhToan,
                TrangThai = "Chờ xác nhận",
                HoTenNhan = hoTenNhan,
                DiaChiNhan = diaChiNhan,
                SDTNhan = sdtNhan,
                GhiChu = ghiChu,
                MaGG = maGgFk,
                TienGiamGia = tienGiam,
                MaCodeGiamGia = codeSnap
            };
            _db.DonHangs.Add(don);
            _db.SaveChanges();

            if (maGgFk.HasValue)
            {
                var vv = _db.MaGiamGias.First(x => x.MaGG == maGgFk.Value);
                var recheck = _vouchers.TryComputeDiscount(codeSnap, tamTinh, utc, out var chkId, out _);
                if (recheck != tienGiam || chkId != maGgFk || !VoucherDAL.IsUsable(vv, utc))
                    throw new InvalidOperationException("Không áp dụng được mã giảm giá (hết lượt hoặc không còn hiệu lực).");

                vv.SoLanDaDung++;
            }

            foreach (var (maSp, qty) in normalized)
            {
                var sp = _db.SanPhams.First(s => s.MaSP == maSp);
                _db.ChiTietDonHangs.Add(new ChiTietDonHang
                {
                    MaDH = don.MaDH,
                    MaSP = sp.MaSP,
                    SoLuong = qty,
                    DonGia = sp.Gia
                });
                sp.SoLuong -= qty;
            }

            _db.SaveChanges();
            tx.Commit();
            return don.MaDH;
        }
        catch
        {
            tx.Rollback();
            throw;
        }
    }

    /// <summary>Chỉ khi đơn «Chờ xác nhận»: hoàn tồn/mã cũ, ghi lại chi tiết và trừ tồn mới.</summary>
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
        out string? error)
    {
        error = null;
        using var tx = _db.Database.BeginTransaction();
        try
        {
            var utc = DateTime.UtcNow;
            var dh = _db.DonHangs
                .Include(d => d.ChiTietDonHangs)
                .FirstOrDefault(d => d.MaDH == maDh);
            if (dh == null)
            {
                error = "Không tìm thấy đơn.";
                tx.Rollback();
                return false;
            }

            if (!string.Equals(dh.TrangThai, OrderWorkflow.AwaitingConfirm, StringComparison.OrdinalIgnoreCase))
            {
                error = "Chỉ sửa được đơn đang « Chờ xác nhận ».";
                tx.Rollback();
                return false;
            }

            var normalized = NormalizeManualLines(lines);
            if (normalized.Count == 0)
            {
                error = "Đơn phải có ít nhất một dòng hàng (sản phẩm và số lượng).";
                tx.Rollback();
                return false;
            }

            RestoreStockAndUndoVoucherForOrder(dh);

            foreach (var ct in dh.ChiTietDonHangs.ToList())
                _db.ChiTietDonHangs.Remove(ct);

            decimal tamTinh = 0;
            foreach (var (maSp, qty) in normalized)
            {
                var sp = _db.SanPhams.FirstOrDefault(s => s.MaSP == maSp);
                if (sp == null)
                {
                    error = $"Sản phẩm #{maSp} không tồn tại.";
                    tx.Rollback();
                    return false;
                }

                if (sp.SoLuong < qty)
                {
                    error = $"Không đủ tồn kho: {sp.TenSP}";
                    tx.Rollback();
                    return false;
                }

                tamTinh += sp.Gia * qty;
            }

            var tienGiam = _vouchers.TryComputeDiscount(maGiamGia, tamTinh, utc, out var maGgFk, out var codeSnap);
            var tongThanhToan = tamTinh - tienGiam + phiVanChuyen;
            if (tongThanhToan < 0)
            {
                error = "Tổng thanh toán không hợp lệ.";
                tx.Rollback();
                return false;
            }

            dh.HoTenNhan = hoTenNhan;
            dh.DiaChiNhan = diaChiNhan;
            dh.SDTNhan = sdtNhan;
            dh.GhiChu = ghiChu;
            dh.PhuongThucThanhToan = phuongThucThanhToan;
            dh.PhiVanChuyen = phiVanChuyen;
            dh.TongTien = tongThanhToan;
            dh.MaGG = maGgFk;
            dh.TienGiamGia = tienGiam;
            dh.MaCodeGiamGia = codeSnap;

            _db.SaveChanges();

            if (maGgFk.HasValue)
            {
                var vv = _db.MaGiamGias.First(x => x.MaGG == maGgFk.Value);
                var recheck = _vouchers.TryComputeDiscount(codeSnap, tamTinh, utc, out var chkId, out _);
                if (recheck != tienGiam || chkId != maGgFk || !VoucherDAL.IsUsable(vv, utc))
                {
                    error = "Không áp dụng được mã giảm giá (hết lượt hoặc không còn hiệu lực).";
                    tx.Rollback();
                    return false;
                }

                vv.SoLanDaDung++;
            }

            foreach (var (maSp, qty) in normalized)
            {
                var sp = _db.SanPhams.First(s => s.MaSP == maSp);
                _db.ChiTietDonHangs.Add(new ChiTietDonHang
                {
                    MaDH = dh.MaDH,
                    MaSP = sp.MaSP,
                    SoLuong = qty,
                    DonGia = sp.Gia
                });
                sp.SoLuong -= qty;
            }

            _db.SaveChanges();
            tx.Commit();
            return true;
        }
        catch (Exception ex)
        {
            tx.Rollback();
            error = ex.Message;
            return false;
        }
    }

    /// <summary>Xóa đơn (không cho đơn Hoàn thành). Hoàn tồn/mã nếu đơn chưa ở trạng thái Đã hủý.</summary>
    public bool TryStaffDeleteOrder(int maDh, out string? error)
    {
        error = null;
        using var tx = _db.Database.BeginTransaction();
        try
        {
            var dh = _db.DonHangs
                .Include(d => d.ChiTietDonHangs)
                .FirstOrDefault(d => d.MaDH == maDh);
            if (dh == null)
            {
                error = "Không tìm thấy đơn.";
                tx.Rollback();
                return false;
            }

            if (string.Equals(dh.TrangThai, "Hoàn thành", StringComparison.OrdinalIgnoreCase))
            {
                error = "Không xóa được đơn đã hoàn thành.";
                tx.Rollback();
                return false;
            }

            if (!string.Equals(dh.TrangThai, "Đã hủý", StringComparison.OrdinalIgnoreCase))
                RestoreStockAndUndoVoucherForOrder(dh);

            _db.ChiTietDonHangs.RemoveRange(dh.ChiTietDonHangs);
            _db.DonHangs.Remove(dh);
            _db.SaveChanges();
            tx.Commit();
            return true;
        }
        catch (Exception ex)
        {
            tx.Rollback();
            error = ex.Message;
            return false;
        }
    }
}
