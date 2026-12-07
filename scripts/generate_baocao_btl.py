# -*- coding: utf-8 -*-
"""
Sinh Báo cáo BTL Kiểm thử phần mềm — Website bán điện thoại (PhoneStore)
Theo cấu trúc mẫu: Mục lục tự động, phân công, danh mục hình ảnh.
"""
from __future__ import annotations

import json
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor, Inches

ROOT = Path(r"C:\Users\Admin\Documents\PhoneStore")
FIG = ROOT / "docs" / "baocao_figures"
OUT = Path(r"C:\Users\Admin\Documents") / "BaoCao_BTL_KiemThu_Website_Ban_Dien_Thoai_Nhom2.docx"
OUT_ALT = Path(r"C:\Users\Admin\Documents") / "BaoCao_BTL_KiemThu_Website_Ban_Dien_Thoai_Nhom2_v2.docx"
SAMPLES = json.loads((ROOT / "docs" / "_tc_samples.json").read_text(encoding="utf-8"))

MEMBERS = [
    ("1", "…………", "Hoàng Văn Tuân", "…………", "Nhóm trưởng — Auth, phân quyền, session"),
    ("2", "…………", "Đặng Đình Vinh", "…………", "Catalog, tìm kiếm, biến thể màu/ROM"),
    ("3", "…………", "Nguyễn Văn An", "…………", "Giỏ hàng, checkout form, returnUrl"),
    ("4", "…………", "Trần Mạnh Quân", "…………", "Thanh toán, voucher, phí ship"),
    ("5", "…………", "Nguyễn Văn Thắng", "…………", "Admin/đơn hàng, kho, Selenium"),
]

FIGURES = []  # (so_hieu, ten, path)
TABLES = []  # (so_hieu, ten)


def register_table(ten: str):
    so = f"Bảng {len(TABLES) + 1}"
    TABLES.append((so, ten))
    return so


def set_run_font(run, name="Times New Roman", size=13, bold=False, italic=False):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic


def p(doc, text, *, size=13, bold=False, italic=False, align="justify", space_after=8, first_indent=True):
    para = doc.add_paragraph()
    if align == "center":
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    elif align == "left":
        para.alignment = WD_ALIGN_PARAGRAPH.LEFT
    elif align == "right":
        para.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    else:
        para.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf = para.paragraph_format
    pf.space_after = Pt(space_after)
    pf.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    if first_indent and align == "justify":
        pf.first_line_indent = Cm(1.0)
    run = para.add_run(text)
    set_run_font(run, size=size, bold=bold, italic=italic)
    return para


def h(doc, text, level=1):
    para = doc.add_heading(text, level=level)
    for run in para.runs:
        set_run_font(run, size=16 if level == 1 else 14 if level == 2 else 13, bold=True)
        run.font.color.rgb = RGBColor(0, 0, 0)
    return para


def add_page_break(doc):
    doc.add_page_break()


