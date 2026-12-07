# -*- coding: utf-8 -*-
"""Expand PhoneStore test workbook to 1000 TCs and polish all sheets."""
from __future__ import annotations

import glob
from pathlib import Path
from shutil import copy2

from openpyxl import load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

HEADERS = [
    "Mã TC",
    "Module / Chức năng",
    "Tên Test Case",
    "Điều kiện tiên quyết",
    "Các bước thực hiện",
    "Dữ liệu đầu vào",
    "Kết quả mong đợi",
    "Mức độ ưu tiên",
    "Kết quả thực tế",
    "Trạng thái",
    "Ghi chú",
    "Người phụ trách",
]

MEMBERS = [
    ("Hoàng Văn Tuân", "Nhóm trưởng", "Tài khoản, xác thực, đăng nhập, phân quyền, session"),
    ("Đặng Đình Vinh", "Thành viên", "Tìm kiếm, bộ lọc, chi tiết SP, biến thể màu/ROM, suggest"),
    ("Nguyễn Văn An", "Thành viên", "Giỏ hàng, checkout form, prefill, returnUrl"),
    ("Trần Mạnh Quân", "Thành viên", "COD/Bank/VNPay/MoMo, voucher, phí ship, demo gateway"),
    ("Nguyễn Văn Thắng", "Thành viên", "Admin/Staff đơn hàng, kho, CMS, automation Selenium"),
]

PRI = ("Cao", "Trung bình", "Thấp")
STATUS = "Chưa thực hiện"

FILL_HDR = PatternFill("solid", fgColor="1F4E79")
FILL_ALT = PatternFill("solid", fgColor="F5F9FC")
FILL_TITLE = Font(bold=True, size=14, color="1F4E79")
THIN = Border(
    left=Side(style="thin", color="D0D0D0"),
    right=Side(style="thin", color="D0D0D0"),
    top=Side(style="thin", color="D0D0D0"),
    bottom=Side(style="thin", color="D0D0D0"),
)
WRAP = Alignment(wrap_text=True, vertical="top")


def owner_for(i: int) -> str:
    return MEMBERS[i % 5][0]


def tc(module, name, pre, steps, data, expect, pri="Cao", note="", owner_idx=0):
    return [module, name, pre, steps, data, expect, pri, "", STATUS, note, owner_for(owner_idx)]


def clear_sheet(ws):
    for rng in list(ws.merged_cells.ranges):
        ws.unmerge_cells(str(rng))
    for row in ws.iter_rows():
        for cell in row:
            cell.value = None
            cell.fill = PatternFill()
            cell.font = Font()


def style_header(ws, row, cols):
    for c in range(1, cols + 1):
        cell = ws.cell(row, c)
        cell.fill = FILL_HDR
        cell.font = Font(color="FFFFFF", bold=True)
        cell.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center")
        cell.border = THIN


# ─── generators ─────────────────────────────────────────────────────────────

