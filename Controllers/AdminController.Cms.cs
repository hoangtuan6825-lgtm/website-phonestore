using Microsoft.AspNetCore.Mvc;
using PhoneStore.Filters;
using PhoneStore.Infrastructure;
using PhoneStore.Models.Entities;
using PhoneStore.Models.ViewModels;

namespace PhoneStore.Controllers;

public partial class AdminController
{
    [AdminOnly]
    public IActionResult SystemSettings()
    {
        ViewData["Title"] = "Cấu hình hệ thống";
        return View(_siteBll.GetSettings());
    }

    [AdminOnly]
    [HttpPost]
    [ValidateAntiForgeryToken]
    public IActionResult SystemSettingsSave(CauHinhSite model)
    {
        _siteBll.SaveSettings(model);
        TempData["Message"] = "Đã lưu cấu hình site.";
        return RedirectToAction(nameof(SystemSettings));
    }

    [AdminOnly]
    public IActionResult MediaLibrary(string? q, string? loai, bool pick = false)
    {
        if (pick && string.IsNullOrWhiteSpace(loai))
            loai = "image";

        ViewBag.PickMode = pick;
        ViewData["Title"] = pick ? "Chọn ảnh — Thư viện" : "Files & Media";
        return View(new AdminMediaPageVm
        {
            Items = _siteBll.ListMedia(q, loai),
            Q = q ?? "",
            Loai = loai ?? ""
        });
    }

    [AdminOnly]
    [HttpPost]
    [ValidateAntiForgeryToken]
    public IActionResult MediaUpload(IFormFile? upload, bool pick = false)
    {
        try
        {
            var saved = MediaStorage.TrySave(_env, upload);
            if (saved == null)
            {
                TempData["Error"] = "Chọn file để tải lên.";
                return pick
                    ? RedirectToAction(nameof(MediaLibrary), new { pick = true, loai = "image" })
                    : RedirectToAction(nameof(MediaLibrary));
            }

            var (url, fileName, mime, size) = saved.Value;
            _siteBll.AddMediaRecord(fileName, url, mime, size);
            TempData["Message"] = "Đã lưu file vào thư viện.";
        }
        catch (Exception ex)
        {
            TempData["Error"] = ex.Message;
        }

        return pick
            ? RedirectToAction(nameof(MediaLibrary), new { pick = true, loai = "image" })
            : RedirectToAction(nameof(MediaLibrary));
    }

    [AdminOnly]
    [HttpPost]
    [ValidateAntiForgeryToken]
    public IActionResult MediaDelete(int id, bool pick = false)
    {
        if (!_siteBll.TryDeleteMedia(id, _env.WebRootPath, out var err))
            TempData["Error"] = err ?? "Không xóa được.";
        else
            TempData["Message"] = "Đã xóa bản ghi media.";

        return pick
            ? RedirectToAction(nameof(MediaLibrary), new { pick = true, loai = "image" })
            : RedirectToAction(nameof(MediaLibrary));
    }

    [AdminOnly]
    public IActionResult BranchesManage(int? edit)
    {
        ViewData["Title"] = "Quản lý chi nhánh";
        var form = new ChiNhanh { MaCN = 0, HoatDong = true };
        if (edit is > 0)
        {
            var b = _siteBll.GetBranch(edit.Value);
            if (b != null)
                form = b;
        }

        return View(new AdminBranchesPageVm { Items = _siteBll.ListBranches(), Form = form });
    }

    [AdminOnly]
    [HttpPost]
    [ValidateAntiForgeryToken]
    public IActionResult BranchSave([Bind(Prefix = "Form")] ChiNhanh model)
    {
        try
        {
            _siteBll.SaveBranch(model);
            TempData["Message"] = "Đã lưu chi nhánh.";
        }
        catch (Exception ex)
        {
            TempData["Error"] = ex.Message;
        }

        return RedirectToAction(nameof(BranchesManage));
    }

    [AdminOnly]
    [HttpPost]
    [ValidateAntiForgeryToken]
    public IActionResult BranchDelete(int id)
    {
        _siteBll.DeleteBranch(id);
        TempData["Message"] = "Đã xóa chi nhánh.";
        return RedirectToAction(nameof(BranchesManage));
    }

