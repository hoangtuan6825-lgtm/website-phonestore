using System.Text.Json;
using Microsoft.AspNetCore.Mvc;
using PhoneStore.BLL;
using PhoneStore.Filters;
using PhoneStore.Infrastructure;
using PhoneStore.Infrastructure.Payments;
using PhoneStore.Models.DTOs;
using PhoneStore.Models.Entities;
using PhoneStore.Models.ViewModels;

namespace PhoneStore.Controllers;

[CustomerLoginRequired]
public class OrderController : Controller
{
    private static readonly JsonSerializerOptions JsonOpts = new() { PropertyNamingPolicy = JsonNamingPolicy.CamelCase, WriteIndented = false };

    private readonly OrderBLL _orderBll;
    private readonly UserBLL _userBll;
    private readonly CartBLL _cartBll;
    private readonly VoucherBLL _voucherBll;
    private readonly OnlinePaymentCoordinator _onlinePay;

    public OrderController(OrderBLL orderBll, UserBLL userBll, CartBLL cartBll, VoucherBLL voucherBll, OnlinePaymentCoordinator onlinePay)
    {
        _orderBll = orderBll;
        _userBll = userBll;
        _cartBll = cartBll;
        _voucherBll = voucherBll;
        _onlinePay = onlinePay;
    }

    private int MaKH => int.Parse(HttpContext.Session.GetString(SessionKeys.MaKH)!);

    public IActionResult Checkout()
    {
        var pend = ReadPendingCheckout();
        if (pend != null && CheckoutShipping.IsBankQrPayment(pend.PaymentMethod))
            return RedirectToAction(nameof(PaymentSimulation));

        var cart = _cartBll.GetCartByUser(MaKH);
        if (!cart.Any())
        {
            TempData["Error"] = "Giỏ hàng trống.";
            return RedirectToAction("Index", "Cart");
        }

        var maTk = int.Parse(HttpContext.Session.GetString(SessionKeys.MaTK)!);
        var kh = _userBll.GetKhachHangByTaiKhoan(maTk);
        var vm = new CheckoutViewModel
        {
            HoTen = kh?.HoTen ?? "",
            SDT = kh?.SDT ?? "",
            DiaChi = kh?.DiaChi ?? "",
            ShippingZone = CheckoutShipping.Zones.Urban,
            PaymentMethod = CheckoutShipping.Payments.Cod
        };
        AttachCheckoutTotals(vm, cart);
        return View(vm);
    }

    [HttpPost]
    [ValidateAntiForgeryToken]
    public async Task<IActionResult> Checkout(CheckoutViewModel model)
    {
        var cart = _cartBll.GetCartByUser(MaKH);
        AttachCheckoutTotals(model, cart);

        if (!cart.Any())
        {
            TempData["Error"] = "Giỏ hàng trống.";
            return RedirectToAction("Index", "Cart");
        }

        if (!CheckoutShipping.Zones.IsValid(model.ShippingZone))
            ModelState.AddModelError(nameof(model.ShippingZone), "Khu vực giao hàng không hợp lệ.");

        if (!CheckoutShipping.Payments.IsValid(model.PaymentMethod))
            ModelState.AddModelError(nameof(model.PaymentMethod), "Phương thức thanh toán không hợp lệ.");

        if (CheckoutShipping.IsGatewayPayment(model.PaymentMethod))
        {
            var cfgErr = _onlinePay.MissingConfigMessage(model.PaymentMethod);
            if (cfgErr != null)
                ModelState.AddModelError(nameof(model.PaymentMethod), cfgErr);
        }

        var phiServer = CheckoutShipping.ComputeShippingFee(model.TamTinhHang, model.ShippingZone);

        if (!string.IsNullOrWhiteSpace(model.MaGiamGia) && model.TienGiamHienThi <= 0)
            ModelState.AddModelError(nameof(model.MaGiamGia),
                "Mã giảm giá không hợp lệ, đã hết hạn hoặc giỏ hàng không đủ điều kiện.");

        if (!ModelState.IsValid)
            return View(model);

        try
        {
            if (CheckoutShipping.IsGatewayPayment(model.PaymentMethod))
            {
                var maDh = _orderBll.CreateOrder(
                    MaKH,
                    model.HoTen.Trim(),
                    model.DiaChi.Trim(),
                    model.SDT.Trim(),
                    string.IsNullOrWhiteSpace(model.GhiChu) ? null : model.GhiChu.Trim(),
                    model.PaymentMethod,
                    phiServer,
                    string.IsNullOrWhiteSpace(model.MaGiamGia) ? null : model.MaGiamGia.Trim(),
                    OrderWorkflow.AwaitingPayment);

                var don = _orderBll.GetOrder(maDh);
                if (don == null)
                {
                    ModelState.AddModelError("", "Không tạo được đơn để thanh toán.");
                    return View(model);
                }

                var started = await _onlinePay.StartAsync(don, Request);
                if (!started.Success || string.IsNullOrWhiteSpace(started.RedirectUrl))
                {
                    TempData["Error"] = started.ErrorMessage
                        ?? "Không chuyển được sang cổng thanh toán. Hãy bấm thanh toán lại trên đơn hàng.";
                    return RedirectToAction(nameof(MyOrderDetail), new { id = maDh });
                }

                return Redirect(started.RedirectUrl);
            }

            if (CheckoutShipping.IsBankQrPayment(model.PaymentMethod))
            {
                var pending = new PendingCheckoutDto
                {
                    HoTen = model.HoTen.Trim(),
                    SDT = model.SDT.Trim(),
                    DiaChi = model.DiaChi.Trim(),
                    GhiChu = string.IsNullOrWhiteSpace(model.GhiChu) ? null : model.GhiChu.Trim(),
                    ShippingZone = model.ShippingZone,
                    PaymentMethod = model.PaymentMethod,
                    PaymentReference = Guid.NewGuid(),
                    MaGiamGia = string.IsNullOrWhiteSpace(model.MaGiamGia) ? null : model.MaGiamGia.Trim()
                };

                HttpContext.Session.SetString(SessionKeys.PendingCheckoutJson, JsonSerializer.Serialize(pending, JsonOpts));
                return RedirectToAction(nameof(PaymentSimulation));
            }

            var id = _orderBll.CreateOrder(
                MaKH,
                model.HoTen.Trim(),
                model.DiaChi.Trim(),
                model.SDT.Trim(),
                string.IsNullOrWhiteSpace(model.GhiChu) ? null : model.GhiChu.Trim(),
                model.PaymentMethod,
                phiServer,
                string.IsNullOrWhiteSpace(model.MaGiamGia) ? null : model.MaGiamGia.Trim());

            return RedirectToAction(nameof(OrderConfirmed), new { id });
        }
        catch (Exception ex)
        {
            ModelState.AddModelError("", ex.Message);
            return View(model);
        }
    }

