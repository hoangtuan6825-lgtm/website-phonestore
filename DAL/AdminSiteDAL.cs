using Microsoft.EntityFrameworkCore;
using PhoneStore.Infrastructure;
using PhoneStore.Models.Entities;

namespace PhoneStore.DAL;

public sealed class AdminSiteDAL
{
    private readonly PhoneStoreDbContext _db;

    public AdminSiteDAL(PhoneStoreDbContext db) => _db = db;

    #region CauHinhSite

    public CauHinhSite GetOrCreateSettings()
    {
        var row = _db.CauHinhSites.OrderBy(x => x.MaCH).FirstOrDefault();
        if (row != null)
            return row;
        row = new CauHinhSite { TenHienThi = "PhoneStore", NgayCapNhatUtc = DateTime.UtcNow };
        _db.CauHinhSites.Add(row);
        _db.SaveChanges();
        return row;
    }

    public void SaveSettings(CauHinhSite input)
    {
        var s = GetOrCreateSettings();
        s.TenHienThi = string.IsNullOrWhiteSpace(input.TenHienThi) ? "PhoneStore" : input.TenHienThi.Trim();
        s.Hotline = TrimOrNull(input.Hotline);
        s.EmailLienHe = TrimOrNull(input.EmailLienHe);
        s.LogoUrl = TrimOrNull(input.LogoUrl);
        s.CheDoBaoTri = input.CheDoBaoTri;
        s.ThongBaoBanner = TrimOrNull(input.ThongBaoBanner);
        s.NgayCapNhatUtc = DateTime.UtcNow;
        _db.SaveChanges();
    }

    static string? TrimOrNull(string? x) => string.IsNullOrWhiteSpace(x) ? null : x.Trim();

    #endregion

    #region Media

    public List<TapTinMedia> ListMedia(string? keyword, string? loaiMime)
    {
        var q = _db.TapTinMedias.AsQueryable();
        if (!string.IsNullOrWhiteSpace(keyword))
        {
            var k = keyword.Trim();
            q = q.Where(m =>
                m.TenFile.Contains(k) ||
                m.DuongDan.Contains(k));
        }

        if (!string.IsNullOrWhiteSpace(loaiMime) && loaiMime != "__all")
        {
            if (loaiMime == "image")
                q = q.Where(m => m.LoaiMime != null && m.LoaiMime.StartsWith("image/"));
            else
                q = q.Where(m => m.LoaiMime != null && m.LoaiMime.Contains(loaiMime));
        }

        return q.OrderByDescending(m => m.NgayTaiUtc).ToList();
    }

    public TapTinMedia AddMediaRecord(string tenHienThi, string duongDan, string? mime, long size)
    {
        var e = new TapTinMedia
        {
            TenFile = tenHienThi,
            DuongDan = duongDan,
            LoaiMime = mime,
            KichThuocByte = size,
            NgayTaiUtc = DateTime.UtcNow
        };
        _db.TapTinMedias.Add(e);
        _db.SaveChanges();
        return e;
    }

    public TapTinMedia? GetMedia(int id) => _db.TapTinMedias.Find(id);

    public bool TryDeleteMedia(int id, string webRootPath, out string? error)
    {
        error = null;
        var e = _db.TapTinMedias.Find(id);
        if (e == null)
        {
            error = "Không tìm thấy file.";
            return false;
        }

        if (e.DuongDan.StartsWith("/uploads/media/", StringComparison.OrdinalIgnoreCase))
        {
            var rel = e.DuongDan.TrimStart('/').Replace('/', Path.DirectorySeparatorChar);
            var full = Path.Combine(webRootPath, rel);
            try
            {
                if (File.Exists(full))
                    File.Delete(full);
            }
            catch (Exception ex)
            {
                error = ex.Message;
                return false;
            }
        }

        _db.TapTinMedias.Remove(e);
        _db.SaveChanges();
        return true;
    }

    #endregion

    #region Chi nhánh

    public List<ChiNhanh> ListBranches() =>
        _db.ChiNhanhs.OrderBy(x => x.MaChiNhanh).ToList();

    public ChiNhanh? GetBranch(int id) => _db.ChiNhanhs.Find(id);

