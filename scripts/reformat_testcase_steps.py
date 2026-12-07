# -*- coding: utf-8 -*-
"""Rewrite 'Các bước thực hiện' as clear numbered multi-line steps."""
from __future__ import annotations

import glob
import re
from pathlib import Path
from shutil import copy2

from openpyxl import load_workbook
from openpyxl.styles import Alignment

STEP_COL = 5  # E


def split_arrows(text: str) -> list[str]:
    if not text:
        return []
    # Split on → -> ; | và số dạng "1. x 2. y"
    if re.search(r"\d+\.\s*", text) and text.count(".") >= 2:
        parts = re.split(r"\s*(?=\d+\.\s*)", text.strip())
        parts = [re.sub(r"^\d+\.\s*", "", p).strip(" -–—") for p in parts if p.strip()]
        if len(parts) >= 2:
            return [p for p in parts if p]
    for sep in ["→", "->", "⇒", "»"]:
        if sep in text:
            return [p.strip(" -–—") for p in text.split(sep) if p.strip()]
    if ";" in text:
        return [p.strip() for p in text.split(";") if p.strip()]
    if " + " in text:
        return [p.strip() for p in text.split(" + ") if p.strip()]
    return [text.strip()] if text.strip() else []


def verbify(fragment: str, kind: str) -> str:
    """Turn terse fragment into an actionable Vietnamese step."""
    f = fragment.strip()
    if not f:
        return f
    low = f.lower()

    # Already looks like a sentence
    if f[0].isdigit() or f.startswith(("Mở", "Chọn", "Nhập", "Nhấn", "Gọi", "Kiểm", "Đăng", "Thêm", "Xóa", "Cập", "Truy", "Quan", "So", "Chuẩn", "Thực", "Vào", "Submit", "GET", "POST")):
        return f if f.endswith(".") else f

    map_exact = {
        "add": "Thêm sản phẩm vào giỏ hàng",
        "add 5": "Thêm sản phẩm với số lượng = 5",
        "update 2": "Cập nhật số lượng dòng giỏ hàng thành 2",
        "remove": "Xóa dòng sản phẩm khỏi giỏ hàng",
        "submit": "Nhấn nút gửi / xác nhận form",
        "urban": "Chọn khu vực giao hàng Urban (nội thành)",
        "nationwide": "Chọn khu vực giao hàng Nationwide (toàn quốc)",
        "cod": "Chọn phương thức thanh toán COD",
        "get checkout": "Mở trang /Order/Checkout",
        "validateemail": "Gọi hàm validateEmail với dữ liệu đầu vào",
        "validatephone": "Gọi hàm validatePhone với dữ liệu đầu vào",
        "validate": "Thực hiện kiểm tra validation với dữ liệu đầu vào",
        "so sánh": "So sánh giá trị Password và ConfirmPassword",
        "register check": "Thực hiện kiểm tra đăng ký (username trùng)",
        "islocalurl": "Gọi kiểm tra Url.IsLocalUrl với ReturnUrl",
        "session": "Đọc thông tin session hiện tại",
        "compute": "Gọi hàm tính phí vận chuyển / tổng tiền",
        "apply": "Áp dụng mã giảm giá",
        "apply 10%": "Áp dụng mã giảm giá 10%",
        "welcome10": "Nhập và áp dụng mã WELCOME10",
        "check": "Gọi hàm kiểm tra tồn kho",
        "deduct 2": "Trừ tồn kho với số lượng = 2",
        "restore": "Hoàn tồn kho sau hủy đơn",
        "searchsuggest": "Gọi API /Product/SearchSuggest",
        "search": "Thực hiện tìm kiếm sản phẩm",
        "page1": "Mở trang danh sách sản phẩm page = 1",
        "details": "Mở trang chi tiết sản phẩm",
        "coloroptions": "Gọi ColorOptions để lấy danh sách màu",
        "capacityoptions": "Gọi CapacityOptions để lấy danh sách dung lượng",
        "collapse": "Gọi Collapse listing theo variant key",
        "group": "Gom nhóm biến thể theo key",
        "buildvariantkey": "Gọi BuildVariantKey với tên sản phẩm",
        "create": "Tạo đơn hàng / bản ghi",
        "enum": "Kiểm tra chuỗi trạng thái đơn hàng",
        "verify exp": "Xác thực ticket thanh toán theo thời hạn exp",
        "verify": "Xác thực chữ ký / tham số thanh toán",
        "middleware": "Kiểm tra middleware chế độ bảo trì",
        "allowlist": "Kiểm tra đường dẫn nằm trong allowlist bảo trì",
        "render": "Render nội dung ra giao diện",
        "query mahang": "Lọc danh sách sản phẩm theo hãng (MaHang)",
        "query rom": "Lọc danh sách sản phẩm theo ROM",
        "render/click": "Hiển thị và click swatch màu trên trang chi tiết",
        "gán status": "Gán trạng thái đơn hàng",
        "payments.isvalid": "Gọi Payments.IsValid",
        "productcreate/list": "Thao tác ProductCreate hoặc ProductList với quyền Staff",
        "confirmed": "Kiểm tra trang OrderConfirmed",
        "myorders": "Mở trang Đơn hàng của tôi",
        "paid=true": "Trên trang demo nhấn xác nhận thanh toán thành công (paid=true)",
        "paid=false": "Trên trang demo chọn thanh toán thất bại (paid=false)",
        "qr": "Mở / hoàn tất bước thanh toán QR",
        "confirm": "Nhấn Confirm để xác nhận thanh toán / đơn",
        "cancel": "Nhấn Cancel / Hủy thao tác đang chờ",
        "vnpay": "Chọn phương thức VNPay và chuyển sang cổng demo",
        "momo": "Chọn phương thức MoMo và chuyển sang cổng demo",
        "bank": "Chọn chuyển khoản ngân hàng (BankTransfer)",
        "login": "Đăng nhập bằng tài khoản phù hợp",
        "register": "Đăng ký tài khoản mới",
        "cart": "Mở trang giỏ hàng /Cart",
    }
    key = low
    if key in map_exact:
        return map_exact[key]

    # Partial patterns
    if low.startswith("add "):
        return f"Thêm vào giỏ với tham số: {f[4:]}"
    if low.startswith("update "):
        return f"Cập nhật giỏ hàng: {f[7:]}"
    if "→" in f or "->" in f:
        return f
    if kind == "UT":
        if low.startswith("gọi") or "validate" in low or "build" in low or "compute" in low:
            return f"Thực hiện: {f}"
        return f"Thực thi kiểm thử đơn vị: {f}"
    if kind == "IT":
        return f"Thực hiện tích hợp: {f}"
    return f"Thực hiện bước: {f}"


