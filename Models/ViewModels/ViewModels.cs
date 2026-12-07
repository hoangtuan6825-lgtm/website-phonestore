using System.ComponentModel.DataAnnotations;
using Microsoft.AspNetCore.Mvc.ModelBinding;
using PhoneStore.Infrastructure;
using PhoneStore.Models.DTOs;
using PhoneStore.Models.Entities;

namespace PhoneStore.Models.ViewModels;

public class LoginViewModel
{
    [Required(ErrorMessage = "Nhập tên đăng nhập")]
    [Display(Name = "Tên đăng nhập")]
    public string Username { get; set; } = string.Empty;

    [Required(ErrorMessage = "Nhập mật khẩu")]
    [DataType(DataType.Password)]
    [Display(Name = "Mật khẩu")]
    public string Password { get; set; } = string.Empty;

    public string? ReturnUrl { get; set; }
}

public class RegisterViewModel
{
    [Required(ErrorMessage = "Nhập tên đăng nhập")]
    [StringLength(50, MinimumLength = 3)]
    [Display(Name = "Tên đăng nhập")]
    public string Username { get; set; } = string.Empty;

    [Required]
    [StringLength(100, MinimumLength = 6)]
    [DataType(DataType.Password)]
    [Display(Name = "Mật khẩu")]
    public string Password { get; set; } = string.Empty;

    [Required]
    [DataType(DataType.Password)]
    [Compare(nameof(Password), ErrorMessage = "Mật khẩu xác nhận không khớp")]
    [Display(Name = "Xác nhận mật khẩu")]
    public string ConfirmPassword { get; set; } = string.Empty;

    [Display(Name = "Họ tên")]
    public string? HoTen { get; set; }

    [VietnamesePhone(AllowEmpty = true)]
    [Display(Name = "Số điện thoại")]
    public string? SDT { get; set; }

    [EmailAddress]
    [Display(Name = "Email")]
    public string? Email { get; set; }
}

public class CheckoutViewModel
{
    [Required(ErrorMessage = "Nhập họ tên người nhận")]
    [Display(Name = "Họ tên")]
    public string HoTen { get; set; } = string.Empty;

    [Required(ErrorMessage = "Nhập SĐT")]
    [VietnamesePhone]
    [Display(Name = "Số điện thoại")]
    public string SDT { get; set; } = string.Empty;

    [Required(ErrorMessage = "Nhập địa chỉ")]
    [Display(Name = "Địa chỉ nhận hàng")]
    public string DiaChi { get; set; } = string.Empty;

    [Display(Name = "Ghi chú đơn hàng")]
    public string? GhiChu { get; set; }

    /// <summary>Urban — nội thành TP.HCM/Hà Nội; Nationwide — tỉnh thành khác.</summary>
    [Required(ErrorMessage = "Chọn khu vực giao hàng")]
    [Display(Name = "Khu vực giao hàng")]
    public string ShippingZone { get; set; } = CheckoutShipping.Zones.Urban;

    [Required(ErrorMessage = "Chọn phương thức thanh toán")]
    [Display(Name = "Phương thức thanh toán")]
    public string PaymentMethod { get; set; } = CheckoutShipping.Payments.Cod;

    [Display(Name = "Mã giảm giá (tuỳ chọn)")]
    [MaxLength(40)]
    public string? MaGiamGia { get; set; }

    /* Hiển thị GET / tái tạo khi POST lỗi — không bind từ form */
    [BindNever]
    public IReadOnlyList<GioHang> CartLines { get; set; } = Array.Empty<GioHang>();

    [BindNever]
    public decimal TamTinhHang { get; set; }

    [BindNever]
    public decimal PhiVanChuyen { get; set; }

    [BindNever]
    public decimal TongThanhToan { get; set; }

    /// <summary>Giảm đã tính trên tạm tính hàng (tuỳ mã áp dụng được).</summary>
    [BindNever]
    public decimal TienGiamHienThi { get; set; }

    [BindNever]
    public bool MaGiamHopLe { get; set; }

    /// <summary>Mã đang hiệu lực để khách chọn nhanh — không bind từ form.</summary>
    [BindNever]
    public IReadOnlyList<MaGiamGia> AvailableVouchers { get; set; } = Array.Empty<MaGiamGia>();
}

/// <summary>Trang quét QR và xác nhận thanh toán online.</summary>
public class PaymentSimulationViewModel
{
    public PendingCheckoutDto Pending { get; set; } = null!;
    public IReadOnlyList<GioHang> CartLines { get; set; } = Array.Empty<GioHang>();
    public decimal TamTinhHang { get; set; }
    public decimal PhiVanChuyen { get; set; }
    public decimal TienGiamGia { get; set; }
    public decimal TongThanhToan { get; set; }
    public string QrImageUrl { get; set; } = string.Empty;
    public string QrPayloadText { get; set; } = string.Empty;
}

