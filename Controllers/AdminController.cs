using Microsoft.AspNetCore.Hosting;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using PhoneStore.BLL;
using PhoneStore.DAL;
using PhoneStore.Filters;
using PhoneStore.Infrastructure;
using PhoneStore.Models.Entities;
using PhoneStore.Models.ViewModels;

namespace PhoneStore.Controllers;

public partial class AdminController : Controller
{
    private readonly IWebHostEnvironment _env;
    private readonly ReportBLL _reportBll;
    private readonly OrderBLL _orderBll;
    private readonly ProductBLL _productBll;
    private readonly CategoryBLL _categoryBll;
    private readonly BrandBLL _brandBll;
    private readonly UserBLL _userBll;
    private readonly VoucherBLL _voucherBll;
    private readonly TradeInBLL _tradeInBll;
    private readonly AdminSiteBLL _siteBll;

    public AdminController(
        IWebHostEnvironment env,
        ReportBLL reportBll,
        OrderBLL orderBll,
        ProductBLL productBll,
        CategoryBLL categoryBll,
        BrandBLL brandBll,
        UserBLL userBll,
        VoucherBLL voucherBll,
        TradeInBLL tradeInBll,
        AdminSiteBLL siteBll)
    {
        _env = env;
        _reportBll = reportBll;
        _orderBll = orderBll;
        _productBll = productBll;
        _categoryBll = categoryBll;
        _brandBll = brandBll;
        _userBll = userBll;
        _voucherBll = voucherBll;
        _tradeInBll = tradeInBll;
        _siteBll = siteBll;
    }

    [StaffOrAdmin]
    public IActionResult Index()
    {
        var role = HttpContext.Session.GetString(SessionKeys.Role);
        var isAdmin = string.Equals(role, "Admin", StringComparison.OrdinalIgnoreCase);
        var stats = _reportBll.GetDashboardStats();
        var vm = new AdminDashboardViewModel
        {
            IsAdmin = isAdmin,
            DonCho = stats.DonCho,
            DonDangGiao = stats.DonDangGiao,
            DonHoanThanh = stats.DonHoanThanh,
            TongDoanhThuThang = stats.TongDoanhThuThang,
            TongDoanhThuNam = stats.TongDoanhThuNam,
            TongSanPham = stats.TongSanPham,
            TongDanhMuc = stats.TongDanhMuc,
            TongHangSx = stats.TongHangSx,
            TongKhachHang = stats.TongKhachHang,
            Orders = _orderBll.GetOrders(),
            TradeInRequests = _tradeInBll.GetAllForAdmin()
        };

        vm.ThuCuChoXacNhan = vm.TradeInRequests.Count(r =>
            string.Equals(r.TrangThai, "Chờ xác nhận", StringComparison.OrdinalIgnoreCase));

        if (isAdmin)
            vm.MonthlyRevenue = _reportBll.GetMonthlyRevenueCompleted();
        else
        {
            vm.TongDoanhThuThang = 0;
            vm.TongDoanhThuNam = 0;
        }

        return View(vm);
    }

    [StaffOrAdmin]
    public IActionResult Products() => RedirectToAction(nameof(ProductList));

    [StaffOrAdmin]
    public IActionResult ProductList()
    {
        ViewData["Title"] = "Danh sách sản phẩm";
        if (IsStaffRole(HttpContext))
        {
            if (!TryGetPhoneSalesCategoryMaDm(out var phoneDm))
            {
                TempData["Error"] = "Không tìm thấy danh mục «Điện thoại» trong hệ thống.";
                return View(new List<SanPham>());
            }

            ViewBag.StaffPhoneSalesOnly = true;
            return View(_productBll.GetProductsByDanhMuc(phoneDm));
        }

        return View(_productBll.GetAllProducts());
    }

    [StaffOrAdmin]
    [HttpGet]
    public IActionResult ProductCreate()
    {
        if (IsStaffRole(HttpContext))
        {
            if (!TryGetPhoneSalesCategoryMaDm(out var phoneDm))
            {
                TempData["Error"] = "Không tìm thấy danh mục «Điện thoại».";
                return RedirectToAction(nameof(ProductList));
            }

            ViewBag.StaffPhoneMaDm = phoneDm;
            ViewBag.DanhMucs = _categoryBll.GetAll().Where(d => d.MaDM == phoneDm).ToList();
        }
        else
            ViewBag.DanhMucs = _categoryBll.GetAll();

        ViewBag.Hangs = _brandBll.GetAll();
        return View(new SanPham());
    }

