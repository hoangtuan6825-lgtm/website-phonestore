using Microsoft.AspNetCore.Mvc;
using PhoneStore.BLL;

namespace PhoneStore.Controllers;

public class TinTucController : Controller
{
    private readonly AdminSiteBLL _siteBll;

    public TinTucController(AdminSiteBLL siteBll) => _siteBll = siteBll;

    public IActionResult Index()
    {
        ViewData["Title"] = "Tin tức";
        return View(_siteBll.ListPublishedPosts());
    }

    public IActionResult ChiTiet(string slug)
    {
        var p = _siteBll.GetPostBySlug(slug);
        if (p == null || !string.Equals(p.TrangThai, "Đăng", StringComparison.OrdinalIgnoreCase))
            return NotFound();
        ViewData["Title"] = p.TieuDe;
        return View(p);
    }
}