def build_unit(n: int = 360) -> list[list]:
    rows: list[list] = []
    i = 0

    def add(*a, pri="Cao", note=""):
        nonlocal i
        rows.append(tc(*a, pri=pri, note=note, owner_idx=i))
        i += 1

    # 1. VietnamesePhone.IsValid & VietnamesePhoneAttribute.IsValid (Infrastructure/VietnamesePhone.cs)
    phone_cases = [
        ("VietnamesePhone.IsValid", "SĐT 10 số đầu 09 hợp lệ", "—", "Gọi VietnamesePhone.IsValid", "0912345678", "true", "Cao"),
        ("VietnamesePhone.IsValid", "SĐT 10 số đầu 03 hợp lệ", "—", "Gọi VietnamesePhone.IsValid", "0387654321", "true", "Cao"),
        ("VietnamesePhone.IsValid", "SĐT 10 số đầu 05 hợp lệ", "—", "Gọi VietnamesePhone.IsValid", "0561234567", "true", "Cao"),
        ("VietnamesePhone.IsValid", "SĐT 10 số đầu 07 hợp lệ", "—", "Gọi VietnamesePhone.IsValid", "0791234567", "true", "Cao"),
        ("VietnamesePhone.IsValid", "SĐT 10 số đầu 08 hợp lệ", "—", "Gọi VietnamesePhone.IsValid", "0861234567", "true", "Cao"),
        ("VietnamesePhone.IsValid", "SĐT có khoảng trắng được chuẩn hóa", "—", "Gọi VietnamesePhone.IsValid", "090 123 4567", "true", "Trung bình"),
        ("VietnamesePhone.IsValid", "SĐT có dấu chấm được chuẩn hóa", "—", "Gọi VietnamesePhone.IsValid", "090.123.4567", "true", "Trung bình"),
        ("VietnamesePhone.IsValid", "SĐT có dấu gạch ngang được chuẩn hóa", "—", "Gọi VietnamesePhone.IsValid", "090-123-4567", "true", "Trung bình"),
        ("VietnamesePhone.IsValid", "SĐT định dạng +84 không khớp regex 0[35789]", "—", "Gọi VietnamesePhone.IsValid", "+84901234567", "false", "Cao"),
        ("VietnamesePhone.IsValid", "SĐT đầu 01 không hợp lệ", "—", "Gọi VietnamesePhone.IsValid", "0123456789", "false", "Cao"),
        ("VietnamesePhone.IsValid", "SĐT đầu 02 không hợp lệ", "—", "Gọi VietnamesePhone.IsValid", "0241234567", "false", "Trung bình"),
        ("VietnamesePhone.IsValid", "SĐT đầu 04 không hợp lệ", "—", "Gọi VietnamesePhone.IsValid", "0412345678", "false", "Thấp"),
        ("VietnamesePhone.IsValid", "SĐT đầu 06 không hợp lệ", "—", "Gọi VietnamesePhone.IsValid", "0612345678", "false", "Thấp"),
        ("VietnamesePhone.IsValid", "SĐT thiếu 1 số (9 số)", "—", "Gọi VietnamesePhone.IsValid", "091234567", "false", "Cao"),
        ("VietnamesePhone.IsValid", "SĐT dư 1 số (11 số)", "—", "Gọi VietnamesePhone.IsValid", "09123456789", "false", "Cao"),
        ("VietnamesePhone.IsValid", "SĐT chứa chữ cái", "—", "Gọi VietnamesePhone.IsValid", "09123abc78", "false", "Cao"),
        ("VietnamesePhone.IsValid", "SĐT null", "—", "Gọi VietnamesePhone.IsValid", "null", "false", "Cao"),
        ("VietnamesePhone.IsValid", "SĐT chuỗi rỗng hoặc khoảng trắng", "—", "Gọi VietnamesePhone.IsValid", "   ", "false", "Trung bình"),
        ("VietnamesePhoneAttribute", "AllowEmpty=true với null", "AllowEmpty=true", "Gọi attribute.IsValid", "null", "true", "Cao"),
        ("VietnamesePhoneAttribute", "AllowEmpty=true với chuỗi rỗng", "AllowEmpty=true", "Gọi attribute.IsValid", "\"\"", "true", "Cao"),
        ("VietnamesePhoneAttribute", "AllowEmpty=false với null", "AllowEmpty=false", "Gọi attribute.IsValid", "null", "false", "Cao"),
        ("VietnamesePhoneAttribute", "AllowEmpty=false với chuỗi rỗng", "AllowEmpty=false", "Gọi attribute.IsValid", "\"\"", "false", "Cao"),
        ("VietnamesePhoneAttribute", "AllowEmpty=true nhưng nhập SĐT sai", "AllowEmpty=true", "Gọi attribute.IsValid", "12345", "false", "Cao"),
    ]
    for c in phone_cases:
        add(*c[:6], pri=c[6])

    # 2. ViewModel DataAnnotations (Validator.TryValidateObject)
    vm_cases = [
        ("LoginViewModel", "Username và Password hợp lệ", "—", "Validator.TryValidateObject", "khachdemo / User@123", "true (0 lỗi)", "Cao"),
        ("LoginViewModel", "Username rỗng báo lỗi Required", "—", "Validator.TryValidateObject", "\"\" / User@123", "false (lỗi Username)", "Cao"),
        ("LoginViewModel", "Password rỗng báo lỗi Required", "—", "Validator.TryValidateObject", "khachdemo / \"\"", "false (lỗi Password)", "Cao"),
        ("RegisterViewModel", "Username 2 ký tự (< MinLength 3)", "—", "Validator.TryValidateObject", "ab", "false (lỗi StringLength)", "Cao"),
        ("RegisterViewModel", "Username đúng biên 3 ký tự", "—", "Validator.TryValidateObject", "abc", "true", "Cao"),
        ("RegisterViewModel", "Username đúng biên 50 ký tự", "—", "Validator.TryValidateObject", "a*50", "true", "Trung bình"),
        ("RegisterViewModel", "Username 51 ký tự (> MaxLength 50)", "—", "Validator.TryValidateObject", "a*51", "false (lỗi StringLength)", "Trung bình"),
        ("RegisterViewModel", "Password 5 ký tự (< MinLength 6)", "—", "Validator.TryValidateObject", "Abc@1", "false (lỗi StringLength)", "Cao"),
        ("RegisterViewModel", "Password đúng biên 6 ký tự", "—", "Validator.TryValidateObject", "Abc@12", "true", "Cao"),
        ("RegisterViewModel", "Password đúng biên 100 ký tự", "—", "Validator.TryValidateObject", "a*100", "true", "Thấp"),
        ("RegisterViewModel", "Password 101 ký tự (> MaxLength 100)", "—", "Validator.TryValidateObject", "a*101", "false (lỗi StringLength)", "Thấp"),
        ("RegisterViewModel", "ConfirmPassword khớp Password", "—", "Validator.TryValidateObject", "User@123 / User@123", "true", "Cao"),
        ("RegisterViewModel", "ConfirmPassword khác Password", "—", "Validator.TryValidateObject", "User@123 / User@124", "false (lỗi Compare)", "Cao"),
        ("RegisterViewModel", "Email hợp lệ chuẩn", "—", "Validator.TryValidateObject", "user@example.com", "true", "Cao"),
        ("RegisterViewModel", "Email thiếu domain (@)", "—", "Validator.TryValidateObject", "user@", "false (lỗi EmailAddress)", "Cao"),
        ("RegisterViewModel", "Email null (không bắt buộc)", "—", "Validator.TryValidateObject", "null", "true", "Trung bình"),
        ("RegisterViewModel", "SDT null (AllowEmpty=true)", "—", "Validator.TryValidateObject", "null", "true", "Trung bình"),
        ("RegisterViewModel", "SDT sai định dạng", "—", "Validator.TryValidateObject", "12345", "false (lỗi VietnamesePhone)", "Cao"),
        ("CheckoutViewModel", "Đầy đủ trường hợp lệ", "—", "Validator.TryValidateObject", "An / 0912345678 / HCM", "true", "Cao"),
        ("CheckoutViewModel", "HoTen rỗng", "—", "Validator.TryValidateObject", "HoTen=\"\"", "false (lỗi Required)", "Cao"),
        ("CheckoutViewModel", "SDT rỗng", "—", "Validator.TryValidateObject", "SDT=\"\"", "false (lỗi Required)", "Cao"),
        ("CheckoutViewModel", "SDT sai chuẩn VN", "—", "Validator.TryValidateObject", "SDT=0123456789", "false (lỗi VietnamesePhone)", "Cao"),
        ("CheckoutViewModel", "DiaChi rỗng", "—", "Validator.TryValidateObject", "DiaChi=\"\"", "false (lỗi Required)", "Cao"),
        ("CheckoutViewModel", "MaGiamGia null hợp lệ", "—", "Validator.TryValidateObject", "MaGiamGia=null", "true", "Cao"),
        ("CheckoutViewModel", "MaGiamGia đúng biên 40 ký tự", "—", "Validator.TryValidateObject", "x*40", "true", "Trung bình"),
        ("CheckoutViewModel", "MaGiamGia 41 ký tự (> MaxLength 40)", "—", "Validator.TryValidateObject", "x*41", "false (lỗi MaxLength)", "Trung bình"),
        ("CheckoutViewModel", "GhiChu null hợp lệ (optional)", "—", "Validator.TryValidateObject", "GhiChu=null", "true", "Thấp"),
    ]
    for c in vm_cases:
        add(*c[:6], pri=c[6])

    # 3. CheckoutShipping (Infrastructure/CheckoutShipping.cs)
    ship_cases = [
        ("CheckoutShipping", "ComputeShippingFee Urban = 0đ -> 29000", "—", "ComputeShippingFee", "0, Urban", "29000", "Trung bình"),
        ("CheckoutShipping", "ComputeShippingFee Urban = 200000 -> 29000", "—", "ComputeShippingFee", "200000, Urban", "29000", "Cao"),
        ("CheckoutShipping", "ComputeShippingFee Urban biên 299999 -> 29000", "—", "ComputeShippingFee", "299999, Urban", "29000", "Cao"),
        ("CheckoutShipping", "ComputeShippingFee Urban biên 300000 -> 0", "—", "ComputeShippingFee", "300000, Urban", "0", "Cao"),
        ("CheckoutShipping", "ComputeShippingFee Urban 1000000 -> 0", "—", "ComputeShippingFee", "1000000, Urban", "0", "Trung bình"),
        ("CheckoutShipping", "ComputeShippingFee Nationwide = 0đ -> 39000", "—", "ComputeShippingFee", "0, Nationwide", "39000", "Trung bình"),
        ("CheckoutShipping", "ComputeShippingFee Nationwide 400000 -> 39000", "—", "ComputeShippingFee", "400000, Nationwide", "39000", "Cao"),
        ("CheckoutShipping", "ComputeShippingFee Nationwide biên 499999 -> 39000", "—", "ComputeShippingFee", "499999, Nationwide", "39000", "Cao"),
        ("CheckoutShipping", "ComputeShippingFee Nationwide biên 500000 -> 0", "—", "ComputeShippingFee", "500000, Nationwide", "0", "Cao"),
        ("CheckoutShipping", "ComputeShippingFee Nationwide 2000000 -> 0", "—", "ComputeShippingFee", "2000000, Nationwide", "0", "Trung bình"),
        ("CheckoutShipping", "Zones.IsValid Urban -> true", "—", "Zones.IsValid", "Urban", "true", "Cao"),
        ("CheckoutShipping", "Zones.IsValid Nationwide -> true", "—", "Zones.IsValid", "Nationwide", "true", "Cao"),
        ("CheckoutShipping", "Zones.IsValid chữ thường urban -> false", "—", "Zones.IsValid", "urban", "false", "Trung bình"),
        ("CheckoutShipping", "Zones.IsValid giá trị lạ -> false", "—", "Zones.IsValid", "Moon", "false", "Trung bình"),
        ("CheckoutShipping", "Zones.IsValid null -> false", "—", "Zones.IsValid", "null", "false", "Trung bình"),
        ("CheckoutShipping", "Payments.IsValid COD -> true", "—", "Payments.IsValid", "COD", "true", "Cao"),
        ("CheckoutShipping", "Payments.IsValid BankTransfer -> true", "—", "Payments.IsValid", "BankTransfer", "true", "Cao"),
        ("CheckoutShipping", "Payments.IsValid VnPay -> true", "—", "Payments.IsValid", "VnPay", "true", "Cao"),
        ("CheckoutShipping", "Payments.IsValid MoMo -> true", "—", "Payments.IsValid", "MoMo", "true", "Cao"),
        ("CheckoutShipping", "Payments.IsValid EWallet (không nằm trong All) -> false", "—", "Payments.IsValid", "EWallet", "false", "Cao"),
        ("CheckoutShipping", "Payments.IsValid cod chữ thường -> false", "—", "Payments.IsValid", "cod", "false", "Trung bình"),
        ("CheckoutShipping", "Payments.IsValid null -> false", "—", "Payments.IsValid", "null", "false", "Cao"),
        ("CheckoutShipping", "IsBankQrPayment BankTransfer -> true", "—", "IsBankQrPayment", "BankTransfer", "true", "Cao"),
        ("CheckoutShipping", "IsBankQrPayment EWallet -> true", "—", "IsBankQrPayment", "EWallet", "true", "Trung bình"),
        ("CheckoutShipping", "IsBankQrPayment COD -> false", "—", "IsBankQrPayment", "COD", "false", "Trung bình"),
        ("CheckoutShipping", "IsGatewayPayment VnPay -> true", "—", "IsGatewayPayment", "VnPay", "true", "Cao"),
        ("CheckoutShipping", "IsGatewayPayment MoMo -> true", "—", "IsGatewayPayment", "MoMo", "true", "Cao"),
        ("CheckoutShipping", "IsGatewayPayment COD -> false", "—", "IsGatewayPayment", "COD", "false", "Trung bình"),
        ("CheckoutShipping", "IsOnlinePayment BankTransfer -> true", "—", "IsOnlinePayment", "BankTransfer", "true", "Trung bình"),
        ("CheckoutShipping", "IsOnlinePayment VnPay -> true", "—", "IsOnlinePayment", "VnPay", "true", "Trung bình"),
        ("CheckoutShipping", "IsOnlinePayment COD -> false", "—", "IsOnlinePayment", "COD", "false", "Cao"),
        ("CheckoutShipping", "ConfirmedHint unpaidGateway=true trả ShortHint", "—", "Payments.ConfirmedHint", "VnPay, true", "Chuyển tới trang thanh toán VNPay...", "Trung bình"),
        ("CheckoutShipping", "ConfirmedHint unpaidGateway=false trả thông báo đã TT", "—", "Payments.ConfirmedHint", "MoMo, false", "Đã thanh toán qua MoMo...", "Trung bình"),
    ]
    for c in ship_cases:
        add(*c[:6], pri=c[6])

    # 4. ProductVariantUi (Infrastructure/ProductVariantUi.cs)
    variant_cases = [
        ("ProductVariantUi", "BuildVariantKey bỏ dung lượng GB", "—", "BuildVariantKey", "iPhone 16 128GB", "iPhone 16", "Cao"),
        ("ProductVariantUi", "BuildVariantKey bỏ dung lượng TB", "—", "BuildVariantKey", "iPhone 16 Pro Max 1TB", "iPhone 16 Pro Max", "Cao"),
        ("ProductVariantUi", "BuildVariantKey bỏ hậu tố màu trong ngoặc", "—", "BuildVariantKey", "iPhone 16 (Trắng)", "iPhone 16", "Cao"),
        ("ProductVariantUi", "BuildVariantKey bỏ cả GB và màu", "—", "BuildVariantKey", "Samsung S25 256GB (Titan Xám)", "Samsung S25", "Cao"),
        ("ProductVariantUi", "BuildVariantKey null -> chuỗi rỗng", "—", "BuildVariantKey", "null", "\"\"", "Cao"),
        ("ProductVariantUi", "BuildVariantKey khoảng trắng -> chuỗi rỗng", "—", "BuildVariantKey", "\"   \"", "\"\"", "Trung bình"),
        ("ProductVariantUi", "BuildVariantKey chuẩn hóa nhiều khoảng trắng", "—", "BuildVariantKey", "iPhone   16   128 GB", "iPhone 16", "Trung bình"),
        ("ProductVariantUi", "DisplayTitle giữ dung lượng chỉ bỏ (màu)", "—", "DisplayTitle", "iPhone 16 128GB (Đen)", "iPhone 16 128GB", "Cao"),
        ("ProductVariantUi", "DisplayTitle null -> chuỗi rỗng", "—", "DisplayTitle", "null", "\"\"", "Trung bình"),
        ("ProductVariantUi", "HasRealColor màu hợp lệ -> true", "—", "HasRealColor", "Đen", "true", "Cao"),
        ("ProductVariantUi", "HasRealColor dấu gạch '-' -> false", "—", "HasRealColor", "-", "false", "Cao"),
        ("ProductVariantUi", "HasRealColor null -> false", "—", "HasRealColor", "null", "false", "Cao"),
        ("ProductVariantUi", "HasRealColor chuỗi rỗng -> false", "—", "HasRealColor", "\"\"", "false", "Trung bình"),
        ("ProductVariantUi", "CapacityOptions lọc bỏ ROM rỗng và '-'", "List<SanPham>", "CapacityOptions", "ROM='-', '128GB', '256GB'", "Chỉ trả 128GB, 256GB", "Cao"),
        ("ProductVariantUi", "CapacityOptions ưu tiên giữ cùng màu đang chọn", "List<SanPham>", "CapacityOptions", "current=128GB Đen", "256GB chọn SKU màu Đen", "Cao"),
        ("ProductVariantUi", "CapacityOptions sắp xếp 128GB trước 1TB", "List<SanPham>", "CapacityOptions", "1TB, 128GB, 256GB", "128GB -> 256GB -> 1TB", "Cao"),
        ("ProductVariantUi", "CapacityOptions group rỗng trả List rỗng", "group=[]", "CapacityOptions", "[]", "Count == 0", "Trung bình"),
        ("ProductVariantUi", "ColorOptions chỉ lấy màu cùng ROM hiện tại", "List<SanPham>", "ColorOptions", "current ROM=128GB", "Chỉ các màu 128GB", "Cao"),
        ("ProductVariantUi", "ColorOptions group không có màu trả màu current nếu hợp lệ", "group khác ROM", "ColorOptions", "current=Trắng", "Count == 1 (Trắng)", "Trung bình"),
        ("ProductVariantUi", "CssHex null trả màu mặc định #9ca3af", "—", "CssHex", "null", "#9ca3af", "Trung bình"),
        ("ProductVariantUi", "CssHex Titan sa mạc -> #c4a484", "—", "CssHex", "Titan sa mạc", "#c4a484", "Thấp"),
        ("ProductVariantUi", "CssHex Titan tự nhiên -> #8b8680", "—", "CssHex", "Titan tự nhiên", "#8b8680", "Thấp"),
        ("ProductVariantUi", "CssHex Xanh lưu ly -> #3b5bdb", "—", "CssHex", "Xanh lưu ly", "#3b5bdb", "Thấp"),
        ("ProductVariantUi", "CssHex Xanh dương -> #2563eb", "—", "CssHex", "Xanh dương", "#2563eb", "Thấp"),
        ("ProductVariantUi", "CssHex Xanh lá -> #16a34a", "—", "CssHex", "Xanh lá", "#16a34a", "Thấp"),
        ("ProductVariantUi", "CssHex Hồng -> #ec4899", "—", "CssHex", "Hồng", "#ec4899", "Thấp"),
        ("ProductVariantUi", "CssHex Tím -> #8b5cf6", "—", "CssHex", "Tím", "#8b5cf6", "Thấp"),
        ("ProductVariantUi", "CssHex Vàng -> #eab308", "—", "CssHex", "Vàng", "#eab308", "Thấp"),
        ("ProductVariantUi", "CssHex Đỏ -> #dc2626", "—", "CssHex", "Đỏ", "#dc2626", "Thấp"),
    ]
    for c in variant_cases:
        add(*c[:6], pri=c[6])

    # 5. OrderWorkflow (Infrastructure/OrderWorkflow.cs)
    workflow_cases = [
        ("OrderWorkflow", "Cancelled constant đúng chuỗi 'Đã hủý'", "—", "Đọc OrderWorkflow.Cancelled", "—", "Đã hủý", "Cao"),
        ("OrderWorkflow", "IsUnpaidGateway với 'Chờ thanh toán' -> true", "—", "IsUnpaidGateway", "Chờ thanh toán", "true", "Cao"),
        ("OrderWorkflow", "IsUnpaidGateway không phân biệt hoa thường", "—", "IsUnpaidGateway", "CHỜ THANH TOÁN", "true", "Trung bình"),
        ("OrderWorkflow", "IsUnpaidGateway với 'Chờ xác nhận' -> false", "—", "IsUnpaidGateway", "Chờ xác nhận", "false", "Cao"),
        ("OrderWorkflow", "IsUnpaidGateway với null -> false", "—", "IsUnpaidGateway", "null", "false", "Trung bình"),
        ("OrderWorkflow", "CustomerCanCancel với 'Chờ xác nhận' -> true", "—", "CustomerCanCancel", "Chờ xác nhận", "true", "Cao"),
        ("OrderWorkflow", "CustomerCanCancel với 'Chờ thanh toán' -> true", "—", "CustomerCanCancel", "Chờ thanh toán", "true", "Cao"),
        ("OrderWorkflow", "CustomerCanCancel với 'Đang giao' -> false", "—", "CustomerCanCancel", "Đang giao", "false", "Cao"),
        ("OrderWorkflow", "CustomerCanCancel với 'Hoàn thành' -> false", "—", "CustomerCanCancel", "Hoàn thành", "false", "Cao"),
        ("OrderWorkflow", "CustomerCanCancel với 'Đã hủý' -> false", "—", "CustomerCanCancel", "Đã hủý", "false", "Cao"),
        ("OrderWorkflow", "CustomerCanCancel với null -> false", "—", "CustomerCanCancel", "null", "false", "Trung bình"),
    ]
    for c in workflow_cases:
        add(*c[:6], pri=c[6])

    # 6. TradeInPricing.Estimate (Infrastructure/TradeInPricing.cs)
    tradein_cases = [
        ("TradeInPricing", "Apple + Tốt + không tên máy", "—", "TradeInPricing.Estimate", "Apple, Tốt, null", "3800000", "Cao"),
        ("TradeInPricing", "Apple + Trung bình + không tên máy", "—", "TradeInPricing.Estimate", "Apple, Trung bình, null", "2750000", "Cao"),
        ("TradeInPricing", "Apple + Kém + không tên máy", "—", "TradeInPricing.Estimate", "Apple, Kém, null", "1800000", "Cao"),
        ("TradeInPricing", "Samsung + Tốt + không tên máy", "—", "TradeInPricing.Estimate", "Samsung, Tốt, null", "2900000", "Cao"),
        ("TradeInPricing", "Samsung + Trung bình + không tên máy", "—", "TradeInPricing.Estimate", "Samsung, Trung bình, null", "2100000", "Cao"),
        ("TradeInPricing", "Samsung + Kém + không tên máy", "—", "TradeInPricing.Estimate", "Samsung, Kém, null", "1400000", "Cao"),
        ("TradeInPricing", "Khác + Tốt + không tên máy", "—", "TradeInPricing.Estimate", "Khác, Tốt, null", "1400000", "Trung bình"),
        ("TradeInPricing", "Khác + Trung bình + không tên máy", "—", "TradeInPricing.Estimate", "Khác, Trung bình, null", "1000000", "Trung bình"),
        ("TradeInPricing", "Khác + Kém + không tên máy", "—", "TradeInPricing.Estimate", "Khác, Kém, null", "650000", "Trung bình"),
        ("TradeInPricing", "Bonus tên máy dài 10 ký tự (+120k)", "—", "TradeInPricing.Estimate", "Apple, Tốt, 'iPhone15PM'", "3900000", "Trung bình"),
        ("TradeInPricing", "Bonus tên máy dài ≥40 ký tự chạm trần +480k", "—", "TradeInPricing.Estimate", "Apple, Tốt, 50 chars", "4300000", "Trung bình"),
        ("TradeInPricing", "Hãng lạ fallback về Khác (1.4tr)", "—", "TradeInPricing.Estimate", "Nokia, Tốt, null", "1400000", "Thấp"),
        ("TradeInPricing", "Tình trạng lạ fallback về Trung bình (0.72)", "—", "TradeInPricing.Estimate", "Apple, Mới, null", "2750000", "Thấp"),
    ]
    for c in tradein_cases:
        add(*c[:6], pri=c[6])

    # 7. TextSlug (Infrastructure/TextSlug.cs)
    slug_cases = [
        ("TextSlug", "Slugify tiêu đề tiếng Việt có dấu", "—", "TextSlug.Slugify", "Đánh giá iPhone 16 Pro Max", "anh-gia-iphone-16-pro-max hoặc danh-gia-iphone-16-pro-max", "Cao"),
        ("TextSlug", "Slugify bỏ ký tự đặc biệt", "—", "TextSlug.Slugify", "Top 5 điện thoại: Giá rẻ & Tốt!", "top-5-ien-thoai-gia-re-tot", "Trung bình"),
        ("TextSlug", "Slugify gộp nhiều khoảng trắng và gạch ngang", "—", "TextSlug.Slugify", "Tin   mới --- 2026", "tin-moi-2026", "Trung bình"),
        ("TextSlug", "Slugify null trả về fallbackPrefix + guid8", "—", "TextSlug.Slugify", "null, 'tin-tuc'", "Bắt đầu bằng 'tin-tuc-'", "Cao"),
        ("TextSlug", "Slugify chuỗi toàn ký tự đặc biệt trả fallback", "—", "TextSlug.Slugify", "!!!@@@", "Bắt đầu bằng 'bai-viet-'", "Trung bình"),
        ("TextSlug", "Slugify cắt tối đa 180 ký tự", "—", "TextSlug.Slugify", "a*250", "Length <= 180", "Trung bình"),
        ("TextSlug", "EnsureUniqueSlug không trùng giữ nguyên", "exists=false", "TextSlug.EnsureUniqueSlug", "iphone-16", "iphone-16", "Cao"),
        ("TextSlug", "EnsureUniqueSlug trùng 1 lần thêm -2", "iphone-16 tồn tại", "TextSlug.EnsureUniqueSlug", "iphone-16", "iphone-16-2", "Cao"),
        ("TextSlug", "EnsureUniqueSlug trùng nhiều lần tăng -3", "iphone-16, -2 tồn tại", "TextSlug.EnsureUniqueSlug", "iphone-16", "iphone-16-3", "Cao"),
    ]
    for c in slug_cases:
        add(*c[:6], pri=c[6])

    # 8. BannerLink & CategoryNavOrder
    misc_infra = [
        ("BannerLink", "ResolveHref null -> null", "—", "BannerLink.ResolveHref", "null", "null", "Cao"),
        ("BannerLink", "ResolveHref khoảng trắng -> null", "—", "BannerLink.ResolveHref", "\"   \"", "null", "Trung bình"),
        ("BannerLink", "ResolveHref chặn protocol-relative //", "—", "BannerLink.ResolveHref", "//evil.com/x", "null", "Cao"),
        ("BannerLink", "ResolveHref giữ nguyên https://", "—", "BannerLink.ResolveHref", "https://example.com", "https://example.com", "Cao"),
        ("BannerLink", "ResolveHref giữ nguyên http://", "—", "BannerLink.ResolveHref", "http://example.com", "http://example.com", "Trung bình"),
        ("BannerLink", "ResolveHref giữ nguyên đường dẫn bắt đầu /", "—", "BannerLink.ResolveHref", "/Product?hang=1", "/Product?hang=1", "Cao"),
        ("BannerLink", "ResolveHref thêm / cho đường dẫn tương đối", "—", "BannerLink.ResolveHref", "Product/Details/5", "/Product/Details/5", "Cao"),
        ("BannerLink", "IsExternal https:// -> true", "—", "BannerLink.IsExternal", "https://apple.com", "true", "Cao"),
        ("BannerLink", "IsExternal /Product -> false", "—", "BannerLink.IsExternal", "/Product", "false", "Cao"),
        ("BannerLink", "IsExternal null -> false", "—", "BannerLink.IsExternal", "null", "false", "Trung bình"),
        ("CategoryNavOrder", "Sort đặt Điện thoại đầu tiên, Linh kiện thứ hai", "List<DanhMuc>", "CategoryNavOrder.Sort", "Phụ kiện(1), Linh kiện(2), Điện thoại(3)", "Điện thoại -> Linh kiện -> Phụ kiện", "Cao"),
        ("CategoryNavOrder", "Sort danh mục ngoài ưu tiên sắp theo MaDM", "List<DanhMuc>", "CategoryNavOrder.Sort", "Tai nghe(5), Sạc(2)", "Sạc(2) -> Tai nghe(5)", "Trung bình"),
        ("CategoryNavOrder", "Sort danh sách rỗng trả về rỗng", "[]", "CategoryNavOrder.Sort", "[]", "Count == 0", "Thấp"),
    ]
    for c in misc_infra:
        add(*c[:6], pri=c[6])

    # 9. BLL / DAL Logic Unit Tests (InMemory / Mocked DbContext — no real DB / HTTP)
    bll_cases = [
        ("VoucherBLL", "PreviewDiscount WELCOME10 đơn ≥300k giảm 10%", "InMemory DB có WELCOME10", "VoucherBLL.PreviewDiscount", "WELCOME10, 1000000", "100000", "Cao"),
        ("VoucherBLL", "PreviewDiscount WELCOME10 đơn <300k trả 0", "InMemory DB có WELCOME10", "VoucherBLL.PreviewDiscount", "WELCOME10, 200000", "0", "Cao"),
        ("VoucherBLL", "PreviewDiscount GIAM300K đơn ≥5tr giảm 300k", "InMemory DB có GIAM300K", "VoucherBLL.PreviewDiscount", "GIAM300K, 5000000", "300000", "Cao"),
        ("VoucherBLL", "PreviewDiscount GIAM300K đơn <5tr trả 0", "InMemory DB có GIAM300K", "VoucherBLL.PreviewDiscount", "GIAM300K, 4999999", "0", "Cao"),
        ("VoucherBLL", "PreviewDiscount mã chữ thường chuẩn hóa uppercase", "InMemory DB có WELCOME10", "VoucherBLL.PreviewDiscount", "welcome10, 1000000", "100000", "Trung bình"),
        ("VoucherBLL", "PreviewDiscount mã không tồn tại trả 0", "InMemory DB", "VoucherBLL.PreviewDiscount", "ABCXYZ, 1000000", "0", "Cao"),
        ("VoucherBLL", "PreviewDiscount mã null hoặc rỗng trả 0", "InMemory DB", "VoucherBLL.PreviewDiscount", "null, 1000000", "0", "Cao"),
        ("VoucherBLL", "PreviewDiscount mã hết hạn trả 0", "Voucher NgayHetHan < UtcNow", "VoucherBLL.PreviewDiscount", "EXPIRED10, 1000000", "0", "Cao"),
        ("VoucherBLL", "PreviewDiscount mã TrangThai=false trả 0", "Voucher TrangThai=false", "VoucherBLL.PreviewDiscount", "OFF10, 1000000", "0", "Cao"),
        ("VoucherBLL", "PreviewDiscount mã vượt SoLanToiDa trả 0", "DaDung >= ToiDa", "VoucherBLL.PreviewDiscount", "MAXED, 1000000", "0", "Cao"),
        ("ReviewBLL", "Clamp số sao > 5 về 5", "InMemory DB", "ReviewBLL.Add", "SoSao = 9", "Lưu SoSao = 5", "Cao"),
        ("ReviewBLL", "Clamp số sao < 1 về 1", "InMemory DB", "ReviewBLL.Add", "SoSao = 0", "Lưu SoSao = 1", "Cao"),
        ("ReviewBLL", "Nội dung đánh giá null hoặc rỗng không exception", "InMemory DB", "ReviewBLL.Add", "NoiDung = null", "Lưu thành công", "Trung bình"),
        ("CartBLL", "AddToCart số lượng ≤ 0 bị từ chối/không thêm", "InMemory DB", "CartBLL.Add", "qty = 0", "Không tạo dòng mới", "Cao"),
        ("CartBLL", "AddToCart sản phẩm HienThi=false bị từ chối", "InMemory DB", "CartBLL.Add", "MaSP ẩn", "Trả lỗi / không thêm", "Cao"),
        ("CartBLL", "AddToCart vượt SoLuongTon bị từ chối", "stock = 2", "CartBLL.Add", "qty = 5", "Không vượt tồn kho", "Cao"),
        ("CartBLL", "UpdateQuantity qty <= 0 xóa dòng giỏ hàng", "InMemory DB có 1 dòng", "CartBLL.UpdateQty", "qty = 0", "Xóa dòng khỏi GioHang", "Cao"),
        ("OrderBLL", "TryCustomerCancelOrder trạng thái Đang giao trả false", "InMemory DB", "OrderBLL.TryCustomerCancelOrder", "Đang giao", "false", "Cao"),
        ("OrderBLL", "TryCustomerCancelOrder trạng thái Chờ xác nhận trả true + hoàn kho", "InMemory DB", "OrderBLL.TryCustomerCancelOrder", "Chờ xác nhận", "true; SoLuongTon tăng", "Cao"),
        ("OrderBLL", "TryCustomerCancelOrder sai MaKH trả false", "InMemory DB", "OrderBLL.TryCustomerCancelOrder", "MaKH khác", "false", "Cao"),
    ]
    for c in bll_cases:
        add(*c[:6], pri=c[6])

    # 10. Parametric Unit Tests — concrete boundary/data-driven cases for real functions (no generic fillers)
    # 10a. VietnamesePhone valid prefixes x suffixes (5 * 6 = 30 cases)
    prefixes = ["032", "056", "070", "083", "098"]
    suffixes = ["1234567", "0000000", "9999999", "0123456", "5555555", "8888888"]
    for pf in prefixes:
        for sf in suffixes:
            num = pf + sf
            add("VietnamesePhone.IsValid", f"SĐT hợp lệ {num}", "—", "VietnamesePhone.IsValid", num, "true", pri="Trung bình")

    # 10b. VietnamesePhone invalid cases (20 cases)
    bad_phones = [
        ("0123456789", "đầu 01"), ("0281234567", "đầu 02"), ("0412345678", "đầu 04"),
        ("0612345678", "đầu 06"), ("1912345678", "không bắt đầu 0"), ("09123456", "8 số"),
        ("091234567", "9 số"), ("09123456789", "11 số"), ("091234567890", "12 số"),
        ("+84912345678", "có +84"), ("84912345678", "có 84"), ("091234567a", "có chữ a"),
        ("0912-3456-7", "9 số có gạch"), ("091234567@", "có ký tự @"), ("(091)2345678", "có ngoặc"),
        ("03", "quá ngắn"), ("0", "1 ký tự"), ("abcdefghij", "toàn chữ"),
        ("0912 345 67", "9 số có space"), ("0912345678 ", "hợp lệ có space cuối -> true"),
    ]
    for raw, desc in bad_phones:
        exp = "true" if desc.endswith("true") else "false"
        add("VietnamesePhone.IsValid", f"Biên SĐT ({desc})", "—", "VietnamesePhone.IsValid", raw, exp, pri="Trung bình")

    # 10c. CheckoutShipping.ComputeShippingFee boundary matrix (30 cases)
    urban_amounts = [0, 1, 50_000, 100_000, 150_000, 250_000, 299_000, 299_999, 300_000, 300_001, 450_000, 500_000, 1_500_000, 10_000_000, 50_000_000]
    for amt in urban_amounts:
        exp = "0" if amt >= 300_000 else "29000"
        add("CheckoutShipping", f"ComputeShippingFee Urban với {amt:,}đ", "—", "ComputeShippingFee", f"{amt}, Urban", exp, pri="Cao" if amt in (299_999, 300_000) else "Trung bình")

    nation_amounts = [0, 1, 99_000, 200_000, 300_000, 400_000, 499_000, 499_999, 500_000, 500_001, 750_000, 1_000_000, 5_000_000, 20_000_000, 50_000_000]
    for amt in nation_amounts:
        exp = "0" if amt >= 500_000 else "39000"
        add("CheckoutShipping", f"ComputeShippingFee Nationwide với {amt:,}đ", "—", "ComputeShippingFee", f"{amt}, Nationwide", exp, pri="Cao" if amt in (499_999, 500_000) else "Trung bình")

    # 10d. TradeInPricing.Estimate full matrix (3 brands * 3 conditions * 3 lengths = 27 cases)
    for brand in ["Apple", "Samsung", "Khác"]:
        for cond in ["Tốt", "Trung bình", "Kém"]:
            for name_len, label in [(0, "rỗng"), (15, "15 ký tự"), (45, "45 ký tự (max bonus)")]:
                base = {"Apple": 3_800_000, "Samsung": 2_900_000}.get(brand, 1_400_000)
                mul = {"Tốt": 1.0, "Trung bình": 0.72, "Kém": 0.48}[cond]
                bonus = min(name_len * 12_000, 480_000)
                raw = base * mul + bonus
                # Round away from zero to nearest 50,000
                expected = int((raw / 50_000.0) + 0.5) * 50_000
                ten_may = "" if name_len == 0 else ("x" * name_len)
                add("TradeInPricing", f"Estimate {brand} / {cond} / tên {label}", "—", "TradeInPricing.Estimate", f"{brand}, {cond}, len={name_len}", str(expected), pri="Trung bình")

    # 10e. ProductVariantUi.BuildVariantKey & DisplayTitle matrix (24 cases)
    models = ["iPhone 16", "iPhone 16 Pro Max", "Samsung Galaxy S25", "Xiaomi 15", "OPPO Find X8", "vivo X200"]
    caps = ["128GB", "256GB", "512GB", "1TB"]
    cols = ["Đen", "Trắng", "Titan Xám", "Xanh"]
    for idx_m, m in enumerate(models):
        for idx_c, cap in enumerate(caps):
            col = cols[(idx_m + idx_c) % len(cols)]
            full_name = f"{m} {cap} ({col})"
            add("ProductVariantUi", f"BuildVariantKey '{full_name}'", "—", "BuildVariantKey", full_name, m, pri="Trung bình")

    # 10f. ProductVariantUi.CssHex color matrix (18 cases)
    hex_map = [
        ("Titan sa mạc", "#c4a484"), ("Titan tự nhiên", "#8b8680"), ("Titan xám", "#6b6e73"),
        ("Xanh lưu ly", "#3b5bdb"), ("Xanh navy", "#1e3a5f"), ("Xanh mint", "#7dd3c0"),
        ("Xanh dương", "#2563eb"), ("Xanh lá", "#16a34a"), ("Xanh ngọc", "#0ea5e9"),
        ("Hồng", "#ec4899"), ("Tím", "#8b5cf6"), ("Vàng", "#eab308"),
        ("Cam", "#f97316"), ("Đỏ", "#dc2626"), ("Bạc", "#c0c0c0"),
        ("Xám", "#6b7280"), ("Màu không xác định", "#9ca3af"), ("", "#9ca3af"),
    ]
    for color_name, expected_hex in hex_map:
        add("ProductVariantUi", f"CssHex '{color_name or 'rỗng'}' -> {expected_hex}", "—", "CssHex", color_name or "\"\"", expected_hex, pri="Thấp")

    # 10g. BannerLink.ResolveHref & TextSlug.Slugify extra cases to reach >= n
    banner_extra = [
        ("/Product", "/Product"), ("/Cart", "/Cart"), ("/Account/Login", "/Account/Login"),
        ("Product", "/Product"), ("TinTuc/Index", "/TinTuc/Index"), ("https://phonestore.vn/km", "https://phonestore.vn/km"),
        ("http://promo.local", "http://promo.local"), ("//phishing.test", "null"), ("   /Sale   ", "/Sale"),
        ("   ", "null"),
    ]
    for raw, exp in banner_extra:
        add("BannerLink", f"ResolveHref '{raw.strip() or 'whitespace'}'", "—", "BannerLink.ResolveHref", raw, exp, pri="Trung bình")

    slug_extra = [
        ("iPhone 16 Pro Max Chính Hãng", "iphone-16-pro-max-chinh-hang"),
        ("Khuyến mãi tháng 12!", "khuyen-mai-thang-12"),
        ("So sánh Galaxy S25 & iPhone 16", "so-sanh-galaxy-s25-iphone-16"),
        ("Pin dự phòng 10.000mAh", "pin-du-phong-10000mah"),
        ("Mở hộp   OPPO   Reno", "mo-hop-oppo-reno"),
        ("---Tiêu đề---", "tieu-de"),
        ("Hỗ trợ 5G tại Việt Nam", "ho-tro-5g-tai-viet-nam"),
        ("Bảo hành 12 tháng 1 đổi 1", "bao-hanh-12-thang-1-oi-1"),
    ]
    for title, exp in slug_extra:
        add("TextSlug", f"Slugify '{title}'", "—", "TextSlug.Slugify", title, exp, pri="Trung bình")

    # 10h. ProductVariantUi.DisplayTitle & CheckoutShipping Labels (18 cases -> >= 360)
    display_samples = [
        ("iPhone 16 128GB (Đen)", "iPhone 16 128GB"),
        ("iPhone 16 Pro Max 256GB (Titan Sa Mạc)", "iPhone 16 Pro Max 256GB"),
        ("Samsung Galaxy S25 512GB (Xanh Navy)", "Samsung Galaxy S25 512GB"),
        ("Xiaomi 15 256GB (Trắng)", "Xiaomi 15 256GB"),
        ("OPPO Find X8 512GB (Hồng)", "OPPO Find X8 512GB"),
        ("vivo X200 256GB (Xám)", "vivo X200 256GB"),
        ("Cáp sạc USB-C 100W", "Cáp sạc USB-C 100W"),
        ("Ốp lưng MagSafe (Trong suốt)", "Ốp lưng MagSafe"),
        ("Tai nghe AirPods 4 (Trắng)", "Tai nghe AirPods 4"),
        ("Sạc dự phòng 20000mAh (Đen)", "Sạc dự phòng 20000mAh"),
        ("   iPhone 15 128GB (Hồng)   ", "iPhone 15 128GB"),
        ("   ", ""),
    ]
    for raw_name, exp_title in display_samples:
        add("ProductVariantUi", f"DisplayTitle '{raw_name.strip() or 'whitespace'}'", "—", "DisplayTitle", raw_name, exp_title or "\"\"", pri="Trung bình")

    label_cases = [
        ("CheckoutShipping", "Zones.Label Urban", "—", "Zones.Label", "Urban", "Nội thành TP.HCM / Hà Nội", "Thấp"),
        ("CheckoutShipping", "Zones.Label Nationwide", "—", "Zones.Label", "Nationwide", "Toàn quốc (ngoại thành / tỉnh khác)", "Thấp"),
        ("CheckoutShipping", "Payments.Label COD", "—", "Payments.Label", "COD", "Thanh toán khi nhận hàng (COD)", "Thấp"),
        ("CheckoutShipping", "Payments.Label VnPay", "—", "Payments.Label", "VnPay", "VNPay (thẻ ATM / QR / Internet Banking)", "Thấp"),
        ("CheckoutShipping", "Payments.Label MoMo", "—", "Payments.Label", "MoMo", "Ví MoMo", "Thấp"),
        ("CheckoutShipping", "Payments.Label không xác định giữ nguyên chuỗi", "—", "Payments.Label", "Crypto", "Crypto", "Thấp"),
    ]
    for c in label_cases:
        add(*c[:6], pri=c[6])

    return rows[:n]