    [StaffOrAdmin]
    [HttpPost]
    [ValidateAntiForgeryToken]
    public IActionResult ProductCreate(SanPham model, IFormFile? hinhTaiLen)
    {
        if (IsStaffRole(HttpContext))
        {
            if (!TryGetPhoneSalesCategoryMaDm(out var phoneDm))
            {
                TempData["Error"] = "Không tìm thấy danh mục «Điện thoại».";
                return RedirectToAction(nameof(ProductList));
            }

            model.MaDM = phoneDm;
        }

        try
        {
            var path = ProductImageStorage.TrySave(_env, hinhTaiLen);
            if (!string.IsNullOrEmpty(path))
                model.HinhAnh = path;
        }
        catch (Exception ex)
        {
            ModelState.AddModelError("", ex.Message);
        }

        if (!ModelState.IsValid)
        {
            if (IsStaffRole(HttpContext) && TryGetPhoneSalesCategoryMaDm(out var phoneDmRv))
            {
                ViewBag.StaffPhoneMaDm = phoneDmRv;
                ViewBag.DanhMucs = _categoryBll.GetAll().Where(d => d.MaDM == phoneDmRv).ToList();
            }
            else
                ViewBag.DanhMucs = _categoryBll.GetAll();

            ViewBag.Hangs = _brandBll.GetAll();
            return View(model);
        }

        _productBll.AddProduct(model);
        TempData["Message"] = "Đã thêm sản phẩm.";
        return RedirectToAction(nameof(ProductList));
    }

    [StaffOrAdmin]
    [HttpGet]
    public IActionResult ProductEdit(int id)
    {
        var p = _productBll.GetProductById(id);
        var block = StaffBlockIfNonPhoneProduct(p);
        if (block != null)
            return block;

        if (p == null)
            return NotFound();

        if (IsStaffRole(HttpContext) && TryGetPhoneSalesCategoryMaDm(out var phoneDmStaff))
        {
            ViewBag.StaffPhoneMaDm = phoneDmStaff;
            ViewBag.DanhMucs = _categoryBll.GetAll().Where(d => d.MaDM == phoneDmStaff).ToList();
        }
        else
            ViewBag.DanhMucs = _categoryBll.GetAll();

        ViewBag.Hangs = _brandBll.GetAll();
        return View(p);
    }

    [StaffOrAdmin]
    [HttpPost]
    [ValidateAntiForgeryToken]
    public IActionResult ProductEdit(SanPham model, IFormFile? hinhTaiLen)
    {
        if (IsStaffRole(HttpContext))
        {
            if (!TryGetPhoneSalesCategoryMaDm(out var phoneDm))
            {
                TempData["Error"] = "Không tìm thấy danh mục «Điện thoại».";
                return RedirectToAction(nameof(ProductList));
            }

            var existing = _productBll.GetProductById(model.MaSP);
            var staffBlock = StaffBlockIfNonPhoneProduct(existing);
            if (staffBlock != null)
                return staffBlock;

            model.MaDM = phoneDm;
        }

        try
        {
            var path = ProductImageStorage.TrySave(_env, hinhTaiLen);
            if (!string.IsNullOrEmpty(path))
                model.HinhAnh = path;
        }
        catch (Exception ex)
        {
            ModelState.AddModelError("", ex.Message);
        }

        if (!ModelState.IsValid)
        {
            if (IsStaffRole(HttpContext) && TryGetPhoneSalesCategoryMaDm(out var phoneDmRv))
            {
                ViewBag.StaffPhoneMaDm = phoneDmRv;
                ViewBag.DanhMucs = _categoryBll.GetAll().Where(d => d.MaDM == phoneDmRv).ToList();
            }
            else
                ViewBag.DanhMucs = _categoryBll.GetAll();

            ViewBag.Hangs = _brandBll.GetAll();
            return View(model);
        }

        _productBll.UpdateProduct(model);
        TempData["Message"] = "Đã cập nhật sản phẩm.";
        return RedirectToAction(nameof(ProductList));
    }

    [StaffOrAdmin]
    [HttpPost]
    [ValidateAntiForgeryToken]
    public IActionResult ProductDelete(int id)
    {
        var staffBlock = StaffEnsurePhoneProductMaSp(id);
        if (staffBlock != null)
            return staffBlock;

        _productBll.DeleteProduct(id);
        TempData["Message"] = "Đã xóa sản phẩm.";
        return RedirectToAction(nameof(ProductList));
    }

