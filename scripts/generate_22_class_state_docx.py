# -*- coding: utf-8 -*-
"""Word: 2.2 Biểu đồ lớp & Biểu đồ trạng thái — mô tả chi tiết."""

from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

OUT_DOCS = Path(__file__).resolve().parents[1] / "docs" / "2.2_Bieu_do_lop_va_trang_thai_PhoneStore.docx"
OUT_ROOT = Path(__file__).resolve().parents[2] / "2.2_Bieu_do_lop_va_trang_thai_PhoneStore.docx"
_CH = 2
_n = 0
_fig = 0


def _tbl(title):
    global _n
    _n += 1
    return f"Bảng {_CH}.{_n}. {title}"


def _fig_cap(title):
    global _fig
    _fig += 1
    return f"Hình {_CH}.{_fig}. {title}"


def _font(r, bold=False, size=13):
    r.font.name = "Times New Roman"
    r._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    r.font.size = Pt(size)
    r.bold = bold


def build():
    global _n, _fig
    _n = _fig = 0
    doc = Document()
    s = doc.styles["Normal"]
    s.font.name = "Times New Roman"
    s.font.size = Pt(13)
    s.paragraph_format.line_spacing = 1.15
    s.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")

    def h(text, lv=2):
        hd = doc.add_heading(text, level=lv)
        for r in hd.runs:
            _font(r)
            r.font.color.rgb = RGBColor(0, 0, 0)

    def p(text, bold=False):
        pr = doc.add_paragraph()
        _font(pr.add_run(text), bold=bold)

    def cap(text, center=True):
        pr = doc.add_paragraph()
        if center:
            pr.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pr.paragraph_format.space_before = Pt(8)
        _font(pr.add_run(text), bold=True, size=12)

    def tbl(headers, rows, title):
        cap(_tbl(title))
        t = doc.add_table(rows=1 + len(rows), cols=len(headers))
        t.style = "Table Grid"
        for i, hd in enumerate(headers):
            t.rows[0].cells[i].text = hd
            for pr in t.rows[0].cells[i].paragraphs:
                for r in pr.runs:
                    _font(r, bold=True, size=12)
        for ri, row in enumerate(rows):
            for ci, v in enumerate(row):
                t.rows[ri + 1].cells[ci].text = v
                for pr in t.rows[ri + 1].cells[ci].paragraphs:
                    for r in pr.runs:
                        _font(r, size=12)
        doc.add_paragraph()

    def bullets(items):
        for it in items:
            pr = doc.add_paragraph(it, style="List Bullet")
            for r in pr.runs:
                _font(r)

    # Title
    t = doc.add_paragraph()
    t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _font(t.add_run("2.2 BIỂU ĐỒ LỚP VÀ BIỂU ĐỒ TRẠNG THÁI"), bold=True, size=16)
    p("Phần này trình bày mô hình cấu trúc dữ liệu (biểu đồ lớp/ERD), kiến trúc phân lớp "
      "và các biểu đồ trạng thái mô tả vòng đời đối tượng nghiệp vụ trong hệ thống PhoneStore. "
      "File PlantUML và ảnh PNG nằm tại thư mục docs/plantuml/.")

    # 2.2.1 Class
    h("2.2.1. Biểu đồ lớp")
    h("2.2.1.1. Mục đích và ký hiệu", 3)
    bullets([
        "Biểu đồ lớp (Class Diagram) mô tả các lớp/thực thể, thuộc tính, quan hệ (association, aggregation).",
        "Ký hiệu <<entity>>: lớp ánh xạ bảng SQL Server qua Entity Framework Core.",
        "Quan hệ 1—n: một khách hàng có nhiều đơn hàng; một đơn có nhiều chi tiết.",
        "PK: khóa chính; FK: khóa ngoại.",
    ])

    h("2.2.1.2. Biểu đồ lớp ERD tổng quan", 3)
    cap(_fig_cap("Biểu đồ lớp (ERD) tổng quan — các thực thể chính"))
    p("File nguồn: docs/plantuml/08-class-erd-tong-quan.puml")
    p("Ảnh: docs/plantuml/output/PhoneStore_Class_ERD_TongQuan.png")
    p("Biểu đồ nhóm bốn package:")
    bullets([
        "Người dùng & phân quyền: TaiKhoan, KhachHang, NhanVien — một tài khoản đăng nhập gắn tối đa một hồ sơ khách hoặc nhân viên.",
        "Danh mục & sản phẩm: DanhMuc, HangSanXuat, SanPham, DanhGia — sản phẩm thuộc một danh mục và một hãng; khách đánh giá sản phẩm.",
        "Mua hàng: GioHang, DonHang, ChiTietDonHang, MaGiamGia, YeuCauThuCu — lõi nghiệp vụ TMĐT.",
        "CMS & vận hành: CauHinhSite, BannerQC, ChiNhanh, FAQ, TinNhanLienHe, BaiViet, TapTinMedia.",
    ])
    tbl(
        ["Thực thể", "Bảng SQL", "Vai trò chính"],
        [
            ["TaiKhoan", "TaiKhoan", "Đăng nhập; Role: Customer/Staff/Admin"],
            ["SanPham", "SanPham", "Catalog, giá, tồn kho, thông số kỹ thuật"],
            ["DonHang", "DonHang", "Đơn mua; trạng thái vận hành"],
            ["ChiTietDonHang", "ChiTietDonHang", "Dòng SP trong đơn; DonGia snapshot"],
            ["MaGiamGia", "MaGiamGia", "Voucher % hoặc VND"],
            ["BannerQC", "BannerQC", "Quảng cáo HOME_TOP, HOME_SUB, CATEGORY"],
        ],
        title="Tóm tắt các thực thể trọng yếu trên ERD",
    )

    h("2.2.1.3. Biểu đồ lớp kiến trúc phân lớp", 3)
    cap(_fig_cap("Biểu đồ lớp — kiến trúc MVC 3 lớp"))
    p("File: docs/plantuml/09-class-kien-truc-lop.puml")
    p("Mô tả luồng phụ thuộc: Controller → BLL → DAL → PhoneStoreDbContext → SQL Server.")
    tbl(
        ["Lớp", "Thành phần tiêu biểu", "Trách nhiệm"],
        [
            ["Presentation", "HomeController, ProductController, OrderController, AdminController", "Nhận HTTP, gọi BLL, trả View"],
            ["BLL", "ProductBLL, OrderBLL, CartBLL, UserBLL, VoucherBLL", "Nghiệp vụ, validate, orchestration"],
            ["DAL", "ProductDAL, OrderDAL, *DAL + DbContext", "Truy vấn EF Core, transaction"],
            ["Models", "Entities, ViewModels, DTOs", "Cấu trúc dữ liệu"],
        ],
        title="Phân lớp kiến trúc PhoneStore",
    )
    p("Ví dụ: OrderController.Checkout() gọi OrderBLL.CreateOrder() → OrderDAL tạo DonHang, "
      "ChiTietDonHang, trừ SoLuong trong transaction.")

    # 2.2.2 State
    h("2.2.2. Biểu đồ trạng thái")
    h("2.2.2.1. Khái niệm", 3)
    p("Biểu đồ trạng thái (State Diagram) mô tả các trạng thái của một đối tượng và "
      "sự kiện/chuyển đổi giữa các trạng thái. Trong PhoneStore, trường TrangThai (string) "
      "hoặc TrangThai (bool) điều khiển hành vi hệ thống.")

    h("2.2.2.2. Trạng thái đơn hàng (DonHang)", 3)
    cap(_fig_cap("Biểu đồ trạng thái — Đơn hàng"))
    p("File: docs/plantuml/11-state-don-hang.puml")
    tbl(
        ["Trạng thái", "Mô tả", "Hành động hệ thống"],
        [
            ["Chờ xác nhận", "Đơn vừa tạo (online/quầy)", "Đã trừ tồn kho; có thể hủy/sửa"],
            ["Đang giao", "Đã xác nhận, đang vận chuyển", "Admin cập nhật từ Dashboard"],
            ["Hoàn thành", "Giao xong / thanh toán xong", "Tính vào báo cáo doanh thu"],
            ["Đã hủy", "Hủy bởi khách hoặc admin", "Hoàn kho nếu từ Chờ/Đang giao"],
        ],
        title="Các trạng thái đơn hàng",
    )
    tbl(
        ["Chuyển đổi", "Tác nhân", "Ghi chú"],
        [
            ["→ Chờ xác nhận", "Hệ thống", "CreateOrder / StaffOrderCreate"],
            ["Chờ → Đang giao", "Admin/Staff", "OrderStatus"],
            ["Đang giao → Hoàn thành", "Admin/Staff", "OrderStatus"],
            ["Chờ → Đã hủy", "Khách", "CancelMyOrder — chỉ khi Chờ"],
            ["Chờ/Đang giao → Đã hủy", "Admin", "Hoàn kho + hoàn lượt voucher"],
        ],
        title="Chuyển đổi trạng thái đơn hàng",
    )

    h("2.2.2.3. Trạng thái thu cũ đổi mới (YeuCauThuCu)", 3)
    cap(_fig_cap("Biểu đồ trạng thái — Thu cũ đổi mới"))
    p("File: docs/plantuml/12-state-thu-cu.puml")
    tbl(
        ["Trạng thái", "Ý nghĩa"],
        [
            ["Chờ xác nhận", "Khách vừa gửi; có GiaUocTinhTam"],
            ["Đã duyệt", "Admin nhập GiaThuXacNhan"],
            ["Từ chối", "Admin từ chối kèm ghi chú"],
        ],
        title="Trạng thái yêu cầu thu cũ",
    )

    h("2.2.2.4. Trạng thái CMS (liên hệ, banner, bài viết)", 3)
    cap(_fig_cap("Biểu đồ trạng thái — CMS"))
    p("File: docs/plantuml/13-state-lien-he-banner-baiviet.puml")
    tbl(
        ["Đối tượng", "Trạng thái", "Ghi chú"],
        [
            ["TinNhanLienHe", "Chưa đọc → Đang xử lý → Đã xử lý", "Form Contact"],
            ["BannerQC", "Nháp → Đang chạy → Tắt", "Hiển thị khi Đang chạy + có ảnh + trong ngày"],
            ["BaiViet", "Nháp → Đăng", "TinTuc chỉ hiện bài Đăng"],
        ],
        title="Trạng thái đối tượng CMS",
    )

    h("2.2.2.5. Trạng thái bổ sung (tài khoản & checkout online)", 3)
    cap(_fig_cap("Biểu đồ trạng thái — Tài khoản và phiên thanh toán online"))
    p("File: docs/plantuml/14-state-tai-khoan-gio.puml")
    bullets([
        "TaiKhoan.TrangThai (bool): true = hoạt động; false = khóa — Admin UserToggle.",
        "Phiên PendingCheckout: giữ thông tin checkout trong Session trước khi tạo DonHang (PTTT online).",
    ])

    h("2.2.3. Danh mục file PlantUML (mục 2.2)", 2)
    tbl(
        ["STT", "File .puml", "Loại", "Nội dung"],
        [
            ["1", "08-class-erd-tong-quan.puml", "Class/ERD", "Thực thể & quan hệ DB"],
            ["2", "09-class-kien-truc-lop.puml", "Class", "MVC + BLL + DAL"],
            ["3", "11-state-don-hang.puml", "State", "Vòng đời đơn hàng"],
            ["4", "12-state-thu-cu.puml", "State", "Vòng đời thu cũ"],
            ["5", "13-state-lien-he-banner-baiviet.puml", "State", "CMS"],
            ["6", "14-state-tai-khoan-gio.puml", "State", "Tài khoản & pending checkout"],
        ],
        title="Danh mục biểu đồ PlantUML mục 2.2",
    )

    h("2.2.4. Hướng dẫn render và chèn báo cáo", 2)
    bullets([
        "Render PNG: cd docs/plantuml && java -jar plantuml.jar -tpng -o output 08*.puml 09*.puml 11*.puml 12*.puml 13*.puml 14*.puml",
        "Chèn ảnh từ output/ vào Word; chú thích theo Hình 2.x (đồng bộ với báo cáo chính).",
        "Sửa sơ đồ: chỉnh file .puml rồi render lại.",
    ])

    p(f"Tài liệu gồm {_n} bảng và {_fig} hình (chú thích mẫu).")

    OUT_DOCS.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT_DOCS)
    try:
        doc.save(OUT_ROOT)
        root = OUT_ROOT
    except PermissionError:
        root = OUT_ROOT.parent / f"{OUT_ROOT.stem}_moi.docx"
        doc.save(root)
    print(f"Word: {OUT_DOCS}\n      {root}")


if __name__ == "__main__":
    build()
