using Microsoft.AspNetCore.Mvc;
using Microsoft.AspNetCore.Mvc.Filters;
using Microsoft.AspNetCore.Mvc.ViewFeatures;
using PhoneStore.Infrastructure;

namespace PhoneStore.Filters;

public class AdminOnlyAttribute : ActionFilterAttribute
{
    public override void OnActionExecuting(ActionExecutingContext context)
    {
        var role = context.HttpContext.Session.GetString(SessionKeys.Role);
        if (string.Equals(role, "Staff", StringComparison.OrdinalIgnoreCase))
        {
            var factory = context.HttpContext.RequestServices.GetRequiredService<ITempDataDictionaryFactory>();
            factory.GetTempData(context.HttpContext)["Error"] =
                "Chỉ Admin được truy cập mục này. Nhân viên chỉ xử lý đơn hàng, thu cũ đổi mới và sản phẩm danh mục Điện thoại.";
            context.Result = new RedirectToActionResult("Index", "Admin", null);
            return;
        }

        if (!string.Equals(role, "Admin", StringComparison.OrdinalIgnoreCase))
        {
            context.Result = new RedirectToActionResult("Login", "Account", new { area = "" });
        }
    }
}

public class StaffOrAdminAttribute : ActionFilterAttribute
{
    public override void OnActionExecuting(ActionExecutingContext context)
    {
        var role = context.HttpContext.Session.GetString(SessionKeys.Role);
        if (role is not ("Admin" or "Staff"))
        {
            context.Result = new RedirectToActionResult("Login", "Account", new { area = "" });
        }
    }
}

public class CustomerLoginRequiredAttribute : ActionFilterAttribute
{
    public override void OnActionExecuting(ActionExecutingContext context)
    {
        var maKh = context.HttpContext.Session.GetString(SessionKeys.MaKH);
        if (string.IsNullOrEmpty(maKh))
        {
            var returnUrl = context.HttpContext.Request.Path + context.HttpContext.Request.QueryString;
            context.Result = new RedirectToActionResult("Login", "Account", new { returnUrl });
        }
    }
}