    [StaffOrAdmin]
    public IActionResult ProductVariants(int id, string? q, string? rom, string? mau, string? tt)
    {
        var anchor = _productBll.GetProductById(id);
        var block = StaffBlockIfNonPhoneProduct(anchor);
        if (block != null)
            return block;

        if (anchor == null)
            return NotFound();

        var group = _productBll.GetVariantGroupAdmin(id);
        IEnumerable<SanPham> rows = group;

        if (!string.IsNullOrWhiteSpace(q))
        {
            var k = q.Trim();
            rows = rows.Where(p =>
                (p.TenSP != null && p.TenSP.Contains(k, StringComparison.OrdinalIgnoreCase)) ||
                (p.Sku != null && p.Sku.Contains(k, StringComparison.OrdinalIgnoreCase)));
        }

        if (!string.IsNullOrWhiteSpace(rom))
            rows = rows.Where(p => string.Equals(p.ROM, rom, StringComparison.OrdinalIgnoreCase));

        if (!string.IsNullOrWhiteSpace(mau))
            rows = rows.Where(p => string.Equals(p.MauSac, mau, StringComparison.OrdinalIgnoreCase));

        if (string.Equals(tt, "on", StringComparison.OrdinalIgnoreCase))
            rows = rows.Where(p => p.HienThi);
        else if (string.Equals(tt, "off", StringComparison.OrdinalIgnoreCase))
            rows = rows.Where(p => !p.HienThi);

        var list = rows.ToList();

        var title = ProductDAL.BuildVariantKey(anchor.TenSP);
        if (string.IsNullOrWhiteSpace(title))
            title = anchor.TenSP ?? "Sản phẩm";

        var vm = new AdminProductVariantsViewModel
        {
            AnchorMaSp = anchor.MaSP,
            SeriesTitle = title,
            Variants = list,
            Keyword = q,
            FilterRom = rom,
            FilterMau = mau,
            FilterTrangThai = tt ?? "",
            RomOptions = group
                .Where(x => !string.IsNullOrWhiteSpace(x.ROM) && x.ROM != "-")
                .Select(x => x.ROM!)
                .Distinct()
                .OrderBy(x => x)
                .ToList(),
            MauOptions = group
                .Where(x => !string.IsNullOrWhiteSpace(x.MauSac) && x.MauSac != "-")
                .Select(x => x.MauSac!)
                .Distinct()
                .OrderBy(x => x)
                .ToList()
        };

        return View(vm);
    }

    [StaffOrAdmin]
    [HttpPost]
    [ValidateAntiForgeryToken]
    public IActionResult ProductVariantToggle(int id, int anchorId, bool hienThi = false)
    {
        var staffBlock = StaffEnsurePhoneProductMaSp(id);
        if (staffBlock != null)
            return staffBlock;

        _productBll.SetProductVisibility(id, hienThi);
        TempData["Message"] = "Đã cập nhật trạng thái hiển thị.";
        return RedirectToAction(nameof(ProductVariants), new { id = anchorId });
    }

    [StaffOrAdmin]
    [HttpPost]
    [ValidateAntiForgeryToken]
    public IActionResult ProductVariantDuplicate(int id, int anchorId)
    {
        var staffBlock = StaffEnsurePhoneProductMaSp(id);
        if (staffBlock != null)
            return staffBlock;

        var newId = _productBll.DuplicateProduct(id);
        if (newId <= 0)
        {
            TempData["Error"] = "Không nhân bản được.";
            return RedirectToAction(nameof(ProductVariants), new { id = anchorId });
        }

        TempData["Message"] = "Đã nhân bản — vui lòng chỉnh SKU và thuộc tính.";
        return RedirectToAction(nameof(ProductEdit), new { id = newId });
    }

    [StaffOrAdmin]
    [HttpPost]
    [ValidateAntiForgeryToken]
    public IActionResult ProductVariantAddNew(int anchorId)
    {
        var staffBlock = StaffEnsurePhoneProductMaSp(anchorId);
        if (staffBlock != null)
            return staffBlock;

        var newId = _productBll.DuplicateProduct(anchorId);
        if (newId <= 0)
        {
            TempData["Error"] = "Không tạo được phiên bản mới.";
            return RedirectToAction(nameof(ProductVariants), new { id = anchorId });
        }

        TempData["Message"] = "Đã tạo phiên bản mới — chỉnh SKU và thông tin.";
        return RedirectToAction(nameof(ProductEdit), new { id = newId });
    }

    [AdminOnly]
    public IActionResult Categories() => RedirectToAction(nameof(CatalogManage));

    [AdminOnly]
    public IActionResult CatalogManage()
    {
        ViewData["Title"] = "Danh mục & hãng sản xuất";
        return View(new AdminCatalogViewModel
        {
            Categories = _categoryBll.GetAll(),
            Brands = _brandBll.GetAll()
        });
    }

    [AdminOnly]
    [HttpPost]
    [ValidateAntiForgeryToken]
    public IActionResult CategorySave(DanhMuc model)
    {
        _categoryBll.Save(model);
        TempData["Message"] = "Đã lưu danh mục.";
        return RedirectToAction(nameof(CatalogManage));
    }

    [AdminOnly]
    [HttpPost]
    [ValidateAntiForgeryToken]
    public IActionResult CategoryDelete(int id)
    {
        try
        {
            _categoryBll.Delete(id);
            TempData["Message"] = "Đã xóa danh mục.";
        }
        catch
        {
            TempData["Error"] = "Không xóa được (có sản phẩm đang dùng).";
        }

        return RedirectToAction(nameof(CatalogManage));
    }

    [AdminOnly]
    public IActionResult Brands() => RedirectToAction(nameof(CatalogManage));

