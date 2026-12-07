using System.Text.RegularExpressions;
using Microsoft.EntityFrameworkCore;
using PhoneStore.Infrastructure;
using PhoneStore.Models.DTOs;
using PhoneStore.Models.Entities;

namespace PhoneStore.DAL;

public class ProductDAL
{
    private readonly PhoneStoreDbContext _db;

    public ProductDAL(PhoneStoreDbContext db) => _db = db;

    public IQueryable<SanPham> Query() =>
        _db.SanPhams
            .Include(s => s.DanhMuc)
            .Include(s => s.HangSanXuat);

    /// <summary>Chỉ sản phẩm đang bật hiển thị trên cửa hàng.</summary>
    public IQueryable<SanPham> QueryCatalog() =>
        Query().Where(p => p.HienThi);

    /// <summary>Lọc theo danh mục + từ khóa (TenSP, CPU) — chạy trên SQL.</summary>
    public static IQueryable<SanPham> ApplyCatalogScope(IQueryable<SanPham> q, int? maDm, string? search)
    {
        if (maDm.HasValue)
            q = q.Where(p => p.MaDM == maDm.Value);
        if (!string.IsNullOrWhiteSpace(search))
        {
            var k = search.Trim();
            q = q.Where(p =>
                (p.TenSP != null && p.TenSP.Contains(k)) ||
                (p.CPU != null && p.CPU.Contains(k)) ||
                (p.Sku != null && p.Sku.Contains(k)));
        }

        return q;
    }

    public (List<string> Rams, List<string> Roms) GetRamRomOptions(int? maDm, string? search)
    {
        var baseQ = ApplyCatalogScope(QueryCatalog(), maDm, search);
        var rams = baseQ
            .Where(p => p.RAM != null && p.RAM != "")
            .Select(p => p.RAM!)
            .Distinct()
            .OrderBy(r => r)
            .ToList();
        var roms = baseQ
            .Where(p => p.ROM != null && p.ROM != "")
            .Select(p => p.ROM!)
            .Distinct()
            .OrderBy(r => r)
            .ToList();
        return (rams, roms);
    }

    public List<SanPham> GetFilteredPaged(
        int? maDm,
        int? maHang,
        decimal? giaMin,
        decimal? giaMax,
        string? ram,
        string? rom,
        string? search,
        int page,
        int pageSize,
        out int total)
    {
        var q = ApplyCatalogScope(QueryCatalog(), maDm, search);
        if (maHang.HasValue)
            q = q.Where(p => p.MaHang == maHang);
        if (giaMin.HasValue)
            q = q.Where(p => p.Gia >= giaMin);
        if (giaMax.HasValue)
            q = q.Where(p => p.Gia <= giaMax);
        if (!string.IsNullOrWhiteSpace(ram))
            q = q.Where(p => p.RAM == ram);
        if (!string.IsNullOrWhiteSpace(rom))
            q = q.Where(p => p.ROM == rom);

        var collapsed = CollapseToVariantRepresentatives(q.AsEnumerable());
        total = collapsed.Count;
        return collapsed
            .OrderByDescending(p => p.MaSP)
            .Skip((page - 1) * pageSize)
            .Take(pageSize)
            .ToList();
    }

    /// <summary>Một đại diện mỗi dòng máy (tránh trùng màu trên lưới catalog).</summary>
    public static List<SanPham> CollapseToVariantRepresentatives(IEnumerable<SanPham> items) =>
        items
            .GroupBy(p => (p.MaDM, p.MaHang, BuildVariantKey(p.TenSP)))
            .Select(g => g.OrderBy(x => x.Gia).ThenBy(x => x.MaSP).First())
            .ToList();

    public List<SanPham> GetTopByCategory(int maDm, int take) =>
        CollapseToVariantRepresentatives(ApplyCatalogScope(QueryCatalog(), maDm, null).AsEnumerable())
            .OrderByDescending(p => p.MaSP)
            .Take(take)
            .ToList();

    public List<SanPham> GetAll() => Query().ToList();

    public List<SanPham> GetAllByMaDm(int maDm) =>
        Query().Where(p => p.MaDM == maDm).OrderByDescending(p => p.MaSP).ToList();

    public List<SanPham> GetPromotionPaged(int page, int pageSize, out int total)
    {
        var q = QueryCatalog().Where(p => p.GiaGoc.HasValue && p.GiaGoc.Value > p.Gia);
        var collapsed = CollapseToVariantRepresentatives(q.AsEnumerable());
        total = collapsed.Count;
        return collapsed
            .OrderByDescending(p => p.MaSP)
            .Skip((page - 1) * pageSize)
            .Take(pageSize)
            .ToList();
    }

