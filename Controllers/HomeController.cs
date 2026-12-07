using System.Diagnostics;
using Microsoft.AspNetCore.Mvc;
using PhoneStore.BLL;
using PhoneStore.Infrastructure;
using PhoneStore.Models;
using PhoneStore.Models.ViewModels;

namespace PhoneStore.Controllers;

public class HomeController : Controller
{
    private readonly ProductBLL _productBll;
    private readonly CategoryBLL _categoryBll;
    private readonly BrandBLL _brandBll;
    private readonly TradeInBLL _tradeInBll;
    private readonly AdminSiteBLL _siteAdmin;

    public HomeController(
        ProductBLL productBll,
        CategoryBLL categoryBll,
        BrandBLL brandBll,
        TradeInBLL tradeInBll,
        AdminSiteBLL siteAdmin)
    {
        _productBll = productBll;
        _categoryBll = categoryBll;
        _brandBll = brandBll;
        _tradeInBll = tradeInBll;
        _siteAdmin = siteAdmin;
    }

    public IActionResult Index()
    {
        var orderedCats = CategoryNavOrder.Sort(_categoryBll.GetAll()).ToList();
        var latest = _productBll.GetLatest(24);
        var featured = latest.OrderByDescending(p => p.Gia).Take(8).ToList();
        var promo = _productBll.GetPromotionProducts(1, 8, out _);
        var flashList = _productBll.GetPromotionProducts(1, 12, out _).Take(8).ToList();
        if (flashList.Count == 0)
            flashList = featured.Take(8).ToList();

        var flashEnds = DateTime.UtcNow.Date.AddDays(1);

        var heroSlideImages = new string?[5];
        var heroSlideLinks = new string?[5];
        var heroBs = _siteAdmin.ListPublishedHeroBannersUtc(DateTime.UtcNow)
            .OrderBy(b => b.ThuTu).ThenBy(b => b.MaBanner).ToList();
        foreach (var b in heroBs)
        {
            if (b.ThuTu >= 1 && b.ThuTu <= 5)
            {
                var idx = b.ThuTu - 1;
                if (!string.IsNullOrWhiteSpace(b.UrlAnh))
                    heroSlideImages[idx] = b.UrlAnh.Trim();
                if (!string.IsNullOrWhiteSpace(b.UrlLienKet))
                    heroSlideLinks[idx] = b.UrlLienKet.Trim();
            }
        }

        foreach (var b in heroBs)
        {
            if (b.ThuTu >= 1 && b.ThuTu <= 5) continue;
            if (string.IsNullOrWhiteSpace(b.UrlAnh)) continue;
            var url = b.UrlAnh.Trim();
            for (var i = 0; i < 5; i++)
            {
                if (heroSlideImages[i] != null) continue;
                heroSlideImages[i] = url;
                break;
            }
        }

        foreach (var b in heroBs)
        {
            if (b.ThuTu >= 1 && b.ThuTu <= 5) continue;
            if (string.IsNullOrWhiteSpace(b.UrlLienKet)) continue;
            var link = b.UrlLienKet.Trim();
            for (var i = 0; i < 5; i++)
            {
                if (heroSlideLinks[i] != null) continue;
                heroSlideLinks[i] = link;
                break;
            }
        }

        var subImgs = new string?[3];
        var subLinks = new string?[3];
        var subTitles = new string?[3];
        var subBs = _siteAdmin.ListPublishedBannersUtc(DateTime.UtcNow, "HOME_SUB")
            .OrderBy(b => b.ThuTu).ThenBy(b => b.MaBanner).ToList();
        foreach (var b in subBs)
        {
            if (b.ThuTu < 1 || b.ThuTu > 3) continue;
            var si = b.ThuTu - 1;
            if (!string.IsNullOrWhiteSpace(b.UrlAnh))
                subImgs[si] = b.UrlAnh.Trim();
            if (!string.IsNullOrWhiteSpace(b.UrlLienKet))
                subLinks[si] = b.UrlLienKet.Trim();
            if (!string.IsNullOrWhiteSpace(b.TieuDe))
                subTitles[si] = b.TieuDe.Trim();
        }

        foreach (var b in subBs)
        {
            if (b.ThuTu >= 1 && b.ThuTu <= 3) continue;
            if (!string.IsNullOrWhiteSpace(b.UrlAnh))
            {
                var url = b.UrlAnh.Trim();
                for (var i = 0; i < 3; i++)
                {
                    if (subImgs[i] != null) continue;
                    subImgs[i] = url;
                    break;
                }
            }
        }

        foreach (var b in subBs)
        {
            if (b.ThuTu >= 1 && b.ThuTu <= 3) continue;
            if (string.IsNullOrWhiteSpace(b.UrlLienKet)) continue;
            var link = b.UrlLienKet.Trim();
            for (var i = 0; i < 3; i++)
            {
                if (subLinks[i] != null) continue;
                subLinks[i] = link;
                break;
            }
        }

        var vm = new HomeIndexViewModel
        {
            IsCustomerLoggedIn = !string.IsNullOrEmpty(HttpContext.Session.GetString(SessionKeys.MaKH)),
            AllCategories = orderedCats,
            Featured = featured,
            PromoProducts = promo,
            Brands = _brandBll.GetAll().OrderBy(b => b.TenHang).Take(16).ToList(),
            FlashSaleProducts = flashList,
            FlashSaleEndsUtc = flashEnds,
            HomeHeroSlideImages = heroSlideImages,
            HomeHeroSlideLinks = heroSlideLinks,
            HomeSubMiniImages = subImgs,
            HomeSubMiniLinks = subLinks,
            HomeSubMiniTitles = subTitles
        };

        return View(vm);
    }