    [AdminOnly]
    [HttpPost]
    [ValidateAntiForgeryToken]
    public IActionResult BrandSave(HangSanXuat model)
    {
        _brandBll.Save(model);
        TempData["Message"] = "Đã lưu hãng.";
        return RedirectToAction(nameof(CatalogManage));
    }

    [AdminOnly]
    [HttpPost]
    [ValidateAntiForgeryToken]
    public IActionResult BrandDelete(int id)
    {
        try
        {
            _brandBll.Delete(id);
            TempData["Message"] = "Đã xóa hãng.";
        }
        catch
        {
            TempData["Error"] = "Không xóa được (có sản phẩm đang dùng).";
        }

        return RedirectToAction(nameof(CatalogManage));
    }

    [StaffOrAdmin]
    public IActionResult Orders() => RedirectToAction(nameof(OrdersList));

    [StaffOrAdmin]
    public IActionResult OrdersList(string? st)
    {
        ViewData["Title"] = "Đơn hàng";
        var all = _orderBll.GetOrders().OrderByDescending(o => o.NgayDat).ToList();
        var known = new[] { "Chờ thanh toán", "Chờ xác nhận", "Đang giao", "Hoàn thành", "Đã hủý" };
        var opts = new List<string> { "" };
        foreach (var k in known)
        {
            if (all.Any(o => string.Equals(o.TrangThai, k, StringComparison.OrdinalIgnoreCase)))
                opts.Add(k);
        }
        var rest = all
            .Select(o => o.TrangThai)
            .Where(s => !string.IsNullOrWhiteSpace(s))
            .Distinct(StringComparer.OrdinalIgnoreCase)
            .Where(s => !known.Any(k => string.Equals(s, k, StringComparison.OrdinalIgnoreCase)))
            .OrderBy(s => s, StringComparer.OrdinalIgnoreCase);
        opts.AddRange(rest);

        var filtered = all;
        if (!string.IsNullOrWhiteSpace(st))
            filtered = all.Where(o => string.Equals(o.TrangThai, st, StringComparison.OrdinalIgnoreCase)).ToList();

        return View(new AdminOrdersViewModel
        {
            FilterStatus = st ?? "",
            StatusOptions = opts,
            Orders = filtered
        });
    }

    [StaffOrAdmin]
    public IActionResult TradeInManage()
    {
        ViewData["Title"] = "Thu cũ đổi mới";
        return View(_tradeInBll.GetAllForAdmin());
    }

    [StaffOrAdmin]
    [HttpPost]
    [ValidateAntiForgeryToken]
    public IActionResult TradeInApprove(int maYc, decimal giaThu, string? ghiChuAdmin)
    {
        if (!_tradeInBll.Approve(maYc, giaThu, ghiChuAdmin, out var err))
            TempData["Error"] = err;
        else
            TempData["Message"] = "Đã duyệt giá thu cho yêu cầu #" + maYc + ".";

        return RedirectToAction(nameof(TradeInManage));
    }

    [StaffOrAdmin]
    [HttpPost]
    [ValidateAntiForgeryToken]
    public IActionResult TradeInReject(int maYc, string? lyDo)
    {
        if (!_tradeInBll.Reject(maYc, lyDo, out var err))
            TempData["Error"] = err;
        else
            TempData["Message"] = "Đã từ chối yêu cầu #" + maYc + ".";

        return RedirectToAction(nameof(TradeInManage));
    }

    [StaffOrAdmin]
    public IActionResult OrderDetail(int id)
    {
        var o = _orderBll.GetOrder(id);
        if (o == null)
            return NotFound();
        return View(o);
    }

    [StaffOrAdmin]
    [HttpPost]
    [ValidateAntiForgeryToken]
    public IActionResult OrderStatus(int id, string status)
    {
        _orderBll.UpdateOrderStatus(id, status);
        TempData["Message"] = "Đã cập nhật trạng thái đơn.";
        return RedirectToAction(nameof(OrderDetail), new { id });
    }

    [StaffOrAdmin]
    [HttpGet]
    public IActionResult StaffOrderCreate()
    {
        ViewData["Title"] = "Tạo đơn";
        PopulateStaffOrderLookups();
        ViewBag.IsStaffOrderEdit = false;
        var vm = new StaffOrderEditorVm();
        for (var i = 0; i < 10; i++)
            vm.Lines.Add(new StaffOrderLineVm());
        return View(vm);
    }

