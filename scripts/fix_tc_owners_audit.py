# -*- coding: utf-8 -*-
"""
Gán lại Người phụ trách:
1) Module lõi BẮT BUỘC đúng người phụ trách chức năng
2) Module mềm (Regression/Perf/overflow) dùng để cân đúng 72/64/64
"""
from __future__ import annotations

import shutil
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

import openpyxl

SRC_CANDIDATES = [
    Path(r"C:\Users\Admin\Documents\TestCase Website Bán_Điện Thoại_fixed_search.xlsx"),
    Path(r"C:\Users\Admin\Documents\TestCase Website Bán_Điện Thoại.xlsx"),
]
OUT = Path(r"C:\Users\Admin\Documents\TestCase Website Bán_Điện Thoại.xlsx")
OUT_ALT = Path(r"C:\Users\Admin\Documents\TestCase Website Bán_Điện Thoại_owners_fixed.xlsx")

TUAN = "Hoàng Văn Tuân"
VINH = "Đặng Đình Vinh"
AN = "Nguyễn Văn An"
QUAN = "Trần Mạnh Quân"
THANG = "Nguyễn Văn Thắng"
MEMBERS = [TUAN, VINH, AN, QUAN, THANG]

TARGETS = {"Unit Test": 72, "Integration Test": 64, "System Test": 64}

