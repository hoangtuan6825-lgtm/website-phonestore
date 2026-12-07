# -*- coding: utf-8 -*-
"""Thêm tên Bảng N. cho bảng chưa có; cập nhật danh mục; giữ nguyên nội dung còn lại."""
from __future__ import annotations

import re
import shutil
from copy import deepcopy
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor
from docx.table import Table
from docx.text.paragraph import Paragraph

SRC = Path(r"C:\Users\Admin\Downloads\Mã đề 05_Nhóm 02_Bài Thi.docx")
BACKUP = SRC.with_name(SRC.stem + "_backup_goc.docx")


def set_run_font(run, size=11, bold=False, italic=True):
    run.font.name = "Times New Roman"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    run.font.color.rgb = RGBColor(0, 0, 0)


def is_bang_caption(text: str) -> bool:
    return bool(re.match(r"^Bảng\s+\d+\.\s*\S", (text or "").strip()))


def infer_title(prev_text: str, headers: list[str]) -> str:
    t = (prev_text or "").strip().rstrip(":")
    h = [x.strip() for x in headers if x and str(x).strip()]

    if re.match(r"^Đặc tả test case\s+\S+", t, re.I):
        return t
    if t.startswith("Bảng ") and not is_bang_caption(t):
        # "Bảng danh sách lỗi ..." -> "Danh sách lỗi ..."
        return re.sub(r"^Bảng\s+", "", t, count=1).strip()
    if "Nhóm IT" in h:
        return "Tổng hợp kết quả Integration Test theo nhóm"
    if "Mã lỗi" in h:
        return "Danh sách lỗi / phát hiện (Integration & liên quan)"
    if "Hạng mục ST" in h:
        return "Tổng hợp kết quả System Test theo hạng mục"
    if len(h) >= 2 and h[0] == "Loại" and "Số TC thiết kế" in h[1]:
        return "Tổng hợp kết quả theo loại kiểm thử"
    if h[:3] == ["Username", "Password", "Vai trò"]:
        return "Tài khoản và dữ liệu demo"
    if "Yêu cầu / luồng" in h:
        return "Ma trận yêu cầu – mức kiểm thử"
    if h[:1] == ["Module"] and "Owner chính" in h:
        return "Tổng hợp phân bổ test case theo module"
    if t and len(t) <= 100:
        return t
    return "Bảng dữ liệu (" + " / ".join(h[:3]) + ")"


def fill_para(para: Paragraph, text: str, *, italic=True, size=11, center=True):
    para.clear()
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER if center else WD_ALIGN_PARAGRAPH.LEFT
    pf = para.paragraph_format
    pf.space_after = Pt(6)
    pf.space_before = Pt(4)
    pf.first_line_indent = Pt(0)
    pf.line_spacing_rule = WD_LINE_SPACING.SINGLE
    run = para.add_run(text)
    set_run_font(run, size=size, italic=italic)


def max_bang_num(doc: Document) -> int:
    mx = 0
    for para in doc.paragraphs:
        m = re.match(r"^Bảng\s+(\d+)\.", para.text.strip())
        if m:
            mx = max(mx, int(m.group(1)))
    return mx