    [AdminOnly]
    public IActionResult BannerManage(string? viTri, string? tt, int? edit)
    {
        ViewData["Title"] = "Quản lý banner";
        ViewBag.ViTriOpts = new[] { "HOME_TOP", "HOME_SUB", "CATEGORY" };
        ViewBag.TrangThaiOpts = new[] { "Đang chạy", "Nháp", "Tắt" };
        var form = new BannerQC
        {
            MaBanner = 0,
            ViTri = string.IsNullOrWhiteSpace(viTri) ? "HOME_TOP" : viTri,
            TrangThai = "Nháp",
            ThuTu = 0
        };
        if (edit is > 0)
        {
            var b = _siteBll.GetBanner(edit.Value);
            if (b != null)
                form = b;
        }

        return View(new AdminBannerPageVm
        {
            Items = _siteBll.ListBanners(viTri, tt),
            Form = form,
            ViTriLoc = viTri ?? "",
            TrangThaiLoc = tt ?? ""
        });
    }

    [AdminOnly]
    [HttpPost]
    [ValidateAntiForgeryToken]
    public IActionResult BannerSave([Bind(Prefix = "Form")] BannerQC model)
    {
        try
        {
            _siteBll.SaveBanner(model);
            TempData["Message"] = "Đã lưu banner.";
        }
        catch (Exception ex)
        {
            TempData["Error"] = ex.Message;
        }

        return RedirectToAction(nameof(BannerManage));
    }

    [AdminOnly]
    [HttpPost]
    [ValidateAntiForgeryToken]
    public IActionResult BannerDelete(int id)
    {
        _siteBll.DeleteBanner(id);
        TempData["Message"] = "Đã xóa banner.";
        return RedirectToAction(nameof(BannerManage));
    }

    [AdminOnly]
    public IActionResult FaqManage(int? edit)
    {
        ViewData["Title"] = "Quản lý FAQ";
        var form = new FaqMuc { MaFAQ = 0, HienThi = true, ThuTu = 0 };
        if (edit is > 0)
        {
            var f = _siteBll.GetFaq(edit.Value);
            if (f != null)
                form = f;
        }

        return View(new AdminFaqPageVm { Items = _siteBll.ListFaqs(), Form = form });
    }

    [AdminOnly]
    [HttpPost]
    [ValidateAntiForgeryToken]
    public IActionResult FaqSave([Bind(Prefix = "Form")] FaqMuc model)
    {
        try
        {
            _siteBll.SaveFaq(model);
            TempData["Message"] = "Đã lưu FAQ.";
        }
        catch (Exception ex)
        {
            TempData["Error"] = ex.Message;
        }

        return RedirectToAction(nameof(FaqManage));
    }

    [AdminOnly]
    [HttpPost]
    [ValidateAntiForgeryToken]
    public IActionResult FaqDelete(int id)
    {
        _siteBll.DeleteFaq(id);
        TempData["Message"] = "Đã xóa FAQ.";
        return RedirectToAction(nameof(FaqManage));
    }

    [AdminOnly]
    public IActionResult ContactInbox(string? q, string? st)
    {
        ViewData["Title"] = "Hộp thư liên hệ";
        ViewBag.TrangThaiOpts = new[] { "Chưa đọc", "Đang xử lý", "Đã xử lý" };
        return View(new AdminContactPageVm
        {
            Items = _siteBll.ListContacts(q, st),
            Q = q ?? "",
            St = st ?? ""
        });
    }

    [AdminOnly]
    public IActionResult ContactDetail(int id)
    {
        var m = _siteBll.GetContact(id);
        if (m == null)
            return NotFound();
        ViewData["Title"] = "Tin #" + id;
        return View(m);
    }

    [AdminOnly]
    [HttpPost]
    [ValidateAntiForgeryToken]
    public IActionResult ContactStatus(int id, string status)
    {
        try
        {
            _siteBll.SetContactStatus(id, status);
            TempData["Message"] = "Đã cập nhật trạng thái.";
        }
        catch (Exception ex)
        {
            TempData["Error"] = ex.Message;
        }

        return RedirectToAction(nameof(ContactInbox));
    }

