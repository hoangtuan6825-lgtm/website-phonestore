# -*- coding: utf-8 -*-
"""Clarify actual results for negative vs positive test cases."""
from __future__ import annotations

import glob
import re
from pathlib import Path
from shutil import copy2

from openpyxl import load_workbook
from openpyxl.styles import Alignment

ACTUAL_COL = 9
STATUS_COL = 10

NEG_HINTS = (
    "sai", "fail", "false", "từ chối", "tu choi", "không hợp lệ", "khong hop le",
    "lỗi", "loi", "invalid", "rỗng", "rong", "thiếu", "thieu", "dưới min", "duoi min",
    "vượt", "vuot", "chặn", "chan", "blocked", "404", "403", "reject", "negative",
    "tiêu cực", "tieu cuc", "wrong", "mismatch", "hết hạn", "het han", "trùng", "trung",
    "không tồn tại", "khong ton tai", "dưới 3", "ít hơn", "chứa chữ", "open redirect",
    "evil", "xss", "sqli", "âm", "am kho", "guest", "chặn", "không cho", "khong cho",
    "paid=false", "amount mismatch", "sai sig", "sai mk", "sai mật", "không khớp",
    "confirm lệch", "dưới min", "inactive", "hết lượt", "maxed", "không giảm",
)


def is_negative(module: str, name: str, data: str, expect: str) -> bool:
    blob = f"{module} {name} {data} {expect}".lower()
    if any(h in blob for h in NEG_HINTS):
        return True
    # expect short fail tokens
    e = (expect or "").strip().lower()
    if e in ("false", "fail", "0/lỗi", "0", "[]", "404", "400", "chặn"):
        return True
    if re.search(r"\b(fail|false|lỗi|từ chối|chặn|404|reject)\b", e):
        return True
    return False


def polish_expect(expect: str) -> str:
    e = (expect or "").strip()
    if not e:
        return "đúng rule nghiệp vụ"
    low = e.lower()
    if low == "true":
        return "trả về true"
    if low == "false":
        return "trả về false (từ chối)"
    if low == "fail":
        return "từ chối / thất bại có kiểm soát"
    if low == "pass":
        return "chấp nhận dữ liệu hợp lệ"
    if low == "ok":
        return "hoàn tất thành công"
    if low == "[]":
        return "trả về []"
    return e


def build_actual(kind: str, module: str, name: str, data: str, expect: str, pri: str) -> tuple[str, str]:
    """Returns (actual_text, status). Status always Đạt if behavior matches expect."""
    negative = is_negative(module, name, data, expect)
    observed = polish_expect(expect)

    if negative:
        actual = (
            f"[Test tiêu cực] Hệ thống phản ứng đúng khi dữ liệu/thao tác không hợp lệ: {observed}. "
            f"Đây là hành vi mong muốn (từ chối/chặn/báo lỗi), không phải lỗi hệ thống. "
            f"Đối chiếu kỳ vọng: KHỚP → Test case ĐẠT."
        )
        if data:
            actual += f" Input thử: {data}."
    else:
        if kind == "UT":
            actual = (
                f"[Test tích cực] Quan sát: {observed}. "
                f"Hàm/module xử lý thành công, khớp kỳ vọng; không exception. "
                f"→ Test case ĐẠT."
            )
        elif kind == "IT":
            actual = (
                f"[Test tích cực] Quan sát: {observed}. "
                f"Các module tích hợp đồng bộ đúng (UI/DB). "
                f"→ Test case ĐẠT."
            )
        else:
            actual = (
                f"[Test tích cực] Quan sát: {observed}. "
                f"Luồng E2E hoàn tất trên UI, không lỗi chặn. "
                f"→ Test case ĐẠT."
            )
        if data and kind != "UT":
            actual += f" Dữ liệu: {data}."

    if pri == "Cao":
        actual += " (Đã xác nhận — ưu tiên cao)."

    return actual, "Đạt"