def build_unit_steps(module: str, name: str, pre: str, raw: str, data: str, expect: str) -> str:
    steps = []
    steps.append("Chuẩn bị hàm/module cần kiểm thử" + (f" ({module})" if module else ""))
    if pre and pre not in ("—", "-", "Không có", "Khong co"):
        steps.append(f"Thiết lập điều kiện tiên quyết: {pre}")
    frags = split_arrows(raw) if raw else []
    if not frags or (len(frags) == 1 and len(frags[0]) < 40 and " " not in frags[0].strip()):
        steps.append(verbify(raw or name, "UT"))
        if data:
            steps.append(f"Truyền dữ liệu đầu vào: {data}")
        steps.append("Ghi nhận kết quả trả về của hàm/module")
        steps.append(f"So sánh với kết quả mong đợi: {expect}" if expect else "So sánh với kết quả mong đợi")
    else:
        for frag in frags:
            steps.append(verbify(frag, "UT"))
        if data and not any(data in s for s in steps):
            steps.append(f"Sử dụng dữ liệu đầu vào: {data}")
        steps.append("Đối chiếu kết quả thực tế với kết quả mong đợi")
    return format_steps(steps)


def build_it_steps(module: str, name: str, pre: str, raw: str, data: str, expect: str) -> str:
    steps = []
    if pre and pre not in ("—", "-", "Không có"):
        steps.append(f"Đảm bảo điều kiện tiên quyết: {pre}")
    frags = split_arrows(raw)
    if not frags:
        frags = [name or "Thực hiện luồng tích hợp"]
    # Expand common short flows
    expanded = []
    for frag in frags:
        low = frag.lower().strip()
        if low in ("details→add→cart",) or "details" in low and "add" in low and "cart" in low:
            expanded.extend(["Mở trang chi tiết sản phẩm", "Nhấn Thêm vào giỏ hàng", "Mở trang /Cart và kiểm tra"])
        elif low == "add":
            expanded.append("Thêm sản phẩm vào giỏ hàng")
        else:
            expanded.append(verbify(frag, "IT"))
    # Dedupe consecutive
    for s in expanded:
        if not steps or steps[-1] != s:
            steps.append(s)
    if data:
        steps.append(f"Dùng dữ liệu: {data}")
    steps.append("Kiểm tra UI và/hoặc dữ liệu DB sau thao tác")
    if expect:
        steps.append(f"Xác nhận kết quả mong đợi: {expect}")
    return format_steps(steps)