def build_integration(n: int = 320) -> list[list]:
    rows: list[list] = []
    i = 0

    def add(*a, pri="Cao", note=""):
        nonlocal i
        rows.append(tc(*a, pri=pri, note=note, owner_idx=i))
        i += 1

    base = [
        ("Giỏ hàng", "Add khi login", "khachdemo; còn hàng", "Details→Add→Cart", "qty=1", "Hiện đúng SP/giá"),
        ("Giỏ + Auth", "Guest Add → Login", "guest", "Add", "returnUrl", "Redirect login"),
        ("Giỏ + Kho", "Không vượt tồn", "stock=2", "Add 5", "5", "Fail"),
        ("Giỏ Update", "Đổi SL cập nhật tiền", "có dòng", "Update 2", "2", "Tổng đúng"),
        ("Giỏ Remove", "Xóa dòng", "có dòng", "Remove", "id", "Mất dòng"),
        ("Checkout rỗng", "Giỏ trống chặn", "login; trống", "GET Checkout", "—", "Redirect+lỗi"),
        ("Checkout valid", "Thiếu HoTen", "có giỏ", "Submit", "HoTen=''", "ModelState lỗi"),
        ("Ship Urban", "29k khi <300k", "giỏ nhỏ", "Urban", "<300k", "Ship 29k"),
        ("Ship free", "Urban ≥300k =0", "giỏ lớn", "Urban", "≥300k", "Ship 0"),
        ("Ship Nationwide", "39k", "giỏ <500k", "Nationwide", "<500k", "39k"),
        ("Voucher WELCOME10", "Giảm 10%", "≥300k", "Áp+COD", "WELCOME10", "Đúng giảm"),
        ("Voucher invalid", "Mã sai", "có giỏ", "ABCXYZ", "ABCXYZ", "Lỗi/0"),
        ("Voucher empty OK", "Không nhập mã", "có giỏ", "COD bỏ trống mã", "", "Đặt được"),
        ("COD + kho", "Trừ tồn", "stock=10 mua2", "COD", "2", "stock=8; Chờ xác nhận"),
        ("Bank QR pending", "Chưa Confirm chưa đơn", "BankTransfer", "Tới Simulation", "—", "Chưa DonHang"),
        ("Bank Confirm", "Tạo đơn", "đang QR", "Confirm", "—", "Chờ xác nhận"),
        ("Bank Cancel", "Clear pending", "đang QR", "Cancel", "—", "Về checkout"),
        ("VnPay demo OK", "paid=true", "UseHostedDemo", "VnPay→Demo", "true", "→Chờ xác nhận"),
        ("MoMo demo OK", "paid=true", "demo", "MoMo", "true", "OK"),
        ("Gateway fail", "paid=false", "đơn chờ TT", "Demo false", "false", "Vẫn chờ TT"),
        ("Cancel unpaid", "Hoàn kho", "VnPay chờ", "CancelMyOrder", "—", "Đã hủý+hoàn"),
        ("Pay again", "Thanh toán lại", "chờ TT", "PayGatewayAgain", "—", "Demo lại OK"),
        ("MyOrders", "Chỉ đơn mình", "có đơn", "MyOrders", "khachdemo", "Đúng MaKH"),
        ("Ownership 404", "Đơn người khác", "login A", "Detail B", "id B", "404"),
        ("Search DB", "iPhone", "seed", "Search=iPhone", "iPhone", "Có kết quả"),
        ("Suggest JSON", "q=ip", "DB", "SearchSuggest", "ip", "JSON≤10"),
        ("Filter hãng+giá", "Samsung khoảng", "catalog", "MaHang+Gia", "—", "Đúng tập"),
        ("Details màu", "Đổi swatch", "≥2 màu", "Click màu", "—", "Đổi MaSP"),
        ("Details ROM", "Đổi chip", "nhiều ROM", "Click 256", "256", "Đúng SKU"),
        ("Review", "Gửi 5 sao", "login", "AddReview", "5", "Hiện review"),
        ("Admin login", "Vào /Admin", "admin/Admin@123", "Login", "admin", "Dashboard"),
        ("Staff AdminOnly", "Chặn voucher", "staff", "VoucherList", "staff", "Chặn"),
        ("Customer /Admin", "Chặn", "khachdemo", "GET /Admin", "—", "Chặn"),
        ("Admin CRUD SP", "Tạo hiện list", "admin", "Create HienThi", "SP test", "Hiện storefront"),
        ("Ẩn SP", "404 Details", "admin ẩn", "Customer Details", "—", "404"),
        ("Order status", "→Đang giao", "admin; chờ", "OrderStatus", "Đang giao", "Lưu"),
        ("Cancel hoàn tồn", "KH hủy chờ", "COD mới", "Cancel", "—", "Hoàn kho"),
        ("Trade-in", "Guest chặn", "guest", "POST", "—", "Login"),
        ("Trade-in duyệt", "Admin approve", "YC chờ", "Approve", "giaThu", "Đã duyệt"),
        ("Contact→Inbox", "Gửi LH", "—", "Contact+Admin", "form", "Có ticket"),
        ("Tin tức Đăng", "Public", "admin Đăng", "TinTuc", "slug", "Hiện"),
        ("Maintenance", "Chặn Product", "bật", "GET /Product", "—", "Maintenance"),
        ("Color→Cart", "Đúng SKU màu", "login", "Chọn màu+Add", "Trắng", "Giỏ đúng MaSP"),
        ("Selenium Auth", "Customer_Login_Success", "app :5077", "dotnet test Auth", "khachdemo", "Pass automation"),
        ("Selenium E2E", "Checkout_COD_Success", "app chạy", "dotnet test E2E", "COD", "Pass OrderConfirmed"),
        ("Selenium Catalog", "Search_IPhone", "app", "dotnet test Catalog", "iPhone", "Pass"),
        ("Selenium Color", "ColorSwatches", "seed màu", "dotnet test Color", "≥2 swatch", "Pass/Skip hợp lệ"),
        ("Selenium Guest cart", "RequiresLogin", "guest", "GET /Cart auto", "—", "Pass redirect"),
    ]
    for b in base:
        add(*b)

    flows = [
        ("IT multi-line", "2 SP checkout", "login", "Add 2 SP→COD", "2 lines", "Đơn 2 dòng"),
        ("IT merge qty", "Add 2 lần cùng SP", "login", "Add+Add", "same id", "qty=2"),
        ("IT voucher cancel", "Hoàn SoLanDaDung", "đơn có mã", "Hủy", "—", "SoLan-1"),
        ("IT IPN idempotent", "IPN 2 lần", "đã paid", "IPN lại", "ref", "OK idempotent"),
        ("IT race stock=1", "2 khách", "stock=1", "A rồi B checkout", "1", "B fail"),
        ("IT antiforgery Cart", "Thiếu token", "login", "POST Add", "no token", "400"),
        ("IT Payment no AF", "DemoConfirm", "ticket", "POST no token", "paid", "vẫn xử lý"),
        ("IT staff order", "Tạo đơn hộ", "staff", "StaffOrderCreate", "MaKH", "Đơn tạo"),
        ("IT report HT", "Doanh thu", "có HT", "RevenueReport", "—", "Khớp HT"),
        ("IT toggle khóa TK", "Khóa KH", "admin", "Toggle+Login", "khachdemo", "Fail login"),
    ]
    for f in flows:
        add(*f, pri="Cao")

    k = 0
    modules = [
        "Cart↔Checkout", "Checkout↔Payment", "Order↔Kho", "Product↔Search",
        "Admin↔Storefront", "CMS↔Public", "Auth↔Cart", "Voucher↔Order",
        "Variant↔Cart", "Staff↔Scope", "TradeIn↔Admin", "Contact↔Inbox",
        "Selenium↔Web", "Banner↔Home", "Settings↔Layout",
    ]
    while len(rows) < n:
        mod = modules[k % len(modules)]
        add(
            f"Tích hợp {mod}",
            f"Luồng tích hợp bổ sung #{k + 1} — {mod}",
            "PhoneStore chạy; demo accounts",
            f"1. Chuẩn bị dữ liệu {mod} 2. Thao tác liên module 3. Kiểm UI+DB",
            f"IT dataset {k + 1}; {mod}",
            "Module đồng bộ đúng trạng thái/dữ liệu",
            pri=PRI[k % 3],
            note="Bổ sung đủ 320 IT",
        )
        k += 1
    return rows[:n]