    /// <summary>Bước quét QR — chỉ sau khi bấm xác nhận mới tạo đơn.</summary>
    public IActionResult PaymentSimulation()
    {
        var pending = ReadPendingCheckout();
        if (pending == null || !CheckoutShipping.IsBankQrPayment(pending.PaymentMethod))
        {
            TempData["Error"] = "Không có giao dịch thanh toán online đang chờ.";
            return RedirectToAction(nameof(Checkout));
        }

        var cart = _cartBll.GetCartByUser(MaKH);
        if (!cart.Any())
        {
            ClearPendingCheckout();
            TempData["Error"] = "Giỏ hàng trống.";
            return RedirectToAction("Index", "Cart");
        }

        if (!CheckoutShipping.Zones.IsValid(pending.ShippingZone))
        {
            ClearPendingCheckout();
            return RedirectToAction(nameof(Checkout));
        }

        var tam = cart.Sum(x => (x.SanPham?.Gia ?? 0) * x.SoLuong);
        var tienGiam = _voucherBll.PreviewDiscount(pending.MaGiamGia, tam);
        var phi = CheckoutShipping.ComputeShippingFee(tam, pending.ShippingZone);
        var tong = tam - tienGiam + phi;

        var payload = PaymentQrDemo.BuildPayload(pending.PaymentReference, pending.PaymentMethod, tong, pending.HoTen);
        var qrUrl = PaymentQrDemo.ToQrServerImageUrl(payload);

        var vm = new PaymentSimulationViewModel
        {
            Pending = pending,
            CartLines = cart,
            TamTinhHang = tam,
            PhiVanChuyen = phi,
            TienGiamGia = tienGiam,
            TongThanhToan = tong,
            QrImageUrl = qrUrl,
            QrPayloadText = payload
        };

        return View(vm);
    }

    [HttpPost]
    [ValidateAntiForgeryToken]
    public IActionResult ConfirmOnlinePayment()
    {
        var pending = ReadPendingCheckout();
        if (pending == null || !CheckoutShipping.IsBankQrPayment(pending.PaymentMethod))
        {
            TempData["Error"] = "Phiên thanh toán không hợp lệ.";
            return RedirectToAction(nameof(Checkout));
        }

        var cart = _cartBll.GetCartByUser(MaKH);
        if (!cart.Any())
        {
            ClearPendingCheckout();
            TempData["Error"] = "Giỏ hàng trống.";
            return RedirectToAction("Index", "Cart");
        }

        if (!CheckoutShipping.Zones.IsValid(pending.ShippingZone))
        {
            ClearPendingCheckout();
            return RedirectToAction(nameof(Checkout));
        }

        var tam = cart.Sum(x => (x.SanPham?.Gia ?? 0) * x.SoLuong);
        var phi = CheckoutShipping.ComputeShippingFee(tam, pending.ShippingZone);

        try
        {
            var id = _orderBll.CreateOrder(
                MaKH,
                pending.HoTen,
                pending.DiaChi,
                pending.SDT,
                pending.GhiChu,
                pending.PaymentMethod,
                phi,
                pending.MaGiamGia);

            ClearPendingCheckout();
            TempData["Message"] = "Đã xác nhận thanh toán online. Đơn hàng được ghi nhận.";
            return RedirectToAction(nameof(OrderConfirmed), new { id });
        }
        catch (Exception ex)
        {
            TempData["Error"] = ex.Message;
            return RedirectToAction(nameof(PaymentSimulation));
        }
    }