    [StaffOrAdmin]
    [HttpPost]
    [ValidateAntiForgeryToken]
    public IActionResult StaffOrderCreate(StaffOrderEditorVm model)
    {
        ValidateStaffOrderShippingPayment(model);

        var norm = NormalizeStaffLines(model.Lines);
        if (norm.Count == 0)
            ModelState.AddModelError("", "Chọn ít nhất một sản phẩm và số lượng hợp lệ.");

        var scopeErr = StaffValidateOrderProductScope(norm);
        if (scopeErr != null)
            return scopeErr;

        decimal tamTinh = 0;
        foreach (var (maSp, qty) in norm)
        {
            var sp = _productBll.GetProductById(maSp);
            if (sp == null)
                ModelState.AddModelError("", $"Không có sản phẩm #{maSp}.");
            else if (sp.SoLuong < qty)
                ModelState.AddModelError("", $"Không đủ tồn kho: {sp.TenSP}");
            else
                tamTinh += sp.Gia * qty;
        }

        if (!ModelState.IsValid)
        {
            PopulateStaffOrderLookups();
            ViewBag.IsStaffOrderEdit = false;
            EnsureStaffOrderLineSlots(model, targetRows: 10);
            return View(model);
        }

        var phi = CheckoutShipping.ComputeShippingFee(tamTinh, model.ShippingZone);
        var maGg = string.IsNullOrWhiteSpace(model.MaGiamGia) ? null : model.MaGiamGia.Trim();

        try
        {
            var newId = _orderBll.CreateManualOrder(
                model.MaKH,
                norm,
                phi,
                model.PaymentMethod,
                model.HoTenNhan.Trim(),
                model.DiaChiNhan.Trim(),
                model.SDTNhan.Trim(),
                string.IsNullOrWhiteSpace(model.GhiChu) ? null : model.GhiChu.Trim(),
                maGg);
            TempData["Message"] = "Đã tạo đơn #" + newId + ".";
            return RedirectToAction(nameof(OrderDetail), new { id = newId });
        }
        catch (InvalidOperationException ex)
        {
            ModelState.AddModelError("", ex.Message);
            PopulateStaffOrderLookups();
            ViewBag.IsStaffOrderEdit = false;
            EnsureStaffOrderLineSlots(model, targetRows: 10);
            return View(model);
        }
    }

    [StaffOrAdmin]
    [HttpGet]
    public IActionResult StaffOrderEdit(int id)
    {
        var o = _orderBll.GetOrder(id);
        if (o == null)
            return NotFound();

        if (!string.Equals(o.TrangThai, "Chờ xác nhận", StringComparison.OrdinalIgnoreCase))
        {
            TempData["Error"] = "Chỉ sửa được đơn đang « Chờ xác nhận ».";
            return RedirectToAction(nameof(OrderDetail), new { id });
        }

        ViewData["Title"] = "Sửa đơn #" + id;
        PopulateStaffOrderLookups();
        ViewBag.IsStaffOrderEdit = true;
        ViewBag.CustomerLabel = $"{o.KhachHang?.HoTen ?? "—"} · {o.KhachHang?.SDT ?? "—"} · #{o.MaKH}";

        var tamHang = o.ChiTietDonHangs.Sum(c => c.DonGia * c.SoLuong);
        var vm = new StaffOrderEditorVm
        {
            MaDH = o.MaDH,
            MaKH = o.MaKH,
            HoTenNhan = o.HoTenNhan ?? "",
            DiaChiNhan = o.DiaChiNhan ?? "",
            SDTNhan = o.SDTNhan ?? "",
            GhiChu = o.GhiChu,
            ShippingZone = InferShippingZoneFromSavedFee(tamHang, o.PhiVanChuyen),
            PaymentMethod = string.IsNullOrWhiteSpace(o.PhuongThucThanhToan)
                ? CheckoutShipping.Payments.Cod
                : o.PhuongThucThanhToan,
            MaGiamGia = o.MaCodeGiamGia,
            Lines = o.ChiTietDonHangs
                .OrderBy(c => c.MaSP)
                .Select(c => new StaffOrderLineVm { MaSP = c.MaSP, SoLuong = c.SoLuong })
                .ToList()
        };
        EnsureStaffOrderLineSlots(vm, Math.Max(10, vm.Lines.Count + 2));
        return View(vm);
    }

