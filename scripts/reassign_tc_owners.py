# -*- coding: utf-8 -*-
"""
Gán lại cột Người phụ trách theo đúng bảng phân công module.
Backup file trước khi ghi.
"""
from __future__ import annotations

import shutil
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

import openpyxl

PATH = Path(r"C:\Users\Admin\Documents\TestCase Website Bán_Điện Thoại.xlsx")

TUAN = "Hoàng Văn Tuân"
VINH = "Đặng Đình Vinh"
AN = "Nguyễn Văn An"
QUAN = "Trần Mạnh Quân"
THANG = "Nguyễn Văn Thắng"
MEMBERS = [TUAN, VINH, AN, QUAN, THANG]

# Map exact module name -> owner
MODULE_OWNER: dict[str, str] = {
    # —— Auth / session / phân quyền ——
    "Xác thực Email": TUAN,
    "Xác thực SĐT": TUAN,
    "Mật khẩu": TUAN,
    "Username": TUAN,
    "Session": TUAN,
    "Phân quyền": TUAN,
    "XSS": TUAN,
    "SQLi": TUAN,
    "Auth E2E": TUAN,
    "Security E2E": TUAN,
    "Giỏ + Auth": TUAN,
    "Admin login": TUAN,
    "Customer /Admin": TUAN,
    "Staff AdminOnly": TUAN,
    "IT antiforgery Cart": TUAN,
    "IT Payment no AF": TUAN,
    "IT toggle khóa TK": TUAN,
    "Selenium Auth": TUAN,
    "E2E guest chặn": TUAN,
    "E2E đăng ký→mua": TUAN,
    "E2E khóa TK": TUAN,
    "E2E XSS review": TUAN,
    "E2E open redirect": TUAN,
    "E2E matrix role": TUAN,
    "Tích hợp Auth↔Cart": TUAN,
    # —— Catalog / search / biến thể ——
    "Bộ lọc": VINH,
    "Tìm kiếm": VINH,
    "Paging": VINH,
    "Biến thể": VINH,
    "Biến thể UI": VINH,
    "Đánh giá": VINH,
    "Ẩn SP": VINH,
    "Catalog E2E": VINH,
    "Variant E2E": VINH,
    "Suggest JSON": VINH,
    "Filter hãng+giá": VINH,
    "Search DB": VINH,
    "Details màu": VINH,
    "Details ROM": VINH,
    "Review": VINH,
    "Color→Cart": VINH,
    "Selenium Catalog": VINH,
    "Selenium Color": VINH,
    "Tích hợp Product↔Search": VINH,
    "Tích hợp Variant↔Cart": VINH,
    "Tích hợp Banner↔Home": VINH,
    "E2E chọn màu": VINH,
    # —— Giỏ / checkout form ——
    "Giỏ hàng": AN,
    "Checkout validate": AN,
    "Tổng đơn": AN,
    "Cart E2E": AN,
    "Giỏ + Kho": AN,
    "Giỏ Update": AN,
    "Giỏ Remove": AN,
    "Checkout rỗng": AN,
    "Checkout valid": AN,
    "Selenium Guest cart": AN,
    "IT multi-line": AN,
    "IT merge qty": AN,
    "Tích hợp Cart↔Checkout": AN,
    "E2E responsive": AN,
    # —— Thanh toán / voucher / ship ——
    "Payment": QUAN,
    "Voucher": QUAN,
    "Phí ship": QUAN,
    "Payment E2E": QUAN,
    "Ship Urban": QUAN,
    "Ship free": QUAN,
    "Ship Nationwide": QUAN,
    "Voucher WELCOME10": QUAN,
    "Voucher invalid": QUAN,
    "Voucher empty OK": QUAN,
    "COD + kho": QUAN,
    "Bank QR pending": QUAN,
    "Bank Confirm": QUAN,
    "Bank Cancel": QUAN,
    "VnPay demo OK": QUAN,
    "MoMo demo OK": QUAN,
    "Gateway fail": QUAN,
    "Pay again": QUAN,
    "IT voucher cancel": QUAN,
    "IT IPN idempotent": QUAN,
    "Tích hợp Checkout↔Payment": QUAN,
    "Tích hợp Voucher↔Order": QUAN,
    "E2E COD": QUAN,
    "E2E VnPay": QUAN,
    "E2E MoMo": QUAN,
    "E2E Bank QR": QUAN,
    "E2E hủy QR→COD": QUAN,
    "E2E voucher+freeship": QUAN,
    "E2E pay again": QUAN,
    "E2E MaGiamGia trống": QUAN,
    # —— Admin / kho / CMS / order / automation ——
    "Admin scope": THANG,
    "OrderLifecycle": THANG,
    "Kho": THANG,
    "Order": THANG,
    "Order status": THANG,
    "Maintenance": THANG,
    "Edu": THANG,
    "Admin E2E": THANG,
    "Staff E2E": THANG,
    "Order E2E": THANG,
    "CMS E2E": THANG,
    "Automation E2E": THANG,
    "Automation Selenium": THANG,
    "Automation POM": THANG,
    "Automation Wait": THANG,
    "Cancel unpaid": THANG,
    "MyOrders": THANG,
    "Ownership 404": THANG,
    "Admin CRUD SP": THANG,
    "Cancel hoàn tồn": THANG,
    "Trade-in": THANG,
    "Trade-in duyệt": THANG,
    "Contact→Inbox": THANG,
    "Tin tức Đăng": THANG,
    "Selenium E2E": THANG,
    "IT race stock=1": THANG,
    "IT staff order": THANG,
    "IT report HT": THANG,
    "Tích hợp Order↔Kho": THANG,
    "Tích hợp Admin↔Storefront": THANG,
    "Tích hợp CMS↔Public": THANG,
    "Tích hợp Staff↔Scope": THANG,
    "Tích hợp TradeIn↔Admin": THANG,
    "Tích hợp Contact↔Inbox": THANG,
    "Tích hợp Selenium↔Web": THANG,
    "Tích hợp Settings↔Layout": THANG,
    "E2E hủy hoàn kho": THANG,
    "E2E admin giao": THANG,
    "E2E race stock": THANG,
    "E2E bảo trì": THANG,
    "E2E staff ĐT": THANG,
    "E2E Selenium suite": THANG,
    "E2E Selenium headed": THANG,
    "E2E đa browser smoke": THANG,
    # Shared / regression / perf → phân theo keyword tên TC, fallback cân bằng
    "Regression unit": None,  # type: ignore
    "Perf smoke": None,  # type: ignore
}