def build_system(n: int = 320) -> list[list]:
    rows: list[list] = []
    i = 0

    def add(*a, pri="Cao", note=""):
        nonlocal i
        rows.append(tc(*a, pri=pri, note=note, owner_idx=i))
        i += 1

    e2e = [
        ("E2E COD", "Mua COD full", "khachdemo; còn hàng", "Login→màu/ROM→Add→Urban COD→Confirmed→MyOrders", "COD", "Đơn chờ xác nhận; kho↓"),
        ("E2E VnPay", "Demo paid", "UseHostedDemo", "Add→VnPay→paid=true", "VnPay", "Chờ TT→Chờ xác nhận"),
        ("E2E MoMo", "Demo paid", "demo", "MoMo→paid=true", "MoMo", "OK"),
        ("E2E Bank QR", "Confirm QR", "login", "Bank→QR→Confirm", "Bank", "Tạo đơn sau confirm"),
        ("E2E hủy QR→COD", "Cancel rồi COD", "pending QR", "Cancel→COD", "—", "COD OK"),
        ("E2E voucher+freeship", "WELCOME10 Urban≥300k", "giỏ đủ", "WELCOME10+COD", "WELCOME10", "Giảm 10%; ship 0"),
        ("E2E guest chặn", "Không guest checkout", "guest", "/Cart hoặc Add", "—", "Ép login"),
        ("E2E đăng ký→mua", "User mới mua", "username mới", "Register→Add→COD", "user mới", "Mua được"),
        ("E2E chọn màu", "Đúng SKU màu", "đa màu", "Swatch→Add→đơn", "màu X", "Đúng MaSP"),
        ("E2E hủy hoàn kho", "Hủy chờ xác nhận", "COD mới", "CancelMyOrder", "—", "Đã hủý; kho↑"),
        ("E2E admin giao", "chờ→giao→HT", "đơn chờ", "Status×2", "—", "KH thấy cập nhật"),
        ("E2E pay again", "fail rồi OK", "VnPay", "false→PayAgain→true", "—", "Cuối OK"),
        ("E2E race stock", "2 khách 1 máy", "stock=1", "A&B checkout", "1", "1 OK; không âm"),
        ("E2E bảo trì", "Bật/tắt", "admin", "CheDoBaoTri", "—", "Chặn rồi mở lại"),
        ("E2E khóa TK", "Toggle", "admin", "Khóa→login fail→mở", "khachdemo", "Đúng"),
        ("E2E staff ĐT", "Staff tạo SP ĐT", "staff+KH", "Create→KH mua", "—", "OK"),
        ("E2E Selenium suite", "dotnet test all", "app :5077; Chrome", "cd UITests; dotnet test", "11 tests", "11 Passed"),
        ("E2E Selenium headed", "Xem UI", "app chạy", "PHONESTORE_HEADED=1 dotnet test", "1", "Chrome hiện; pass"),
        ("E2E XSS review", "Không chạy script", "login", "Review <script>", "script", "Encoded"),
        ("E2E open redirect", "ReturnUrl evil", "—", "Login ReturnUrl", "evil.com", "Không ra ngoài"),
        ("E2E matrix role", "Guest/KH/Staff/Admin", "4 phiên", "Hit /Cart /Admin /Voucher", "—", "Allow/deny đúng"),
        ("E2E MaGiamGia trống", "Checkout không mã", "giỏ", "COD để trống mã", "", "Đặt OK (sau fix)"),
        ("E2E responsive", "Mobile viewport", "DevTools", "375px mua COD", "mobile", "Hoàn tất"),
        ("E2E đa browser smoke", "Chrome+Edge", "—", "Login+Home", "2 browser", "Không lỗi nặng"),
    ]
    for e in e2e:
        add(*e)

    k = 0
    themes = [
        ("Auth E2E", "Đăng nhập/đăng xuất/đổi MK"),
        ("Catalog E2E", "Search/filter/paging/details"),
        ("Variant E2E", "Màu + dung lượng + giỏ"),
        ("Cart E2E", "Add/update/remove/badge"),
        ("Payment E2E", "COD/Bank/VnPay/MoMo"),
        ("Order E2E", "MyOrders/hủy/pay again"),
        ("Admin E2E", "SP/đơn/voucher/CMS"),
        ("Staff E2E", "Phạm vi ĐT + đơn hộ"),
        ("CMS E2E", "Banner/FAQ/Branch/Post"),
        ("Security E2E", "XSS/SQLi/CSRF/ownership"),
        ("Perf smoke", "Load trang ≤ ngưỡng local"),
        ("Automation E2E", "Selenium regression"),
    ]
    while len(rows) < n:
        theme, desc = themes[k % len(themes)]
        add(
            theme,
            f"{desc} — kịch bản hệ thống #{k + 1}",
            "Website PhoneStore localhost:5077; tài khoản demo",
            f"1. Thực hiện luồng {theme} #{k + 1} trên UI 2. Kiểm màn hình + dữ liệu 3. Ghi kết quả",
            f"ST dataset #{k + 1}; {theme}",
            "Hệ thống ổn định; đúng nghiệp vụ PhoneStore",
            pri=PRI[k % 3],
            note="Bổ sung đủ 320 ST",
        )
        k += 1
    return rows[:n]