    [StaffOrAdmin]
    [HttpPost]
    [ValidateAntiForgeryToken]
    public IActionResult StaffOrderEdit(int id, StaffOrderEditorVm model)
    {
        model.MaDH = id;

        ValidateStaffOrderShippingPayment(model);

        var norm = NormalizeStaffLines(model.Lines);
        if (norm.Count == 0)
            ModelState.AddModelError("", "Chọn ít nhất một sản phẩm và số lượng hợp lệ.");

        var scopeErr = StaffValidateOrderProductScope(norm);
        if (scopeErr != null)
            return scopeErr;

        decimal tamTinh = 0;
        foreach (var (maSp, qty) in norm)
        {
            var sp = _productBll.GetProductById(maSp);
            if (sp == null)
                ModelState.AddModelError("", $"Không có sản phẩm #{maSp}.");
            else if (sp.SoLuong < qty)
                ModelState.AddModelError("", $"Không đủ tồn kho: {sp.TenSP}");
            else
                tamTinh += sp.Gia * qty;
        }

        if (!ModelState.IsValid)
        {
            PopulateStaffOrderLookups();
            ViewBag.IsStaffOrderEdit = true;
            var o = _orderBll.GetOrder(id);
            ViewBag.CustomerLabel = o == null
                ? ""
                : $"{o.KhachHang?.HoTen ?? "—"} · {o.KhachHang?.SDT ?? "—"} · #{o.MaKH}";
            EnsureStaffOrderLineSlots(model, Math.Max(10, model.Lines.Count));
            return View(model);
        }

        var phi = CheckoutShipping.ComputeShippingFee(tamTinh, model.ShippingZone);
        var maGg = string.IsNullOrWhiteSpace(model.MaGiamGia) ? null : model.MaGiamGia.Trim();

        if (!_orderBll.TryStaffUpdatePendingOrder(
                id,
                norm,
                phi,
                model.PaymentMethod,
                model.HoTenNhan.Trim(),
                model.DiaChiNhan.Trim(),
                model.SDTNhan.Trim(),
                string.IsNullOrWhiteSpace(model.GhiChu) ? null : model.GhiChu.Trim(),
                maGg,
                out var err))
        {
            ModelState.AddModelError("", err ?? "Không lưu được đơn.");
            PopulateStaffOrderLookups();
            ViewBag.IsStaffOrderEdit = true;
            var o = _orderBll.GetOrder(id);
            ViewBag.CustomerLabel = o == null
                ? ""
                : $"{o.KhachHang?.HoTen ?? "—"} · {o.KhachHang?.SDT ?? "—"} · #{o.MaKH}";
            EnsureStaffOrderLineSlots(model, Math.Max(10, model.Lines.Count));
            return View(model);
        }

        TempData["Message"] = "Đã cập nhật đơn #" + id + ".";
        return RedirectToAction(nameof(OrderDetail), new { id });
    }

    [StaffOrAdmin]
    [HttpPost]
    [ValidateAntiForgeryToken]
    public IActionResult StaffOrderDelete(int id)
    {
        if (!_orderBll.TryStaffDeleteOrder(id, out var err))
            TempData["Error"] = err;
        else
            TempData["Message"] = "Đã xóa đơn #" + id + ".";

        return RedirectToAction(nameof(OrdersList));
    }

    [AdminOnly]
    public IActionResult Users() => RedirectToAction(nameof(CustomerAccounts));

    [AdminOnly]
    public IActionResult CustomerAccounts()
    {
        ViewData["Title"] = "Khách hàng";
        var list = _userBll.GetAllAccounts()
            .Where(a => string.Equals(a.Role, "Customer", StringComparison.OrdinalIgnoreCase))
            .ToList();
        return View("AccountsPage", new AdminAccountsPageViewModel
        {
            Heading = "Khách hàng",
            Subtitle = "Tài khoản đăng ký mua hàng trên cửa hàng.",
            UserToggleReturn = "customers",
            Accounts = list
        });
    }

/// <summary>Chỉ tài khoản Admin — nhân viên quản lý tại StaffAccounts.</summary>
    [AdminOnly]
    public IActionResult Administrators()
    {
        ViewData["Title"] = "Quản trị viên (Admin)";
        var list = _userBll.GetAllAccounts()
            .Where(a => string.Equals(a.Role, "Admin", StringComparison.OrdinalIgnoreCase))
            .ToList();
        return View("AccountsPage", new AdminAccountsPageViewModel
        {
            Heading = "Quản trị viên",
            Subtitle = "Chỉ tài khoản Administrator — khóa/mở truy cập hệ thống.",
            UserToggleReturn = "admins",
            Accounts = list
        });
    }

    [AdminOnly]
    public IActionResult StaffAccounts()
    {
        ViewData["Title"] = "Tài khoản nhân viên";
        return View(_userBll.GetStaffAccounts());
    }

    [AdminOnly]
    [HttpGet]
    public IActionResult StaffAccountCreate() => View();

    [AdminOnly]
    [HttpPost]
    [ValidateAntiForgeryToken]
    public IActionResult StaffAccountCreate(string username, string password, string? hoTen, string? sdt, string? chucVu)
    {
        try
        {
            _userBll.CreateStaffAccount(username ?? "", password ?? "", hoTen, sdt, chucVu);
            TempData["Message"] = "Đã tạo tài khoản nhân viên.";
            return RedirectToAction(nameof(StaffAccounts));
        }
        catch (Exception ex)
        {
            TempData["Error"] = ex.Message;
            return View();
        }
    }

    [AdminOnly]
    [HttpGet]
    public IActionResult StaffAccountEdit(int id)
    {
        var u = _userBll.GetAccountById(id);
        if (u == null || !string.Equals(u.Role, "Staff", StringComparison.OrdinalIgnoreCase))
            return NotFound();
        ViewBag.HoTenNv = u.NhanVien?.HoTen;
        ViewBag.SdtNv = u.NhanVien?.SDT;
        ViewBag.ChucVuNv = u.NhanVien?.ChucVu;
        return View(u);
    }