    public SanPham? GetById(int id) =>
        Query().FirstOrDefault(s => s.MaSP == id);

    public SanPham? GetByIdCatalog(int id) =>
        QueryCatalog().FirstOrDefault(s => s.MaSP == id);

    /// <summary>
    /// Các SKU cùng &quot;dòng&quot; (cùng danh mục + hãng, tên sau khi bỏ hậu tố dung lượng / màu).
    /// Dùng cho ô chọn phiên bản và màu trên trang chi tiết.
    /// </summary>
    public List<SanPham> GetVariantGroup(int maSp)
    {
        var p = QueryCatalog().FirstOrDefault(s => s.MaSP == maSp);
        if (p == null)
            return new List<SanPham>();

        var key = BuildVariantKey(p.TenSP);
        if (string.IsNullOrWhiteSpace(key))
            return new List<SanPham>();

        var narrowed = QueryCatalog()
            .Where(x => x.MaDM == p.MaDM && x.MaHang == p.MaHang)
            .AsEnumerable()
            .Where(x => BuildVariantKey(x.TenSP) == key)
            .OrderBy(x => x.Gia)
            .ThenBy(x => x.MaSP)
            .ToList();

        return narrowed.Count > 1 ? narrowed : new List<SanPham>();
    }

    /// <summary>Bỏ phần dung lượng GB/TB và hậu tố màu (… ) ở cuối tên để nhóm phiên bản.</summary>
    public static string BuildVariantKey(string? tenSp) =>
        ProductVariantUi.BuildVariantKey(tenSp);

    /// <summary>Toàn bộ SKU cùng dòng (admin), luôn có ít nhất một phần tử nếu tồn tại MaSP.</summary>
    public List<SanPham> GetVariantGroupAdmin(int maSp)
    {
        var p = Query().FirstOrDefault(s => s.MaSP == maSp);
        if (p == null)
            return new List<SanPham>();

        var key = BuildVariantKey(p.TenSP);
        if (string.IsNullOrWhiteSpace(key))
            return new List<SanPham> { p };

        return Query()
            .Where(x => x.MaDM == p.MaDM && x.MaHang == p.MaHang)
            .AsEnumerable()
            .Where(x => BuildVariantKey(x.TenSP) == key)
            .OrderBy(x => x.Gia)
            .ThenBy(x => x.MaSP)
            .ToList();
    }

    public bool TrySetHienThi(int maSp, bool hienThi)
    {
        var e = _db.SanPhams.Find(maSp);
        if (e == null)
            return false;
        e.HienThi = hienThi;
        _db.SaveChanges();
        return true;
    }

    public int DuplicateProduct(int maSp)
    {
        var src = _db.SanPhams.AsNoTracking().FirstOrDefault(x => x.MaSP == maSp);
        if (src == null)
            return 0;

        var copy = new SanPham
        {
            TenSP = (src.TenSP ?? "Sản phẩm") + " (bản sao)",
            Gia = src.Gia,
            GiaGoc = src.GiaGoc,
            SoLuong = src.SoLuong,
            RAM = src.RAM,
            ROM = src.ROM,
            Pin = src.Pin,
            Camera = src.Camera,
            ManHinh = src.ManHinh,
            CPU = src.CPU,
            MauSac = src.MauSac,
            HinhAnh = src.HinhAnh,
            MoTa = src.MoTa,
            MaDM = src.MaDM,
            MaHang = src.MaHang,
            Sku = null,
            HienThi = src.HienThi
        };
        _db.SanPhams.Add(copy);
        _db.SaveChanges();
        return copy.MaSP;
    }

    public void Insert(SanPham sp)
    {
        _db.SanPhams.Add(sp);
        _db.SaveChanges();
    }

    public void Update(SanPham sp)
    {
        _db.SanPhams.Update(sp);
        _db.SaveChanges();
    }

    public void Delete(int id)
    {
        var sp = _db.SanPhams.Find(id);
        if (sp != null)
        {
            _db.SanPhams.Remove(sp);
            _db.SaveChanges();
        }
    }

    /// <summary>Gợi ý SP khi gõ ô tìm kiếm (tối đa <paramref name="take"/>).</summary>
    public List<ProductSuggestDto> SearchSuggest(string q, int take)
    {
        q = q.Trim();
        if (q.Length < 2 || take <= 0)
            return new List<ProductSuggestDto>();

        var rows = ApplyCatalogScope(QueryCatalog(), null, q)
            .OrderByDescending(p => p.MaSP)
            .Take(take)
            .ToList();

        return rows.ConvertAll(p => new ProductSuggestDto
        {
            MaSP = p.MaSP,
            TenSP = p.TenSP ?? "",
            Gia = p.Gia,
            HinhAnh = p.HinhAnh
        });
    }
}