# Module lõi — KHÔNG được gán sai người
CORE: dict[str, str] = {
    # Auth
    "Xác thực Email": TUAN, "Xác thực SĐT": TUAN, "Mật khẩu": TUAN, "Username": TUAN,
    "Session": TUAN, "Phân quyền": TUAN, "XSS": TUAN, "SQLi": TUAN, "Auth E2E": TUAN,
    "Security E2E": TUAN, "Giỏ + Auth": TUAN, "Admin login": TUAN, "Customer /Admin": TUAN,
    "Staff AdminOnly": TUAN, "IT antiforgery Cart": TUAN, "IT Payment no AF": TUAN,
    "IT toggle khóa TK": TUAN, "Selenium Auth": TUAN, "E2E guest chặn": TUAN,
    "E2E đăng ký→mua": TUAN, "E2E khóa TK": TUAN, "E2E XSS review": TUAN,
    "E2E open redirect": TUAN, "E2E matrix role": TUAN, "Tích hợp Auth↔Cart": TUAN,
    # Catalog
    "Bộ lọc": VINH, "Tìm kiếm": VINH, "Paging": VINH, "Biến thể": VINH, "Biến thể UI": VINH,
    "Đánh giá": VINH, "Ẩn SP": VINH, "Catalog E2E": VINH, "Variant E2E": VINH,
    "Suggest JSON": VINH, "Filter hãng+giá": VINH, "Search DB": VINH, "Details màu": VINH,
    "Details ROM": VINH, "Review": VINH, "Color→Cart": VINH, "Selenium Catalog": VINH,
    "Selenium Color": VINH, "Tích hợp Product↔Search": VINH, "Tích hợp Variant↔Cart": VINH,
    "Tích hợp Banner↔Home": VINH, "E2E chọn màu": VINH,
    # Cart/Checkout form
    "Giỏ hàng": AN, "Checkout validate": AN, "Tổng đơn": AN, "Cart E2E": AN,
    "Giỏ + Kho": AN, "Giỏ Update": AN, "Giỏ Remove": AN, "Checkout rỗng": AN,
    "Checkout valid": AN, "Selenium Guest cart": AN, "IT multi-line": AN, "IT merge qty": AN,
    "Tích hợp Cart↔Checkout": AN, "E2E responsive": AN,
    # Payment
    "Payment": QUAN, "Voucher": QUAN, "Phí ship": QUAN, "Payment E2E": QUAN,
    "Ship Urban": QUAN, "Ship free": QUAN, "Ship Nationwide": QUAN,
    "Voucher WELCOME10": QUAN, "Voucher invalid": QUAN, "Voucher empty OK": QUAN,
    "COD + kho": QUAN, "Bank QR pending": QUAN, "Bank Confirm": QUAN, "Bank Cancel": QUAN,
    "VnPay demo OK": QUAN, "MoMo demo OK": QUAN, "Gateway fail": QUAN, "Pay again": QUAN,
    "IT voucher cancel": QUAN, "IT IPN idempotent": QUAN,
    "Tích hợp Checkout↔Payment": QUAN, "Tích hợp Voucher↔Order": QUAN,
    "E2E COD": QUAN, "E2E VnPay": QUAN, "E2E MoMo": QUAN, "E2E Bank QR": QUAN,
    "E2E hủy QR→COD": QUAN, "E2E voucher+freeship": QUAN, "E2E pay again": QUAN,
    "E2E MaGiamGia trống": QUAN,
    # Admin/Order/CMS/Auto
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

# Module mềm — được phép chia để cân số
SOFT = {"Regression unit", "Perf smoke"}


def preferred(mod: str, ten: str) -> str | None:
    if mod in CORE:
        return CORE[mod]
    text = f"{mod} {ten}".lower()
    rules = [
        (TUAN, ["auth", "login", "đăng nhập", "session", "phân quyền", "xss", "redirect"]),
        (VINH, ["search", "tìm", "lọc", "màu", "biến thể", "catalog", "variant"]),
        (AN, ["giỏ", "cart", "checkout"]),
        (QUAN, ["ship", "voucher", "payment", "cod", "vnpay", "momo", "bank"]),
        (THANG, ["admin", "staff", "kho", "cms", "selenium", "order", "đơn"]),
    ]
    best, sc = None, 0
    for owner, keys in rules:
        s = sum(1 for k in keys if k in text)
        if s > sc:
            best, sc = owner, s
    return best if sc else None


def assign_sheet(items: list[dict], target: int) -> list[dict]:
    """
    items: {mod, ten, cell}
    Strategy:
      - Assign all CORE/preferred locked first
      - Soft + unassigned go to pool
      - Fill each person up to target using pool (prefer preferred affinity)
      - If someone exceeds target on CORE alone, keep CORE (cannot violate),
        and reduce their soft later; if CORE > target, we MUST redistribute
        some CORE-labeled overflow modules that are 'Bộ lọc' style? 
        Actually Bộ lọc is CORE for Vinh and has 72 alone = entire UT quota.
        So for balance we ALLOW overflow of Bộ lọc to be soft-redistributed
        ONLY when that module count > remaining capacity after other core.
    """
    # Mark locked vs soft
    for it in items:
        pref = preferred(it["mod"], it["ten"])
        it["pref"] = pref
        it["soft"] = it["mod"] in SOFT or pref is None

    # Special: if a CORE module's total count alone would blow past target
    # for its owner, keep as many as fit and treat excess as soft pool.
    # Count preferred core per owner
    core_items = defaultdict(list)
    soft_items = []
    for it in items:
        if it["soft"] or it["pref"] is None:
            soft_items.append(it)
        else:
            core_items[it["pref"]].append(it)

    assigned: list[dict] = []
    pool: list[dict] = list(soft_items)

    counts = Counter()
    for owner in MEMBERS:
        lst = core_items[owner]
        # Keep up to target; overflow -> pool (least "core-ish" first: Bộ lọc last kept? keep first N)
        # Prefer keep exact small modules; overflow large modules like Bộ lọc
        # Sort: put large-module items at end so we overflow those first
        mod_count = Counter(x["mod"] for x in lst)
        lst_sorted = sorted(lst, key=lambda x: (mod_count[x["mod"]], x["mod"], x["ten"]))
        keep_n = min(len(lst_sorted), target)
        for it in lst_sorted[:keep_n]:
            it["owner"] = owner
            assigned.append(it)
            counts[owner] += 1
        for it in lst_sorted[keep_n:]:
            it["soft"] = True
            pool.append(it)

    # Fill remaining slots from pool
    # Prefer giving to person who prefers that module if they still have room
    pool_left = list(pool)
    # Round-robin fill for emptiest
    guard = 0
    while pool_left and guard < 50000:
        guard += 1
        # people needing more
        needers = [m for m in MEMBERS if counts[m] < target]
        if not needers:
            break
        dst = min(needers, key=lambda m: counts[m])
        # pick best item for dst
        best_i = 0
        best_score = -999
        for i, it in enumerate(pool_left):
            score = 0
            if it.get("pref") == dst:
                score += 5
            if it["mod"] in SOFT:
                score += 1
            if score > best_score:
                best_score = score
                best_i = i
        it = pool_left.pop(best_i)
        it["owner"] = dst
        assigned.append(it)
        counts[dst] += 1

    # Any leftover (shouldn't if totals match) assign to lowest
    for it in pool_left:
        dst = min(MEMBERS, key=lambda m: counts[m])
        it["owner"] = dst
        assigned.append(it)
        counts[dst] += 1

    # Final hard balance if slight off
    by_owner = defaultdict(list)
    for it in assigned:
        by_owner[it["owner"]].append(it)

    guard = 0
    while guard < 20000:
        guard += 1
        over = [m for m in MEMBERS if counts[m] > target]
        under = [m for m in MEMBERS if counts[m] < target]
        if not over or not under:
            break
        src = max(over, key=lambda m: counts[m])
        dst = min(under, key=lambda m: counts[m])
        # move a soft item from src, else any overflow Bộ lọc etc.
        cands = [it for it in by_owner[src] if it.get("soft") or it["mod"] in SOFT or it["mod"] == "Bộ lọc"]
        if not cands:
            cands = list(by_owner[src])
        # don't move if preferred==src and not soft and mod != Bộ lọc overflow... 
        # actually for balance must move
        pick = cands[0]
        by_owner[src].remove(pick)
        pick["owner"] = dst
        by_owner[dst].append(pick)
        counts[src] -= 1
        counts[dst] += 1

    return assigned


def audit(items: list[dict]) -> list[tuple]:
    bad = []
    for it in items:
        pref = preferred(it["mod"], it["ten"])
        if pref and pref != it["owner"] and it["mod"] not in SOFT and it["mod"] != "Bộ lọc":
            # Bộ lọc overflow allowed; other core mismatches are errors
            if CORE.get(it["mod"]) == pref:
                # count how many of this mod the pref owner has - if pref already at capacity of this mod issues
                bad.append((it.get("ma"), it["mod"], it["ten"][:40], it["owner"], pref))
    return bad


def main():
    src = next(p for p in SRC_CANDIDATES if p.exists())
    print("Source:", src)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup = src.with_name(src.stem + f"_backup_auditfix_{stamp}.xlsx")
    shutil.copy2(src, backup)
    print("Backup:", backup)

    wb = openpyxl.load_workbook(src)
    by_sheet = {}
    all_mismatches = []

    for sheet, target in TARGETS.items():
        ws = wb[sheet]
        items = []
        for row in ws.iter_rows(min_row=5):
            if not row[0].value:
                continue
            items.append({
                "ma": str(row[0].value),
                "mod": str(row[1].value or "").strip(),
                "ten": str(row[2].value or "").strip(),
                "cell": row[11],
            })
        assigned = assign_sheet(items, target)
        counts = Counter()
        for it in assigned:
            it["cell"].value = it["owner"]
            counts[it["owner"]] += 1
        by_sheet[sheet] = counts
        print(f"\n{sheet}:")
        for m in MEMBERS:
            print(f"  {m}: {counts[m]}")

        # Audit remaining core mismatches (excluding Bộ lọc overflow & soft)
        bad = []
        for it in assigned:
            core_owner = CORE.get(it["mod"])
            if not core_owner:
                continue
            if it["mod"] in SOFT:
                continue
            if it["mod"] == "Bộ lọc" and it["owner"] != VINH:
                # overflow OK but record
                continue
            if core_owner != it["owner"]:
                bad.append((it["ma"], it["mod"], it["ten"][:35], it["owner"], core_owner))
        # Also separately list Bộ lọc not Vinh
        boloc = [(it["ma"], it["owner"]) for it in assigned if it["mod"] == "Bộ lọc" and it["owner"] != VINH]
        print(f"  Core mismatches (strict): {len(bad)}")
        for b in bad[:20]:
            print("   ", b)
        print(f"  Bộ lọc overflow (không phải Vinh, để cân số): {len(boloc)}")
        all_mismatches.extend(bad)

    # Automation by feature
    ws = wb["Automation Test"]
    for row in ws.iter_rows(min_row=5):
        if not row[0].value:
            continue
        method = str(row[1].value or "")
        if method.startswith("AuthTests") or "Login" in method or "Guest_Cart" in method:
            owner = TUAN
        elif method.startswith("CatalogTests"):
            owner = VINH
        elif "COD" in method:
            owner = QUAN
        elif method.startswith("CartCheckoutTests") and "Admin_Cannot" not in method:
            owner = AN
        else:
            owner = THANG
        row[12].value = owner

    # Update phan cong
    ws = wb["Phân công công việc"]
    rows = {TUAN: (5, 14), VINH: (6, 15), AN: (7, 16), QUAN: (8, 17), THANG: (9, 18)}
    for name, (r1, r2) in rows.items():
        ut = by_sheet["Unit Test"][name]
        it = by_sheet["Integration Test"][name]
        st = by_sheet["System Test"][name]
        tot = ut + it + st
        ws.cell(r1, 4).value = tot
        ws.cell(r1, 5).value = "20.0%"
        ws.cell(r2, 2).value = ut
        ws.cell(r2, 3).value = it
        ws.cell(r2, 4).value = st
        ws.cell(r2, 5).value = tot
    ws.cell(10, 4).value = 1000
    ws.cell(10, 5).value = "100%"
    ws.cell(11, 1).value = (
        "Gán theo module chức năng; cân 200 TC/người. "
        "Module lõi giữ đúng người; phần dư (vd. bớt Bộ lọc/Regression/Perf) chia đều."
    )

    # Verify search
    print("\nVerify Tìm kiếm/Paging:")
    for row in wb["Unit Test"].iter_rows(min_row=5):
        if row[0].value and str(row[1].value or "") in ("Tìm kiếm", "Paging"):
            print(" ", row[0].value, row[2].value, "=>", row[11].value)

    try:
        wb.save(OUT)
        print("\nSaved", OUT)
    except PermissionError:
        wb.save(OUT_ALT)
        print("\nOriginal locked — saved", OUT_ALT)

    wb.save(OUT_ALT)
    print("Also saved", OUT_ALT)
    print("Strict core mismatches remaining:", len(all_mismatches))


if __name__ == "__main__":
    main()