    public void SaveBranch(ChiNhanh model)
    {
        model.MaChiNhanh = model.MaChiNhanh.Trim();
        model.TenChiNhanh = model.TenChiNhanh.Trim();
        model.KhuVuc = TrimOrNull(model.KhuVuc);
        if (model.MaCN == 0)
        {
            _db.ChiNhanhs.Add(model);
        }
        else
        {
            var e = _db.ChiNhanhs.Find(model.MaCN) ?? throw new InvalidOperationException("Không tìm thấy chi nhánh.");
            e.MaChiNhanh = model.MaChiNhanh;
            e.TenChiNhanh = model.TenChiNhanh;
            e.KhuVuc = model.KhuVuc;
            e.HoatDong = model.HoatDong;
        }

        _db.SaveChanges();
    }

    public void DeleteBranch(int id)
    {
        var e = _db.ChiNhanhs.Find(id);
        if (e == null)
            return;
        _db.ChiNhanhs.Remove(e);
        _db.SaveChanges();
    }

    #endregion

    #region Banner

    public List<BannerQC> ListBanners(string? viTri, string? trangThai)
    {
        var q = _db.BannerQCs.AsQueryable();
        if (!string.IsNullOrWhiteSpace(viTri))
            q = q.Where(b => b.ViTri == viTri);
        if (!string.IsNullOrWhiteSpace(trangThai) && trangThai != "__all")
            q = q.Where(b => b.TrangThai == trangThai);
        return q.OrderBy(b => b.ThuTu).ThenBy(b => b.MaBanner).ToList();
    }

    /// <summary>Banner «Đang chạy», trong khung ngày (UTC). <paramref name="requireImage"/> — chỉ dòng có <see cref="BannerQC.UrlAnh"/>.</summary>
    public List<BannerQC> ListPublishedBannersUtc(DateTime utcNow, string viTri, bool requireImage = true)
    {
        var q = _db.BannerQCs.AsNoTracking()
            .Where(b => b.ViTri == viTri && b.TrangThai == "Đang chạy")
            .Where(b => b.TuNgayUtc == null || utcNow >= b.TuNgayUtc)
            .Where(b => b.DenNgayUtc == null || utcNow <= b.DenNgayUtc);

        if (requireImage)
            q = q.Where(b => b.UrlAnh != null && b.UrlAnh != "");

        return q.OrderBy(b => b.ThuTu).ThenBy(b => b.MaBanner).ToList();
    }

    /// <summary>Banner carousel đầu trang chủ — alias <see cref="ListPublishedBannersUtc"/> HOME_TOP có ảnh.</summary>
    public List<BannerQC> ListPublishedHeroBannersUtc(DateTime utcNow, string viTri = "HOME_TOP") =>
        ListPublishedBannersUtc(utcNow, viTri, requireImage: true);

    public BannerQC? GetBanner(int id) => _db.BannerQCs.Find(id);

    public void SaveBanner(BannerQC model)
    {
        model.ViTri = model.ViTri.Trim();
        model.TieuDe = model.TieuDe.Trim();
        model.TrangThai = model.TrangThai.Trim();
        model.UrlAnh = TrimOrNull(model.UrlAnh);
        model.UrlLienKet = TrimOrNull(model.UrlLienKet);
        if (model.MaBanner == 0)
            _db.BannerQCs.Add(model);
        else
        {
            var e = _db.BannerQCs.Find(model.MaBanner) ?? throw new InvalidOperationException("Không tìm thấy banner.");
            e.ViTri = model.ViTri;
            e.TieuDe = model.TieuDe;
            e.TrangThai = model.TrangThai;
            e.TuNgayUtc = model.TuNgayUtc;
            e.DenNgayUtc = model.DenNgayUtc;
            e.UrlAnh = model.UrlAnh;
            e.UrlLienKet = model.UrlLienKet;
            e.ThuTu = model.ThuTu;
        }

        _db.SaveChanges();
    }

    public void DeleteBanner(int id)
    {
        var e = _db.BannerQCs.Find(id);
        if (e == null)
            return;
        _db.BannerQCs.Remove(e);
        _db.SaveChanges();
    }

    #endregion

    #region FAQ

    public List<FaqMuc> ListFaqs() =>
        _db.FaqMucs.OrderBy(x => x.ThuTu).ThenBy(x => x.MaFAQ).ToList();

    public List<FaqMuc> ListPublishedFaqs() =>
        _db.FaqMucs
            .Where(x => x.HienThi)
            .OrderBy(x => x.ThuTu)
            .ThenBy(x => x.MaFAQ)
            .ToList();

