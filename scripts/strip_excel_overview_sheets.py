# -*- coding: utf-8 -*-
"""Remove Tổng quan / Phân công; keep only testcase sheets in Excel files."""
from __future__ import annotations

from copy import copy
from pathlib import Path

from openpyxl import Workbook, load_workbook

REMOVE = {"Phân công công việc", "Tổng quan"}
KEEP = ["Unit Test", "Integration Test", "System Test", "Automation Test"]
LEVELS = [
    ("Unit Test", "TestCase_Unit_Test.xlsx"),
    ("Integration Test", "TestCase_Integration_Test.xlsx"),
    ("System Test", "TestCase_System_Test.xlsx"),
    ("Automation Test", "TestCase_Automation_Test.xlsx"),
]

MAIN = Path(r"C:\Users\Admin\Documents\TestCase Website Bán_Điện Thoại.xlsx")
ALT = Path(r"C:\Users\Admin\Documents\TestCase Website Bán_Điện Thoại_owners_fixed.xlsx")
OUT_DIR = Path(r"C:\Users\Admin\Documents\TestCase_Theo_Muc")


def copy_sheet(src_ws, dst_wb, title: str | None = None):
    dst_ws = dst_wb.create_sheet(title=title or src_ws.title)
    for col_letter, col_dim in src_ws.column_dimensions.items():
        dst_ws.column_dimensions[col_letter].width = col_dim.width
    for idx, row_dim in src_ws.row_dimensions.items():
        dst_ws.row_dimensions[idx].height = row_dim.height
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
    for merged in src_ws.merged_cells.ranges:
        dst_ws.merge_cells(str(merged))
    dst_ws.freeze_panes = src_ws.freeze_panes
    if src_ws.auto_filter.ref:
        dst_ws.auto_filter.ref = src_ws.auto_filter.ref
    return dst_ws


def strip_and_order(wb):
    for n in list(wb.sheetnames):
        if n in REMOVE:
            del wb[n]
            print("Removed:", n)
    for i, name in enumerate(KEEP):
        if name in wb.sheetnames:
            wb.move_sheet(name, offset=i - wb.sheetnames.index(name))


def save_wb(wb, path: Path) -> Path:
    try:
        wb.save(path)
        return path
    except PermissionError:
        alt = path.with_name(path.stem + "_chi_testcase.xlsx")
        wb.save(alt)
        print("WARNING locked, wrote", alt)
        return alt


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    wb = load_workbook(MAIN)
    print("Before:", wb.sheetnames)

    shared = [n for n in wb.sheetnames if n in REMOVE]
    if shared:
        awb = Workbook()
        awb.remove(awb.active)
        for n in shared:
            copy_sheet(wb[n], awb)
        assign_path = OUT_DIR / "00_Phan_Cong_Va_Tong_Quan.xlsx"
        awb.save(assign_path)
        print("Archived ->", assign_path)

    strip_and_order(wb)
    saved = save_wb(wb, MAIN)
    print("Main sheets:", load_workbook(saved, read_only=True).sheetnames)

    src_wb = load_workbook(saved)
    for sheet_name, file_name in LEVELS:
        if sheet_name not in src_wb.sheetnames:
            print("SKIP", sheet_name)
            continue
        nwb = Workbook()
        nwb.remove(nwb.active)
        copy_sheet(src_wb[sheet_name], nwb)
        out = OUT_DIR / file_name
        nwb.save(out)
        print(f"Wrote {out.name} sheets={nwb.sheetnames} rows={src_wb[sheet_name].max_row}")

    slim = OUT_DIR / "Chi_sheet_test"
    slim.mkdir(exist_ok=True)
    for sheet_name, file_name in LEVELS:
        if sheet_name not in src_wb.sheetnames:
            continue
        nwb = Workbook()
        nwb.remove(nwb.active)
        copy_sheet(src_wb[sheet_name], nwb)
        nwb.save(slim / file_name)

    if ALT.exists():
        try:
            aw = load_workbook(ALT)
            strip_and_order(aw)
            save_wb(aw, ALT)
            print("Cleaned owners_fixed:", load_workbook(ALT, read_only=True).sheetnames)
        except PermissionError:
            print("owners_fixed locked — skip")

    print("DONE")


if __name__ == "__main__":
    main()
