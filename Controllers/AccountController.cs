using Microsoft.AspNetCore.Mvc;
using PhoneStore.BLL;
using PhoneStore.Infrastructure;
using PhoneStore.Models.ViewModels;

namespace PhoneStore.Controllers;

public class AccountController : Controller
{
    private readonly UserBLL _userBll;

    public AccountController(UserBLL userBll) => _userBll = userBll;

    [HttpGet]
    public IActionResult Login(string? returnUrl)
    {
        return View(new LoginViewModel { ReturnUrl = returnUrl });
    }

    [HttpPost]
    [ValidateAntiForgeryToken]
    public IActionResult Login(LoginViewModel model)
    {
        if (!ModelState.IsValid)
            return View(model);

        var u = _userBll.Login(model.Username, model.Password);
        if (u == null)
        {
            ModelState.AddModelError("", "Sai tên đăng nhập hoặc mật khẩu.");
            return View(model);
        }

        HttpContext.Session.SetString(SessionKeys.Username, u.Username);
        HttpContext.Session.SetString(SessionKeys.Role, u.Role);
        HttpContext.Session.SetString(SessionKeys.MaTK, u.MaTK.ToString());

        if (string.Equals(u.Role, "Customer", StringComparison.OrdinalIgnoreCase))
        {
            var kh = _userBll.GetKhachHangByTaiKhoan(u.MaTK);
            if (kh != null)
                HttpContext.Session.SetString(SessionKeys.MaKH, kh.MaKH.ToString());
        }
        else
        {
            HttpContext.Session.Remove(SessionKeys.MaKH);
        }

        if (!string.IsNullOrEmpty(model.ReturnUrl) && Url.IsLocalUrl(model.ReturnUrl))
            return Redirect(model.ReturnUrl);

        if (string.Equals(u.Role, "Admin", StringComparison.OrdinalIgnoreCase) ||
            string.Equals(u.Role, "Staff", StringComparison.OrdinalIgnoreCase))
            return RedirectToAction("Index", "Admin");

        return RedirectToAction("Index", "Home");
    }

    [HttpGet]
    public IActionResult Register() => View(new RegisterViewModel());

    [HttpPost]
    [ValidateAntiForgeryToken]
    public IActionResult Register(RegisterViewModel model)
    {
        if (!ModelState.IsValid)
            return View(model);

        try
        {
            _userBll.Register(model.Username, model.Password, model.HoTen, model.SDT, model.Email);
        }
        catch (Exception ex)
        {
            ModelState.AddModelError("", ex.Message);
            return View(model);
        }

        var u = _userBll.Login(model.Username, model.Password);
        if (u != null)
        {
            HttpContext.Session.SetString(SessionKeys.Username, u.Username);
            HttpContext.Session.SetString(SessionKeys.Role, u.Role);
            HttpContext.Session.SetString(SessionKeys.MaTK, u.MaTK.ToString());
            var kh = _userBll.GetKhachHangByTaiKhoan(u.MaTK);
            if (kh != null)
                HttpContext.Session.SetString(SessionKeys.MaKH, kh.MaKH.ToString());
        }

        return RedirectToAction("Index", "Home");
    }

    public IActionResult Logout()
    {
        HttpContext.Session.Clear();
        return RedirectToAction("Index", "Home");
    }

    [HttpGet]
    public IActionResult ChangePassword()
    {
        if (string.IsNullOrEmpty(HttpContext.Session.GetString(SessionKeys.MaTK)))
            return RedirectToAction(nameof(Login));
        return View(new ChangePasswordViewModel());
    }

    [HttpPost]
    [ValidateAntiForgeryToken]
    public IActionResult ChangePassword(ChangePasswordViewModel model)
    {
        if (string.IsNullOrEmpty(HttpContext.Session.GetString(SessionKeys.MaTK)))
            return RedirectToAction(nameof(Login));

        if (!ModelState.IsValid)
            return View(model);

        var maTk = int.Parse(HttpContext.Session.GetString(SessionKeys.MaTK)!);
        try
        {
            _userBll.ChangePassword(maTk, model.OldPassword, model.NewPassword);
            TempData["Message"] = "Đổi mật khẩu thành công.";
            return RedirectToAction("Index", "Home");
        }
        catch (Exception ex)
        {
            ModelState.AddModelError("", ex.Message);
            return View(model);
        }
    }
}