public class PaymentResultViewModel
{
    public bool Success { get; set; }
    public int? MaDh { get; set; }
    public string Message { get; set; } = "";
    public DonHang? Order { get; set; }
}

public class PaymentDemoViewModel
{
    public string Provider { get; set; } = "";
    public string ProviderLabel { get; set; } = "";
    public string OrderRef { get; set; } = "";
    public int MaDh { get; set; }
    public decimal Amount { get; set; }
    public string Exp { get; set; } = "";
    public string Sig { get; set; } = "";
    public DonHang? Order { get; set; }
}

public class ProductListViewModel
{
    public int? MaDm { get; set; }
    public string? CategoryTitle { get; set; }
    public List<Models.Entities.SanPham> Products { get; set; } = new();

    /// <summary>Các SKU cùng dòng (MaSP → danh sách), chỉ có entry khi &gt;1 phiên bản.</summary>
    public Dictionary<int, List<Models.Entities.SanPham>> VariantOptionsByProductId { get; set; } = new();
    public int Page { get; set; } = 1;
    public int PageSize { get; set; } = 8;
    public int Total { get; set; }
    public int? MaHang { get; set; }
    public decimal? GiaMin { get; set; }
    public decimal? GiaMax { get; set; }
    public string? RAM { get; set; }
    public string? ROM { get; set; }
    public string? Search { get; set; }
    /// <summary>Ẩn sidebar lọc (trang khuyến mãi).</summary>
    public bool HideCatalogFilters { get; set; }

    /// <summary>Banner vị trí CATEGORY — đầu trang danh sách / khuyến mãi.</summary>
    public List<BannerQC> CatalogBanners { get; set; } = new();

    public List<HangSanXuat> Brands { get; set; } = new();
    public List<string> RamOptions { get; set; } = new();
    public List<string> RomOptions { get; set; } = new();
}

public class ProductCardViewModel
{
    public SanPham Product { get; set; } = null!;
    public IReadOnlyList<SanPham> VariantOptions { get; set; } = Array.Empty<SanPham>();
}

public class ProductDetailsViewModel
{
    public Models.Entities.SanPham Product { get; set; } = null!;
    public List<Models.Entities.DanhGia> Reviews { get; set; } = new();
    public ReviewInputViewModel ReviewInput { get; set; } = new();

    /// <summary>Các phiên bản cùng dòng (khác RAM/ROM/dung lượng trong tên). Rỗng nếu chỉ có một SKU.</summary>
    public List<Models.Entities.SanPham> VariantOptions { get; set; } = new();

    /// <summary>Chọn dung lượng (một SKU / ROM, ưu tiên cùng màu).</summary>
    public List<Models.Entities.SanPham> CapacityOptions { get; set; } = new();

    /// <summary>Chọn màu sắc cùng dung lượng hiện tại.</summary>
    public List<Models.Entities.SanPham> ColorOptions { get; set; } = new();

    /// <summary>Điểm sao trung bình (0 nếu chưa có đánh giá).</summary>
    public double AverageStarRating { get; set; }

    public int ReviewCount { get; set; }
}

public class ReviewInputViewModel
{
    public int MaSP { get; set; }

    [Range(1, 5)]
    public int SoSao { get; set; } = 5;

    [MaxLength(500)]
    public string? NoiDung { get; set; }
}

public class ChangePasswordViewModel
{
    [Required, DataType(DataType.Password), Display(Name = "Mật khẩu hiện tại")]
    public string OldPassword { get; set; } = string.Empty;

    [Required, StringLength(100, MinimumLength = 6), DataType(DataType.Password), Display(Name = "Mật khẩu mới")]
    public string NewPassword { get; set; } = string.Empty;

    [Required, DataType(DataType.Password), Compare(nameof(NewPassword)), Display(Name = "Xác nhận mật khẩu mới")]
    public string Confirm { get; set; } = string.Empty;
}

/// <summary>Trang khách — gửi yêu cầu thu cũ đổi mới và xem lịch sử.</summary>
public class TradeInPageViewModel
{
    public bool IsCustomerLoggedIn { get; set; }
    public int? MaKH { get; set; }
    public List<YeuCauThuCu> MyRequests { get; set; } = new();

    [Required(ErrorMessage = "Nhập tên hoặc dòng máy.")]
    [StringLength(200, MinimumLength = 3, ErrorMessage = "Mô tả ít nhất 3 ký tự.")]
    [Display(Name = "Tên / dòng máy cũ")]
    public string TenMayCu { get; set; } = "";