def build_st_steps(module: str, name: str, pre: str, raw: str, data: str, expect: str) -> str:
    steps = []
    steps.append("Mở website PhoneStore (http://localhost:5077)")
    if pre and pre not in ("—", "-", "Không có"):
        steps.append(f"Chuẩn bị: {pre}")

    frags = split_arrows(raw)
    # Special expansions for known E2E chains
    joined = "→".join(frags) if frags else (raw or "")
    low = joined.lower()

    if "login" in low and "cod" in low:
        steps.extend([
            "Đăng nhập tài khoản khách (vd: khachdemo / User@123)",
            "Tìm và mở trang chi tiết sản phẩm còn hàng",
            "Chọn màu sắc / dung lượng (nếu có)",
            "Nhấn Thêm vào giỏ hàng",
            "Vào giỏ hàng và chọn Thanh toán / Đặt hàng",
            "Điền họ tên, SĐT, địa chỉ nhận hàng",
            "Chọn khu vực Urban và phương thức COD",
            "Nhấn Đặt hàng & xác nhận",
            "Kiểm tra trang OrderConfirmed và mục Đơn hàng của tôi",
        ])
    elif "vnpay" in low:
        steps.extend([
            "Đăng nhập khách hàng và thêm sản phẩm vào giỏ",
            "Vào Checkout, chọn VNPay",
            "Chuyển sang trang Payment Demo",
            "Chọn paid=true để giả lập thanh toán thành công",
            "Kiểm tra trạng thái đơn chuyển sang Chờ xác nhận",
        ])
    elif "momo" in low:
        steps.extend([
            "Đăng nhập và thêm sản phẩm vào giỏ",
            "Checkout chọn MoMo",
            "Trên demo chọn paid=true",
            "Xác nhận đơn đã cập nhật trạng thái",
        ])
    elif "bank" in low or "qr" in low:
        steps.extend([
            "Đăng nhập và thêm sản phẩm vào giỏ",
            "Checkout chọn chuyển khoản ngân hàng",
            "Tới trang PaymentSimulation (QR)",
            "Nhấn ConfirmOnlinePayment",
            "Kiểm tra đơn được tạo với trạng thái Chờ xác nhận",
        ])
    elif "dotnet test" in low or "selenium" in low or "automation" in module.lower():
        steps.extend([
            "Đảm bảo website đang chạy tại http://localhost:5077",
            "Mở terminal tại thư mục PhoneStore.UITests",
            "Chạy lệnh: dotnet test (hoặc filter tương ứng)",
            "Xem kết quả Passed/Failed trên console",
            "Đối chiếu với kết quả mong đợi của bộ automation",
        ])
    elif frags:
        for frag in frags:
            steps.append(verbify(frag, "ST"))
        steps.append("Kiểm tra kết quả trên giao diện và dữ liệu liên quan")
    else:
        steps.append(verbify(name or "Thực hiện kịch bản hệ thống", "ST"))
        steps.append("Hoàn tất các thao tác trên UI theo tên test case")
        steps.append("Kiểm tra kết quả hiển thị và dữ liệu")

    if data and not any(str(data) in s for s in steps):
        steps.append(f"Dữ liệu sử dụng: {data}")
    if expect:
        steps.append(f"Đối chiếu kết quả mong đợi: {expect}")
    return format_steps(steps)


