using System.Globalization;
using System.Text.Json;
using Microsoft.AspNetCore.Mvc;
using PhoneStore.BLL;
using PhoneStore.Infrastructure;
using PhoneStore.Infrastructure.Payments;
using PhoneStore.Models.Entities;
using PhoneStore.Models.ViewModels;

namespace PhoneStore.Controllers;

[IgnoreAntiforgeryToken]
public class PaymentController : Controller
{
    private readonly OnlinePaymentCoordinator _onlinePay;
    private readonly VnPayPaymentClient _vnPay;
    private readonly MoMoPaymentClient _moMo;
    private readonly OrderBLL _orders;

    public PaymentController(
        OnlinePaymentCoordinator onlinePay,
        VnPayPaymentClient vnPay,
        MoMoPaymentClient moMo,
        OrderBLL orders)
    {
        _onlinePay = onlinePay;
        _vnPay = vnPay;
        _moMo = moMo;
        _orders = orders;
    }

    [HttpGet]
    public IActionResult Demo(string? provider, string? orderRef, string? amount, string? exp, string? sig)
    {
        if (!_onlinePay.TryReadHostedDemo(provider, orderRef, amount, exp, sig, out var amt) ||
            !GatewayTxnRef.TryParseOrderId(orderRef, out var maDh))
        {
            return View("Result", new PaymentResultViewModel
            {
                Success = false,
                Message = "Phiên thanh toán hết hạn hoặc không hợp lệ. Vào chi tiết đơn để thanh toán lại."
            });
        }

        var don = _orders.GetOrder(maDh);
        return View(new PaymentDemoViewModel
        {
            Provider = provider!,
            ProviderLabel = CheckoutShipping.Payments.Label(provider!),
            OrderRef = orderRef!,
            MaDh = maDh,
            Amount = amt,
            Exp = exp!,
            Sig = sig!,
            Order = don
        });
    }

    [HttpPost]
    public IActionResult DemoConfirm(string provider, string orderRef, string amount, string exp, string sig, bool paid)
    {
        if (!_onlinePay.TryReadHostedDemo(provider, orderRef, amount, exp, sig, out var amt))
        {
            return View("Result", new PaymentResultViewModel
            {
                Success = false,
                Message = "Phiên thanh toán hết hạn hoặc không hợp lệ."
            });
        }

        var verify = new PaymentVerifyResult(true, paid, orderRef, amt, paid ? "Thanh toán thành công." : "Khách hủy thanh toán.");
        return FinishUserReturn(verify);
    }

    [HttpGet]
    public IActionResult VnPayReturn()
    {
        var verify = _vnPay.Verify(Request.Query);
        return FinishUserReturn(verify);
    }

    [HttpGet]
    public IActionResult VnPayIpn()
    {
        var verify = _vnPay.Verify(Request.Query);
        var applied = _onlinePay.ApplyVerifiedPayment(verify);
        return Content($"RspCode={applied.Code}&Message={applied.Message}", "text/plain");
    }

    [HttpGet]
    public IActionResult MoMoReturn()
    {
        var verify = _moMo.Verify(FlattenQuery(Request.Query));
        return FinishUserReturn(verify);
    }

    [HttpPost]
    public async Task<IActionResult> MoMoIpn()
    {
        using var reader = new StreamReader(Request.Body);
        var raw = await reader.ReadToEndAsync();
        Dictionary<string, string> fields;
        try
        {
            var json = JsonSerializer.Deserialize<Dictionary<string, JsonElement>>(raw) ?? new();
            fields = json.ToDictionary(
                kv => kv.Key,
                kv => kv.Value.ValueKind is JsonValueKind.String or JsonValueKind.Number or JsonValueKind.True or JsonValueKind.False
                    ? kv.Value.ToString()
                    : kv.Value.GetRawText(),
                StringComparer.OrdinalIgnoreCase);
        }
        catch
        {
            return BadRequest();
        }

        var verify = _moMo.Verify(fields);
        _onlinePay.ApplyVerifiedPayment(verify);
        return NoContent();
    }

    private IActionResult FinishUserReturn(PaymentVerifyResult verify)
    {
        var applied = _onlinePay.ApplyVerifiedPayment(verify);
        if (applied.Paid && applied.MaDh is int maDh)
        {
            TempData["Message"] = "Thanh toán thành công. Đơn hàng đã được ghi nhận.";
            var don = _orders.GetOrder(maDh);
            var maKh = HttpContext.Session.GetString(SessionKeys.MaKH);
            if (!string.IsNullOrEmpty(maKh)
                && don != null
                && int.TryParse(maKh, out var sessionKh)
                && don.MaKH == sessionKh)
            {
                return RedirectToAction("OrderConfirmed", "Order", new { id = maDh });
            }

            return View("Result", new PaymentResultViewModel
            {
                Success = true,
                MaDh = maDh,
                Message = "Thanh toán thành công. Đơn hàng đã được ghi nhận.",
                Order = don
            });
        }

        DonHang? failedOrder = null;
        if (applied.MaDh is int failedId)
            failedOrder = _orders.GetOrder(failedId);

        return View("Result", new PaymentResultViewModel
        {
            Success = false,
            MaDh = applied.MaDh,
            Message = applied.Message,
            Order = failedOrder
        });
    }

    private static Dictionary<string, string> FlattenQuery(IQueryCollection query)
    {
        var d = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);
        foreach (var kv in query)
            d[kv.Key] = kv.Value.ToString();
        return d;
    }
}
