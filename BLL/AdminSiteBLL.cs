using Microsoft.Extensions.Caching.Memory;
using PhoneStore.DAL;
using PhoneStore.Models.Entities;

namespace PhoneStore.BLL;

public sealed class AdminSiteBLL
{
    private readonly AdminSiteDAL _dal;
    private readonly IMemoryCache _cache;

    private const string CacheKeySettings = "pub:CauHinhSite";

    public AdminSiteBLL(AdminSiteDAL dal, IMemoryCache cache)
    {
        _dal = dal;
        _cache = cache;
    }

    public void InvalidatePublicSettingsCache() => _cache.Remove(CacheKeySettings);

    /// <summary>Cấu hình hiển thị storefront — có cache ngắn.</summary>
    public CauHinhSite GetPublicSettingsCached(TimeSpan? ttl = null)
    {
        var t = ttl ?? TimeSpan.FromMinutes(2);
        return _cache.GetOrCreate(CacheKeySettings, e =>
        {
            e.AbsoluteExpirationRelativeToNow = t;
            return _dal.GetOrCreateSettings();
        })!;
    }

    public CauHinhSite GetSettings() => _dal.GetOrCreateSettings();

    public void SaveSettings(CauHinhSite model)
    {
        _dal.SaveSettings(model);
        InvalidatePublicSettingsCache();
    }

    public List<TapTinMedia> ListMedia(string? keyword, string? loaiMime) =>
        _dal.ListMedia(keyword, loaiMime);

    public TapTinMedia AddMediaRecord(string tenHienThi, string duongDan, string? mime, long size) =>
        _dal.AddMediaRecord(tenHienThi, duongDan, mime, size);

    public bool TryDeleteMedia(int id, string webRootPath, out string? error) =>
        _dal.TryDeleteMedia(id, webRootPath, out error);

    public List<ChiNhanh> ListBranches() => _dal.ListBranches();

    public ChiNhanh? GetBranch(int id) => _dal.GetBranch(id);

    public void SaveBranch(ChiNhanh model)
    {
        _dal.SaveBranch(model);
        InvalidatePublicSettingsCache();
    }

    public void DeleteBranch(int id)
    {
        _dal.DeleteBranch(id);
        InvalidatePublicSettingsCache();
    }

    public List<BannerQC> ListBanners(string? viTri, string? trangThai) =>
        _dal.ListBanners(viTri, trangThai);

    public List<BannerQC> ListPublishedHeroBannersUtc(DateTime utcNow) =>
        _dal.ListPublishedHeroBannersUtc(utcNow);

    /// <summary>Banner storefront theo vị trí (HOME_SUB, CATEGORY, …).</summary>
    public List<BannerQC> ListPublishedBannersUtc(DateTime utcNow, string viTri) =>
        _dal.ListPublishedBannersUtc(utcNow, viTri);

    public BannerQC? GetBanner(int id) => _dal.GetBanner(id);

    public void SaveBanner(BannerQC model)
    {
        _dal.SaveBanner(model);
        InvalidatePublicSettingsCache();
    }

    public void DeleteBanner(int id)
    {
        _dal.DeleteBanner(id);
        InvalidatePublicSettingsCache();
    }

    public List<FaqMuc> ListFaqs() => _dal.ListFaqs();

    public List<FaqMuc> ListPublishedFaqs() => _dal.ListPublishedFaqs();

    public FaqMuc? GetFaq(int id) => _dal.GetFaq(id);

    public void SaveFaq(FaqMuc model)
    {
        _dal.SaveFaq(model);
        InvalidatePublicSettingsCache();
    }

    public void DeleteFaq(int id)
    {
        _dal.DeleteFaq(id);
        InvalidatePublicSettingsCache();
    }

    public List<TinNhanLienHe> ListContacts(string? keyword, string? trangThai) =>
        _dal.ListContacts(keyword, trangThai);

    public TinNhanLienHe? GetContact(int id) => _dal.GetContact(id);

    public void AddContact(string hoTen, string email, string tieuDe, string noiDung) =>
        _dal.AddContact(hoTen, email, tieuDe, noiDung);

    public void SetContactStatus(int id, string trangThai) => _dal.SetContactStatus(id, trangThai);

    public void DeleteContact(int id) => _dal.DeleteContact(id);

    public List<DanhMucBaiViet> ListPostCategories() => _dal.ListPostCategories();

    public DanhMucBaiViet? GetPostCategory(int id) => _dal.GetPostCategory(id);

    public void SavePostCategory(DanhMucBaiViet model)
    {
        _dal.SavePostCategory(model);
        InvalidatePublicSettingsCache();
    }

    public void DeletePostCategory(int id)
    {
        _dal.DeletePostCategory(id);
        InvalidatePublicSettingsCache();
    }

    public List<BaiViet> ListPosts(string? keyword, int? maDmbv, string? trangThai) =>
        _dal.ListPosts(keyword, maDmbv, trangThai);

    public List<BaiViet> ListPublishedPosts() => _dal.ListPublishedPosts();

    public BaiViet? GetPostBySlug(string slug) => _dal.GetPostBySlug(slug);

    public BaiViet? GetPost(int id) => _dal.GetPost(id);

    public void SavePost(BaiViet model)
    {
        _dal.SavePost(model);
        InvalidatePublicSettingsCache();
    }

    public void DeletePost(int id)
    {
        _dal.DeletePost(id);
        InvalidatePublicSettingsCache();
    }
}