    public FaqMuc? GetFaq(int id) => _db.FaqMucs.Find(id);

    public void SaveFaq(FaqMuc model)
    {
        model.CauHoi = model.CauHoi.Trim();
        model.TraLoi = model.TraLoi.Trim();
        if (model.MaFAQ == 0)
            _db.FaqMucs.Add(model);
        else
        {
            var e = _db.FaqMucs.Find(model.MaFAQ) ?? throw new InvalidOperationException("Không tìm thấy FAQ.");
            e.CauHoi = model.CauHoi;
            e.TraLoi = model.TraLoi;
            e.HienThi = model.HienThi;
            e.ThuTu = model.ThuTu;
        }

        _db.SaveChanges();
    }

    public void DeleteFaq(int id)
    {
        var e = _db.FaqMucs.Find(id);
        if (e == null)
            return;
        _db.FaqMucs.Remove(e);
        _db.SaveChanges();
    }

    #endregion

    #region Liên hệ

    public List<TinNhanLienHe> ListContacts(string? keyword, string? trangThai)
    {
        var q = _db.TinNhanLienHes.AsQueryable();
        if (!string.IsNullOrWhiteSpace(trangThai) && trangThai != "__all")
            q = q.Where(x => x.TrangThai == trangThai);
        if (!string.IsNullOrWhiteSpace(keyword))
        {
            var k = keyword.Trim();
            q = q.Where(x =>
                x.HoTen.Contains(k) ||
                x.Email.Contains(k) ||
                x.TieuDe.Contains(k) ||
                x.NoiDung.Contains(k));
        }

        return q.OrderByDescending(x => x.NgayGuiUtc).ToList();
    }

    public TinNhanLienHe? GetContact(int id) => _db.TinNhanLienHes.Find(id);

    public void AddContact(string hoTen, string email, string tieuDe, string noiDung)
    {
        _db.TinNhanLienHes.Add(new TinNhanLienHe
        {
            HoTen = hoTen.Trim(),
            Email = email.Trim(),
            TieuDe = tieuDe.Trim(),
            NoiDung = noiDung.Trim(),
            NgayGuiUtc = DateTime.UtcNow,
            TrangThai = "Chưa đọc"
        });
        _db.SaveChanges();
    }

    public void SetContactStatus(int id, string trangThai)
    {
        var e = _db.TinNhanLienHes.Find(id) ?? throw new InvalidOperationException("Không tìm thấy tin.");
        e.TrangThai = trangThai.Trim();
        _db.SaveChanges();
    }

    public void DeleteContact(int id)
    {
        var e = _db.TinNhanLienHes.Find(id);
        if (e == null)
            return;
        _db.TinNhanLienHes.Remove(e);
        _db.SaveChanges();
    }

    #endregion

    #region Blog

    public List<DanhMucBaiViet> ListPostCategories() =>
        _db.DanhMucBaiViets.OrderBy(x => x.ThuTu).ThenBy(x => x.MaDMBV).ToList();

    public DanhMucBaiViet? GetPostCategory(int id) => _db.DanhMucBaiViets.Find(id);

    public void SavePostCategory(DanhMucBaiViet model)
    {
        model.TenDanhMuc = model.TenDanhMuc.Trim();
        var slugBase = string.IsNullOrWhiteSpace(model.Slug)
            ? TextSlug.Slugify(model.TenDanhMuc, "danh-muc")
            : TextSlug.Slugify(model.Slug, "danh-muc");

        if (model.MaDMBV == 0)
        {
            slugBase = TextSlug.EnsureUniqueSlug(slugBase,
                s => _db.DanhMucBaiViets.Any(x => x.Slug == s));
            _db.DanhMucBaiViets.Add(new DanhMucBaiViet
            {
                TenDanhMuc = model.TenDanhMuc,
                Slug = slugBase,
                ThuTu = model.ThuTu
            });
        }
        else
        {
            var e = _db.DanhMucBaiViets.Find(model.MaDMBV)
                    ?? throw new InvalidOperationException("Không tìm thấy danh mục.");
            e.TenDanhMuc = model.TenDanhMuc;
            slugBase = TextSlug.EnsureUniqueSlug(slugBase,
                s => _db.DanhMucBaiViets.Any(x => x.Slug == s && x.MaDMBV != e.MaDMBV));
            e.Slug = slugBase;
            e.ThuTu = model.ThuTu;
        }

        _db.SaveChanges();
    }