    [AdminOnly]
    [HttpPost]
    [ValidateAntiForgeryToken]
    public IActionResult StaffAccountEdit(int id, string? hoTen, string? sdt, string? chucVu, bool trangThai, string? newPassword)
    {
        try
        {
            _userBll.UpdateStaffAccount(id, hoTen, sdt, chucVu, trangThai, string.IsNullOrWhiteSpace(newPassword) ? null : newPassword);
            TempData["Message"] = "Đã cập nhật nhân viên.";
            return RedirectToAction(nameof(StaffAccounts));
        }
        catch (Exception ex)
        {
            TempData["Error"] = ex.Message;
            var u = _userBll.GetAccountById(id);
            if (u == null || !string.Equals(u.Role, "Staff", StringComparison.OrdinalIgnoreCase))
                return NotFound();
            ViewBag.HoTenNv = hoTen ?? u.NhanVien?.HoTen;
            ViewBag.SdtNv = sdt ?? u.NhanVien?.SDT;
            ViewBag.ChucVuNv = chucVu ?? u.NhanVien?.ChucVu;
            return View(u);
        }
    }

    [AdminOnly]
    [HttpPost]
    [ValidateAntiForgeryToken]
    public IActionResult StaffAccountDelete(int id)
    {
        try
        {
            var acting = int.Parse(HttpContext.Session.GetString(SessionKeys.MaTK)!);
            _userBll.DeleteStaffAccount(id, acting);
            TempData["Message"] = "Đã xóa tài khoản nhân viên.";
        }
        catch (Exception ex)
        {
            TempData["Error"] = ex.Message;
        }

        return RedirectToAction(nameof(StaffAccounts));
    }

    [AdminOnly]
    [HttpPost]
    [ValidateAntiForgeryToken]
    public IActionResult UserToggle(int id, string returnPage = "dashboard")
    {
        var acc = _userBll.GetAccountById(id);
        if (acc == null)
            return NotFound();

        bool ok = returnPage switch
        {
            "customers" => string.Equals(acc.Role, "Customer", StringComparison.OrdinalIgnoreCase),
            "admins" => string.Equals(acc.Role, "Admin", StringComparison.OrdinalIgnoreCase),
            "staffaccounts" => string.Equals(acc.Role, "Staff", StringComparison.OrdinalIgnoreCase),
            _ => false
        };
        if (!ok)
        {
            TempData["Error"] = "Thao tác không hợp lệ cho loại tài khoản này.";
            return RedirectForUserToggle(returnPage);
        }

        try
        {
            _userBll.ToggleAccountStatus(id);
            TempData["Message"] = "Đã cập nhật trạng thái tài khoản.";
        }
        catch (InvalidOperationException)
        {
            return NotFound();
        }

        return RedirectForUserToggle(returnPage);
    }

    private IActionResult RedirectForUserToggle(string returnPage) =>
        returnPage switch
        {
            "customers" => RedirectToAction(nameof(CustomerAccounts)),
            "admins" => RedirectToAction(nameof(Administrators)),
            "staffaccounts" => RedirectToAction(nameof(StaffAccounts)),
            _ => RedirectToAction(nameof(Index)),
        };

    [AdminOnly]
    public IActionResult Report() => RedirectToAction(nameof(RevenueReport));

    [AdminOnly]
    public IActionResult RevenueReport()
    {
        ViewData["Title"] = "Báo cáo doanh thu";
        return View(new AdminRevenueReportViewModel { MonthlyRevenue = _reportBll.GetMonthlyRevenueCompleted() });
    }

    [AdminOnly]
    public IActionResult Vouchers() => RedirectToAction(nameof(VoucherList));

    [AdminOnly]
    public IActionResult VoucherList()
    {
        ViewData["Title"] = "Mã giảm giá";
        return View(new AdminVouchersPageViewModel { Vouchers = _voucherBll.GetAll() });
    }

    [AdminOnly]
    [HttpPost]
    [ValidateAntiForgeryToken]
    public IActionResult VoucherSave(MaGiamGia model)
    {
        model.MaCode = VoucherDAL.NormalizeCode(model.MaCode);
        if (string.IsNullOrWhiteSpace(model.MaCode))
        {
            TempData["Error"] = "Nhập mã voucher.";
            return RedirectToAction(nameof(VoucherList));
        }

        var isNew = model.MaGG == 0;
        if (isNew)
        {
            model.NgayBatDauUtc = DateTime.UtcNow.Date;
            model.NgayKetThucUtc = DateTime.UtcNow.Date.AddYears(2);
            model.SoLanDaDung = 0;
            model.HoatDong = true;
        }

        if (model.LaPhanTram && model.GiaTri > 90m)
        {
            TempData["Error"] = "Phần trăm giảm tối đa 90%.";
            return RedirectToAction(nameof(VoucherList));
        }

        _voucherBll.Save(model);
        TempData["Message"] = isNew ? "Đã thêm mã giảm giá." : "Đã cập nhật mã.";
        return RedirectToAction(nameof(VoucherList));
    }