    [Display(Name = "Hãng")]
    public string HangMay { get; set; } = "Khác";

    [Display(Name = "Tình trạng")]
    public string TinhTrang { get; set; } = "Trung bình";

    [StringLength(1000)]
    [Display(Name = "Mô tả thêm")]
    public string? MoTaThem { get; set; }
}

/// <summary>Bảng điều khiển admin — một trang đủ các khối quản lý.</summary>
public class AdminDashboardViewModel
{
    public bool IsAdmin { get; set; }

    public int DonCho { get; set; }
    public int DonDangGiao { get; set; }
    public int DonHoanThanh { get; set; }
    public decimal TongDoanhThuThang { get; set; }
    public decimal TongDoanhThuNam { get; set; }

    public int TongSanPham { get; set; }
    public int TongDanhMuc { get; set; }
    public int TongHangSx { get; set; }
    public int TongKhachHang { get; set; }

    public List<SanPham> Products { get; set; } = new();
    public List<DanhMuc> Categories { get; set; } = new();
    public List<HangSanXuat> Brands { get; set; } = new();
    public List<DonHang> Orders { get; set; } = new();
    public List<TaiKhoan> Accounts { get; set; } = new();
    public List<MonthlyRevenueRow> MonthlyRevenue { get; set; } = new();
    public List<MaGiamGia> Vouchers { get; set; } = new();

    /// <summary>Yêu cầu thu cũ đổi mới — nhân viên &amp; admin xử lý.</summary>
    public List<YeuCauThuCu> TradeInRequests { get; set; } = new();

    /// <summary>Số yêu cầu thu cũ đang chờ xác nhận — hiển thị KPI nhân viên.</summary>
    public int ThuCuChoXacNhan { get; set; }
}

/// <summary>Trang admin — quản lý các phiên bản (SKU) cùng một dòng sản phẩm.</summary>
public class AdminProductVariantsViewModel
{
    public int AnchorMaSp { get; set; }
    public string SeriesTitle { get; set; } = "";

    public List<SanPham> Variants { get; set; } = new();

    public string? Keyword { get; set; }
    public string? FilterRom { get; set; }
    public string? FilterMau { get; set; }

    /// <summary>"" | "on" | "off"</summary>
    public string FilterTrangThai { get; set; } = "";

    public List<string> RomOptions { get; set; } = new();
    public List<string> MauOptions { get; set; } = new();
}

/// <summary>Trang danh mục &amp; hãng SX.</summary>
public class AdminCatalogViewModel
{
    public List<DanhMuc> Categories { get; set; } = new();
    public List<HangSanXuat> Brands { get; set; } = new();
}

/// <summary>Danh sách đơn kèm lọc trạng thái.</summary>
public class AdminOrdersViewModel
{
    public string? FilterStatus { get; set; }
    public List<string> StatusOptions { get; set; } = new();
    public List<DonHang> Orders { get; set; } = new();
}

/// <summary>Tài khoản khách hoặc nhân sự.</summary>
public class AdminAccountsPageViewModel
{
    public required string Heading { get; set; }
    public required string Subtitle { get; set; }

    /// <summary>customers | admins — đưa vào UserToggle.</summary>
    public required string UserToggleReturn { get; set; }

    public List<TaiKhoan> Accounts { get; set; } = new();
}

/// <summary>Báo cáo doanh thu theo tháng.</summary>
public class AdminRevenueReportViewModel
{
    public List<MonthlyRevenueRow> MonthlyRevenue { get; set; } = new();
}

/// <summary>Mã giảm giá — trang riêng.</summary>
public class AdminVouchersPageViewModel
{
    public List<MaGiamGia> Vouchers { get; set; } = new();
}

public class HomeIndexViewModel
{
    /// <summary>Đã đăng nhập khách (có MaKH) — mới được mở form xác nhận HS/SV/GV.</summary>
    public bool IsCustomerLoggedIn { get; set; }

    public List<DanhMuc> AllCategories { get; set; } = new();
    public List<SanPham> Featured { get; set; } = new();
    public List<SanPham> PromoProducts { get; set; } = new();
    public List<HangSanXuat> Brands { get; set; } = new();

    /// <summary>Flash sale — ưu tiên SP đang KM.</summary>
    public List<SanPham> FlashSaleProducts { get; set; } = new();

    /// <summary>Thời điểm kết thúc đếm ngược Flash sale (UTC).</summary>
    public DateTime FlashSaleEndsUtc { get; set; }

    /// <summary>Ảnh nền 5 slide hero (giữ nguyên chữ/nút mặc định). Map từ Admin Banner HOME_TOP.</summary>
    public string?[] HomeHeroSlideImages { get; set; } = new string?[5];