    [HttpPost]
    [ValidateAntiForgeryToken]
    public IActionResult CancelOnlinePayment()
    {
        ClearPendingCheckout();
        TempData["Message"] = "Đã huỷ thanh toán online. Bạn có thể chọn phương thức khác.";
        return RedirectToAction(nameof(Checkout));
    }

    public IActionResult OrderConfirmed(int id)
    {
        var don = _orderBll.GetOrder(id);
        if (don == null || don.MaKH != MaKH)
            return NotFound();

        var unpaid = OrderWorkflow.IsUnpaidGateway(don.TrangThai);
        ViewBag.PaymentHint = CheckoutShipping.Payments.ConfirmedHint(don.PhuongThucThanhToan, unpaid);
        return View(don);
    }

    public IActionResult MyOrders() => View(_orderBll.GetOrdersByCustomer(MaKH));

    public IActionResult MyOrderDetail(int id)
    {
        var don = _orderBll.GetOrder(id);
        if (don == null || don.MaKH != MaKH)
            return NotFound();

        return View(don);
    }

    [HttpPost]
    [ValidateAntiForgeryToken]
    public IActionResult CancelMyOrder(int id)
    {
        if (_orderBll.TryCustomerCancelOrder(id, MaKH))
            TempData["Message"] = "Đã hủy đơn hàng và hoàn số lượng về kho.";
        else
            TempData["Error"] = "Chỉ có thể hủy đơn đang chờ thanh toán hoặc chờ xác nhận.";

        return RedirectToAction(nameof(MyOrderDetail), new { id });
    }

    [HttpPost]
    [ValidateAntiForgeryToken]
    public async Task<IActionResult> PayGatewayAgain(int id)
    {
        var don = _orderBll.GetOrder(id);
        if (don == null || don.MaKH != MaKH)
            return NotFound();
        if (!CheckoutShipping.IsGatewayPayment(don.PhuongThucThanhToan) || !OrderWorkflow.IsUnpaidGateway(don.TrangThai))
        {
            TempData["Error"] = "Đơn này không cần thanh toán lại trên cổng.";
            return RedirectToAction(nameof(MyOrderDetail), new { id });
        }

        var started = await _onlinePay.StartAsync(don, Request);
        if (!started.Success || string.IsNullOrWhiteSpace(started.RedirectUrl))
        {
            TempData["Error"] = started.ErrorMessage ?? "Không khởi tạo được cổng thanh toán.";
            return RedirectToAction(nameof(MyOrderDetail), new { id });
        }

        return Redirect(started.RedirectUrl);
    }

    private PendingCheckoutDto? ReadPendingCheckout()
    {
        var json = HttpContext.Session.GetString(SessionKeys.PendingCheckoutJson);
        if (string.IsNullOrEmpty(json))
            return null;
        try
        {
            return JsonSerializer.Deserialize<PendingCheckoutDto>(json, JsonOpts);
        }
        catch
        {
            return null;
        }
    }

    private void ClearPendingCheckout() =>
        HttpContext.Session.Remove(SessionKeys.PendingCheckoutJson);

    private void AttachCheckoutTotals(CheckoutViewModel vm, IReadOnlyList<GioHang> cart)
    {
        vm.CartLines = cart;
        vm.TamTinhHang = cart.Sum(x => (x.SanPham?.Gia ?? 0) * x.SoLuong);
        var (disc, _, _) = _voucherBll.ResolveForOrder(vm.MaGiamGia, vm.TamTinhHang);
        vm.TienGiamHienThi = disc;
        vm.MaGiamHopLe = disc > 0;
        vm.PhiVanChuyen = CheckoutShipping.ComputeShippingFee(vm.TamTinhHang, vm.ShippingZone);
        vm.TongThanhToan = vm.TamTinhHang - vm.TienGiamHienThi + vm.PhiVanChuyen;
        vm.AvailableVouchers = _voucherBll.GetActiveVouchersForCheckoutUtc(DateTime.UtcNow);
    }
}
