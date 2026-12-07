# -*- coding: utf-8 -*-
"""Fill meaningful 'Ghi chú' for all PhoneStore test cases."""
from __future__ import annotations

import glob
import re
from pathlib import Path
from shutil import copy2

from openpyxl import load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

NOTE_COL = 11  # K for UT/IT/ST


def build_note(kind: str, code: str, module: str, name: str, pre: str, data: str, expect: str, pri: str, existing: str | None) -> str:
    bits: list[str] = []
    mod = (module or "").lower()
    nam = (name or "").lower()
    pre_l = (pre or "").lower()
    data_l = (data or "").lower()
    blob = f"{mod} {nam} {pre_l} {data_l}"

    # Keep useful existing notes (not generic pad)
    if existing and str(existing).strip():
        ex = str(existing).strip()
        if not ex.startswith("Bổ sung đủ") and ex not in ("PhoneStore.UITests",):
            bits.append(ex)
        elif ex == "PhoneStore.UITests":
            bits.append("Liên quan project automation PhoneStore.UITests")

    # Kind-specific
    if kind == "UT":
        bits.append("Kiểm thử đơn vị: chạy độc lập, có thể mock/không cần full UI")
    elif kind == "IT":
        bits.append("Kiểm thử tích hợp: cần app + DB/seed; kiểm UI và dữ liệu sau thao tác")
    else:
        bits.append("Kiểm thử hệ thống E2E: chạy trên UI thật http://localhost:5077")

    # Priority
    if pri == "Cao":
        bits.append("Ưu tiên cao — nên chạy trong smoke / trước khi demo")
    elif pri == "Thấp":
        bits.append("Ưu tiên thấp — bổ sung khi còn thời gian")

    # Domain hints
    if any(k in blob for k in ("đăng nhập", "login", "auth", "username", "mật khẩu", "session", "phân quyền", "khachdemo", "admin@", "staff@")):
        bits.append("TK demo: khachdemo/User@123 | admin/Admin@123 | staff/Staff@123")
    if any(k in blob for k in ("voucher", "welcome10", "giam300k", "giảm giá", "magiam")):
        bits.append("Voucher seed: WELCOME10 (≥300k), GIAM300K (≥5tr); mã để trống vẫn checkout được")
    if any(k in blob for k in ("urban", "nationwide", "phí ship", "phí vận", "vận chuyển", "freeship", "free ship")):
        bits.append("Ship: Urban 29k (<300k) / free ≥300k; Nationwide 39k (<500k) / free ≥500k")
    if any(k in blob for k in ("vnpay", "momo", "gateway", "paid=", "usehost", "hosted demo", "cổng demo", "payment demo")):
        bits.append("PaymentGateway UseHostedDemo=true; ticket demo hết hạn 30 phút")
    if any(k in blob for k in ("bank", "qr", "chuyển khoản")):
        bits.append("BankTransfer: đơn chỉ tạo sau ConfirmOnlinePayment")
    if any(k in blob for k in ("màu", "swatch", "biến thể", "rom", "dung lượng", "variant")):
        bits.append("Biến thể: chọn màu/ROM đổi MaSP; list gom 1 card/series")
    if any(k in blob for k in ("kho", "tồn", "stock", "hết hàng")):
        bits.append("Hủy đơn (Chờ TT / Chờ xác nhận) phải hoàn tồn kho")
    if any(k in blob for k in ("hủy", "hủý", "cancel")):
        bits.append("Trạng thái hủy đúng chuỗi: Đã hủý")
    if any(k in blob for k in ("admin", "staff", "cms", "voucherlist")):
        bits.append("Staff chỉ quản Điện thoại; module AdminOnly Staff bị chặn")
    if any(k in blob for k in ("selenium", "dotnet test", "automation", "uitests")):
        bits.append("Chạy: cd PhoneStore.UITests && dotnet test (web đang listen :5077)")
    if any(k in blob for k in ("xss", "script", "sqli", "csrf", "antiforgery", "open redirect")):
        bits.append("Bảo mật: không lộ dữ liệu nhạy cảm; encode output; chặn open redirect")
    if any(k in blob for k in ("bảo trì", "maintenance")):
        bits.append("CheDoBaoTri: chặn storefront; vẫn cho /Admin, /Account, /Payment")
    if any(k in blob for k in ("guest", "vãng lai", "chưa login")):
        bits.append("Guest không có MaKH — Cart/Checkout bắt buộc đăng nhập")
    if (any(k in blob for k in ("cod", "checkout", "đặt hàng", "orderconfirmed")) and kind != "UT"):
        bits.append("Sau COD kỳ vọng trạng thái Chờ xác nhận + OrderConfirmed")
    if "suggest" in blob:
        bits.append("SearchSuggest: q < 2 ký tự trả [] ; tối đa 10 kết quả")
    if "edu" in blob or "hs123" in blob or "sv123" in blob:
        bits.append("Edu: mã hợp lệ HS123 / SV123 / GV123 (cần login khách)")

    # Code-range convenience
    num = 0
    m = re.search(r"-(\d+)$", code or "")
    if m:
        num = int(m.group(1))
    if kind == "UT" and num <= 50:
        bits.append("Nhóm validate cốt lõi — gắn với đăng ký/đăng nhập/checkout")
    if kind == "ST" and num <= 30:
        bits.append("Luồng E2E chính — chụp màn hình khi demo/báo cáo nếu cần")

    # Deduplicate while preserving order
    seen = set()
    out = []
    for b in bits:
        b = b.strip()
        if not b or b.lower() in seen:
            continue
        seen.add(b.lower())
        out.append(b)
    return " | ".join(out)