    /// <summary>URL quảng cáo / landing khi click vùng banner hoặc «Xem thêm» — map cùng slot với ảnh (UrlLienKet).</summary>
    public string?[] HomeHeroSlideLinks { get; set; } = new string?[5];

    /// <summary>Ảnh nền 3 ô mini dưới hero (HOME_SUB, Thứ tự 1…3).</summary>
    public string?[] HomeSubMiniImages { get; set; } = new string?[3];

    /// <summary>Link click 3 ô mini — HOME_SUB UrlLienKet.</summary>
    public string?[] HomeSubMiniLinks { get; set; } = new string?[3];

    /// <summary>Tiêu đề hiển thị trên ảnh (HOME_SUB TieuDe); trống thì dùng chữ mặc định.</summary>
    public string?[] HomeSubMiniTitles { get; set; } = new string?[3];
}

public class ContactFormViewModel
{
    [Required(ErrorMessage = "Nhập họ tên")]
    [MaxLength(120)]
    public string HoTen { get; set; } = "";

    [Required(ErrorMessage = "Nhập email")]
    [EmailAddress]
    [MaxLength(200)]
    public string Email { get; set; } = "";

    [Required(ErrorMessage = "Nhập tiêu đề")]
    [MaxLength(300)]
    public string TieuDe { get; set; } = "";

    [Required(ErrorMessage = "Nhập nội dung")]
    public string NoiDung { get; set; } = "";
}

public class AdminBranchesPageVm
{
    public List<ChiNhanh> Items { get; set; } = new();
    public ChiNhanh Form { get; set; } = new();
}

public class AdminBannerPageVm
{
    public List<BannerQC> Items { get; set; } = new();
    public BannerQC Form { get; set; } = new();
    public string ViTriLoc { get; set; } = "";
    public string TrangThaiLoc { get; set; } = "";
}

public class AdminFaqPageVm
{
    public List<FaqMuc> Items { get; set; } = new();
    public FaqMuc Form { get; set; } = new();
}

public class AdminPostCategoriesPageVm
{
    public List<DanhMucBaiViet> Items { get; set; } = new();
    public DanhMucBaiViet Form { get; set; } = new();
}

public class AdminPostsPageVm
{
    public List<BaiViet> Items { get; set; } = new();
    public List<DanhMucBaiViet> Categories { get; set; } = new();
    public string Q { get; set; } = "";
    public int? Cat { get; set; }
    public string St { get; set; } = "";
}

public class AdminContactPageVm
{
    public List<TinNhanLienHe> Items { get; set; } = new();
    public string Q { get; set; } = "";
    public string St { get; set; } = "";
}

public class AdminMediaPageVm
{
    public List<TapTinMedia> Items { get; set; } = new();
    public string Q { get; set; } = "";
    public string Loai { get; set; } = "";
}

public sealed class SupportPolicyPageVm
{
    public required string ActiveKey { get; init; }
    public List<FaqMuc> Faqs { get; init; } = new();
}

/// <summary>Dòng hàng form tạo/sửa đơn nhân viên.</summary>
public class StaffOrderLineVm
{
    public int MaSP { get; set; }
    public int SoLuong { get; set; }
}

/// <summary>Form tạo hoặc sửa đơn thủ công (admin/nhân viên).</summary>
public class StaffOrderEditorVm
{
    public int MaDH { get; set; }

    [Range(1, int.MaxValue, ErrorMessage = "Chọn khách hàng.")]
    public int MaKH { get; set; }

    [Required(ErrorMessage = "Nhập họ tên người nhận")]
    [Display(Name = "Người nhận")]
    public string HoTenNhan { get; set; } = "";

    [Required(ErrorMessage = "Nhập địa chỉ")]
    [Display(Name = "Địa chỉ nhận")]
    public string DiaChiNhan { get; set; } = "";

    [Required(ErrorMessage = "Nhập SĐT người nhận")]
    [VietnamesePhone]
    [Display(Name = "SĐT người nhận")]
    public string SDTNhan { get; set; } = "";

    [Display(Name = "Ghi chú")]
    public string? GhiChu { get; set; }

    [Required(ErrorMessage = "Chọn khu vực giao hàng")]
    [Display(Name = "Khu vực giao hàng")]
    public string ShippingZone { get; set; } = CheckoutShipping.Zones.Urban;

    [Required(ErrorMessage = "Chọn phương thức thanh toán")]
    [Display(Name = "Phương thức thanh toán")]
    public string PaymentMethod { get; set; } = CheckoutShipping.Payments.Cod;

    [Display(Name = "Mã giảm giá")]
    [MaxLength(40)]
    public string? MaGiamGia { get; set; }

    public List<StaffOrderLineVm> Lines { get; set; } = new();
}
