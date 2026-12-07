using Microsoft.EntityFrameworkCore;
using PhoneStore.Models.Entities;

namespace PhoneStore.DAL;

public class VoucherDAL
{
    private readonly PhoneStoreDbContext _db;

    public VoucherDAL(PhoneStoreDbContext db) => _db = db;

    public static string NormalizeCode(string? code) =>
        string.IsNullOrWhiteSpace(code) ? "" : code.Trim().ToUpperInvariant();

    public List<MaGiamGia> GetAll() =>
        _db.MaGiamGias.OrderByDescending(x => x.MaGG).ToList();

    /// <summary>Mã đang bật, trong khung thời gian và còn lượt — hiển thị cho khách ở checkout.</summary>
    public List<MaGiamGia> ListActiveForCustomerUtc(DateTime utcNow) =>
        _db.MaGiamGias.AsNoTracking()
            .Where(v => v.HoatDong
                && utcNow >= v.NgayBatDauUtc
                && utcNow <= v.NgayKetThucUtc
                && (!v.SoLanToiDa.HasValue || v.SoLanDaDung < v.SoLanToiDa.Value))
            .OrderByDescending(v => v.MaGG)
            .ToList();

    public void Save(MaGiamGia model)
    {
        model.MaCode = NormalizeCode(model.MaCode);
        if (model.MaGG == 0)
        {
            _db.MaGiamGias.Add(model);
        }
        else
        {
            var cur = _db.MaGiamGias.Find(model.MaGG);
            if (cur == null)
                return;
            cur.MaCode = model.MaCode;
            cur.LaPhanTram = model.LaPhanTram;
            cur.GiaTri = model.GiaTri;
            cur.DonToiThieu = model.DonToiThieu;
            cur.NgayBatDauUtc = model.NgayBatDauUtc;
            cur.NgayKetThucUtc = model.NgayKetThucUtc;
            cur.SoLanToiDa = model.SoLanToiDa;
            cur.HoatDong = model.HoatDong;
            cur.GhiChu = model.GhiChu;
        }

        _db.SaveChanges();
    }

    public void Delete(int id)
    {
        var v = _db.MaGiamGias.Find(id);
        if (v != null)
        {
            _db.MaGiamGias.Remove(v);
            _db.SaveChanges();
        }
    }

    public void ToggleActive(int maGg)
    {
        var v = _db.MaGiamGias.Find(maGg);
        if (v != null)
        {
            v.HoatDong = !v.HoatDong;
            _db.SaveChanges();
        }
    }

    /// <summary>Tính số tiền giảm hợp lệ cho tạm tính hàng; trả MaGG khi áp được.</summary>
    public decimal TryComputeDiscount(string? voucherCode, decimal tamTinhHang, DateTime utcNow, out int? maGg, out string? codeSnapshot)
    {
        maGg = null;
        codeSnapshot = null;
        var norm = NormalizeCode(voucherCode);
        if (norm.Length == 0 || tamTinhHang <= 0)
            return 0;

        var v = _db.MaGiamGias.AsNoTracking().FirstOrDefault(x => x.MaCode == norm);
        if (v == null || !IsUsable(v, utcNow) || tamTinhHang < v.DonToiThieu)
            return 0;

        var raw = v.LaPhanTram
            ? tamTinhHang * (v.GiaTri / 100m)
            : v.GiaTri;
        if (raw <= 0)
            return 0;

        var discount = decimal.Round(Math.Min(raw, tamTinhHang), 0, MidpointRounding.AwayFromZero);
        if (discount <= 0)
            return 0;

        maGg = v.MaGG;
        codeSnapshot = v.MaCode;
        return discount;
    }

    public static bool IsUsable(MaGiamGia v, DateTime utcNow) =>
        v.HoatDong
        && utcNow >= v.NgayBatDauUtc
        && utcNow <= v.NgayKetThucUtc
        && (!v.SoLanToiDa.HasValue || v.SoLanDaDung < v.SoLanToiDa.Value);
}