    [AdminOnly]
    [HttpPost]
    [ValidateAntiForgeryToken]
    public IActionResult VoucherDelete(int id)
    {
        try
        {
            _voucherBll.Delete(id);
            TempData["Message"] = "Đã xóa mã giảm giá.";
        }
        catch (DbUpdateException)
        {
            TempData["Error"] = "Không xóa được mã.";
        }

        return RedirectToAction(nameof(VoucherList));
    }

    [AdminOnly]
    [HttpPost]
    [ValidateAntiForgeryToken]
    public IActionResult VoucherToggle(int id)
    {
        _voucherBll.ToggleActive(id);
        TempData["Message"] = "Đã cập nhật trạng thái mã.";
        return RedirectToAction(nameof(VoucherList));
    }

    private void PopulateStaffOrderLookups()
    {
        ViewBag.Customers = _userBll.ListKhachHangForDropdown();
        ViewBag.StaffOrderProducts = StaffOrderProductChoices();
    }

    private List<SanPham> StaffOrderProductChoices()
    {
        if (IsStaffRole(HttpContext) && TryGetPhoneSalesCategoryMaDm(out var phoneDm))
            return _productBll.GetProductsByDanhMuc(phoneDm);
        return _productBll.GetAllProducts();
    }

    private static List<(int MaSP, int SoLuong)> NormalizeStaffLines(IEnumerable<StaffOrderLineVm>? lines) =>
        (lines ?? Enumerable.Empty<StaffOrderLineVm>())
            .Where(l => l.MaSP > 0 && l.SoLuong > 0)
            .GroupBy(l => l.MaSP)
            .Select(g => (g.Key, g.Sum(x => x.SoLuong)))
            .ToList();

    private static void EnsureStaffOrderLineSlots(StaffOrderEditorVm model, int targetRows)
    {
        while (model.Lines.Count < targetRows)
            model.Lines.Add(new StaffOrderLineVm());
    }

    private void ValidateStaffOrderShippingPayment(StaffOrderEditorVm model)
    {
        if (!CheckoutShipping.Zones.IsValid(model.ShippingZone))
            ModelState.AddModelError(nameof(model.ShippingZone), "Khu vực giao hàng không hợp lệ.");
        if (!CheckoutShipping.Payments.IsValid(model.PaymentMethod))
            ModelState.AddModelError(nameof(model.PaymentMethod), "Phương thức thanh toán không hợp lệ.");
    }

    /// <summary>Suy ra khu vực từ phí đã lưu (ưu tiên Toàn quốc nếu khớp riêng).</summary>
    private static string InferShippingZoneFromSavedFee(decimal tamHang, decimal phiSaved)
    {
        var urban = CheckoutShipping.ComputeShippingFee(tamHang, CheckoutShipping.Zones.Urban);
        var nationwide = CheckoutShipping.ComputeShippingFee(tamHang, CheckoutShipping.Zones.Nationwide);
        if (phiSaved == nationwide && phiSaved != urban)
            return CheckoutShipping.Zones.Nationwide;
        return CheckoutShipping.Zones.Urban;
    }

    private IActionResult? StaffValidateOrderProductScope(IReadOnlyList<(int MaSP, int SoLuong)> norm)
    {
        if (!IsStaffRole(HttpContext))
            return null;
        foreach (var (maSp, _) in norm)
        {
            var block = StaffEnsurePhoneProductMaSp(maSp);
            if (block != null)
                return block;
        }

        return null;
    }

    private static bool IsStaffRole(HttpContext ctx) =>
        string.Equals(ctx.Session.GetString(SessionKeys.Role), "Staff", StringComparison.OrdinalIgnoreCase);

    private bool TryGetPhoneSalesCategoryMaDm(out int maDm)
    {
        maDm = 0;
        var dm = _categoryBll.GetByTenDm(StaffSalesScope.PhoneCategoryTenDm);
        if (dm == null)
            return false;
        maDm = dm.MaDM;
        return true;
    }

    /// <summary>Nội bộ: Staff chỉ được thao tác sản phẩm danh mục Điện thoại.</summary>
    private IActionResult? StaffBlockIfNonPhoneProduct(SanPham? product)
    {
        if (product == null)
            return NotFound();

        if (!IsStaffRole(HttpContext))
            return null;

        if (!TryGetPhoneSalesCategoryMaDm(out var phoneDm))
        {
            TempData["Error"] = "Không tìm thấy danh mục «Điện thoại» trong hệ thống.";
            return RedirectToAction(nameof(ProductList));
        }

        if (product.MaDM != phoneDm)
        {
            TempData["Error"] = "Nhân viên chỉ quản lý sản phẩm danh mục Điện thoại.";
            return RedirectToAction(nameof(ProductList));
        }

        return null;
    }

    private IActionResult? StaffEnsurePhoneProductMaSp(int maSp)
    {
        if (!IsStaffRole(HttpContext))
            return null;
        var p = _productBll.GetProductById(maSp);
        return StaffBlockIfNonPhoneProduct(p);
    }
}