# Keyword rules on (module + ten) when MODULE_OWNER is None or unknown
KEYWORD_RULES: list[tuple[list[str], str]] = [
    ([
        "email", "sđt", "password", "mật khẩu", "username", "login", "đăng nhập",
        "đăng ký", "session", "returnurl", "phân quyền", "role", "guest", "auth",
        "xss", "sqli", "antiforgery", "redirect", "khóa tk", "token",
    ], TUAN),
    ([
        "search", "tìm", "lọc", "filter", "hãng", "ram", "rom", "màu", "biến thể",
        "variant", "catalog", "paging", "suggest", "chi tiết", "pdp", "đánh giá", "review",
    ], VINH),
    ([
        "giỏ", "cart", "checkout", "prefill", "qty", "số lượng", "thêm giỏ", "merge",
    ], AN),
    ([
        "ship", "phí", "voucher", "giảm giá", "welcome", "cod", "bank", "vnpay", "momo",
        "payment", "thanh toán", "gateway", "qr", "magiamgia", "ipn",
    ], QUAN),
    ([
        "admin", "staff", "kho", "tồn", "cms", "banner", "tin tức", "đơn", "order",
        "hủy", "hoàn", "selenium", "automation", "bảo trì", "trade", "contact", "inbox",
        "báo cáo", "maintenance",
    ], THANG),
]


def pick_owner(mod: str, ten: str, rr: list[int]) -> str:
    mod = (mod or "").strip()
    ten = (ten or "").strip()
    if mod in MODULE_OWNER and MODULE_OWNER[mod]:
        return MODULE_OWNER[mod]

    text = f"{mod} {ten}".lower()
    scores = {m: 0 for m in MEMBERS}
    for keys, owner in KEYWORD_RULES:
        for k in keys:
            if k in text:
                scores[owner] += 1
    best = max(MEMBERS, key=lambda m: scores[m])
    if scores[best] > 0:
        return best

    # Round-robin fallback for pure regression/perf leftovers
    i = rr[0] % 5
    rr[0] += 1
    return MEMBERS[i]