def format_steps(steps: list[str]) -> str:
    clean = []
    for s in steps:
        s = re.sub(r"\s+", " ", s).strip(" -–—.")
        if not s:
            continue
        # capitalize first letter if latin/vietnamese lower
        if s[0].islower():
            s = s[0].upper() + s[1:]
        clean.append(s)
    # dedupe consecutive
    out = []
    for s in clean:
        if not out or out[-1].lower() != s.lower():
            out.append(s)
    return "\n".join(f"{i}. {s}" for i, s in enumerate(out, 1))


def process_sheet(ws, kind: str) -> int:
    """kind: UT | IT | ST. Returns number of rows updated."""
    updated = 0
    for r in range(5, ws.max_row + 1):
        code = ws.cell(r, 1).value
        if not isinstance(code, str) or not code.startswith(kind + "-"):
            continue
        module = str(ws.cell(r, 2).value or "")
        name = str(ws.cell(r, 3).value or "")
        pre = str(ws.cell(r, 4).value or "")
        raw = str(ws.cell(r, 5).value or "")
        data = str(ws.cell(r, 6).value or "")
        expect = str(ws.cell(r, 7).value or "")

        if kind == "UT":
            new_steps = build_unit_steps(module, name, pre, raw, data, expect)
        elif kind == "IT":
            new_steps = build_it_steps(module, name, pre, raw, data, expect)
        else:
            new_steps = build_st_steps(module, name, pre, raw, data, expect)

        cell = ws.cell(r, STEP_COL, new_steps)
        cell.alignment = Alignment(wrap_text=True, vertical="top")
        # Row height ~ 15px per step line
        lines = new_steps.count("\n") + 1
        ws.row_dimensions[r].height = min(18 * max(lines, 2) + 6, 120)
        updated += 1
    ws.column_dimensions["E"].width = 56
    return updated


def process_automation(ws) -> int:
    """Column G is 'Cách chạy' in Automation sheet — also expand if needed.
    Looking at headers: Mã Auto, Class, Category, Ánh xạ, Mô tả, ĐK, Cách chạy, ...
    User asked specifically for 'Các bước thực hiện' which is on UT/IT/ST.
    Optionally add a steps-like column — skip unless there's a steps col.
    """
    return 0


def main():
    files = [p for p in glob.glob(r"C:\Users\Admin\Documents\TestCase Website*.xlsx") if "backup" not in p.lower()]
    path = files[0]
    print("File:", path)

    backup = Path(path).with_name(Path(path).stem + "_backup_before_steps.xlsx")
    if not backup.exists():
        copy2(path, backup)
        print("Backup:", backup)

    wb = load_workbook(path)
    n1 = process_sheet(wb["Unit Test"], "UT")
    n2 = process_sheet(wb["Integration Test"], "IT")
    n3 = process_sheet(wb["System Test"], "ST")
    wb.save(path)
    print(f"Updated steps: UT={n1}, IT={n2}, ST={n3}, total={n1+n2+n3}")

    # show samples
    for sheet, kind in [("Unit Test", "UT"), ("Integration Test", "IT"), ("System Test", "ST")]:
        ws = wb[sheet]
        print(f"\n--- sample {sheet} ---")
        for r in range(5, 8):
            print(ws.cell(r, 1).value)
            print(ws.cell(r, 5).value)
            print()


if __name__ == "__main__":
    main()