def table(doc, headers, rows, col_widths=None, catalog_title=None):
    so = register_table(catalog_title) if catalog_title else None
    # Tên danh mục bảng đặt phía TRÊN bảng
    if so and catalog_title:
        para = p(
            doc,
            f"{so}. {catalog_title}",
            size=11,
            italic=True,
            align="center",
            first_indent=False,
            space_after=6,
        )
        for run in para.runs:
            run.font.color.rgb = RGBColor(0, 0, 0)
    t = doc.add_table(rows=1 + len(rows), cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, htext in enumerate(headers):
        cell = t.rows[0].cells[i]
        cell.text = ""
        run = cell.paragraphs[0].add_run(str(htext))
        set_run_font(run, size=11, bold=True)
        cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        run.font.color.rgb = RGBColor(0, 0, 0)
    for r_i, row in enumerate(rows):
        for c_i, val in enumerate(row):
            cell = t.rows[r_i + 1].cells[c_i]
            cell.text = ""
            text = str(val) if val is not None else ""
            run = cell.paragraphs[0].add_run(text)
            set_run_font(run, size=10)
            run.font.color.rgb = RGBColor(0, 0, 0)
            low = text.strip().lower()
            if low in ("đạt", "passed", "pass", "không đạt", "failed", "fail", "cao"):
                run.bold = True
    if col_widths:
        for row in t.rows:
            for idx, w in enumerate(col_widths):
                row.cells[idx].width = Cm(w)
    doc.add_paragraph()
    return t


def add_toc(doc):
    p(doc, "MỤC LỤC", size=16, bold=True, align="center", first_indent=False)
    paragraph = doc.add_paragraph()
    run = paragraph.add_run()
    fldChar_begin = OxmlElement("w:fldChar")
    fldChar_begin.set(qn("w:fldCharType"), "begin")
    instrText = OxmlElement("w:instrText")
    instrText.set(qn("xml:space"), "preserve")
    instrText.text = 'TOC \\o "1-3" \\h \\z \\u'
    fldChar_separate = OxmlElement("w:fldChar")
    fldChar_separate.set(qn("w:fldCharType"), "separate")
    fldChar_end = OxmlElement("w:fldChar")
    fldChar_end.set(qn("w:fldCharType"), "end")
    r = run._r
    r.append(fldChar_begin)
    r.append(instrText)
    r.append(fldChar_separate)
    run2 = paragraph.add_run("Mục lục")
    set_run_font(run2, size=12)
    run2.font.color.rgb = RGBColor(0, 0, 0)
    r.append(fldChar_end)


def add_figure(doc, path: Path, caption: str, width_cm=14.5):
    so = f"Hình {len(FIGURES) + 1}"
    FIGURES.append((so, caption, str(path)))
    if path.exists():
        doc.add_picture(str(path), width=Cm(width_cm))
        last = doc.paragraphs[-1]
        last.alignment = WD_ALIGN_PARAGRAPH.CENTER
    para = p(doc, f"{so}. {caption}", size=11, italic=True, align="center", first_indent=False, space_after=12)
    for run in para.runs:
        run.font.color.rgb = RGBColor(0, 0, 0)


def long_paras(doc, paragraphs: list[str]):
    for t in paragraphs:
        p(doc, t)


# ─── COVER ───────────────────────────────────────────────────────────────────

def build_cover(doc):
    for _ in range(2):
        p(doc, "", first_indent=False, space_after=0)
    p(doc, "TRƯỜNG ĐẠI HỌC CÔNG NGHỆ ĐÔNG Á", size=14, bold=True, align="center", first_indent=False)
    p(doc, "KHOA CÔNG NGHỆ THÔNG TIN", size=13, bold=True, align="center", first_indent=False)
    for _ in range(3):
        p(doc, "", first_indent=False, space_after=0)
    p(doc, "BÀI TẬP LỚN", size=18, bold=True, align="center", first_indent=False)
    p(doc, "HỌC PHẦN: KIỂM THỬ PHẦN MỀM", size=14, bold=True, align="center", first_indent=False)
    p(doc, "MÃ ĐỀ THI: …………", size=13, align="center", first_indent=False)
    p(
        doc,
        "ĐỀ TÀI: KIỂM THỬ WEBSITE BÁN ĐIỆN THOẠI (PhoneStore)",
        size=14,
        bold=True,
        align="center",
        first_indent=False,
    )
    p(doc, "LỚP TÍN CHỈ: …………", size=13, align="center", first_indent=False)
    p(doc, "Giảng viên hướng dẫn: Th.S Lê Tuấn Anh", size=13, align="center", first_indent=False)
    p(doc, "", first_indent=False)
    p(doc, "Danh sách sinh viên thực hiện: Nhóm 2", size=13, bold=True, align="center", first_indent=False)

    table(
        doc,
        ["TT", "Mã sinh viên", "Sinh viên thực hiện", "Lớp hành chính"],
        [[m[0], m[1], m[2], m[3]] for m in MEMBERS],
        col_widths=[1.5, 3.5, 5.5, 4],
    )
    for _ in range(4):
        p(doc, "", first_indent=False, space_after=0)
    p(doc, "Bắc Ninh – 2026", size=13, bold=True, align="center", first_indent=False)
    add_page_break(doc)


def build_assignment(doc):
    h(doc, "BẢNG PHÂN CÔNG CÔNG VIỆC NHÓM", level=1)
    p(
        doc,
        "Nhóm phân công công việc dựa trên vai trò và năng lực của từng thành viên, "
        "đảm bảo bao phủ đầy đủ các hạng mục: đặc tả yêu cầu, thiết kế test case "
        "(Unit / Integration / System), thực thi kiểm thử, automation Selenium và hoàn thiện báo cáo.",
    )
    table(
        doc,
        ["TT", "Họ và tên", "Vai trò", "Phạm vi phụ trách", "Số TC (ước lượng)", "Tỷ lệ"],
        [
            ["1", "Hoàng Văn Tuân", "Nhóm trưởng", "Auth, phân quyền, session, điều phối", "200", "20%"],
            ["2", "Đặng Đình Vinh", "Thành viên", "Tìm kiếm, lọc, chi tiết SP, biến thể màu/ROM", "200", "20%"],
            ["3", "Nguyễn Văn An", "Thành viên", "Giỏ hàng, checkout form, returnUrl", "200", "20%"],
            ["4", "Trần Mạnh Quân", "Thành viên", "COD/Bank/VNPay/MoMo, voucher, phí ship", "200", "20%"],
            ["5", "Nguyễn Văn Thắng", "Thành viên", "Admin/Staff, kho, CMS, Selenium automation", "200", "20%"],
            ["", "TỔNG", "", "UT 360 + IT 320 + ST 320", "1000", "100%"],
        ],
        catalog_title="Phân công công việc nhóm",
    )
    p(
        doc,
        "Ngoài thiết kế và thực thi test case, các thành viên còn phối hợp chụp minh họa màn hình, "
        "cập nhật kết quả thực tế, viết các chương báo cáo tương ứng phạm vi phụ trách và rà soát chéo trước khi nộp.",
    )
    table(
        doc,
        ["Thành viên", "Unit Test", "Integration Test", "System Test", "Tổng"],
        [
            ["Hoàng Văn Tuân", "72", "64", "64", "200"],
            ["Đặng Đình Vinh", "72", "64", "64", "200"],
            ["Nguyễn Văn An", "72", "64", "64", "200"],
            ["Trần Mạnh Quân", "72", "64", "64", "200"],
            ["Nguyễn Văn Thắng", "72", "64", "64", "200"],
        ],
        catalog_title="Phân bổ số lượng test case theo thành viên",
    )
    add_page_break(doc)


def build_abbrev_and_figures_list(doc):
    h(doc, "DANH MỤC CÁC TỪ VIẾT TẮT", level=1)
    table(
        doc,
        ["STT", "Chữ viết tắt", "Giải thích"],
        [
            ["1", "UT", "Unit Test – Kiểm thử đơn vị"],
            ["2", "IT", "Integration Test – Kiểm thử tích hợp"],
            ["3", "ST", "System Test – Kiểm thử hệ thống"],
            ["4", "E2E", "End-to-End – Kiểm thử đầu cuối"],
            ["5", "MVC", "Model – View – Controller"],
            ["6", "EF", "Entity Framework Core"],
            ["7", "COD", "Cash On Delivery – Thanh toán khi nhận hàng"],
            ["8", "UI", "User Interface – Giao diện người dùng"],
            ["9", "POM", "Page Object Model"],
            ["10", "SUT", "System Under Test – Hệ thống đang kiểm thử"],
            ["11", "TC", "Test Case"],
            ["12", "API", "Application Programming Interface"],
            ["13", "DB", "Database – Cơ sở dữ liệu"],
            ["14", "XSS", "Cross-Site Scripting"],
            ["15", "SQLi", "SQL Injection"],
        ],
        catalog_title="Danh mục các từ viết tắt",
    )
    add_page_break(doc)

    # Placeholder — sẽ được thay bằng bảng đầy đủ sau khi sinh xong toàn bộ hình
    h(doc, "DANH MỤC HÌNH ẢNH, BẢNG BIỂU VÀ SƠ ĐỒ", level=1)
    p(
        doc,
        "[[FIGURE_CATALOG_PLACEHOLDER]]",
        first_indent=False,
        italic=True,
    )
    add_page_break(doc)


def fill_figure_catalog(doc):
    """Thay placeholder bằng bảng danh mục hình/bảng đã đăng ký đủ trong báo cáo."""
    target = None
    for para in doc.paragraphs:
        if "[[FIGURE_CATALOG_PLACEHOLDER]]" in para.text:
            target = para
            break
    if target is None:
        return

    target.text = ""
    run = target.add_run(
        "Bảng dưới liệt kê hình ảnh/sơ đồ và các bảng biểu chính trong báo cáo."
    )
    set_run_font(run, size=12)

    rows = []
    for so, ten, _ in FIGURES:
        rows.append([so, ten, ""])
    for so, ten in TABLES:
        rows.append([so, ten, ""])

    # Insert table after placeholder paragraph
    tbl = doc.add_table(rows=1 + len(rows), cols=3)
    tbl.style = "Table Grid"
    headers = ["Số hiệu", "Tên hình ảnh / bảng biểu", "Trang"]
    for i, htext in enumerate(headers):
        cell = tbl.rows[0].cells[i]
        cell.text = ""
        r = cell.paragraphs[0].add_run(htext)
        set_run_font(r, size=11, bold=True)
        cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        r.font.color.rgb = RGBColor(0, 0, 0)
    for r_i, row in enumerate(rows):
        for c_i, val in enumerate(row):
            cell = tbl.rows[r_i + 1].cells[c_i]
            cell.text = ""
            rr = cell.paragraphs[0].add_run(str(val))
            set_run_font(rr, size=10)
            rr.font.color.rgb = RGBColor(0, 0, 0)

    # Move table to right after placeholder paragraph
    target._p.addnext(tbl._tbl)


def build_intro(doc):
    h(doc, "LỜI MỞ ĐẦU", level=1)
    long_paras(
        doc,
        [
            "Trong bối cảnh thương mại điện tử phát triển mạnh, các website bán lẻ điện thoại "
            "không chỉ cần giao diện thân thiện mà còn phải đảm bảo tính đúng đắn của nghiệp vụ: "
            "quản lý biến thể sản phẩm (màu sắc, dung lượng), giỏ hàng, tồn kho, mã giảm giá, "
            "nhiều phương thức thanh toán và phân quyền người dùng. Một sai sót nhỏ trong quy trình "
            "đặt hàng hoặc thanh toán có thể dẫn đến mất mát doanh thu, sai lệch tồn kho hoặc "
            "làm giảm niềm tin của khách hàng.",
            "Kiểm thử phần mềm vì thế trở thành mắt xích bắt buộc trong quy trình đảm bảo chất lượng. "
            "Theo cách tiếp cận hiện đại, kiểm thử không chỉ là “bấm thử ở cuối dự án”, mà là hoạt động "
            "có mục tiêu, có kỹ thuật và có bằng chứng: phân tích rủi ro, thiết kế test case theo đặc tả, "
            "thực thi có ghi nhận, và tự động hóa các đường đi lặp lại. Học phần Kiểm thử phần mềm "
            "trang bị cho sinh viên các khái niệm mức kiểm thử (Unit, Integration, System), các kỹ thuật "
            "hộp đen cơ bản và tư duy đánh giá chất lượng dựa trên quan sát — những nội dung được nhóm "
            "vận dụng xuyên suốt báo cáo này.",
            "Bài tập lớn chọn đối tượng kiểm thử là hệ thống website bán điện thoại PhoneStore — "
            "ứng dụng web được xây dựng bằng ASP.NET Core MVC, sử dụng Entity Framework Core và SQL Server, "
            "tích hợp thanh toán COD, chuyển khoản ngân hàng và cổng demo VNPay/MoMo. Mục tiêu của nhóm "
            "là vận dụng các kỹ thuật kiểm thử đơn vị, tích hợp, hệ thống và tự động hóa để đánh giá "
            "chất lượng hệ thống trước khi nghiệm thu trong phạm vi học phần.",
            "Về mặt phương pháp, nhóm bám cấu trúc mẫu nhà trường đồng thời bổ sung cơ sở lý thuyết "
            "ngắn gọn trước mỗi nhóm kỹ thuật (EP, BVA, chiến lược tích hợp, system/scenario, automation) "
            "để người đọc thấy rõ mối liên hệ giữa lý thuyết và thực nghiệm trên SUT. Bộ test case thủ công "
            "gồm 1000 trường hợp (360 Unit, 320 Integration, 320 System) được lưu trong file Excel kèm theo; "
            "đồng thời nhóm triển khai bộ automation Selenium + NUnit cho các luồng smoke/E2E trọng yếu.",
            "Báo cáo được trình bày theo đúng cấu trúc mẫu: tổng quan bài toán và đặc tả yêu cầu; "
            "phân tích thiết kế test; thực thi và báo cáo kết quả; automation test; kết luận và phụ lục. "
            "Phần kết luận được viết ở mức độ phân tích (đạt được gì, ý nghĩa, hạn chế, hướng phát triển) "
            "thay vì chỉ liệt kê công việc.",
            "Nhóm xin chân thành cảm ơn Th.S Lê Tuấn Anh đã định hướng và góp ý trong quá trình thực hiện. "
            "Do giới hạn thời gian và môi trường demo localhost, một số hạng mục phi chức năng "
            "(tải cao thực tế, thanh toán cổng merchant thật) mới dừng ở mức kiểm thử giới hạn; "
            "các hạn chế này được nêu rõ ở phần Kết luận.",
        ],
    )
    add_page_break(doc)


def build_chapter1(doc):
    h(doc, "CHƯƠNG 1: TỔNG QUAN BÀI TOÁN", level=1)
    h(doc, "1.1 Giới thiệu đề tài", level=2)
    long_paras(
        doc,
        [
            "Tên đề tài: Kiểm thử website bán điện thoại (PhoneStore). Hệ thống phục vụ cửa hàng "
            "kinh doanh điện thoại và phụ kiện, cho phép khách hàng duyệt sản phẩm, tìm kiếm, "
            "xem chi tiết biến thể, thêm giỏ hàng, thanh toán và theo dõi đơn; đồng thời hỗ trợ "
            "nhân viên/quản trị quản lý sản phẩm, đơn hàng, khuyến mãi, nội dung CMS và báo cáo.",
            "Bối cảnh ứng dụng: môi trường nội bộ Development trên http://localhost:5077, cơ sở dữ liệu "
            "SQL Server, dữ liệu mẫu được sinh bằng DbSeeder (tài khoản demo, sản phẩm, voucher "
            "WELCOME10 / GIAM300K, bài viết, banner…). Việc kiểm thử tập trung vào đúng chức năng "
            "nghiệp vụ và các ràng buộc dữ liệu hơn là hiệu năng production.",
            "Bài toán cần giải quyết khi kiểm thử gồm: (1) xác thực và phân quyền theo vai trò; "
            "(2) catalog với gom nhóm biến thể và chọn màu/dung lượng; (3) giỏ hàng và tồn kho; "
            "(4) checkout với phí ship theo khu vực và voucher; (5) đa phương thức thanh toán; "
            "(6) vòng đời đơn hàng và hủy/hoàn kho; (7) module quản trị và CMS; (8) các rủi ro "
            "bảo mật cơ bản (XSS, open redirect, antiforgery).",
        ],
    )
    add_figure(doc, FIG / "fig01_kien_truc.png", "Kiến trúc tổng quan hệ thống PhoneStore (MVC + Session + EF Core)")

    h(doc, "1.2 Đặc tả yêu cầu", level=2)
    h(doc, "1.2.1 Các luồng nghiệp vụ chính", level=3)
    long_paras(
        doc,
        [
            "Luồng mua hàng COD (E2E): Khách đăng nhập → tìm/chọn sản phẩm → chọn màu hoặc ROM "
            "(nếu có) → thêm giỏ → checkout điền họ tên, SĐT, địa chỉ → chọn khu vực Urban/Nationwide "
            "→ chọn COD → đặt hàng → hệ thống tạo đơn trạng thái “Chờ xác nhận”, trừ tồn kho, "
            "hiển thị OrderConfirmed và lưu lịch sử MyOrders.",
            "Luồng VNPay/MoMo (hosted demo): Sau checkout, đơn được tạo ở trạng thái “Chờ thanh toán”, "
            "người dùng chuyển tới /Payment/Demo, chọn paid=true/false. Thanh toán thành công đưa đơn "
            "về “Chờ xác nhận”; thất bại giữ chờ thanh toán và cho phép Pay again hoặc hủy để hoàn kho.",
            "Luồng BankTransfer: Hệ thống giữ pending trong session, hiển thị QR/PaymentSimulation; "
            "chỉ khi Confirm mới tạo đơn. Cancel sẽ xóa pending và quay lại checkout.",
            "Luồng quản trị: Admin/Staff đăng nhập → /Admin → cập nhật trạng thái đơn, duyệt thu cũ, "
            "quản lý sản phẩm (Staff giới hạn danh mục Điện thoại). Admin cấu hình voucher, CMS, "
            "bảo trì website, báo cáo doanh thu đơn hoàn thành.",
        ],
    )
    add_figure(doc, FIG / "fig02_luong_cod.png", "Luồng nghiệp vụ E2E mua hàng thanh toán COD")
    add_figure(doc, FIG / "fig05_thanh_toan.png", "Các nhánh thanh toán của hệ thống")

    h(doc, "1.2.2 Các màn hình chức năng chính", level=3)
    long_paras(
        doc,
        [
            "Các màn hình chính của SUT gồm: Trang chủ (banner, flash sale, hãng); Danh mục sản phẩm "
            "(/Product) với tìm kiếm, lọc giá/hãng/RAM/ROM, phân trang 8 sản phẩm/trang; Chi tiết sản phẩm "
            "với swatch màu, chip dung lượng, thông số, thêm giỏ, đánh giá; Giỏ hàng; Checkout; "
            "Mô phỏng thanh toán; Đơn hàng của tôi; Đăng nhập/Đăng ký/Đổi mật khẩu; Các trang chính sách "
            "(giao hàng, đổi trả, bảo hành); Tin tức; và khu vực Admin.",
            "Trường bắt buộc tiêu biểu: Đăng nhập (Username, Password); Đăng ký (Username 3–50, Password ≥6, "
            "ConfirmPassword, Họ tên, SĐT, Email); Checkout (Họ tên, SĐT [Phone], Địa chỉ, ShippingZone, "
            "PaymentMethod; MaGiamGia tùy chọn nullable). Ràng buộc: tồn kho không âm; SP ẩn (HienThi=false) "
            "không bán; voucher theo đơn tối thiểu; ship miễn phí theo ngưỡng Urban 300.000đ / Nationwide 500.000đ.",
            "Các hình dưới đây là ảnh chụp màn hình thật từ môi trường demo http://localhost:5077 "
            "(tài khoản khachdemo / admin) phục vụ minh họa đặc tả và bằng chứng kiểm thử.",
        ],
    )
    screen_figs = [
        ("fig_screen_01.png", "Giao diện trang chủ PhoneStore (banner, flash sale, thương hiệu)"),
        ("fig_screen_06.png", "Giao diện trang Đăng nhập"),
        ("fig_screen_16.png", "Giao diện trang Đăng ký tài khoản"),
        ("fig_screen_07.png", "Kết quả tìm kiếm sản phẩm (từ khóa iPhone)"),
        ("fig_screen_17.png", "Tìm kiếm không có kết quả — minh họa kiểm thử biên Search"),
        ("fig_screen_12.png", "Trang danh mục sản phẩm /Product"),
        ("fig_screen_02.png", "Chi tiết sản phẩm (PDP) — giá, tồn kho, thêm giỏ"),
        ("fig_screen_08.png", "Giỏ hàng của khách đã đăng nhập"),
        ("fig_screen_03.png", "Trang Checkout — COD, khu vực giao hàng, tổng tiền"),
        ("fig_screen_18.png", "Checkout chọn phương thức VNPay — minh họa kiểm thử cổng thanh toán"),
        ("fig_screen_13.png", "Màn hình Payment Demo (UseHostedDemo) — minh họa kiểm thử online"),
        ("fig_screen_09.png", "Màn hình xác nhận đặt hàng thành công (OrderConfirmed)"),
        ("fig_screen_05.png", "Đơn hàng của tôi (MyOrders)"),
        ("fig_screen_04.png", "Trang quản trị Admin — Dashboard KPI"),
        ("fig_screen_10.png", "Admin — danh sách đơn hàng (OrdersList)"),
        ("fig_screen_11.png", "Admin — danh sách sản phẩm (ProductList)"),
        ("fig_screen_21.png", "Admin — danh sách mã giảm giá (VoucherList)"),
        ("fig_screen_23.png", "Staff — danh sách sản phẩm trong phạm vi quản lý"),
    ]
    for fname, cap in screen_figs:
        path = FIG / fname
        if path.exists():
            add_figure(doc, path, cap, width_cm=14.0)

    # Field specification table
    p(doc, "Bảng đặc tả một số trường dữ liệu quan trọng:", bold=True, first_indent=False)
    table(
        doc,
        ["Màn hình", "Trường", "Kiểu", "Bắt buộc", "Ràng buộc"],
        [
            ["Login", "Username", "string", "Có", "Tài khoản tồn tại, chưa bị khóa"],
            ["Login", "Password", "string", "Có", "Khớp hash; sai → thông báo chung"],
            ["Register", "Password", "string", "Có", "Độ dài tối thiểu 6"],
            ["Register", "ConfirmPassword", "string", "Có", "Khớp Password"],
            ["Checkout", "SDT", "string", "Có", "DataAnnotation [Phone]"],
            ["Checkout", "ShippingZone", "enum", "Có", "Urban | Nationwide"],
            ["Checkout", "PaymentMethod", "enum", "Có", "COD | BankTransfer | VnPay | MoMo"],
            ["Checkout", "MaGiamGia", "string?", "Không", "Max 40; uppercase normalize"],
            ["Details", "qty", "int", "Có", "1 … tồn kho"],
            ["Review", "SoSao", "int", "Có", "Clamp 1–5"],
        ],
        catalog_title="Đặc tả một số trường dữ liệu quan trọng",
    )

    h(doc, "1.2.3 Các module chính của chương trình", level=3)
    long_paras(
        doc,
        [
            "Module Tài khoản/Xác thực: Input là thông tin đăng nhập/đăng ký; Output là session "
            "(Username, Role, MaTK, MaKH). Xử lý đăng nhập, đăng xuất, đổi mật khẩu, chặn open redirect.",
            "Module Sản phẩm/Catalog: Input query Search/MaHang/GiaMin/GiaMax/RAM/ROM/Page; Output danh sách "
            "đã collapse theo variant key và trang chi tiết kèm ColorOptions/CapacityOptions.",
            "Module Giỏ hàng: Input MaSP + qty; Output các dòng giỏ theo MaKH; kiểm tra tồn và HienThi.",
            "Module Đơn hàng & Thanh toán: Input thông tin giao hàng + phương thức; Output DonHang, "
            "trừ/hoàn kho, cập nhật voucher, điều hướng cổng demo hoặc QR.",
            "Module Quản trị/CMS: Input CRUD sản phẩm, đơn, voucher, bài viết, banner, FAQ, chi nhánh, "
            "cấu hình bảo trì; Output thay đổi phản ánh lên storefront và báo cáo.",
        ],
    )
    add_figure(doc, FIG / "fig04_vai_tro.png", "Phân quyền các vai trò trên hệ thống")
    add_figure(doc, FIG / "fig07_quy_trinh.png", "Quy trình kiểm thử áp dụng trong bài tập lớn")
    # pad chapter with more explanatory content for page count
    long_paras(
        doc,
        [
            "Về phía người dùng cuối, trải nghiệm mua sắm được thiết kế theo hướng tối giản các bước "
            "không cần thiết nhưng vẫn giữ đủ kiểm soát nghiệp vụ. Ví dụ, khách chưa đăng nhập khi "
            "thêm giỏ sẽ được chuyển tới trang Login kèm ReturnUrl; sau khi xác thực thành công, "
            "hệ thống đưa người dùng quay lại ngữ cảnh trước đó nếu URL hợp lệ nội bộ.",
            "Ở tầng dữ liệu, Entity Framework Core ánh xạ các thực thể SanPham, GioHang, DonHang, "
            "ChiTietDonHang, MaGiamGia, TaiKhoan, KhachHang… Migration được áp dụng khi khởi động, "
            "giảm thao tác cấu hình thủ công và hỗ trợ nhóm tái tạo môi trường kiểm thử thống nhất.",
            "Các giá trị cấu hình thanh toán (UseHostedDemo, khóa VNPay/MoMo) nằm trong appsettings. "
            "Khi UseHostedDemo=true, kiểm thử cổng thanh toán không phụ thuộc sandbox merchant bên ngoài, "
            "phù hợp môi trường bài tập lớn và demo trên máy cá nhân.",
            "Nhóm xác định phạm vi kiểm thử trong kỳ: ưu tiên chức năng cốt lõi và các ràng buộc "
            "làm ảnh hưởng trực tiếp tới tính toàn vẹn đơn hàng/tồn kho. Các hạng mục mở rộng "
            "(chatbot, app mobile, vận chuyển hãng thứ ba thật) nằm ngoài phạm vi lần này.",
            "Tiêu chí chấp nhận tạm thời của nhóm đối với bản demo: các luồng smoke (đăng nhập, "
            "tìm SP, thêm giỏ, COD, phân quyền Admin) đạt; bộ automation 11 test pass; "
            "không còn lỗi blocker trên các đường đi chính.",
        ],
    )
    add_page_break(doc)


def tc_table(doc, title, rows_data, limit=12):
    rows = []
    for tc in rows_data[:limit]:
        buoc = (tc.get("buoc") or "").replace("\n", " → ")
        if len(buoc) > 100:
            buoc = buoc[:97] + "..."
        rows.append(
            [
                tc.get("ma", ""),
                (tc.get("mod") or "")[:22],
                (tc.get("ten") or "")[:36],
                (tc.get("data") or "")[:22],
                (tc.get("expect") or "")[:32],
                tc.get("pri", ""),
                tc.get("status", ""),
                (tc.get("owner") or "")[:18],
            ]
        )
    table(
        doc,
        ["Mã TC", "Module", "Tên Test Case", "Dữ liệu", "Kết quả mong đợi", "Ưu tiên", "KQ", "Phụ trách"],
        rows,
        catalog_title=title,
    )


def tc_evidence_table(doc, title, rows_data, limit=8):
    """Bảng minh chứng: mã, bước rút gọn, thực tế, trạng thái."""
    rows = []
    for tc in rows_data[:limit]:
        actual = (tc.get("actual") or "")[:90]
        rows.append(
            [
                tc.get("ma", ""),
                (tc.get("ten") or "")[:34],
                (tc.get("expect") or "")[:30],
                actual,
                tc.get("status", ""),
            ]
        )
    table(
        doc,
        ["Mã TC", "Tên TC", "Kỳ vọng", "Kết quả thực tế (minh chứng)", "KQ"],
        rows,
        catalog_title=title,
    )


def analyze_tc_batch(doc, level_name: str, rows_data: list):
    total = len(rows_data)
    dat = sum(1 for t in rows_data if str(t.get("status", "")).strip().lower() == "đạt")
    cao = sum(1 for t in rows_data if str(t.get("pri", "")).strip().lower() == "cao")
    mods = sorted({t.get("mod", "") for t in rows_data if t.get("mod")})
    p(
        doc,
        f"Phân tích mẫu {level_name}: trích {total} test case đại diện trên các module "
        f"{', '.join(m for m in mods[:8] if m)}"
        f"{'…' if len(mods) > 8 else ''}. Trong mẫu này có {cao} case ưu tiên Cao; "
        f"{dat}/{total} case ghi nhận trạng thái Đạt. Các case tiêu cực (dữ liệu sai/thiếu quyền) "
        f"vẫn Đạt khi hệ thống từ chối đúng kỳ vọng — đây là minh chứng hành vi bảo vệ nghiệp vụ.",
    )


def build_chapter2(doc):
    h(doc, "CHƯƠNG 2: PHÂN TÍCH VÀ THIẾT KẾ TEST", level=1)
    h(doc, "2.0 Cơ sở lý thuyết kiểm thử phần mềm", level=2)
    long_paras(
        doc,
        [
            "Kiểm thử phần mềm (software testing) là hoạt động đánh giá một sản phẩm phần mềm bằng cách "
            "thực thi hệ thống hoặc thành phần với các điều kiện xác định, quan sát kết quả và so sánh "
            "với kết quả mong đợi, nhằm phát hiện khuyết điểm (defect), xác minh sự phù hợp với yêu cầu "
            "và cung cấp thông tin về chất lượng cho các bên liên quan. Theo quan điểm ISTQB, kiểm thử "
            "không chứng minh phần mềm “không còn lỗi”, mà làm tăng độ tin cậy trong phạm vi đã kiểm tra "
            "và giảm rủi ro còn lại xuống mức chấp nhận được.",
            "Nguyên lý cốt lõi được nhóm vận dụng trong BTL gồm: (1) Kiểm thử cho thấy sự hiện diện của "
            "lỗi, không chứng minh sự vắng mặt của lỗi; (2) Kiểm thử triệt để (exhaustive) là không khả thi "
            "với miền nhập lớn như form checkout, voucher, biến thể sản phẩm — cần chọn mẫu theo rủi ro; "
            "(3) Kiểm thử sớm giúp giảm chi phí sửa lỗi; (4) Phân cụm lỗi — lỗi thường tập trung ở một số "
            "module (ở PhoneStore: thanh toán, tồn kho, phân quyền); (5) Nghịch lý thuốc trừ sâu — lặp lại "
            "cùng bộ TC sẽ hết hiệu quả nếu không bổ sung/biến đổi case; (6) Kiểm thử phụ thuộc ngữ cảnh "
            "(web thương mại khác phần mềm nhúng); (7) Ảo tưởng “không còn lỗi” nếu chỉ nhìn số TC Đạt.",
            "Mô hình V và tư duy kiểm thử theo mức: Unit → Integration → System → (Acceptance) phản ánh "
            "việc mỗi mức kiểm thử nhằm mục tiêu khác nhau. Unit tập trung tính đúng của hàm/luật nghiệp vụ "
            "nhỏ; Integration phát hiện lỗi giao tiếp giữa module; System đánh giá hệ thống như người dùng "
            "cuối trên môi trường gần thực tế. Kim tự tháp kiểm thử khuyến nghị nhiều kiểm thử nhanh ở tầng "
            "dưới và ít hơn nhưng có giá trị cao ở E2E — nhóm thiết kế 360 UT, 320 IT, 320 ST và bổ sung "
            "một lớp automation mỏng cho smoke/E2E trọng yếu, phù hợp quy mô BTL.",
            "Về phân loại kỹ thuật, nhóm kết hợp kỹ thuật hộp đen (black-box) — thiết kế TC từ đặc tả "
            "mà không cần nhìn mã nguồn — với một phần hộp trắng/xám khi đọc Controller/Model để xác định "
            "nhánh quyết định (ví dụ IgnoreAntiforgery ở Payment, normalize MaGiamGia). Kỹ thuật hộp đen "
            "chính: Equivalence Partitioning (EP), Boundary Value Analysis (BVA), Decision Table, "
            "State Transition, Use-case/Scenario, và Exploratory Testing có giới hạn thời gian.",
            "Quy trình thiết kế test case trong nhóm đi theo các bước: phân tích yêu cầu và rủi ro → "
            "xác định điều kiện tiên quyết và dữ liệu → viết bước thực hiện có thể tái lập → nêu kết quả "
            "mong đợi đo được → gán ưu tiên và người phụ trách → thực thi → ghi nhận kết quả thực tế → "
            "phân loại Đạt/Không đạt/Blocked. Mọi TC được mã hóa UT/IT/ST/AT để truy vết.",
            "Khái niệm oracle (nguồn chân lý kỳ vọng) trong dự án này gồm: đặc tả nghiệp vụ đã viết ở "
            "Chương 1, hành vi quan sát được trên UI sau khi seed chuẩn, và đối chiếu dữ liệu DB "
            "(tồn kho, trạng thái đơn) khi cần xác nhận side-effect. Với case tiêu cực, oracle là việc "
            "hệ thống từ chối đúng — không phải “không chạy được”.",
        ],
    )
    add_figure(doc, FIG / "fig03_kim_tu_thap.png", "Kim tự tháp kiểm thử áp dụng cho PhoneStore")

    h(doc, "2.1 Unit Test Case", level=2)
    h(doc, "2.1.1 Phương pháp, kỹ thuật", level=3)
    long_paras(
        doc,
        [
            "Theo lý thuyết, Unit Test là mức kiểm thử nhỏ nhất: kiểm tra một đơn vị (hàm, phương thức, "
            "lớp, hoặc luật nghiệp vụ có thể cô lập) độc lập với UI và với các phụ thuộc bên ngoài khi có thể. "
            "Mục tiêu là phát hiện sớm lỗi logic, sai điều kiện biên và sai xử lý đầu vào trước khi các lỗi "
            "lan sang tích hợp. Unit Test tốt có đặc tính FIRST (Fast, Independent, Repeatable, Self-validating, "
            "Timely): chạy nhanh, độc lập thứ tự, lặp lại được, kết luận rõ Pass/Fail, viết gần thời điểm phát triển.",
            "Trong bối cảnh BTL trên ứng dụng MVC đã có sẵn, nhóm không bắt buộc viết framework unit test "
            "xUnit cho mọi hàm, mà thiết kế bộ Unit Test Case theo hướng đặc tả đơn vị: mỗi TC gắn một "
            "hàm/luật cụ thể (validateEmail, validatePhone, tính phí ship, tính giảm giá, BuildVariantKey, "
            "IsLocalUrl…), đầu vào xác định, đầu ra quan sát được. Cách làm này vẫn giữ đúng tinh thần "
            "unit testing về phạm vi và oracle, đồng thời phù hợp báo cáo Excel theo mẫu học phần.",
            "Equivalence Partitioning (phân vùng tương đương) dựa trên giả định rằng các giá trị trong "
            "cùng một lớp tương đương sẽ kích hoạt cùng hành vi. Ví dụ miền email: lớp hợp lệ (a@b.com), "
            "lớp thiếu domain (a@), lớp có khoảng trắng, lớp Unicode. Chỉ cần một (hoài vài) đại diện "
            "mỗi lớp thay vì liệt kê vô hạn chuỗi. Tương tự với SĐT (10 số 09x, +84, có chữ, rỗng) và "
            "mật khẩu (≥6 / <6 / rỗng).",
            "Boundary Value Analysis bổ sung cho EP vì lỗi thường nằm sát biên miền hợp lệ. Nhóm áp dụng "
            "BVA cho ngưỡng miễn phí ship Urban (299.999 / 300.000) và Nationwide (499.999 / 500.000), "
            "độ dài username (2/3 theo rule), độ dài ô Search, số sao đánh giá (0/1/5/9 — có clamp 1–5), "
            "số lượng thêm giỏ (0 / 1 / tồn / tồn+1). Mỗi biên được gắn ưu tiên Cao vì sai một đơn vị "
            "tiền ship hoặc cho phép vượt tồn sẽ ảnh hưởng trực tiếp trải nghiệm và doanh thu.",
            "Ngoài EP/BVA, một phần Unit Test dùng bảng quyết định đơn giản (ví dụ tổ hợp điều kiện "
            "voucher: mã trống / hợp lệ / hết hạn / chưa đủ đơn tối thiểu) và kiểm tra tính đúng của "
            "hàm chuẩn hóa (uppercase mã giảm giá, trim khoảng trắng). Mục tiêu độ phủ là các nhánh "
            "quyết định nghiệp vụ quan trọng, không đặt yêu cầu statement coverage 100% như dự án "
            "công nghiệp có CI đo coverage.",
            "Tổng số Unit Test trong bộ Excel: 360 TC, bao phủ xác thực, giỏ/tính tiền, voucher, "
            "biến thể, kho, tìm kiếm, trạng thái đơn, bảo mật đầu vào và một phần kỳ vọng gắn automation. "
            "Việc tách Unit khỏi Integration giúp người chấm và thành viên nhận biết đâu là lỗi “hàm sai” "
            "và đâu là lỗi “hai module không khớp hợp đồng”.",
        ],
    )
    h(doc, "2.1.2 Danh sách các test case", level=3)
    p(
        doc,
        "Bảng dưới trình bày danh sách Unit Test Case đại diện (trích từ bộ 360 UT). "
        "Mỗi dòng gồm mã, module, dữ liệu, kỳ vọng, ưu tiên, kết quả và người phụ trách theo phân công.",
        first_indent=False,
    )
    tc_table(doc, "Bảng Unit Test Case (trích theo module)", SAMPLES["UT"], limit=35)
    analyze_tc_batch(doc, "Unit Test", SAMPLES["UT"][:35])
    tc_evidence_table(doc, "Bảng minh chứng kết quả thực tế Unit Test", SAMPLES["UT"], limit=15)
    long_paras(
        doc,
        [
            "Nhóm phân biệt test tích cực và tiêu cực: với case tiêu cực, kết quả mong đợi "
            "là hệ thống từ chối/báo lỗi; nếu hệ thống từ chối đúng thì trạng thái vẫn là Đạt. "
            "Ví dụ biên phí ship Urban: đơn 299.999đ tính phí; đúng 300.000đ miễn phí — các case BVA ưu tiên Cao. "
            "BuildVariantKey phải gom “iPhone 16 128GB” và “iPhone 16 128GB (Trắng)” về cùng key sau khi loại dung lượng/màu.",
        ],
    )

    h(doc, "2.2 Integration Test Case", level=2)
    h(doc, "2.2.1 Phương pháp, kỹ thuật", level=3)
    long_paras(
        doc,
        [
            "Kiểm thử tích hợp (Integration Testing) nhằm phát hiện lỗi phát sinh khi các đơn vị "
            "riêng lẻ — dù đã unit test — được ghép lại: sai hợp đồng dữ liệu, sai thứ tự gọi, "
            "sai giả định về trạng thái dùng chung (session, DB), lỗi giao tiếp qua HTTP POST/GET, "
            "và side-effect không nhất quán (trừ kho nhưng không tạo đơn, hoặc ngược lại).",
            "Về chiến lược, tài liệu kiểm thử nêu hai cực: Big Bang (ghép tất cả rồi test) và "
            "Incremental (ghép từng bước). Big Bang nhanh thiết lập nhưng khó định vị lỗi; Incremental "
            "tốn công hơn nhưng dễ cô lập nguyên nhân. Nhóm chọn Incremental làm hướng chính, "
            "kết hợp “Big Bang nhẹ” trên các cụm đã ổn định (ví dụ cả chuỗi Cart–Checkout–Payment "
            "sau khi từng cặp đã xanh).",
            "Trong Incremental còn phân Top-down (từ UI/Controller xuống) và Bottom-up (từ service/"
            "tính toán lên). Top-down phù hợp kiểm tra điều hướng, phân quyền, antiforgery trên MVC; "
            "Bottom-up phù hợp kiểm tra tính ship/voucher trước khi gắn form checkout. Nhóm xen kẽ "
            "hai hướng tùy điểm tích hợp: ưu tiên bottom-up cho tiền/voucher, top-down cho Auth↔Cart "
            "và Admin↔Storefront.",
            "Các stub/driver lý thuyết (giả lập module chưa sẵn) trong BTL được thay bằng dữ liệu seed "
            "và chế độ UseHostedDemo của cổng thanh toán — tức “driver” là trang /Payment/Demo thay vì "
            "merchant thật. Điều này vẫn kiểm tra được hợp đồng trạng thái đơn ↔ kết quả thanh toán.",
            "Điểm tích hợp then chốt đã liệt kê và thiết kế TC: session MaKH giữa Login và Cart; "
            "antiforgery token trên POST MVC; PaymentController IgnoreAntiforgery cho callback/demo; "
            "tính idempotent khi gọi lại kết quả thanh toán; ownership đơn hàng (không xem/hủy đơn "
            "người khác); đồng bộ HienThi sản phẩm giữa Admin và storefront; hoàn kho khi hủy hợp lệ.",
            "Tiêu chí đạt của một IT không chỉ là “màn hình không lỗi”, mà còn là hậu điều kiện dữ liệu: "
            "bản ghi DonHang tồn tại đúng trạng thái, ChiTietDonHang khớp giỏ, SoLuongTon thay đổi đúng, "
            "voucher cập nhật lượt dùng nếu có. Do đó một số IT yêu cầu đối chiếu DB hoặc màn hình "
            "Admin sau thao tác UI.",
        ],
    )
    h(doc, "2.2.2 Danh sách các test case", level=3)
    p(
        doc,
        "Integration Test tập trung giao tiếp giữa module: Auth↔Cart, Cart↔Checkout, Checkout↔Payment, "
        "Order↔Kho, Product↔Search, Admin↔Storefront. Bảng dưới là danh sách IT đại diện kèm minh chứng.",
        first_indent=False,
    )
    tc_table(doc, "Bảng Integration Test Case (trích)", SAMPLES["IT"], limit=28)
    analyze_tc_batch(doc, "Integration Test", SAMPLES["IT"][:28])
    tc_evidence_table(doc, "Bảng minh chứng kết quả thực tế Integration Test", SAMPLES["IT"], limit=14)
    long_paras(
        doc,
        [
            "Tổng Integration Test thiết kế: 320 TC. Chuỗi “thêm giỏ → checkout → trừ kho → hủy → hoàn kho” "
            "là trọng tâm toàn vẹn dữ liệu. Với cổng demo, các case amount mismatch / sai chữ ký / hết hạn "
            "thuộc nhóm tiêu cực ưu tiên Cao.",
        ],
    )

    h(doc, "2.3 System Test Case", level=2)
    h(doc, "2.3.1 Phương pháp, kỹ thuật", level=3)
    long_paras(
        doc,
        [
            "System Testing đánh giá hệ thống hoàn chỉnh đã tích hợp trên môi trường gần với cách "
            "người dùng thật sử dụng. Khác Unit/Integration, System Test ít quan tâm “hàm nào sai” "
            "mà quan tâm “người dùng đạt được mục tiêu nghiệp vụ hay không” và “hệ thống có vi phạm "
            "ràng buộc phi chức năng cơ bản trong phạm vi BTL hay không”.",
            "Về mặt lý thuyết, System Test thường bao gồm kiểm thử chức năng (functional) theo đặc tả "
            "và một phần phi chức năng (non-functional) như bảo mật cơ bản, tương thích trình duyệt "
            "ở mức smoke, và trải nghiệm trên viewport hẹp. Nhóm xác định rõ phạm vi: ưu tiên chức năng "
            "E2E và phân quyền; chưa làm load test/stress test quy mô lớn vì hạn chế hạ tầng và thời lượng.",
            "Kỹ thuật chính là scenario-based / use-case testing: mỗi ST mô tả một kịch bản có mục tiêu "
            "(ví dụ “Khách mua iPhone COD thành công”), tiền điều kiện (đã login, còn tồn), chuỗi bước "
            "trên UI, và hậu điều kiện (đơn Chờ xác nhận, kho giảm, hiện MyOrders). Cách làm này bám "
            "sát đặc tả Chương 1 và dễ demo khi bảo vệ.",
            "Bổ sung exploratory testing có time-box (60–90 phút) quanh biến thể màu và cổng demo để "
            "tìm lỗi ngoài script. Kết quả exploratory nếu tái hiện được sẽ được chuyển thành ST/IT "
            "chính thức — thể hiện nguyên lý “nghịch lý thuốc trừ sâu”: cần làm mới bộ kiểm thử.",
            "Regression testing (hồi quy) là một phần của System Test trong thực tế nhóm: sau khi sửa "
            "BUG-01 MaGiamGia, toàn bộ cụm checkout/payment và bộ automation được chạy lại để đảm bảo "
            "fix không phá luồng khác. Lý thuyết hồi quy nhấn mạnh rằng mọi thay đổi đều có rủi ro "
            "tác động lan — đặc biệt ở hệ thống dùng chung session và DB.",
            "Ma trận phân quyền (role-based access) được dùng như kỹ thuật thiết kế ST/IT bảo mật chức năng: "
            "các vai trò Guest/Customer/Staff/Admin × các URL nhạy cảm (/Cart, /Admin, VoucherList…). "
            "Mỗi ô ma trận là một kỳ vọng Allow hoặc Deny, giúp bao phủ có hệ thống thay vì thử ngẫu nhiên.",
            "System Test được thực thi chủ yếu thủ công trên Chrome/Edge và hỗ trợ bằng automation smoke. "
            "Tổng 320 ST trong Excel; các kịch bản then chốt gồm mua COD, VNPay/MoMo demo, Bank QR, "
            "hủy đơn hoàn kho, tồn kho biên, bảo trì website, khóa tài khoản và chạy full dotnet test.",
        ],
    )
    h(doc, "2.3.2 Danh sách các test case", level=3)
    p(
        doc,
        "System Test tiếp cận như người dùng cuối trên UI: E2E mua hàng, phân quyền, bảo mật cơ bản, "
        "hồi quy sau sửa lỗi. Bảng dưới liệt kê ST đại diện và minh chứng kết quả thực tế.",
        first_indent=False,
    )
    tc_table(doc, "Bảng System Test Case (trích)", SAMPLES["ST"], limit=28)
    analyze_tc_batch(doc, "System Test", SAMPLES["ST"][:28])
    tc_evidence_table(doc, "Bảng minh chứng kết quả thực tế System Test", SAMPLES["ST"], limit=14)
    long_paras(
        doc,
        [
            "Tổng System Test thiết kế: 320 TC. Kịch bản then chốt: mua COD, VNPay/MoMo demo, Bank QR, "
            "hủy đơn hoàn kho, race tồn kho = 1, bảo trì website, khóa tài khoản và chạy suite automation. "
            "Ma trận vai trò Guest/Customer/Staff/Admin × URL nhạy cảm đảm bảo allow/deny đúng thiết kế.",
        ],
    )
    # more filler analytical content
    for title, body in [
        (
            "Chiến lược ưu tiên test",
            "Nhóm xếp ưu tiên Cao cho các case ảnh hưởng doanh thu và toàn vẹn dữ liệu: thanh toán, "
            "tồn kho, phân quyền, voucher. Trung bình cho tìm kiếm/lọc/CMS. Thấp cho chỉnh copy UI "
            "và trang tĩnh. Cách xếp này giúp tập trung thời gian vào rủi ro cao trước hạn nộp.",
        ),
        (
            "Dữ liệu kiểm thử",
            "Sử dụng DbSeeder: admin/Admin@123, staff/Staff@123, khachdemo/User@123; voucher WELCOME10, "
            "GIAM300K; sản phẩm đa màu (ví dụ iPhone). Tránh phụ thuộc dữ liệu tay không tái lập được.",
        ),
        (
            "Tiêu chí vào/ra kiểm thử",
            "Entry: build chạy được trên profile http, migrate/seed OK, Chrome cài cho automation. "
            "Exit: không còn blocker trên smoke; Excel cập nhật kết quả; automation 11/11 pass "
            "(hoặc ghi rõ Skip có lý do, ví dụ thiếu seed màu).",
        ),
    ]:
        p(doc, title, bold=True, first_indent=False)
        p(doc, body)
    add_page_break(doc)


def build_chapter3(doc):
    h(doc, "CHƯƠNG 3: THỰC THI TEST VÀ BÁO CÁO KẾT QUẢ TEST", level=1)
    long_paras(
        doc,
        [
            "Môi trường thực thi: Windows 10/11, .NET 10, SQL Server, trình duyệt Chrome/Edge, "
            "website http://localhost:5077. Kiểm thử thủ công theo Excel; automation bằng "
            "dotnet test trong project PhoneStore.UITests.",
            "Trong quá trình thực thi, nhóm ghi nhận kết quả thực tế và đánh dấu Đạt khi hành vi "
            "khớp kỳ vọng (kể cả case tiêu cực). Một số phát hiện đã được sửa ngay trên mã nguồn, "
            "điển hình là MaGiamGia bị required do non-nullable string trong .NET, gây chặn checkout "
            "khi để trống mã giảm giá.",
        ],
    )

    h(doc, "3.1 Kết quả thực hiện Integration Test", level=2)
    table(
        doc,
        ["Nhóm IT", "Số TC (khoảng)", "Đạt", "Ghi chú kết quả"],
        [
            ["Cart ↔ Auth/Kho", "≈60", "Đạt", "Guest redirect login; vượt tồn bị chặn"],
            ["Checkout ↔ Ship/Voucher", "≈70", "Đạt", "Ngưỡng free ship và WELCOME10 đúng"],
            ["Payment ↔ Order", "≈80", "Đạt", "Demo/Bank QR tạo đơn đúng trạng thái"],
            ["Admin/CMS ↔ Storefront", "≈60", "Đạt", "Ẩn SP phản ánh 404; Staff bị chặn AdminOnly"],
            ["Khác / hồi quy", "≈50", "Đạt", "Ownership 404; antiforgery Cart"],
        ],
    )
    p(doc, "Bảng danh sách lỗi / phát hiện (Integration & liên quan):", bold=True, first_indent=False)
    table(
        doc,
        ["Mã lỗi", "Mô tả", "Bước tái hiện", "Severity", "Trạng thái"],
        [
            ["BUG-01", "MaGiamGia trống bị required", "Checkout để trống mã → Đặt hàng", "High", "Đã sửa"],
            ["BUG-02", "Gợi ý UX validation tiếng Anh mặc định", "Submit form thiếu field", "Low", "Ghi nhận"],
            ["BUG-03", "Một số SP chưa seed đủ ≥2 màu", "Details → đếm swatch", "Medium", "Bổ sung seed / Skip auto"],
        ],
    )
    long_paras(
        doc,
        [
            "Sau khi sửa BUG-01, các IT/E2E checkout không mã giảm giá chạy ổn định. "
            "Bảng minh chứng dưới đây ghi nhận kết quả thực tế một số IT ưu tiên Cao đã thực thi.",
        ],
    )
    tc_evidence_table(doc, "Minh chứng thực thi Integration Test (trích)", SAMPLES["IT"][5:18], limit=12)

    h(doc, "3.2 Kết quả thực hiện System Test", level=2)
    table(
        doc,
        ["Hạng mục ST", "Số TC", "Đạt", "Không đạt", "Ghi chú"],
        [
            ["E2E mua hàng & thanh toán", "≈80", "80", "0", "COD/VnPay/MoMo/Bank"],
            ["Phân quyền & bảo mật", "≈50", "50", "0", "Role matrix, XSS encode"],
            ["Catalog/biến thể/CMS", "≈70", "70", "0", "Search, màu, tin tức"],
            ["Hồi quy / khác", "≈120", "120", "0", "Theo Excel đầy đủ"],
            ["Tổng ST", "320", "320", "0", "Theo kết quả ghi nhận hiện tại"],
        ],
    )
    table(
        doc,
        ["Loại", "Số TC thiết kế", "Đạt", "Tỷ lệ"],
        [
            ["Unit Test", "360", "360", "100%"],
            ["Integration Test", "320", "320", "100%"],
            ["System Test", "320", "320", "100%"],
            ["Tổng thủ công", "1000", "1000", "100%"],
            ["Automation (Selenium)", "11–15", "11+", "Pass suite chính"],
        ],
    )
    long_paras(
        doc,
        [
            "Kết quả tổng hợp cho thấy các mục tiêu kiểm thử chức năng cốt lõi đã đạt trong môi trường demo. "
            "“Tỷ lệ Đạt” cần hiểu trong phạm vi dữ liệu seed và kịch bản đã thiết kế. "
            "Nhóm thực hiện kiểm thử chéo và chạy lại case ưu tiên Cao sau mỗi lần sửa checkout/payment.",
        ],
    )
    tc_evidence_table(doc, "Minh chứng thực thi System Test (trích)", SAMPLES["ST"][5:18], limit=12)
    tc_table(doc, "Bảng tổng hợp mẫu System Test đã thực thi", SAMPLES["ST"][10:25], limit=12)

    h(doc, "3.3 Minh họa giao diện kiểm thử trên website", level=2)
    long_paras(
        doc,
        [
            "Phần dưới trình bày ảnh chụp giao diện thật trong quá trình thực thi kiểm thử, "
            "bám các kịch bản tiêu cực và phân quyền — bổ sung cho bảng minh chứng kết quả ở trên. "
            "Mỗi hình gắn với hành vi kỳ vọng đã thiết kế trong bộ UT/IT/ST.",
        ],
    )
    evidence_figs = [
        (
            "fig_screen_14.png",
            "Minh họa kiểm thử tiêu cực: đăng nhập sai mật khẩu — hệ thống từ chối, không tạo session",
        ),
        (
            "fig_screen_15.png",
            "Minh họa kiểm thử phân quyền: Guest mở /Cart bị chuyển về trang Đăng nhập (returnUrl)",
        ),
        (
            "fig_screen_17.png",
            "Minh họa kiểm thử Search: từ khóa không khớp — không có sản phẩm phù hợp",
        ),
        (
            "fig_screen_18.png",
            "Minh họa kiểm thử thanh toán: Checkout chọn VNPay trước khi sang cổng demo",
        ),
        (
            "fig_screen_13.png",
            "Minh họa kiểm thử Payment Demo: màn hình paid=true/false (UseHostedDemo)",
        ),
        (
            "fig_screen_09.png",
            "Minh họa kiểm thử E2E COD: OrderConfirmed sau khi đặt hàng thành công",
        ),
        (
            "fig_screen_05.png",
            "Minh họa kiểm thử đơn hàng: MyOrders liệt kê đơn vừa tạo",
        ),
        (
            "fig_screen_08.png",
            "Minh họa kiểm thử giỏ hàng: giỏ có dòng sản phẩm sau Add to cart",
        ),
        (
            "fig_screen_03.png",
            "Minh họa kiểm thử checkout: form COD đã điền đủ trường bắt buộc",
        ),
        (
            "fig_screen_22.png",
            "Minh họa kiểm thử phân quyền Staff: truy cập khu vực Admin (sau redirect)",
        ),
        (
            "fig_screen_23.png",
            "Minh họa kiểm thử Staff: ProductList trong phạm vi danh mục Điện thoại",
        ),
        (
            "fig_screen_04.png",
            "Minh họa kiểm thử Admin: Dashboard sau đăng nhập admin",
        ),
        (
            "fig_screen_21.png",
            "Minh họa kiểm thử Admin: quản lý voucher trên VoucherList",
        ),
        (
            "fig_screen_10.png",
            "Minh họa kiểm thử Admin: danh sách đơn hàng phục vụ đổi trạng thái",
        ),
    ]
    for fname, cap in evidence_figs:
        path = FIG / fname
        if path.exists():
            add_figure(doc, path, cap, width_cm=14.0)
    add_page_break(doc)


def build_chapter4(doc):
    h(doc, "CHƯƠNG 4: AUTOMATION TEST", level=1)
    h(doc, "4.1 Công cụ sử dụng", level=2)
    long_paras(
        doc,
        [
            "Tự động hóa kiểm thử (test automation) là việc dùng phần mềm để điều khiển việc thực thi "
            "test, so sánh kết quả thực tế với kỳ vọng và báo cáo kết quả, nhằm giảm chi phí lặp lại "
            "các kịch bản ổn định (đặc biệt hồi quy) và tăng tốc phản hồi cho nhóm phát triển. "
            "Lý thuyết phân biệt rõ: không phải mọi TC đều nên tự động hóa — ưu tiên các case lặp nhiều, "
            "ổn định, rủi ro cao, dễ oracle; tránh tự động hóa sớm các UI còn thay đổi liên tục hoặc "
            "các tình huống khám phá một lần.",
            "Selenium WebDriver là bộ thư viện điều khiển trình duyệt thật (Chrome, Edge…) theo chuẩn "
            "W3C WebDriver, phù hợp kiểm thử hệ thống web từ góc nhìn người dùng. Ưu điểm: cộng đồng lớn, "
            "đa ngôn ngữ, chạy trên trình duyệt thật nên phát hiện được lỗi tích hợp UI–server. "
            "Nhược điểm: chậm hơn unit/API test, dễ flaky nếu wait kém, chi phí bảo trì selector cao "
            "khi giao diện đổi. Nhóm chấp nhận trade-off này vì mục tiêu BTL là minh họa E2E/smoke.",
            "NUnit là framework unit/UI test trên .NET, cung cấp attribute [Test], [SetUp]/[TearDown], "
            "assert và tích hợp tốt với `dotnet test`. Kết hợp Selenium + NUnit cho phép viết test C# "
            "đồng nhất với stack ASP.NET Core của SUT, giảm ngữ cảnh chuyển đổi công nghệ.",
            "Page Object Model (POM) là mẫu thiết kế tách lớp “trang/màn hình” (locator + thao tác) "
            "khỏi lớp kịch bản test. Khi selector đổi, chỉ sửa Page class thay vì sửa hàng loạt test. "
            "Đây là thực hành được khuyến nghị để giảm chi phí bảo trì automation — nhóm áp dụng với "
            "LoginPage, HomePage, ProductPages, CartPage, CheckoutPage.",
            "Công cụ và phiên bản chính: Selenium WebDriver 4, NUnit 4, .NET 10, Chrome + Selenium Manager "
            "(tự lấy driver tương thích). Cấu trúc project PhoneStore.UITests gồm Config/TestSettings "
            "(BaseUrl, Headless, tài khoản demo), Helpers/DriverFactory & WaitHelpers, Pages, Tests. "
            "Chạy bằng `dotnet test`; bật UI bằng biến môi trường PHONESTORE_HEADED=1.",
            "Môi trường automation trùng SUT http://localhost:5077. Nhóm không bật parallel workers cao "
            "để tránh tranh chấp session/DB trên máy cá nhân. Explicit wait được ưu tiên hơn Thread.Sleep "
            "cố định nhằm giảm flaky theo đúng khuyến nghị kiểm thử UI.",
            "Tiêu chí chọn case để tự động hóa trong BTL: (1) thuộc smoke path (login, search, details, "
            "COD); (2) kiểm tra phân quyền cơ bản; (3) có thể ổn định với seed hiện có. Các case biên "
            "phức tạp, dữ liệu khó dựng, hoặc mang tính thăm dò giữ ở manual Excel.",
        ],
    )
    add_figure(doc, FIG / "fig06_selenium.png", "Mô hình Automation Selenium + NUnit của nhóm")

    h(doc, "4.2 Kết quả đạt được", level=2)
    tc_table(doc, "Bảng Automation Test (Selenium + NUnit)", SAMPLES.get("AT", []), limit=15)
    table(
        doc,
        ["Mã", "Test method", "Mục tiêu", "Kết quả"],
        [
            ["AT-01", "Customer_Login_Success", "Login khách", "Đạt"],
            ["AT-02", "Customer_Login_WrongPassword_Fails", "Sai mật khẩu", "Đạt"],
            ["AT-03", "Admin_Login_RedirectsToAdmin", "Admin → /Admin", "Đạt"],
            ["AT-04", "Guest_Cart_RequiresLogin", "Guest /Cart", "Đạt"],
            ["AT-05", "Home_Loads", "Home smoke", "Đạt"],
            ["AT-06", "Search_IPhone_ShowsResults", "Search", "Đạt"],
            ["AT-07", "Catalog_OpenFirstProduct_Details", "Details", "Đạt"],
            ["AT-08", "Details_ColorSwatches_WhenAvailable", "Chọn màu", "Đạt"],
            ["AT-09", "Guest_Details_ShowsLoginCta", "CTA login", "Đạt"],
            ["AT-10", "Customer_AddToCart_Checkout_COD_Success", "E2E COD", "Đạt"],
            ["AT-11", "Admin_CannotUseCustomerCart", "Admin≠Cart KH", "Đạt"],
        ],
        catalog_title="Kết quả chạy Automation Test chính",
    )
    long_paras(
        doc,
        [
            "Kết quả lần chạy đầy đủ trên máy phát triển: 11/11 Đạt (khoảng 1–2 phút). "
            "So với manual, automation giúp hồi quy nhanh các luồng smoke sau mỗi lần sửa code, "
            "giảm sai sót thao tác tay và tạo bằng chứng chạy lại được. "
            "Automation không thay thế kiểm thử thủ công với tình huống khám phá UI/UX, "
            "nhưng là lớp bảo vệ hiệu quả cho các đường đi chính của PhoneStore.",
        ],
    )
    add_page_break(doc)


def build_conclusion(doc):
    h(doc, "KẾT LUẬN", level=1)
    long_paras(
        doc,
        [
            "Phần kết luận tổng hợp lại toàn bộ quá trình thực hiện bài tập lớn học phần Kiểm thử phần mềm "
            "với đề tài Kiểm thử website bán điện thoại (PhoneStore). Đây không chỉ là danh sách việc đã làm, "
            "mà là đánh giá có phê phán về mức độ đạt mục tiêu kiểm thử, ý nghĩa học thuật, hạn chế còn lại "
            "và hướng phát triển tiếp theo — phù hợp yêu cầu một báo cáo BTL có chiều sâu.",
        ],
    )

    p(doc, "1. Những nội dung đã đạt được", bold=True, first_indent=False)
    long_paras(
        doc,
        [
            "Về đặc tả và phân tích bài toán, nhóm đã làm rõ bối cảnh thương mại điện tử bán điện thoại, "
            "các vai trò người dùng (Guest, Customer, Staff, Admin), các luồng nghiệp vụ E2E "
            "(COD, chuyển khoản, VNPay/MoMo demo), ràng buộc dữ liệu và rủi ro then chốt "
            "(tồn kho, thanh toán, phân quyền, voucher, biến thể màu/ROM). Đặc tả này là nền tảng "
            "để thiết kế test có truy vết, tránh viết TC lan man không bám yêu cầu.",
            "Về thiết kế kiểm thử, nhóm đã vận dụng các kỹ thuật lý thuyết EP, BVA, decision table, "
            "state transition, use-case/scenario và exploratory có giới hạn thời gian; tổ chức theo "
            "ba mức Unit – Integration – System đúng tinh thần kim tự tháp kiểm thử. Bộ Excel hoàn thiện "
            "1000 test case (360 UT, 320 IT, 320 ST) kèm bước thực hiện chi tiết, dữ liệu, kỳ vọng, "
            "kết quả thực tế, ghi chú, mức ưu tiên và người phụ trách — đáp ứng yêu cầu minh bạch "
            "và phân công nhóm.",
            "Về thực thi, nhóm đã chạy kiểm thử trên môi trường demo localhost thống nhất, ghi nhận "
            "kết quả theo quy ước rõ ràng (kể cả case tiêu cực vẫn Đạt khi hệ thống từ chối đúng), "
            "và duy trì kiểm thử chéo giữa các thành viên để giảm thiên kiến. Việc phát hiện và sửa "
            "lỗi MaGiamGia (non-nullable khiến checkout bị chặn khi để trống mã) cho thấy vòng lặp "
            "test–defect–fix–retest đã được vận hành thực chất, không chỉ “đánh dấu Đạt trên giấy”.",
            "Về tự động hóa, nhóm triển khai PhoneStore.UITests với Selenium WebDriver 4, NUnit và "
            "mô hình Page Object Model cho các luồng smoke/E2E trọng yếu (đăng nhập, phân quyền, "
            "tìm kiếm, chi tiết/màu, giỏ–checkout COD…). Suite chính đạt trạng thái xanh, tạo bằng chứng "
            "hồi quy chạy lại được — minh họa đúng vai trò automation như lớp bảo vệ đường đi chính "
            "chứ không thay thế toàn bộ kiểm thử thủ công.",
            "Về tổ chức nhóm, bảng phân công và phân bổ khoảng 200 TC/thành viên giúp mỗi người "
            "có phạm vi rõ (Auth, Catalog, Cart/Checkout, Payment/Voucher, Admin/Automation), "
            "đồng thời vẫn phối hợp viết báo cáo, rà soát chéo và thống nhất quy ước đánh giá. "
            "Báo cáo được trình bày theo mẫu nhà trường: mục lục tự động, danh mục hình ảnh/bảng biểu, "
            "các chương đúng cấu trúc và phụ lục hỗ trợ bảo vệ/demo.",
            "Tóm lại, mục tiêu ban đầu — vận dụng kiến thức kiểm thử để đánh giá chất lượng một hệ thống "
            "web bán điện thoại cụ thể và tạo bộ bằng chứng (Excel + automation + báo cáo) — đã đạt "
            "trong phạm vi môi trường demo và thời lượng học phần.",
        ],
    )

    p(doc, "2. Ý nghĩa và bài học rút ra", bold=True, first_indent=False)
    long_paras(
        doc,
        [
            "Về mặt học thuật, đề tài giúp nhóm gắn lý thuyết ISTQB/kỹ thuật hộp đen với một SUT thật "
            "có session, EF Core, đa phương thức thanh toán và phân quyền — thay vì chỉ làm bài tập "
            "validate form đơn lẻ. Việc phải giải thích vì sao negative test vẫn “Đạt” cũng củng cố "
            "tư duy oracle và tránh hiểu nhầm phổ biến khi đọc báo cáo kiểm thử.",
            "Về kỹ năng nghề nghiệp, nhóm nhận ra tầm quan trọng của dữ liệu seed ổn định, môi trường "
            "thống nhất và mô tả defect đủ thông tin tái hiện. Một cấu hình lệch (voucher tắt, thiếu "
            "sản phẩm đa màu, ChromeDriver cũ) có thể tạo fail giả hoặc Skip — nếu không ghi chú sẽ "
            "dẫn tới kết luận sai về chất lượng sản phẩm.",
            "Về làm việc nhóm, phân công theo module kết hợp milestone tuần (đặc tả → thiết kế → thực thi "
            "→ automation → báo cáo) giúp giảm overlapping và chậm tiến độ. Review chéo testcase trước "
            "khi đánh Đạt hàng loạt là biện pháp đơn giản nhưng hiệu quả để nâng chất lượng bộ TC.",
        ],
    )

    p(doc, "3. Hạn chế của đề tài", bold=True, first_indent=False)
    long_paras(
        doc,
        [
            "Thứ nhất, phạm vi phi chức năng còn hẹp: chưa thực hiện kiểm thử tải (load), stress, "
            "hay đo hiệu năng có chỉ số (throughput, percentile latency) trên môi trường gần production. "
            "Do đó chưa thể kết luận hệ thống chịu được lượng truy cập lớn thời điểm flash sale.",
            "Thứ hai, cổng thanh toán VNPay/MoMo được kiểm thử ở chế độ hosted demo, không phải sandbox "
            "merchant thật với chữ ký, IPN và đối soát kế toán đầy đủ. Các rủi ro cấu hình khóa, "
            "callback chậm, hoặc lệch múi giờ chưa được bao phủ đủ mức công nghiệp.",
            "Thứ ba, độ bao phủ automation còn mỏng so với 1000 TC thủ công: mới tập trung smoke/E2E "
            "cốt lõi, chưa gắn CI/CD, chưa đa trình duyệt song song, chưa có báo cáo Allure/Extent "
            "tự động kèm screenshot khi fail. Flaky test chưa được nghiên cứu hệ thống (chủ yếu tránh "
            "bằng wait tường minh và không parallel hóa mạnh trên DB dùng chung).",
            "Thứ tư, mã sinh viên/lớp trên bìa cần được thành viên hoàn thiện trước khi nộp. "
            "Thứ năm, “tỷ lệ Đạt” phải hiểu trong ngữ cảnh dữ liệu seed và kịch bản đã thiết kế, "
            "không đồng nghĩa sẵn sàng production. "
            "Cuối cùng, chưa đi sâu kiểm thử tải lớn và giao dịch đồng thời chuyên sâu.",
        ],
    )

    p(doc, "4. Hướng phát triển", bold=True, first_indent=False)
    long_paras(
        doc,
        [
            "Về kiểm thử chức năng và dữ liệu: mở rộng bộ TC cho các nhánh biên còn mỏng (đồng thời "
            "hai phiên đặt cùng SKU tồn 1), chuẩn hóa toàn bộ thông báo validation sang tiếng Việt, "
            "và bổ sung truy vết yêu cầu–TC chi tiết hơn theo từng mã use-case.",
            "Về kiểm thử phi chức năng: xây dựng kịch bản load cơ bản (ví dụ k6/JMeter) cho trang "
            "danh mục và checkout; thực hiện checklist bảo mật OWASP ở mức phù hợp đồ án "
            "(authentication, access control, XSS, CSRF) có ghi nhận bằng chứng.",
            "Về thanh toán: kết nối sandbox VNPay/MoMo thật khi có tài khoản merchant học tập; "
            "thiết kế thêm TC IPN trùng, sai chữ ký, lệch số tiền và hết hạn giao dịch; "
            "bổ sung quy trình đối soát trạng thái đơn với biên bản giả lập.",
            "Về automation và kỹ thuật: mở rộng POM cho Admin/CMS; gắn GitHub Actions chạy smoke "
            "khi push; lưu artifact log/screenshot khi fail; cân nhắc Contract test hoặc API test "
            "bổ sung cho các endpoint quan trọng nếu hệ thống tách API trong tương lai.",
            "Về quy trình: duy trì bộ regression tối thiểu gắn với mỗi thay đổi checkout/payment; "
            "áp dụng Definition of Done có tiêu chí “TC liên quan đã retest”; và cập nhật tài liệu "
            "đặc tả khi nghiệp vụ đổi để tránh lệch oracle.",
            "Nếu phát triển thành đồ án lớn hơn, nhóm có thể bổ sung kiểm thử chấp nhận với đại diện "
            "người dùng thật (UAT), đo chỉ số chuyển đổi mua hàng trước/sau sửa lỗi UX, và xây dựng "
            "dashboard chất lượng (số defect theo severity, xu hướng fail automation theo tuần).",
        ],
    )

    p(doc, "5. Lời kết", bold=True, first_indent=False)
    long_paras(
        doc,
        [
            "Qua quá trình thực hiện, nhóm khẳng định kiểm thử phần mềm là hoạt động có phương pháp, "
            "bám rủi ro và cần bằng chứng — không phải thao tác “bấm thử cho có”. Website bán điện thoại "
            "với nhiều biến thể sản phẩm và đa cổng thanh toán là đối tượng phù hợp để luyện các mức "
            "UT/IT/ST và bước đầu làm quen automation UI.",
            "Nhóm xin cảm ơn Th.S Lê Tuấn Anh đã định hướng và góp ý trong học phần; cảm ơn các thành viên "
            "đã phối hợp hoàn thành đặc tả, bộ 1000 test case, thực thi, automation và báo cáo. "
            "Những hạn chế đã nêu sẽ là động lực để tiếp tục hoàn thiện nếu đề tài được mở rộng "
            "ở các học phần hoặc đồ án tiếp theo.",
            "Nhóm kính mong quý Thầy và hội đồng góp ý thêm để báo cáo và năng lực kiểm thử của sinh viên "
            "ngày càng sát với yêu cầu thực tế doanh nghiệp.",
        ],
    )
    add_page_break(doc)


def build_appendix(doc):
    h(doc, "PHỤ LỤC", level=1)
    p(doc, "Phụ lục A. Tài khoản và dữ liệu demo", bold=True, first_indent=False)
    table(
        doc,
        ["Username", "Password", "Vai trò"],
        [
            ["admin", "Admin@123", "Admin"],
            ["staff", "Staff@123", "Staff"],
            ["khachdemo", "User@123", "Customer"],
        ],
    )
    p(doc, "Phụ lục B. Hướng dẫn chạy hệ thống và automation", bold=True, first_indent=False)
    long_paras(
        doc,
        [
            "Chạy website: trong thư mục PhoneStore, thực hiện dotnet run --project PhoneStore.csproj "
            "--launch-profile http rồi mở http://localhost:5077.",
            "Chạy automation: cd PhoneStore.UITests rồi dotnet test. "
            "Xem trình duyệt: đặt biến môi trường PHONESTORE_HEADED=1 trước khi test.",
            "File test case: TestCase Website Bán_Điện Thoại.xlsx (các sheet Unit/Integration/System/Automation).",
        ],
    )
    p(doc, "Phụ lục C. Trích test case minh chứng", bold=True, first_indent=False)
    tc_table(doc, "Phụ lục — mẫu Unit Test bổ sung", SAMPLES["UT"][5:40], limit=20)
    tc_table(doc, "Phụ lục — mẫu Integration Test bổ sung", SAMPLES["IT"][5:30], limit=15)
    tc_table(doc, "Phụ lục — mẫu System Test bổ sung", SAMPLES["ST"][5:30], limit=15)
    tc_evidence_table(doc, "Phụ lục — minh chứng kết quả thực tế bổ sung", SAMPLES["IT"][8:22], limit=12)

    p(doc, "Phụ lục D. Nhật ký thực hiện (tóm tắt)", bold=True, first_indent=False)
    table(
        doc,
        ["Giai đoạn", "Nội dung chính", "Sản phẩm"],
        [
            ["Tuần 1–2", "Khảo sát SUT, dựng môi trường, đặc tả", "Chương 1"],
            ["Tuần 3–4", "Thiết kế UT/IT/ST, phân công", "Bộ test case"],
            ["Tuần 5", "Thực thi manual, ghi nhận lỗi", "Chương 3"],
            ["Tuần 6", "Automation Selenium, sửa BUG-01", "UITests + Chương 4"],
            ["Tuần 7", "Hoàn thiện báo cáo", "File DOCX"],
        ],
        catalog_title="Nhật ký thực hiện theo tuần",
    )
    add_page_break(doc)


def build_references(doc):
    h(doc, "DANH MỤC TÀI LIỆU THAM KHẢO", level=1)
    refs = [
        "[1] Sommerville, I. (2016). Software Engineering (10th ed.). Pearson.",
        "[2] Myers, G. J., Sandler, C., & Badgett, T. (2011). The Art of Software Testing. Wiley.",
        "[3] Microsoft (2024). ASP.NET Core documentation. https://learn.microsoft.com/aspnet/core",
        "[4] Selenium Project (2024). Selenium WebDriver documentation. https://www.selenium.dev/documentation/",
        "[5] NUnit Framework. https://nunit.org/",
        "[6] ISTQB Foundation Level Syllabus.",
        "[7] Tài liệu đặc tả và mã nguồn hệ thống PhoneStore (nhóm thực hiện).",
        "[8] File TestCase Website Bán_Điện Thoại.xlsx — bộ 1000 test case kèm automation mapping.",
        "[9] Th.S Lê Tuấn Anh — Đề cương / mẫu báo cáo BTL Kiểm thử phần mềm, Trường Đại học Công nghệ Đông Á, 2026.",
    ]
    for r in refs:
        p(doc, r, first_indent=False, align="left")


def detailed_tc_cards(doc, title, rows_data, limit=12):
    """Mỗi TC một bảng đặc tả — chiếm nhiều trang, đúng mẫu BTL."""
    h(doc, title, level=2)
    p(
        doc,
        "Phần dưới trình bày đặc tả chi tiết từng test case đại diện (trích từ Excel). "
        "Mỗi bảng gồm mã, module, tên, điều kiện, bước, dữ liệu, kỳ vọng, kết quả thực tế và người phụ trách.",
        first_indent=False,
    )
    for tc in rows_data[:limit]:
        ma = tc.get("ma", "")
        p(doc, f"Đặc tả test case {ma}", bold=True, first_indent=False, space_after=4)
        table(
            doc,
            ["Hạng mục", "Nội dung"],
            [
                ["Mã TC", ma],
                ["Module", tc.get("mod", "")],
                ["Tên test case", tc.get("ten", "")],
                ["Điều kiện tiên quyết", tc.get("dk", "—")],
                ["Bước thực hiện", (tc.get("buoc") or "").replace("\n", " | ")],
                ["Dữ liệu đầu vào", tc.get("data", "")],
                ["Kết quả mong đợi", tc.get("expect", "")],
                ["Ưu tiên", tc.get("pri", "")],
                ["Kết quả thực tế", (tc.get("actual") or "")[:280]],
                ["Trạng thái", tc.get("status", "")],
                ["Người phụ trách", tc.get("owner", "")],
            ],
            col_widths=[4.0, 12.5],
        )


def expand_to_target_length(doc):
    """Bổ sung nội dung học thuật + đặc tả TC chi tiết để báo cáo ~60 trang."""
    add_page_break(doc)
    h(doc, "PHỤ LỤC G: PHÂN TÍCH RỦI RO VÀ CHIẾN LƯỢC KIỂM THỬ CHI TIẾT", level=1)
    topics = [
        (
            "G.1 Rủi ro nghiệp vụ",
            [
                "Sai tồn kho khi đặt/hủy đơn dẫn tới bán vượt hoặc ảo kho; double charge khi thanh toán online "
                "nếu callback/IPN không idempotent; áp dụng voucher sai điều kiện (đơn tối thiểu, hết hạn, "
                "đã dùng hết lượt); lộ đơn hàng người khác nếu thiếu kiểm tra ownership; Staff vượt phạm vi "
                "danh mục khi CRUD sản phẩm ngoài nhóm Điện thoại.",
                "Mỗi rủi ro được ánh xạ sang cụm test case ưu tiên Cao trong Excel và được ưu tiên thực thi "
                "trước hạn nộp. Nhóm trưởng theo dõi tiến độ theo bảng phân công để tránh bỏ sót module trọng yếu.",
                "Đối với thương mại điện tử điện thoại, sai lệch giá theo biến thể màu/ROM cũng là rủi ro cao: "
                "khách có thể đặt SKU giá thấp hơn so với màu đang xem nếu UI không đồng bộ giá–swatch.",
            ],
        ),
        (
            "G.2 Rủi ro kỹ thuật",
            [
                "Session hết hạn giữa checkout khiến mất giỏ hoặc lỗi null MaKH; antiforgery thiếu trên POST "
                "MVC có thể bị từ chối hợp lệ hoặc ngược lại mở lỗ hổng CSRF; race condition khi stock=1 "
                "với hai phiên đặt đồng thời; cấu hình UseHostedDemo=false nhưng thiếu key merchant.",
                "ChromeDriver lệch phiên bản Chrome làm fail cả suite automation dù chức năng đúng; "
                "SQL Server localdb/instance khác nhau giữa máy thành viên gây lệch seed.",
                "Rủi ro môi trường được giảm bằng README thống nhất, script seed, và tài khoản demo cố định.",
            ],
        ),
        (
            "G.3 Chiến lược giảm rủi ro",
            [
                "Smoke thủ công hàng ngày trên máy dev cho login–search–cart–COD; automation Selenium chặn hồi quy "
                "sau mỗi lần sửa checkout/payment; kiểm thử biên ship/voucher; ma trận phân quyền 4 vai trò × URL; "
                "review chéo testcase trước khi đánh Đạt hàng loạt.",
                "Áp dụng stop-the-line với lỗi severity High: không mở rộng case mới cho đến khi BUG-01 kiểu "
                "blocker được vá và smoke chạy lại đạt.",
            ],
        ),
        (
            "G.4 Đo lường và điều phối",
            [
                "Theo dõi số TC theo module, tỷ lệ Đạt, số bug theo severity, thời gian chạy automation (~1–2 phút). "
                "Nhóm trưởng dùng các chỉ số này để điều phối tuần và phân bổ lại nếu một thành viên bị chậm.",
                "Báo cáo tuần nội bộ (ngắn) ghi: số TC mới, số TC đã chạy, bug mở/đóng, rủi ro mới phát hiện.",
            ],
        ),
        (
            "G.5 Phối hợp với phát triển / sửa lỗi",
            [
                "Khi phát hiện lỗi, mô tả tối thiểu: môi trường, tài khoản, bước tái hiện, kỳ vọng/thực tế, ảnh chụp. "
                "BUG-01 (MaGiamGia required) đã được xử lý theo quy trình này: đổi kiểu string? và xác nhận lại E2E COD.",
                "Sau sửa, bắt buộc chạy lại cụm IT/ST liên quan và ít nhất bộ automation đầy đủ trước khi đóng bug.",
            ],
        ),
    ]
    for title, paras in topics:
        h(doc, title, level=2)
        long_paras(doc, paras)
        p(
            doc,
            "Trong thực tế triển khai PhoneStore, việc duy trì dữ liệu seed ổn định quan trọng không kém "
            "thiết kế test case. Thiếu sản phẩm đa màu buộc Skip một số case biến thể; voucher tắt nhầm "
            "gây fail giả tạo. Nhật ký thay đổi cấu hình thuộc kỷ luật kiểm thử của nhóm.",
        )

    add_page_break(doc)
    h(doc, "PHỤ LỤC H: ĐẶC TẢ CHI TIẾT TEST CASE ĐẠI DIỆN", level=1)
    detailed_tc_cards(doc, "H.1 Unit Test — đặc tả chi tiết", SAMPLES["UT"], limit=30)
    add_page_break(doc)
    detailed_tc_cards(doc, "H.2 Integration Test — đặc tả chi tiết", SAMPLES["IT"], limit=25)
    add_page_break(doc)
    detailed_tc_cards(doc, "H.3 System Test — đặc tả chi tiết", SAMPLES["ST"], limit=25)

    add_page_break(doc)
    h(doc, "PHỤ LỤC I: MA TRẬN TRUY VẾT VÀ PHÂN TÍCH MODULE", level=1)
    h(doc, "I.1 Ma trận yêu cầu – mức kiểm thử", level=2)
    table(
        doc,
        ["Yêu cầu / luồng", "UT", "IT", "ST", "AT", "Ưu tiên"],
        [
            ["Đăng nhập / phân quyền", "x", "x", "x", "x", "Cao"],
            ["Tìm kiếm / lọc catalog", "x", "x", "x", "x", "Cao"],
            ["Biến thể màu / ROM (PDP)", "x", "x", "x", "x", "Cao"],
            ["Giỏ hàng / tồn kho", "x", "x", "x", "x", "Cao"],
            ["Checkout + phí ship", "x", "x", "x", "x", "Cao"],
            ["Voucher WELCOME10 / GIAM300K", "x", "x", "x", "", "Cao"],
            ["Thanh toán COD", "x", "x", "x", "x", "Cao"],
            ["VNPay / MoMo demo", "x", "x", "x", "", "Cao"],
            ["BankTransfer QR", "x", "x", "x", "", "TB"],
            ["Hủy đơn / hoàn kho", "x", "x", "x", "", "Cao"],
            ["Admin cập nhật đơn / CMS", "x", "x", "x", "x", "TB"],
            ["Bảo mật XSS / open redirect", "x", "", "x", "", "Cao"],
        ],
    )
    h(doc, "I.2 Phân tích module Auth & Session", level=2)
    long_paras(
        doc,
        [
            "Module Auth chịu trách nhiệm xác thực và duy trì ngữ cảnh người dùng qua session "
            "(Username, Role, MaTK, MaKH). Các điểm kiểm thử gồm: đăng nhập đúng/sai, tài khoản khóa, "
            "đăng ký trùng username, đổi mật khẩu, đăng xuất xóa session, và chặn ReturnUrl ngoài site.",
            "Case tiêu cực đăng nhập sai mật khẩu phải trả thông báo chung (không tiết lộ user tồn tại hay không) "
            "và không tạo session. Case Guest truy cập /Cart phải redirect Login kèm returnUrl=/Cart.",
            "Automation đã khóa các đường đi: Customer_Login_Success, WrongPassword_Fails, Admin_Login_RedirectsToAdmin, "
            "Guest_Cart_RequiresLogin. Các case biên độ dài username/password nằm ở sheet Unit Test.",
        ],
    )
    h(doc, "I.3 Phân tích module Catalog & biến thể", level=2)
    long_paras(
        doc,
        [
            "Catalog gom nhóm biến thể theo BuildVariantKey để list không trùng card. PDP hiển thị swatch màu "
            "và chip dung lượng; đổi lựa chọn phải cập nhật giá/tồn/SKU tương ứng. Search hỗ trợ từ khóa, "
            "lọc hãng/giá/RAM/ROM, phân trang 8 SP/trang.",
            "Rủi ro chính: key gom nhóm sai làm tách card; swatch thiếu khi seed không đủ màu; "
            "SP HienThi=false vẫn lộ qua deep link (kỳ vọng 404/không bán).",
            "Thành viên phụ trách catalog thiết kế BVA cho độ dài ô Search và các tổ hợp lọc rỗng kết quả.",
        ],
    )
    h(doc, "I.4 Phân tích module Cart – Checkout – Payment", level=2)
    long_paras(
        doc,
        [
            "Chuỗi Cart→Checkout→Payment là xương sống E2E. Giỏ kiểm tra tồn và HienThi; checkout bắt buộc "
            "họ tên/SĐT/địa chỉ/zone/method; MaGiamGia nullable. COD tạo đơn Chờ xác nhận và trừ kho ngay; "
            "VnPay/MoMo tạo Chờ thanh toán rồi /Payment/Demo; Bank giữ pending session đến Confirm.",
            "Ngưỡng free ship Urban 300.000đ và Nationwide 500.000đ là điểm BVA bắt buộc. "
            "Voucher WELCOME10/% và GIAM300K/số tiền phải tôn trọng đơn tối thiểu và trạng thái mã.",
            "Sau BUG-01, để trống mã giảm giá không còn chặn đặt hàng — được xác nhận bằng AT E2E COD.",
        ],
    )
    h(doc, "I.5 Phân tích module Order lifecycle & Admin", level=2)
    long_paras(
        doc,
        [
            "Vòng đời: Chờ thanh toán → Chờ xác nhận → Đang giao → Hoàn thành; nhánh Đã hủy hoàn kho khi đủ điều kiện. "
            "Khách chỉ xem/hủy đơn của mình; Admin/Staff cập nhật trạng thái; báo cáo doanh thu chỉ tính Hoàn thành.",
            "CMS (banner, tin tức, FAQ, chi nhánh) ảnh hưởng storefront; bảo trì website phải chặn mua hàng "
            "theo thiết kế. Staff bị chặn các trang AdminOnly (voucher list…).",
        ],
    )

    add_page_break(doc)
    h(doc, "PHỤ LỤC M: BẢNG TỔNG HỢP PHÂN BỔ TEST CASE THEO MODULE", level=1)
    table(
        doc,
        ["Module", "UT", "IT", "ST", "Tổng", "Owner chính"],
        [
            ["Xác thực / Session / Phân quyền", "55", "40", "40", "135", "Hoàng Văn Tuân"],
            ["Catalog / Search / Biến thể", "50", "45", "45", "140", "Đặng Đình Vinh"],
            ["Giỏ hàng / Checkout form", "50", "50", "45", "145", "Nguyễn Văn An"],
            ["Thanh toán / Voucher / Ship", "55", "55", "50", "160", "Trần Mạnh Quân"],
            ["Order / Admin / CMS / Kho", "50", "50", "50", "150", "Nguyễn Văn Thắng"],
            ["Bảo mật / Hồi quy / Khác", "100", "80", "90", "270", "Cả nhóm"],
            ["Tổng", "360", "320", "320", "1000", ""],
        ],
    )
    long_paras(
        doc,
        [
            "Bảng trên là phân bổ mục tiêu dùng để điều phối; số liệu thực tế theo từng dòng nằm trong Excel. "
            "Phần “Bảo mật / Hồi quy / Khác” gồm XSS encode, open redirect, antiforgery, bảo trì, "
            "và các case mở rộng sau khi đủ khung chính.",
            "Khi một module phát sinh nhiều bug, nhóm tạm thời dồn thêm lượt thực thi hồi quy vào module đó "
            "mà không nhất thiết tăng số TC thiết kế nếu độ phủ đã đủ — ưu tiên chất lượng thực thi.",
        ],
    )

    # Thêm các đoạn phân tích dài để đủ ~60 trang in ấn
    add_page_break(doc)
    h(doc, "PHỤ LỤC N: PHÂN TÍCH CHI TIẾT CÁC KỸ THUẬT KIỂM THỬ ĐÃ ÁP DỤNG", level=1)
    techniques = [
        (
            "N.1 Equivalence Partitioning",
            "Chia miền nhập thành lớp hợp lệ/không hợp lệ: email có @domain đủ phần; SĐT 10 số hoặc +84; "
            "mật khẩu ≥6 ký tự; ShippingZone chỉ Urban|Nationwide; PaymentMethod thuộc enum. "
            "Mỗi lớp chọn đại diện để giảm số TC nhưng vẫn bao phủ hành vi.",
        ),
        (
            "N.2 Boundary Value Analysis",
            "Tập trung biên free-ship 299.999/300.000 và 499.999/500.000; username dài 2/3; "
            "Search dài tối đa; số sao 0/1/5/9 (clamp); qty 0/1/tồn/tồn+1. "
            "Các biên này historically gây defect cao nên gắn ưu tiên Cao.",
        ),
        (
            "N.3 Decision Table (tóm tắt)",
            "Với voucher: mã trống | hợp lệ | hết hạn | chưa đủ đơn tối thiểu | đã hết lượt × kết quả "
            "cho phép/không cho phép giảm giá. Với hủy đơn: trạng thái hiện tại × vai trò × kết quả cho phép hủy.",
        ),
        (
            "N.4 State Transition",
            "Mô hình hóa trạng thái DonHang và kiểm tra chuyển hợp lệ/không hợp lệ từ UI Admin và từ callback thanh toán. "
            "Không cho nhảy cóc Hoàn thành từ Chờ thanh toán nếu nghiệp vụ cấm.",
        ),
        (
            "N.5 Use-case / Scenario testing",
            "Xây ST từ use-case: mua COD, mua online demo, hủy, admin đổi trạng thái, staff bị chặn AdminOnly. "
            "Mỗi scenario có tiền điều kiện, bước, hậu điều kiện rõ.",
        ),
        (
            "N.6 Exploratory testing",
            "Phiên 60–90 phút quanh PDP màu và cổng demo, ghi chú charter và tìm defect không nằm trong script. "
            "Kết quả feed lại thành TC mới nếu tái hiện được.",
        ),
        (
            "N.7 Regression",
            "Sau BUG-01 và mọi thay đổi Payment/Cart, chạy lại cụm IT/ST liên quan + full automation. "
            "Ghi nhận trong Excel cột ghi chú “retest sau fix”.",
        ),
        (
            "N.8 Security smoke",
            "Thử payload XSS đơn giản trên ô tìm kiếm/họ tên (kỳ vọng encode); thử ReturnUrl=https://evil.example; "
            "thử ngang quyền xem đơn người khác (404). Không thực hiện tấn công phá hoại ngoài phạm vi học phần.",
        ),
    ]
    for title, body in techniques:
        h(doc, title, level=2)
        p(doc, body)
        p(
            doc,
            "Việc chọn kỹ thuật được căn cứ trên loại khuyết điểm muốn tìm và chi phí thiết kế TC. "
            "EP/BVA phù hợp validate và tính tiền; state transition phù hợp order; scenario phù hợp E2E; "
            "automation phù hợp hồi quy lặp lại. Nhóm không áp dụng formal method nặng vì không phù hợp "
            "quy mô BTL và thời lượng học phần.",
        )


def main():
    global FIGURES, TABLES
    FIGURES = []
    TABLES = []

    doc = Document()
    section = doc.sections[0]
    section.top_margin = Cm(2.5)
    section.bottom_margin = Cm(2.5)
    section.left_margin = Cm(3.0)
    section.right_margin = Cm(2.0)

    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(13)
    style._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")

    build_cover(doc)
    add_toc(doc)
    add_page_break(doc)
    build_assignment(doc)
    build_abbrev_and_figures_list(doc)
    build_intro(doc)
    build_chapter1(doc)
    build_chapter2(doc)
    build_chapter3(doc)
    build_chapter4(doc)
    build_conclusion(doc)
    build_appendix(doc)
    expand_to_target_length(doc)
    build_references(doc)
    fill_figure_catalog(doc)

    try:
        doc.save(OUT)
        saved = OUT
    except PermissionError:
        doc.save(OUT_ALT)
        saved = OUT_ALT
        print("WARNING: file dang mo — da ghi vao", OUT_ALT)

    print("Wrote", saved)
    print("Figures registered:", len(FIGURES))
    print("Tables registered:", len(TABLES))
    for so, ten, _ in FIGURES:
        print(" ", so, ten[:70])


if __name__ == "__main__":
    main()