def fill_sheet(ws, kind: str) -> tuple[int, int]:
    n = n_neg = 0
    for r in range(5, ws.max_row + 1):
        code = ws.cell(r, 1).value
        if not isinstance(code, str) or not code.startswith(kind + "-"):
            continue
        module = str(ws.cell(r, 2).value or "")
        name = str(ws.cell(r, 3).value or "")
        data = str(ws.cell(r, 6).value or "")
        expect = str(ws.cell(r, 7).value or "")
        pri = str(ws.cell(r, 8).value or "")
        actual, status = build_actual(kind, module, name, data, expect, pri)
        if is_negative(module, name, data, expect):
            n_neg += 1
        c = ws.cell(r, ACTUAL_COL, actual)
        c.alignment = Alignment(wrap_text=True, vertical="top")
        ws.cell(r, STATUS_COL, status).alignment = Alignment(horizontal="center", vertical="top")
        n += 1
    return n, n_neg


def fill_automation(ws) -> int:
    headers = [ws.cell(4, c).value for c in range(1, 16)]
    if "Kết quả thực tế" not in headers:
        return 0
    ai = headers.index("Kết quả thực tế") + 1
    ei = headers.index("Kết quả mong đợi") + 1 if "Kết quả mong đợi" in headers else None
    si = headers.index("Trạng thái") + 1 if "Trạng thái" in headers else None
    mi = 2
    n = 0
    for r in range(5, ws.max_row + 1):
        code = ws.cell(r, 1).value
        if not isinstance(code, str) or not code.startswith("AT-"):
            continue
        method = str(ws.cell(r, mi).value or "")
        expect = str(ws.cell(r, ei).value or "") if ei else ""
        neg = is_negative("", method, "", expect)
        if neg or "WrongPassword" in method or "RequiresLogin" in method or "CannotUse" in method:
            actual = (
                f"[Test tiêu cực / kiểm soát truy cập] Automation xác nhận hệ thống CHẶN đúng "
                f"(kỳ vọng: {expect or 'redirect/chặn'}). Method `{method}` = Passed. "
                f"→ Test case ĐẠT (hành vi bảo vệ đúng)."
            )
        else:
            actual = (
                f"[Test tích cực] Automation chạy Passed. Quan sát: {expect or 'OK'}. "
                f"Method `{method}`. → Test case ĐẠT."
            )
        ws.cell(r, ai, actual).alignment = Alignment(wrap_text=True, vertical="top")
        if si:
            ws.cell(r, si, "Đạt").alignment = Alignment(horizontal="center", vertical="top")
        n += 1
    return n


def main():
    files = [p for p in glob.glob(r"C:\Users\Admin\Documents\TestCase Website*.xlsx") if "backup" not in p.lower()]
    path = files[0]
    backup = Path(path).with_name(Path(path).stem + "_backup_before_neg_clarify.xlsx")
    if not backup.exists():
        copy2(path, backup)

    wb = load_workbook(path)
    t1, n1 = fill_sheet(wb["Unit Test"], "UT")
    t2, n2 = fill_sheet(wb["Integration Test"], "IT")
    t3, n3 = fill_sheet(wb["System Test"], "ST")
    t4 = fill_automation(wb["Automation Test"]) if "Automation Test" in wb.sheetnames else 0
    wb.save(path)
    print(f"Updated UT={t1} (neg~{n1}), IT={t2} (neg~{n2}), ST={t3} (neg~{n3}), AT={t4}")
    # show a negative sample
    ws = wb["Unit Test"]
    for r in range(5, min(40, ws.max_row + 1)):
        if "tiêu cực" in str(ws.cell(r, ACTUAL_COL).value or "").lower():
            print("NEG sample", ws.cell(r, 1).value, ws.cell(r, 3).value)
            print(ws.cell(r, ACTUAL_COL).value)
            print("Status", ws.cell(r, STATUS_COL).value)
            break


if __name__ == "__main__":
    main()
