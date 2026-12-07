# -*- coding: utf-8 -*-
"""Tách các mức test (UT/IT/ST/AT) thành file Excel riêng."""
from __future__ import annotations

from copy import copy
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.utils import get_column_letter

SRC = Path(r"C:\Users\Admin\Documents\TestCase Website Bán_Điện Thoại.xlsx")
OUT_DIR = Path(r"C:\Users\Admin\Documents\TestCase_Theo_Muc")

LEVELS = [
    ("Unit Test", "TestCase_Unit_Test.xlsx"),
    ("Integration Test", "TestCase_Integration_Test.xlsx"),
    ("System Test", "TestCase_System_Test.xlsx"),
    ("Automation Test", "TestCase_Automation_Test.xlsx"),
]

# Sheet tổng quan / phân công — không còn gắn vào file mức test
SHARED = []


def copy_sheet(src_ws, dst_wb, title: str | None = None):
    dst_ws = dst_wb.create_sheet(title=title or src_ws.title)

    # Column widths
    for col_letter, col_dim in src_ws.column_dimensions.items():
        dst_ws.column_dimensions[col_letter].width = col_dim.width

    # Row heights
    for idx, row_dim in src_ws.row_dimensions.items():
        dst_ws.row_dimensions[idx].height = row_dim.height

    # Cells
    for row in src_ws.iter_rows():
        for cell in row:
            new_cell = dst_ws.cell(row=cell.row, column=cell.column, value=cell.value)
            if cell.has_style:
                new_cell.font = copy(cell.font)
                new_cell.border = copy(cell.border)
                new_cell.fill = copy(cell.fill)
                new_cell.number_format = cell.number_format
                new_cell.protection = copy(cell.protection)
                new_cell.alignment = copy(cell.alignment)

    # Merged cells
    for merged in src_ws.merged_cells.ranges:
        dst_ws.merge_cells(str(merged))

    # Freeze panes
    dst_ws.freeze_panes = src_ws.freeze_panes
    dst_ws.auto_filter.ref = src_ws.auto_filter.ref

    return dst_ws


def main():
    if not SRC.exists():
        alt = Path(r"C:\Users\Admin\Documents\TestCase Website Bán_Điện Thoại_owners_fixed.xlsx")
        src = alt if alt.exists() else SRC
    else:
        src = SRC

    print("Source:", src)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    wb = load_workbook(src)

    # Mỗi mức test một file — CHỈ sheet testcase (không Tổng quan / Phân công)
    for sheet_name, file_name in LEVELS:
        if sheet_name not in wb.sheetnames:
            print("SKIP missing sheet", sheet_name)
            continue
        nwb = Workbook()
        nwb.remove(nwb.active)
        copy_sheet(wb[sheet_name], nwb)
        out = OUT_DIR / file_name
        nwb.save(out)
        rows = wb[sheet_name].max_row
        print(f"Wrote {out} (sheet '{sheet_name}', max_row={rows})")

    print("\nDone. Folder:", OUT_DIR)


if __name__ == "__main__":
    main()