def write_cases(ws, title, subtitle, cases, prefix):
    clear_sheet(ws)
    ws["A1"] = title
    ws["A1"].font = FILL_TITLE
    ws["A2"] = subtitle
    ws["A2"].font = Font(italic=True, size=10)
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=12)
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=12)

    for i, h in enumerate(HEADERS, 1):
        ws.cell(4, i, h)
    style_header(ws, 4, len(HEADERS))

    for idx, case in enumerate(cases, 1):
        r = 4 + idx
        values = [f"{prefix}-{idx:03d}"] + case
        for c, v in enumerate(values, 1):
            cell = ws.cell(r, c, v)
            cell.alignment = WRAP
            cell.border = THIN
            if idx % 2 == 0:
                cell.fill = FILL_ALT

    widths = [10, 26, 44, 34, 50, 26, 40, 12, 16, 14, 20, 20]
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.row_dimensions[4].height = 32
    ws.freeze_panes = "A5"
    ws.auto_filter.ref = f"A4:L{4 + len(cases)}"


def write_automation_sheet(wb, n_ut, n_it, n_st):
    name = "Automation Test"
    if name in wb.sheetnames:
        ws = wb[name]
        clear_sheet(ws)
    else:
        ws = wb.create_sheet(name)

    ws["A1"] = "BỘ AUTOMATION TEST — Selenium + NUnit (PhoneStore.UITests)"
    ws["A1"].font = FILL_TITLE
    ws["A2"] = "Ánh xạ test tự động với bộ testcase thủ công | Chạy: cd PhoneStore.UITests && dotnet test (web :5077)"
    ws["A2"].font = Font(italic=True, size=10)

    headers = ["Mã Auto", "Class / Method", "Category", "Ánh xạ TC thủ công", "Mô tả", "ĐK tiên quyết", "Cách chạy", "Kết quả mong đợi", "Ưu tiên", "Trạng thái", "Người phụ trách"]
    for i, h in enumerate(headers, 1):
        ws.cell(4, i, h)
    style_header(ws, 4, len(headers))

    autos = [
        ("AT-001", "AuthTests.Customer_Login_Success", "Auth,Smoke", "ST/IT Auth login", "Login khachdemo thành công", "App :5077", "dotnet test --filter Customer_Login", "Không còn /Login; đã login", "Cao", STATUS, MEMBERS[0][0]),
        ("AT-002", "AuthTests.Customer_Login_WrongPassword_Fails", "Auth", "UT/ST sai MK", "Sai mật khẩu", "App chạy", "dotnet test --filter WrongPassword", "Vẫn trang Login", "Cao", STATUS, MEMBERS[0][0]),
        ("AT-003", "AuthTests.Admin_Login_RedirectsToAdmin", "Auth", "IT Admin", "Admin → /Admin", "admin/Admin@123", "dotnet test --filter Admin_Login", "URL chứa /Admin", "Cao", STATUS, MEMBERS[0][0]),
        ("AT-004", "AuthTests.Guest_Cart_RequiresLogin", "Auth", "IT Guest cart", "Guest /Cart", "Chưa login", "dotnet test --filter Guest_Cart", "Redirect Login", "Cao", STATUS, MEMBERS[2][0]),
        ("AT-005", "CatalogTests.Home_Loads", "Catalog,Smoke", "ST Home", "Home load", "App chạy", "dotnet test --filter Home_Loads", "Title + HTML >500", "Cao", STATUS, MEMBERS[1][0]),
        ("AT-006", "CatalogTests.Search_IPhone_ShowsResults", "Catalog", "IT Search", "Search iPhone", "Seed SP", "dotnet test --filter Search_IPhone", "Có kết quả iPhone", "Cao", STATUS, MEMBERS[1][0]),
        ("AT-007", "CatalogTests.Catalog_OpenFirstProduct_Details", "Catalog", "IT Details", "Mở Details", "Có SP", "dotnet test --filter OpenFirstProduct", "URL Details", "Cao", STATUS, MEMBERS[1][0]),
        ("AT-008", "CatalogTests.Details_ColorSwatches_WhenAvailable", "Catalog", "IT màu", "Swatch màu", "Seed đa màu", "dotnet test --filter ColorSwatches", "≥2 swatch / Skip", "Trung bình", STATUS, MEMBERS[1][0]),
        ("AT-009", "CartCheckoutTests.Guest_Details_ShowsLoginCta", "Cart", "IT Guest CTA", "CTA đăng nhập Details", "Guest", "dotnet test --filter Guest_Details", "Thấy Mua ngay—Đăng nhập", "Cao", STATUS, MEMBERS[2][0]),
        ("AT-010", "CartCheckoutTests.Customer_AddToCart_Checkout_COD_Success", "E2E,Checkout", "ST E2E COD", "Full COD", "khachdemo; còn hàng", "dotnet test --filter Checkout_COD", "OrderConfirmed", "Cao", STATUS, MEMBERS[3][0]),
        ("AT-011", "CartCheckoutTests.Admin_CannotUseCustomerCart", "Cart,Auth", "IT Admin cart", "Admin không cart KH", "admin", "dotnet test --filter Admin_CannotUse", "Bị chặn", "Cao", STATUS, MEMBERS[4][0]),
        ("AT-012", "Suite Smoke", "Smoke", "ST smoke", "Chạy Category=Smoke", "App+Chrome", "dotnet test --filter Category=Smoke", "All smoke pass", "Cao", STATUS, MEMBERS[4][0]),
        ("AT-013", "Suite E2E", "E2E", "ST E2E", "Category=E2E", "App+Chrome", "dotnet test --filter Category=E2E", "E2E pass", "Cao", STATUS, MEMBERS[3][0]),
        ("AT-014", "Full suite 11+", "All", f"UT{n_ut}/IT{n_it}/ST{n_st} ánh xạ", "dotnet test toàn bộ", "App :5077", "dotnet test", "Failed=0", "Cao", STATUS, MEMBERS[4][0]),
        ("AT-015", "Headed mode", "Config", "ST headed", "PHONESTORE_HEADED=1", "Chrome UI", "$env:PHONESTORE_HEADED=1; dotnet test", "Thấy browser", "Thấp", STATUS, MEMBERS[4][0]),
    ]
    for idx, row in enumerate(autos, 1):
        r = 4 + idx
        for c, v in enumerate(row, 1):
            cell = ws.cell(r, c, v)
            cell.alignment = WRAP
            cell.border = THIN
            if idx % 2 == 0:
                cell.fill = FILL_ALT
    for i, w in enumerate([10, 48, 16, 22, 28, 22, 36, 28, 10, 14, 18], 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = "A5"


def update_overview(ws, n_ut, n_it, n_st, n_at=15):
    clear_sheet(ws)
    total = n_ut + n_it + n_st
    ws["B2"] = "BỘ TEST CASE KIỂM THỬ WEBSITE BÁN ĐIỆN THOẠI (PhoneStore)"
    ws["B2"].font = FILL_TITLE
    ws["B3"] = "Unit / Integration / System (thủ công) + Automation Selenium | Tổng thủ công 1000 TC"
    ws["B3"].font = Font(italic=True, size=10)

    for i, h in enumerate(["#", "Loại kiểm thử", "Số lượng TC", "Mô tả"], 1):
        ws.cell(5, i, h)
    style_header(ws, 5, 4)

    data = [
        (1, "Unit Test", n_ut, "Kiểm thử đơn vị độc lập các lớp Infrastructure, ViewModel, BLL (không UI/DB thật)"),
        (2, "Integration Test", n_it, "Tích hợp Cart–Checkout–Payment–Order–Admin–CMS–DB–Selenium"),
        (3, "System Test", n_st, "E2E người dùng thật + regression + security + responsive"),
        (4, "Automation Test (Selenium)", n_at, "Chạy tự động trong PhoneStore.UITests (NUnit) — sheet riêng"),
    ]
    for r, row in enumerate(data, 6):
        for c, v in enumerate(row, 1):
            ws.cell(r, c, v)
    ws["B10"] = "TỔNG TC THỦ CÔNG (UT+IT+ST)"
    ws["C10"] = total
    ws["B10"].font = Font(bold=True)
    ws["C10"].font = Font(bold=True)
    ws["B11"] = "TỔNG KÈM AUTOMATION (tham chiếu)"
    ws["C11"] = total + n_at
    ws["A13"] = "Ghi chú hoàn thiện"
    ws["A13"].font = Font(bold=True)
    ws["A14"] = "• Cột Trạng thái mặc định: Chưa thực hiện | Kết quả thực tế để trống khi chưa chạy"
    ws["A15"] = "• Có cột Người phụ trách theo phân công nhóm"
    ws["A16"] = "• Tài khoản demo: khachdemo/User@123 | admin/Admin@123 | staff/Staff@123"
    ws["A17"] = "• Automation: http://localhost:5077 + dotnet test trong PhoneStore.UITests"
    for col, w in zip("ABCD", [6, 36, 14, 78]):
        ws.column_dimensions[col].width = w


def update_assignment(ws, n_ut, n_it, n_st):
    clear_sheet(ws)
    total = n_ut + n_it + n_st
    base, rem = divmod(total, 5)
    counts = [base + (1 if i < rem else 0) for i in range(5)]
    ut_c = [n_ut // 5 + (1 if i < n_ut % 5 else 0) for i in range(5)]
    it_c = [n_it // 5 + (1 if i < n_it % 5 else 0) for i in range(5)]
    st_c = [n_st // 5 + (1 if i < n_st % 5 else 0) for i in range(5)]

    ws["A1"] = "PHÂN CÔNG THỰC HIỆN TEST CASE - NHÓM 2"
    ws["A1"].font = FILL_TITLE
    ws["A2"] = f"Phân công theo module — tổng {total} TC thủ công PhoneStore (+ sheet Automation)"
    for i, h in enumerate(["Thành viên", "Vai trò", "Phạm vi phụ trách (module)", "Số TC được giao", "Tỷ lệ (%)"], 1):
        ws.cell(4, i, h)
    style_header(ws, 4, 5)
    for i, (m, role, scope) in enumerate(MEMBERS):
        r = 5 + i
        ws.cell(r, 1, m)
        ws.cell(r, 2, role)
        ws.cell(r, 3, scope)
        ws.cell(r, 4, counts[i])
        ws.cell(r, 5, f"{counts[i] * 100 / total:.1f}%")
    ws.cell(10, 1, "TỔNG CỘNG")
    ws.cell(10, 4, total)
    ws.cell(10, 5, "100%")
    ws["A10"].font = Font(bold=True)

    ws["A12"] = "Chi tiết theo loại kiểm thử"
    ws["A12"].font = Font(bold=True)
    for i, h in enumerate(["Thành viên", "Unit Test", "Integration Test", "System Test", "Tổng"], 1):
        ws.cell(13, i, h)
    style_header(ws, 13, 5)
    for i, (m, _, _) in enumerate(MEMBERS):
        r = 14 + i
        ws.cell(r, 1, m)
        ws.cell(r, 2, ut_c[i])
        ws.cell(r, 3, it_c[i])
        ws.cell(r, 4, st_c[i])
        ws.cell(r, 5, ut_c[i] + it_c[i] + st_c[i])

    ws["A20"] = "Hướng dẫn cập nhật kết quả"
    ws["A20"].font = Font(bold=True)
    ws["A21"] = "1. Khi chạy TC: điền Kết quả thực tế + đổi Trạng thái = Đạt / Không đạt / Blocked"
    ws["A22"] = "2. Automation: chạy dotnet test, đối chiếu sheet Automation Test (AT-xxx)"
    ws["A23"] = "3. Ưu tiên Cao chạy trước (smoke + thanh toán + phân quyền)"

    for col, w in zip("ABCDE", [22, 14, 58, 18, 12]):
        ws.column_dimensions[col].width = w


def main():
    files = [p for p in glob.glob(r"C:\Users\Admin\Documents\TestCase Website*.xlsx") if "backup" not in p.lower()]
    if not files:
        raise SystemExit("Excel not found")
    path = files[0]
    print("Updating:", path)

    n_ut, n_it, n_st = 360, 320, 320
    ut, it, st = build_unit(n_ut), build_integration(n_it), build_system(n_st)
    assert len(ut) == n_ut and len(it) == n_it and len(st) == n_st

    backup = Path(path).with_name(Path(path).stem + "_backup_before_1000.xlsx")
    if not backup.exists():
        copy2(path, backup)
        print("Backup:", backup)

    wb = load_workbook(path)
    write_cases(
        wb["Unit Test"],
        "BỘ TEST CASE - UNIT TEST",
        "PhoneStore | Kiểm thử đơn vị (validate, tính toán, rule nghiệp vụ) — 360 TC",
        ut, "UT",
    )
    write_cases(
        wb["Integration Test"],
        "BỘ TEST CASE - INTEGRATION TEST",
        "PhoneStore | Kiểm thử tích hợp module/API/DB/Selenium — 320 TC",
        it, "IT",
    )
    write_cases(
        wb["System Test"],
        "BỘ TEST CASE - SYSTEM TEST",
        "PhoneStore | Kiểm thử hệ thống E2E — 320 TC",
        st, "ST",
    )
    if "Tổng quan" in wb.sheetnames:
        update_overview(wb["Tổng quan"], n_ut, n_it, n_st)
    if "Phân công công việc" in wb.sheetnames:
        update_assignment(wb["Phân công công việc"], n_ut, n_it, n_st)
    write_automation_sheet(wb, n_ut, n_it, n_st)

    # Order sheets
    order = ["Phân công công việc", "Tổng quan", "Unit Test", "Integration Test", "System Test", "Automation Test"]
    for idx, name in enumerate(order):
        if name in wb.sheetnames:
            wb.move_sheet(name, offset=idx - wb.sheetnames.index(name))

    wb.save(path)
    print(f"Saved {n_ut + n_it + n_st} manual TCs + Automation sheet -> {path}")


if __name__ == "__main__":
    main()
