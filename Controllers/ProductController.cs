using Microsoft.AspNetCore.Mvc;
using PhoneStore.BLL;
using PhoneStore.Filters;
using PhoneStore.Infrastructure;
using PhoneStore.Models.Entities;
using PhoneStore.Models.ViewModels;

namespace PhoneStore.Controllers;

public class ProductController : Controller
{
    private readonly ProductBLL _productBll;
    private readonly BrandBLL _brandBll;
    private readonly ReviewBLL _reviewBll;
    private readonly CategoryBLL _categoryBll;
    private readonly AdminSiteBLL _siteAdmin;

    public ProductController(
        ProductBLL productBll,
        BrandBLL brandBll,
        ReviewBLL reviewBll,
        CategoryBLL categoryBll,
        AdminSiteBLL siteAdmin)
    {
        _productBll = productBll;
        _brandBll = brandBll;
        _reviewBll = reviewBll;
        _categoryBll = categoryBll;
        _siteAdmin = siteAdmin;
    }

    /// <summary>Gợi ý sản phẩm realtime cho ô tìm kiếm header.</summary>
    [HttpGet]
    public IActionResult SearchSuggest(string? q)
    {
        var items = _productBll.SearchSuggest(q ?? "", 10);
        var payload = items.Select(p => new
        {
            p.MaSP,
            p.TenSP,
            gia = p.Gia,
            p.HinhAnh,
            url = Url.Action(nameof(Details), new { id = p.MaSP }) ?? ""
        });
        return Json(payload);
    }

    /// <summary>Phiên bản cùng dòng — dùng trong menu danh mục (AJAX).</summary>
    [HttpGet]
    public IActionResult VariantChips(int id)
    {
        var current = _productBll.GetProductByIdForCustomer(id);
        if (current == null)
            return NotFound();

        var opts = _productBll.GetVariantGroup(id);
        if (opts.Count == 0)
            return Json(new { variants = Array.Empty<object>() });

        var variants = opts.Select(v => new
        {
            id = v.MaSP,
            label = VariantChipLabel(v),
            tenSp = v.TenSP ?? "",
            price = v.Gia,
            current = v.MaSP == id,
            img = v.HinhAnh ?? "",
            url = Url.Action(nameof(Details), new { id = v.MaSP }) ?? ""
        });
        return Json(new { variants });
    }

    private static string VariantChipLabel(SanPham v)
    {
        if (!string.IsNullOrWhiteSpace(v.ROM) && v.ROM != "-")
            return v.ROM!;
        return ProductVariantUi.DisplayTitle(v.TenSP);
    }

    private void AttachVariantOptions(ProductListViewModel vm)
    {
        vm.VariantOptionsByProductId.Clear();
        foreach (var p in vm.Products)
        {
            var g = _productBll.GetVariantGroup(p.MaSP);
            if (g.Count > 0)
                vm.VariantOptionsByProductId[p.MaSP] = g;
        }
    }

    public IActionResult Index(ProductListViewModel filter)
    {
        filter.Page = filter.Page < 1 ? 1 : filter.Page;
        filter.PageSize = 8;
        filter.HideCatalogFilters = false;
        filter.Brands = _brandBll.GetAll();

        if (filter.MaDm.HasValue)
        {
            var dm = _categoryBll.GetById(filter.MaDm.Value);
            filter.CategoryTitle = dm?.TenDM ?? "Danh mục";
        }
        else
            filter.CategoryTitle = string.IsNullOrWhiteSpace(filter.Search) ? "Tất cả sản phẩm" : $"Tìm “{filter.Search}”";

        var (rams, roms) = _productBll.GetCatalogRamRomOptions(filter.MaDm, filter.Search);
        filter.RamOptions = rams;
        filter.RomOptions = roms;

        filter.Products = _productBll.FilterProduct(
            filter.MaDm,
            filter.MaHang,
            filter.GiaMin,
            filter.GiaMax,
            filter.RAM,
            filter.ROM,
            filter.Search,
            filter.Page,
            filter.PageSize,
            out var total);
        filter.Total = total;

        filter.CatalogBanners = _siteAdmin.ListPublishedBannersUtc(DateTime.UtcNow, "CATEGORY");

        AttachVariantOptions(filter);

        return View(filter);
    }

    /// <summary>Sản phẩm đang giảm giá (có giá niêm yết &gt; giá bán).</summary>
    public IActionResult Promotion(int page = 1)
    {
        page = page < 1 ? 1 : page;
        var vm = new ProductListViewModel
        {
            Page = page,
            PageSize = 8,
            CategoryTitle = "Khuyến mãi hot",
            HideCatalogFilters = true,
            Brands = _brandBll.GetAll(),
            Products = _productBll.GetPromotionProducts(page, 8, out var total),
            Total = total,
            RamOptions = new List<string>(),
            RomOptions = new List<string>(),
            CatalogBanners = _siteAdmin.ListPublishedBannersUtc(DateTime.UtcNow, "CATEGORY")
        };
        var edu = HttpContext.Session.GetString(SessionKeys.EduDiscountVerified);
        if (edu is "HS" or "SV" or "GV")
        {
            ViewData["EduDiscountActive"] = true;
            ViewData["EduDiscountRoleLabel"] = edu switch
            {
                "HS" => "Học sinh",
                "SV" => "Sinh viên",
                "GV" => "Giáo viên",
                _ => ""
            };
        }

        AttachVariantOptions(vm);

        return View("Index", vm);
    }

    public IActionResult Details(int id)
    {
        var p = _productBll.GetProductByIdForCustomer(id);
        if (p == null)
            return NotFound();

        var (avgStars, reviewCount) = _reviewBll.GetRatingSummary(id);
        var variants = _productBll.GetVariantGroup(id);
        var vm = new ProductDetailsViewModel
        {
            Product = p,
            Reviews = _reviewBll.GetByProduct(id),
            ReviewInput = new ReviewInputViewModel { MaSP = id },
            VariantOptions = variants,
            CapacityOptions = ProductVariantUi.CapacityOptions(variants.Count > 0 ? variants : new List<SanPham> { p }, p),
            ColorOptions = ProductVariantUi.ColorOptions(variants.Count > 0 ? variants : new List<SanPham> { p }, p),
            AverageStarRating = avgStars,
            ReviewCount = reviewCount
        };
        return View(vm);
    }

    [HttpPost]
    [ValidateAntiForgeryToken]
    [CustomerLoginRequired]
    public IActionResult AddReview(ReviewInputViewModel model)
    {
        var maKhStr = HttpContext.Session.GetString(SessionKeys.MaKH);
        if (string.IsNullOrEmpty(maKhStr) || !int.TryParse(maKhStr, out var maKh))
            return RedirectToAction("Login", "Account");

        if (_productBll.GetProductByIdForCustomer(model.MaSP) == null)
            return NotFound();

        _reviewBll.AddReview(maKh, model.MaSP, model.SoSao, model.NoiDung);

        TempData["Message"] = "Cảm ơn bạn đã đánh giá.";
        return RedirectToAction(nameof(Details), new { id = model.MaSP });
    }
}