    public void DeletePostCategory(int id)
    {
        if (_db.BaiViets.Any(b => b.MaDMBV == id))
            throw new InvalidOperationException("Còn bài viết trong danh mục — không xóa được.");
        var e = _db.DanhMucBaiViets.Find(id);
        if (e == null)
            return;
        _db.DanhMucBaiViets.Remove(e);
        _db.SaveChanges();
    }

    public List<BaiViet> ListPosts(string? keyword, int? maDmbv, string? trangThai)
    {
        var q = _db.BaiViets.Include(b => b.DanhMucBaiViet).AsQueryable();
        if (maDmbv is > 0)
            q = q.Where(b => b.MaDMBV == maDmbv.Value);
        if (!string.IsNullOrWhiteSpace(trangThai) && trangThai != "__all")
            q = q.Where(b => b.TrangThai == trangThai);
        if (!string.IsNullOrWhiteSpace(keyword))
        {
            var k = keyword.Trim();
            q = q.Where(b => b.TieuDe.Contains(k) || b.Slug.Contains(k) || (b.TomTat != null && b.TomTat.Contains(k)));
        }

        return q.OrderByDescending(b => b.NgayTaoUtc).ToList();
    }

    public List<BaiViet> ListPublishedPosts()
    {
        var now = DateTime.UtcNow;
        return _db.BaiViets
            .Include(b => b.DanhMucBaiViet)
            .Where(b => b.TrangThai == "Đăng" && (b.NgayXuatBanUtc == null || b.NgayXuatBanUtc <= now))
            .OrderByDescending(b => b.NgayXuatBanUtc ?? b.NgayTaoUtc)
            .ToList();
    }

    public BaiViet? GetPostBySlug(string slug) =>
        _db.BaiViets
            .Include(b => b.DanhMucBaiViet)
            .FirstOrDefault(b => b.Slug == slug);

    public BaiViet? GetPost(int id) =>
        _db.BaiViets.Include(b => b.DanhMucBaiViet).FirstOrDefault(b => b.MaBV == id);

    public void SavePost(BaiViet model)
    {
        if (!_db.DanhMucBaiViets.Any(d => d.MaDMBV == model.MaDMBV))
            throw new InvalidOperationException("Danh mục không tồn tại.");

        model.TieuDe = model.TieuDe.Trim();
        model.TomTat = TrimOrNull(model.TomTat);
        model.NoiDung = model.NoiDung.Trim();
        model.TrangThai = model.TrangThai.Trim();

        if (model.MaBV == 0)
        {
            model.Slug = TextSlug.EnsureUniqueSlug(
                TextSlug.Slugify(model.TieuDe),
                s => _db.BaiViets.Any(b => b.Slug == s));
            model.NgayTaoUtc = DateTime.UtcNow;
            if (model.TrangThai == "Đăng" && model.NgayXuatBanUtc == null)
                model.NgayXuatBanUtc = DateTime.UtcNow;
            _db.BaiViets.Add(model);
        }
        else
        {
            var e = _db.BaiViets.Find(model.MaBV) ?? throw new InvalidOperationException("Không tìm thấy bài viết.");
            e.MaDMBV = model.MaDMBV;
            e.TieuDe = model.TieuDe;
            e.TomTat = model.TomTat;
            e.NoiDung = model.NoiDung;
            e.TrangThai = model.TrangThai;

            var desiredSlug = string.IsNullOrWhiteSpace(model.Slug)
                ? TextSlug.Slugify(model.TieuDe)
                : TextSlug.Slugify(model.Slug);
            if (!string.Equals(e.Slug, desiredSlug, StringComparison.Ordinal))
            {
                e.Slug = TextSlug.EnsureUniqueSlug(desiredSlug, s =>
                    _db.BaiViets.Any(b => b.Slug == s && b.MaBV != e.MaBV));
            }

            e.NgayXuatBanUtc = model.NgayXuatBanUtc;
            if (model.TrangThai == "Đăng" && e.NgayXuatBanUtc == null)
                e.NgayXuatBanUtc = DateTime.UtcNow;
        }

        _db.SaveChanges();
    }

    public void DeletePost(int id)
    {
        var e = _db.BaiViets.Find(id);
        if (e == null)
            return;
        _db.BaiViets.Remove(e);
        _db.SaveChanges();
    }

    #endregion
}