def main():
    if not BACKUP.exists():
        shutil.copy2(SRC, BACKUP)
        print("Created backup", BACKUP)
    else:
        # ensure working from clean original
        shutil.copy2(BACKUP, SRC)
        print("Reset working copy from backup")

    doc = Document(str(SRC))
    body = doc.element.body

    template_para = next(
        (p for p in doc.paragraphs if p.text.strip().startswith("Bảng 1.")),
        doc.paragraphs[0],
    )

    next_num = max_bang_num(doc) + 1
    new_captions: list[str] = []

    children = list(body.iterchildren())
    i = 0
    while i < len(children):
        child = children[i]
        if child.tag != qn("w:tbl"):
            i += 1
            continue

        tbl = Table(child, doc)
        headers = [(c.text or "").strip().replace("\n", " ") for c in tbl.rows[0].cells]

        prev_para = None
        for j in range(i - 1, -1, -1):
            if children[j].tag == qn("w:p"):
                pp = Paragraph(children[j], doc)
                if pp.text.strip():
                    prev_para = pp
                    break
            elif children[j].tag == qn("w:tbl"):
                break

        prev_text = prev_para.text.strip() if prev_para else ""
        if is_bang_caption(prev_text):
            i += 1
            continue

        title = infer_title(prev_text, headers)
        caption = f"Bảng {next_num}. {title}"
        next_num += 1
        new_captions.append(caption)

        convert = prev_para is not None and (
            re.match(r"^Đặc tả test case\s+\S+", prev_text, re.I)
            or (prev_text.startswith("Bảng ") and not is_bang_caption(prev_text))
        )
        if convert:
            fill_para(prev_para, caption, italic=True, size=11, center=True)
        else:
            new_p = deepcopy(template_para._p)
            for r in list(new_p.findall(qn("w:r"))):
                new_p.remove(r)
            child.addprevious(new_p)
            fill_para(Paragraph(new_p, doc), caption, italic=True, size=11, center=True)
            children = list(body.iterchildren())
            i = children.index(child)
        i += 1

    # --- Update DANH MỤC: keep old lines + append missing Bảng + ensure Bảng 2 ---
    cat_idx = None
    for idx, para in enumerate(doc.paragraphs):
        if para.text.strip() == "DANH MỤC HÌNH ẢNH, BẢNG BIỂU VÀ SƠ ĐỒ":
            cat_idx = idx
    if cat_idx is None:
        raise SystemExit("No danh mục section")

    end_idx = None
    for idx in range(cat_idx + 1, len(doc.paragraphs)):
        if doc.paragraphs[idx].text.strip() == "LỜI MỞ ĐẦU":
            end_idx = idx
            break
    if end_idx is None:
        raise SystemExit("No LỜI MỞ ĐẦU after danh mục")

    # Existing catalog map so -> full line
    existing_lines = []
    existing_so = set()
    for idx in range(cat_idx + 1, end_idx):
        t = doc.paragraphs[idx].text.strip()
        if not t:
            continue
        m = re.match(r"^((?:Bảng|Hình)\s+\d+)\.", t)
        if m:
            existing_lines.append(t)
            existing_so.add(m.group(1))

    # Collect body captions (no tab) for Bảng/Hình
    body_bang = []
    body_hinh = []
    seen_b, seen_h = set(), set()
    for para in doc.paragraphs:
        t = para.text.strip()
        if "\t" in t:
            continue
        mb = re.match(r"^(Bảng\s+)(\d+)\.\s*(.+)$", t)
        if mb:
            n = int(mb.group(2))
            so = f"Bảng {n}"
            ten = mb.group(3).strip()
            if so not in seen_b:
                seen_b.add(so)
                body_bang.append((n, so, ten))
            continue
        mh = re.match(r"^(Hình\s+)(\d+)\.\s*(.+)$", t)
        if mh:
            n = int(mh.group(2))
            so = f"Hình {n}"
            ten = mh.group(3).strip()
            if so not in seen_h:
                seen_h.add(so)
                body_hinh.append((n, so, ten))

    body_bang.sort(key=lambda x: x[0])
    body_hinh.sort(key=lambda x: x[0])

    # Build final catalog: all body bang + hinh, preserve page from old when possible
    pages = {}
    for line in existing_lines:
        parts = line.split("\t")
        left = parts[0].strip()
        page = parts[-1].strip().lstrip(".") if len(parts) > 1 else ""
        m = re.match(r"^((?:Bảng|Hình)\s+\d+)", left)
        if m and page:
            pages[m.group(1)] = page

    final_lines = []
    for n, so, ten in body_bang:
        page = pages.get(so, "")
        final_lines.append(f"{so}. {ten}\t{page}" if page else f"{so}. {ten}")
    for n, so, ten in body_hinh:
        page = pages.get(so, "")
        final_lines.append(f"{so}. {ten}\t{page}" if page else f"{so}. {ten}")

    cat_paras = [doc.paragraphs[idx] for idx in range(cat_idx + 1, end_idx)]
    if len(cat_paras) < len(final_lines):
        loi = doc.paragraphs[end_idx]
        need = len(final_lines) - len(cat_paras)
        for _ in range(need):
            new_p = deepcopy(template_para._p)
            for r in list(new_p.findall(qn("w:r"))):
                new_p.remove(r)
            loi._p.addprevious(new_p)
        # refresh
        cat_paras = []
        # re-find end
        for idx, para in enumerate(doc.paragraphs):
            if para.text.strip() == "DANH MỤC HÌNH ẢNH, BẢNG BIỂU VÀ SƠ ĐỒ":
                cat_idx = idx
        for idx in range(cat_idx + 1, len(doc.paragraphs)):
            if doc.paragraphs[idx].text.strip() == "LỜI MỞ ĐẦU":
                end_idx = idx
                break
        cat_paras = [doc.paragraphs[idx] for idx in range(cat_idx + 1, end_idx)]

    for k, para in enumerate(cat_paras):
        if k < len(final_lines):
            fill_para(para, final_lines[k], italic=False, size=12, center=False)
        else:
            if para.text.strip():
                para.clear()

    # Verify no table missing caption
    children = list(body.iterchildren())
    miss = 0
    for i, child in enumerate(children):
        if child.tag != qn("w:tbl"):
            continue
        prev = ""
        for j in range(i - 1, -1, -1):
            if children[j].tag == qn("w:p"):
                t = Paragraph(children[j], doc).text.strip()
                if t:
                    prev = t
                    break
            elif children[j].tag == qn("w:tbl"):
                break
        if not is_bang_caption(prev):
            miss += 1
            print("MISS", prev[:70])

    try:
        doc.save(str(SRC))
        saved = SRC
    except PermissionError:
        saved = SRC.with_name(SRC.stem + "_da_them_ten_bang.docx")
        doc.save(str(saved))

    print("New captions:", len(new_captions))
    print("Catalog lines:", len(final_lines), "(Bảng", len(body_bang), "+ Hình", len(body_hinh), ")")
    print("Tables still missing caption:", miss)
    print("Saved:", saved)
    print("Backup gốc:", BACKUP)
    for c in new_captions[:8]:
        print(" +", c)
    if len(new_captions) > 8:
        print(" ... +" + str(len(new_captions) - 8) + " nữa")


if __name__ == "__main__":
    main()