def fill_sheet(ws, kind: str) -> int:
    n = 0
    for r in range(5, ws.max_row + 1):
        code = ws.cell(r, 1).value
        if not isinstance(code, str) or not code.startswith(kind + "-"):
            continue
        note = build_note(
            kind,
            code,
            str(ws.cell(r, 2).value or ""),
            str(ws.cell(r, 3).value or ""),
            str(ws.cell(r, 4).value or ""),
            str(ws.cell(r, 6).value or ""),
            str(ws.cell(r, 7).value or ""),
            str(ws.cell(r, 8).value or ""),
            None,  # luôn sinh lại ghi chú đầy đủ
        )
        cell = ws.cell(r, NOTE_COL, note)
        cell.alignment = Alignment(wrap_text=True, vertical="top")
        n += 1
    ws.column_dimensions["K"].width = 48
    return n


def fill_automation(ws) -> int:
    """Add Ghi chú column if missing and fill."""
    headers = [ws.cell(4, c).value for c in range(1, 15)]
    if "Ghi chú" in headers:
        gi = headers.index("Ghi chú") + 1
    else:
        # Insert after Trạng thái (col 10) or at end before người phụ trách
        # Current: ... Ưu tiên(9), Trạng thái(10), Người phụ trách(11)
        # Insert Ghi chú as col 11, shift người phụ trách to 12
        gi = 11
        # Shift Người phụ trách right
        for r in range(4, ws.max_row + 1):
            ws.cell(r, 12).value = ws.cell(r, 11).value
            if r == 4:
                continue
            ws.cell(r, 11).value = None
        ws.cell(4, 11).value = "Ghi chú"
        # style header
        cell = ws.cell(4, 11)
        cell.fill = PatternFill("solid", fgColor="1F4E79")
        cell.font = Font(color="FFFFFF", bold=True)
        cell.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center")
        cell.border = Border(
            left=Side(style="thin", color="D0D0D0"),
            right=Side(style="thin", color="D0D0D0"),
            top=Side(style="thin", color="D0D0D0"),
            bottom=Side(style="thin", color="D0D0D0"),
        )

    n = 0
    for r in range(5, ws.max_row + 1):
        code = ws.cell(r, 1).value
        if not isinstance(code, str) or not code.startswith("AT-"):
            continue
        method = str(ws.cell(r, 2).value or "")
        cat = str(ws.cell(r, 3).value or "")
        note = (
            f"Automation Selenium/NUnit | Category: {cat} | "
            f"Cần Chrome + web :5077 | "
            f"Khi fail: chạy lại với PHONESTORE_HEADED=1 để quan sát UI | "
            f"Method: {method}"
        )
        cell = ws.cell(r, gi, note)
        cell.alignment = Alignment(wrap_text=True, vertical="top")
        n += 1
    ws.column_dimensions["K"].width = 52
    return n


def main():
    files = [p for p in glob.glob(r"C:\Users\Admin\Documents\TestCase Website*.xlsx") if "backup" not in p.lower()]
    path = files[0]
    backup = Path(path).with_name(Path(path).stem + "_backup_before_notes.xlsx")
    if not backup.exists():
        copy2(path, backup)
        print("Backup:", backup)

    wb = load_workbook(path)
    n1 = fill_sheet(wb["Unit Test"], "UT")
    n2 = fill_sheet(wb["Integration Test"], "IT")
    n3 = fill_sheet(wb["System Test"], "ST")
    n4 = fill_automation(wb["Automation Test"]) if "Automation Test" in wb.sheetnames else 0
    wb.save(path)
    print(f"Filled notes UT={n1} IT={n2} ST={n3} AT={n4}")

    # samples
    for sheet, kind in [("Unit Test", "UT"), ("Integration Test", "IT"), ("System Test", "ST")]:
        ws = wb[sheet]
        print(f"\n{sheet} sample:")
        print(ws.cell(5, 1).value, "=>", ws.cell(5, NOTE_COL).value)


if __name__ == "__main__":
    main()
