using Microsoft.AspNetCore.Mvc;
using PhoneStore.BLL;
using PhoneStore.Filters;
using PhoneStore.Infrastructure;

namespace PhoneStore.Controllers;

[CustomerLoginRequired]
public class CartController : Controller
{
    private readonly CartBLL _cartBll;

    public CartController(CartBLL cartBll) => _cartBll = cartBll;

    private int MaKH => int.Parse(HttpContext.Session.GetString(SessionKeys.MaKH)!);

    public IActionResult Index()
    {
        var items = _cartBll.GetCartByUser(MaKH);
        return View(items);
    }

    [HttpPost]
    [ValidateAntiForgeryToken]
    public IActionResult Add(int id, int qty = 1)
    {
        try
        {
            _cartBll.AddToCart(MaKH, id, qty);
            TempData["Message"] = "Đã thêm vào giỏ hàng.";
        }
        catch (Exception ex)
        {
            TempData["Error"] = ex.Message;
        }

        return RedirectToAction(nameof(Index));
    }

    [HttpPost]
    [ValidateAntiForgeryToken]
    public IActionResult Update(int id, int qty)
    {
        try
        {
            _cartBll.UpdateQuantity(MaKH, id, qty);
        }
        catch (Exception ex)
        {
            TempData["Error"] = ex.Message;
        }

        return RedirectToAction(nameof(Index));
    }

    [HttpPost]
    [ValidateAntiForgeryToken]
    public IActionResult Remove(int id)
    {
        _cartBll.RemoveItem(MaKH, id);
        return RedirectToAction(nameof(Index));
    }
}