    public IActionResult Stores() => View(_siteAdmin.ListBranches());

    public IActionResult GiaoHang() =>
        View(MakeSupportPage("giao-hang"));

    public IActionResult DoiTra() =>
        View(MakeSupportPage("doi-tra"));

    public IActionResult BaoHanh() =>
        View(MakeSupportPage("bao-hanh"));

    private SupportPolicyPageVm MakeSupportPage(string key) =>
        new()
        {
            ActiveKey = key,
            Faqs = _siteAdmin.ListPublishedFaqs()
        };

    [HttpPost]
    [ValidateAntiForgeryToken]
    public IActionResult ConfirmEduDiscount(string eduRole, string schoolCode, string? returnUrl)
    {
        if (string.IsNullOrEmpty(HttpContext.Session.GetString(SessionKeys.MaKH)))
        {
            TempData["Error"] =
                "Vui lòng đăng nhập tài khoản khách hàng để xác nhận ưu đãi học sinh / sinh viên / giáo viên.";
            return RedirectToAction(nameof(Index));
        }

        eduRole = eduRole?.Trim().ToUpperInvariant() ?? "";
        schoolCode = schoolCode?.Trim() ?? "";

        var expected = eduRole switch
        {
            "HS" => "HS123",
            "SV" => "SV123",
            "GV" => "GV123",
            _ => ""
        };

        if (expected.Length == 0 || !string.Equals(schoolCode, expected, StringComparison.Ordinal))
        {
            TempData["Error"] =
                "Mã xác nhận không đúng với đối tượng đã chọn. Vui lòng kiểm tra lại.";
            return RedirectToAction(nameof(Index));
        }

        HttpContext.Session.SetString(SessionKeys.EduDiscountVerified, eduRole);

        var label = eduRole switch
        {
            "HS" => "học sinh",
            "SV" => "sinh viên",
            "GV" => "giáo viên",
            _ => eduRole
        };
        TempData["Message"] =
            $"Đã xác nhận ({label}) với mã hợp lệ. Ưu đãi giáo dục được áp dụng trên trang khuyến mãi.";

        if (string.IsNullOrEmpty(returnUrl) || !Url.IsLocalUrl(returnUrl))
            returnUrl = Url.Action("Promotion", "Product")!;
        return LocalRedirect(returnUrl);
    }

    public IActionResult Privacy() => View();

    public IActionResult Maintenance()
    {
        ViewData["Title"] = "Đang bảo trì";
        return View(_siteAdmin.GetSettings());
    }

    public IActionResult Contact() => View(new ContactFormViewModel());

    [HttpPost]
    [ValidateAntiForgeryToken]
    public IActionResult Contact(ContactFormViewModel model)
    {
        if (!ModelState.IsValid)
            return View(model);

        _siteAdmin.AddContact(model.HoTen, model.Email, model.TieuDe, model.NoiDung);
        TempData["Message"] = "Đã gửi tin nhắn — chúng tôi sẽ phản hồi qua email.";
        return RedirectToAction(nameof(Contact));
    }

    public IActionResult TradeIn()
    {
        var vm = BuildTradeInPage();
        return View(vm);
    }

    [HttpPost]
    [ValidateAntiForgeryToken]
    public IActionResult TradeIn([Bind(nameof(TradeInPageViewModel.TenMayCu), nameof(TradeInPageViewModel.HangMay),
        nameof(TradeInPageViewModel.TinhTrang), nameof(TradeInPageViewModel.MoTaThem))] TradeInPageViewModel model)
    {
        var maKhStr = HttpContext.Session.GetString(SessionKeys.MaKH);
        model.IsCustomerLoggedIn = !string.IsNullOrEmpty(maKhStr);

        if (!model.IsCustomerLoggedIn)
        {
            TempData["Error"] =
                "Vui lòng đăng nhập tài khoản khách hàng để gửi yêu cầu thu cũ đổi mới và xem giá ước tính.";
            model.MyRequests = new();
            return View(model);
        }

        if (!int.TryParse(maKhStr, out var maKh))
        {
            TempData["Error"] = "Phiên đăng nhập không hợp lệ.";
            model.MyRequests = new();
            return View(model);
        }

        model.MaKH = maKh;
        model.MyRequests = _tradeInBll.GetByKhachHang(maKh);

        if (!ModelState.IsValid)
            return View(model);

        try
        {
            var saved = _tradeInBll.Submit(maKh, model.TenMayCu, model.HangMay, model.TinhTrang, model.MoTaThem);
            TempData["Message"] =
                $"Đã gửi yêu cầu #{saved.MaYC}. Giá ước tính tạm: {saved.GiaUocTinhTam:N0} đ — cửa hàng sẽ xác nhận sau.";
            return RedirectToAction(nameof(TradeIn));
        }
        catch (ArgumentException ex)
        {
            ModelState.AddModelError("", ex.Message);
            return View(model);
        }
    }

    private TradeInPageViewModel BuildTradeInPage()
    {
        var maKhStr = HttpContext.Session.GetString(SessionKeys.MaKH);
        var vm = new TradeInPageViewModel { IsCustomerLoggedIn = !string.IsNullOrEmpty(maKhStr) };

        if (!int.TryParse(maKhStr, out var maKh))
            return vm;

        vm.MaKH = maKh;
        vm.MyRequests = _tradeInBll.GetByKhachHang(maKh);
        return vm;
    }

    [ResponseCache(Duration = 0, Location = ResponseCacheLocation.None, NoStore = true)]
    public IActionResult Error()
    {
        return View(new ErrorViewModel { RequestId = Activity.Current?.Id ?? HttpContext.TraceIdentifier });
    }
}
