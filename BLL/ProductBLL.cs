using PhoneStore.DAL;
using PhoneStore.Models.DTOs;
using PhoneStore.Models.Entities;

namespace PhoneStore.BLL;

public class ProductBLL
{
    private readonly ProductDAL _dal;

    public ProductBLL(ProductDAL dal) => _dal = dal;

    public List<SanPham> GetAllProducts() => _dal.GetAll();

    public List<SanPham> GetProductsByDanhMuc(int maDm) => _dal.GetAllByMaDm(maDm);

    public SanPham? GetProductById(int id) => _dal.GetById(id);

    public SanPham? GetProductByIdForCustomer(int id) => _dal.GetByIdCatalog(id);

    public void AddProduct(SanPham sp) => _dal.Insert(sp);

    public void UpdateProduct(SanPham sp) => _dal.Update(sp);

    public void DeleteProduct(int id) => _dal.Delete(id);

    public List<SanPham> SearchProduct(string? keyword)
    {
        if (string.IsNullOrWhiteSpace(keyword))
            return _dal.GetAll();
        var k = keyword.Trim().ToLower();
        return _dal.Query().AsEnumerable()
            .Where(p => (p.TenSP ?? "").ToLower().Contains(k) || (p.CPU ?? "").ToLower().Contains(k))
            .ToList();
    }

    public (List<string> Rams, List<string> Roms) GetCatalogRamRomOptions(int? maDm, string? search) =>
        _dal.GetRamRomOptions(maDm, search);

    public List<SanPham> FilterProduct(
        int? maDm,
        int? maHang,
        decimal? giaMin,
        decimal? giaMax,
        string? ram,
        string? rom,
        string? search,
        int page,
        int pageSize,
        out int total) =>
        _dal.GetFilteredPaged(maDm, maHang, giaMin, giaMax, ram, rom, search, page, pageSize, out total);

    public List<SanPham> GetLatest(int count) =>
        ProductDAL.CollapseToVariantRepresentatives(_dal.QueryCatalog().AsEnumerable())
            .OrderByDescending(p => p.MaSP)
            .Take(count)
            .ToList();

    public List<SanPham> GetPromotionProducts(int page, int pageSize, out int total) =>
        _dal.GetPromotionPaged(page, pageSize, out total);

    public List<SanPham> GetTopByCategory(int maDm, int take) =>
        _dal.GetTopByCategory(maDm, take);

    public List<ProductSuggestDto> SearchSuggest(string? q, int take = 10) =>
        _dal.SearchSuggest(q ?? "", take);

    public List<SanPham> GetVariantGroup(int maSp) => _dal.GetVariantGroup(maSp);

    public List<SanPham> GetVariantGroupAdmin(int maSp) => _dal.GetVariantGroupAdmin(maSp);

    public bool SetProductVisibility(int maSp, bool hienThi) => _dal.TrySetHienThi(maSp, hienThi);

    public int DuplicateProduct(int maSp) => _dal.DuplicateProduct(maSp);
}
