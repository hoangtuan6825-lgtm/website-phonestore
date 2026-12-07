# -*- coding: utf-8 -*-
"""
Cân đối số TC ~200/người (72 UT + 64 IT + 64 ST),
ưu tiên giữ đúng module khi có thể; phần dư chuyển người thiếu.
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

SHEET_TARGETS = {
    "Unit Test": 72,
    "Integration Test": 64,
    "System Test": 64,
}

# Primary module owner (affinity base)
MODULE_OWNER: dict[str, str] = {
    "Xác thực Email": TUAN, "Xác thực SĐT": TUAN, "Mật khẩu": TUAN, "Username": TUAN,
    "Session": TUAN, "Phân quyền": TUAN, "XSS": TUAN, "SQLi": TUAN, "Auth E2E": TUAN,
    "Security E2E": TUAN, "Giỏ + Auth": TUAN, "Admin login": TUAN, "Customer /Admin": TUAN,
    "Staff AdminOnly": TUAN, "IT antiforgery Cart": TUAN, "IT Payment no AF": TUAN,
    "IT toggle khóa TK": TUAN, "Selenium Auth": TUAN, "E2E guest chặn": TUAN,
    "E2E đăng ký→mua": TUAN, "E2E khóa TK": TUAN, "E2E XSS review": TUAN,
    "E2E open redirect": TUAN, "E2E matrix role": TUAN, "Tích hợp Auth↔Cart": TUAN,
    "Bộ lọc": VINH, "Tìm kiếm": VINH, "Paging": VINH, "Biến thể": VINH, "Biến thể UI": VINH,
    "Đánh giá": VINH, "Ẩn SP": VINH, "Catalog E2E": VINH, "Variant E2E": VINH,
    "Suggest JSON": VINH, "Filter hãng+giá": VINH, "Search DB": VINH, "Details màu": VINH,
    "Details ROM": VINH, "Review": VINH, "Color→Cart": VINH, "Selenium Catalog": VINH,
    "Selenium Color": VINH, "Tích hợp Product↔Search": VINH, "Tích hợp Variant↔Cart": VINH,
    "Tích hợp Banner↔Home": VINH, "E2E chọn màu": VINH,
    "Giỏ hàng": AN, "Checkout validate": AN, "Tổng đơn": AN, "Cart E2E": AN,
    "Giỏ + Kho": AN, "Giỏ Update": AN, "Giỏ Remove": AN, "Checkout rỗng": AN,
    "Checkout valid": AN, "Selenium Guest cart": AN, "IT multi-line": AN, "IT merge qty": AN,
    "Tích hợp Cart↔Checkout": AN, "E2E responsive": AN,
    "Payment": QUAN, "Voucher": QUAN, "Phí ship": QUAN, "Payment E2E": QUAN,
    "Ship Urban": QUAN, "Ship free": QUAN, "Ship Nationwide": QUAN, "Voucher WELCOME10": QUAN,
    "Voucher invalid": QUAN, "Voucher empty OK": QUAN, "COD + kho": QUAN,
    "Bank QR pending": QUAN, "Bank Confirm": QUAN, "Bank Cancel": QUAN,
    "VnPay demo OK": QUAN, "MoMo demo OK": QUAN, "Gateway fail": QUAN, "Pay again": QUAN,
    "IT voucher cancel": QUAN, "IT IPN idempotent": QUAN, "Tích hợp Checkout↔Payment": QUAN,
    "Tích hợp Voucher↔Order": QUAN, "E2E COD": QUAN, "E2E VnPay": QUAN, "E2E MoMo": QUAN,
    "E2E Bank QR": QUAN, "E2E hủy QR→COD": QUAN, "E2E voucher+freeship": QUAN,
    "E2E pay again": QUAN, "E2E MaGiamGia trống": QUAN,
    "Admin scope": THANG, "OrderLifecycle": THANG, "Kho": THANG, "Order": THANG,
    "Order status": THANG, "Maintenance": THANG, "Edu": THANG, "Admin E2E": THANG,
    "Staff E2E": THANG, "Order E2E": THANG, "CMS E2E": THANG, "Automation E2E": THANG,
    "Automation Selenium": THANG, "Automation POM": THANG, "Automation Wait": THANG,
    "Cancel unpaid": THANG, "MyOrders": THANG, "Ownership 404": THANG,
    "Admin CRUD SP": THANG, "Cancel hoàn tồn": THANG, "Trade-in": THANG,
    "Trade-in duyệt": THANG, "Contact→Inbox": THANG, "Tin tức Đăng": THANG,
    "Selenium E2E": THANG, "IT race stock=1": THANG, "IT staff order": THANG,
    "IT report HT": THANG, "Tích hợp Order↔Kho": THANG, "Tích hợp Admin↔Storefront": THANG,
    "Tích hợp CMS↔Public": THANG, "Tích hợp Staff↔Scope": THANG,
    "Tích hợp TradeIn↔Admin": THANG, "Tích hợp Contact↔Inbox": THANG,
    "Tích hợp Selenium↔Web": THANG, "Tích hợp Settings↔Layout": THANG,
    "E2E hủy hoàn kho": THANG, "E2E admin giao": THANG, "E2E race stock": THANG,
    "E2E bảo trì": THANG, "E2E staff ĐT": THANG, "E2E Selenium suite": THANG,
    "E2E Selenium headed": THANG, "E2E đa browser smoke": THANG,
}

KEYWORD_RULES: list[tuple[list[str], str]] = [
    (["email", "sđt", "password", "mật khẩu", "username", "login", "đăng nhập", "đăng ký",
      "session", "returnurl", "phân quyền", "role", "guest", "auth", "xss", "sqli",
      "antiforgery", "redirect", "khóa tk"], TUAN),
    (["search", "tìm", "lọc", "filter", "hãng", "ram", "rom", "màu", "biến thể", "variant",
      "catalog", "paging", "suggest", "chi tiết", "pdp", "đánh giá", "review"], VINH),
    (["giỏ", "cart", "checkout", "prefill", "qty", "số lượng", "thêm giỏ", "merge"], AN),
    (["ship", "phí", "voucher", "giảm giá", "welcome", "cod", "bank", "vnpay", "momo",
      "payment", "thanh toán", "gateway", "qr", "magiamgia", "ipn"], QUAN),
    (["admin", "staff", "kho", "tồn", "cms", "banner", "tin tức", "đơn", "order", "hủy",
      "hoàn", "selenium", "automation", "bảo trì", "trade", "contact", "inbox", "báo cáo",
      "maintenance"], THANG),
]


def affinity(mod: str, ten: str, person: str) -> int:
    """Điểm phù hợp module với người (cao = nên giữ)."""
    score = 0
    if MODULE_OWNER.get(mod) == person:
        score += 10
    text = f"{mod} {ten}".lower()
    for keys, owner in KEYWORD_RULES:
        if owner == person:
            score += sum(2 for k in keys if k in text)
    # Shared / soft modules — dễ chuyển
    soft = {"Regression unit", "Perf smoke"}
    if mod in soft:
        score = max(0, score - 5)
    return score


def primary_owner(mod: str, ten: str) -> str:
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
    # soft default by hash of ma/ten for stability
    return MEMBERS[hash(f"{mod}|{ten}") % 5]


def balance_sheet(items: list[dict], target: int) -> list[dict]:
    """
    items: {row_idx, mod, ten, owner}
    Reassign owner to hit ~target each.
    """
    # 1) primary assign
    for it in items:
        it["owner"] = primary_owner(it["mod"], it["ten"])

    counts = Counter(it["owner"] for it in items)

    # 2) move from over to under
    # Prefer moving items with low affinity to current owner,
    # and high affinity to destination (or at least not worse).
    guard = 0
    while guard < 20000:
        guard += 1
        over = [m for m in MEMBERS if counts[m] > target]
        under = [m for m in MEMBERS if counts[m] < target]
        if not over or not under:
            break

        # Pick most overloaded and most underloaded
        src = max(over, key=lambda m: counts[m])
        dst = min(under, key=lambda m: counts[m])
        if counts[src] <= target or counts[dst] >= target:
            break

        # Candidates owned by src, sorted by: low affinity to src, then high to dst
        cands = [it for it in items if it["owner"] == src]
        if not cands:
            break
        cands.sort(
            key=lambda it: (
                affinity(it["mod"], it["ten"], src),
                -affinity(it["mod"], it["ten"], dst),
            )
        )
        # Don't move ultra-core if alternatives exist (affinity >= 10 means exact module owner)
        movable = [it for it in cands if affinity(it["mod"], it["ten"], src) < 10]
        if not movable:
            movable = cands  # must move something to balance
        pick = movable[0]
        pick["owner"] = dst
        counts[src] -= 1
        counts[dst] += 1

    return items


def update_assignment_sheet(ws, by_sheet: dict[str, Counter]):
    name_rows = {
        TUAN: (5, 14),
        VINH: (6, 15),
        AN: (7, 16),
        QUAN: (8, 17),
        THANG: (9, 18),
    }
    for name, (r1, r2) in name_rows.items():
        ut = by_sheet["Unit Test"][name]
        it = by_sheet["Integration Test"][name]
        st = by_sheet["System Test"][name]
        tot = ut + it + st
        ws.cell(r1, 4).value = tot
        ws.cell(r1, 5).value = f"{tot / 10:.1f}%"  # /1000*100
        ws.cell(r2, 2).value = ut
        ws.cell(r2, 3).value = it
        ws.cell(r2, 4).value = st
        ws.cell(r2, 5).value = tot
    ws.cell(10, 4).value = 1000
    ws.cell(10, 5).value = "100%"
    ws.cell(11, 1).value = (
        "Đã cân đối ~200 TC/người (72 UT + 64 IT + 64 ST). "
        "Ưu tiên giữ đúng module; phần dư chuyển sang người còn thiếu."
    )


def main():
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup = PATH.with_name(PATH.stem + f"_backup_before_balance_{stamp}.xlsx")
    shutil.copy2(PATH, backup)
    print("Backup:", backup)

    wb = openpyxl.load_workbook(PATH)
    by_sheet: dict[str, Counter] = {}

    for sheet_name, target in SHEET_TARGETS.items():
        ws = wb[sheet_name]
        items = []
        row_map = []  # parallel list of row objects for owner cell
        for row in ws.iter_rows(min_row=5):
            if not row[0].value:
                continue
            items.append(
                {
                    "mod": str(row[1].value or ""),
                    "ten": str(row[2].value or ""),
                    "owner": "",
                    "cell": row[11],
                }
            )
        balanced = balance_sheet(items, target)
        counts = Counter()
        for it in balanced:
            it["cell"].value = it["owner"]
            counts[it["owner"]] += 1
        by_sheet[sheet_name] = counts
        print(f"\n{sheet_name} (target {target}/người):")
        for m in MEMBERS:
            print(f"  {m}: {counts[m]}")

    # Automation: keep feature split but not part of 1000 balance
    ws = wb["Automation Test"]
    for row in ws.iter_rows(min_row=5):
        if not row[0].value:
            continue
        method = str(row[1].value or "")
        if method.startswith("AuthTests") or "Login" in method or "Guest_Cart" in method:
            owner = TUAN
        elif method.startswith("CatalogTests"):
            owner = VINH
        elif method.startswith("CartCheckoutTests") and "Admin_Cannot" not in method and "COD" not in method:
            owner = AN
        elif "COD" in method:
            owner = QUAN
        else:
            owner = THANG
        row[12].value = owner

    update_assignment_sheet(wb["Phân công công việc"], by_sheet)
    wb.save(PATH)

    print("\n=== TỔNG UT+IT+ST ===")
    for m in MEMBERS:
        tot = sum(by_sheet[s][m] for s in SHEET_TARGETS)
        print(f"  {m}: {tot}")
    print("Saved", PATH)


if __name__ == "__main__":
    main()