def reassign_sheet(ws, owner_col: int, counts: Counter, by_sheet: dict) -> int:
    changed = 0
    rr = [0]
    sheet_counts = Counter()
    for row in ws.iter_rows(min_row=5):
        ma = row[0].value
        if not ma:
            continue
        mod = str(row[1].value or "")
        ten = str(row[2].value or "")
        # Automation sheet: col1 is class/method — use that as "ten" if needed
        owner = pick_owner(mod, ten, rr)
        # Special: Automation Test — map by class name in col B
        if ws.title == "Automation Test":
            method = str(row[1].value or "")
            if method.startswith("AuthTests") or "Login" in method or "Guest_Cart" in method:
                owner = TUAN
            elif method.startswith("CatalogTests") or "Home_Loads" in method or "Search" in method or "Color" in method:
                owner = VINH
            elif method.startswith("CartCheckoutTests") and "Admin_Cannot" not in method:
                owner = AN
            elif "Admin_Cannot" in method or method.startswith("Suite") or "Full suite" in method or "Headed" in method:
                owner = THANG
            elif "COD" in method:
                owner = QUAN
        cell = row[owner_col]
        if str(cell.value or "").strip() != owner:
            cell.value = owner
            changed += 1
        else:
            cell.value = owner
        counts[owner] += 1
        sheet_counts[owner] += 1
    by_sheet[ws.title] = sheet_counts
    return changed


def update_assignment_sheet(ws, total_counts: Counter, by_sheet: dict):
    # Rows 5-9: member, role, scope, so TC, %
    # Rows 14-18: UT/IT/ST breakdown
    name_to_row = {
        TUAN: (5, 14),
        VINH: (6, 15),
        AN: (7, 16),
        QUAN: (8, 17),
        THANG: (9, 18),
    }
    grand = sum(total_counts.values()) or 1
    for name, (r1, r2) in name_to_row.items():
        total = total_counts[name]
        ut = by_sheet.get("Unit Test", Counter())[name]
        it = by_sheet.get("Integration Test", Counter())[name]
        st = by_sheet.get("System Test", Counter())[name]
        ws.cell(r1, 4).value = total
        ws.cell(r1, 5).value = f"{total / grand * 100:.1f}%"
        ws.cell(r2, 2).value = ut
        ws.cell(r2, 3).value = it
        ws.cell(r2, 4).value = st
        ws.cell(r2, 5).value = ut + it + st
    ws.cell(10, 4).value = grand
    ws.cell(10, 5).value = "100%"


def main():
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup = PATH.with_name(PATH.stem + f"_backup_before_reassign_{stamp}.xlsx")
    shutil.copy2(PATH, backup)
    print("Backup:", backup)

    wb = openpyxl.load_workbook(PATH)
    total = Counter()
    by_sheet: dict[str, Counter] = {}

    changed = 0
    changed += reassign_sheet(wb["Unit Test"], 11, total, by_sheet)  # col L = 12 -> index 11
    changed += reassign_sheet(wb["Integration Test"], 11, total, by_sheet)
    changed += reassign_sheet(wb["System Test"], 11, total, by_sheet)
    # Automation: owner at col 13 (index 12)
    changed += reassign_sheet(wb["Automation Test"], 12, total, by_sheet)

    update_assignment_sheet(wb["Phân công công việc"], total, by_sheet)

    wb.save(PATH)
    print("Changed cells:", changed)
    print("\nTổng theo người (UT+IT+ST+AT):")
    for m in MEMBERS:
        ut = by_sheet["Unit Test"][m]
        it = by_sheet["Integration Test"][m]
        st = by_sheet["System Test"][m]
        at = by_sheet["Automation Test"][m]
        print(f"  {m}: UT {ut} | IT {it} | ST {st} | AT {at} | Tổng {ut+it+st+at} (thủ công {ut+it+st})")
    print("Saved", PATH)


if __name__ == "__main__":
    main()