    [AdminOnly]
    [HttpPost]
    [ValidateAntiForgeryToken]
    public IActionResult ContactDelete(int id)
    {
        _siteBll.DeleteContact(id);
        TempData["Message"] = "Đã xóa tin nhắn.";
        return RedirectToAction(nameof(ContactInbox));
    }

    [AdminOnly]
    public IActionResult PostCategoriesManage(int? edit)
    {
        ViewData["Title"] = "Danh mục bài viết";
        var form = new DanhMucBaiViet { MaDMBV = 0, ThuTu = 0 };
        if (edit is > 0)
        {
            var c = _siteBll.GetPostCategory(edit.Value);
            if (c != null)
                form = c;
        }

        return View(new AdminPostCategoriesPageVm { Items = _siteBll.ListPostCategories(), Form = form });
    }

    [AdminOnly]
    [HttpPost]
    [ValidateAntiForgeryToken]
    public IActionResult PostCategorySave([Bind(Prefix = "Form")] DanhMucBaiViet model)
    {
        try
        {
            _siteBll.SavePostCategory(model);
            TempData["Message"] = "Đã lưu danh mục.";
        }
        catch (Exception ex)
        {
            TempData["Error"] = ex.Message;
        }

        return RedirectToAction(nameof(PostCategoriesManage));
    }

    [AdminOnly]
    [HttpPost]
    [ValidateAntiForgeryToken]
    public IActionResult PostCategoryDelete(int id)
    {
        try
        {
            _siteBll.DeletePostCategory(id);
            TempData["Message"] = "Đã xóa danh mục.";
        }
        catch (Exception ex)
        {
            TempData["Error"] = ex.Message;
        }

        return RedirectToAction(nameof(PostCategoriesManage));
    }

    [AdminOnly]
    public IActionResult PostsManage(string? q, int? cat, string? st)
    {
        ViewData["Title"] = "Bài viết & tin tức";
        ViewBag.TrangThaiOpts = new[] { "Đăng", "Nháp" };
        return View(new AdminPostsPageVm
        {
            Items = _siteBll.ListPosts(q, cat, st),
            Categories = _siteBll.ListPostCategories(),
            Q = q ?? "",
            Cat = cat,
            St = st ?? ""
        });
    }

    [AdminOnly]
    [HttpPost]
    [ValidateAntiForgeryToken]
    public IActionResult PostDelete(int id)
    {
        _siteBll.DeletePost(id);
        TempData["Message"] = "Đã xóa bài viết.";
        return RedirectToAction(nameof(PostsManage));
    }

    [AdminOnly]
    [HttpGet]
    public IActionResult PostEdit(int? id)
    {
        ViewData["Title"] = id is > 0 ? "Sửa bài viết" : "Viết bài mới";
        var cats = _siteBll.ListPostCategories();
        if (cats.Count == 0)
        {
            TempData["Error"] = "Tạo danh mục bài viết trước.";
            return RedirectToAction(nameof(PostCategoriesManage));
        }

        BaiViet model;
        if (id is > 0)
        {
            model = _siteBll.GetPost(id.Value) ?? new BaiViet();
            if (model.MaBV == 0)
                return NotFound();
        }
        else
        {
            model = new BaiViet
            {
                MaBV = 0,
                MaDMBV = cats[0].MaDMBV,
                TrangThai = "Nháp",
                NgayTaoUtc = DateTime.UtcNow,
                Slug = "",
                NoiDung = "",
                TieuDe = ""
            };
        }

        ViewBag.Categories = cats;
        ViewBag.TrangThaiOpts = new[] { "Đăng", "Nháp" };
        return View(model);
    }

    [AdminOnly]
    [HttpPost]
    [ValidateAntiForgeryToken]
    public IActionResult PostEdit(BaiViet model)
    {
        try
        {
            _siteBll.SavePost(model);
            TempData["Message"] = "Đã lưu bài viết.";
            return RedirectToAction(nameof(PostsManage));
        }
        catch (Exception ex)
        {
            TempData["Error"] = ex.Message;
            ViewBag.Categories = _siteBll.ListPostCategories();
            ViewBag.TrangThaiOpts = new[] { "Đăng", "Nháp" };
            return View(model);
        }
    }
}
