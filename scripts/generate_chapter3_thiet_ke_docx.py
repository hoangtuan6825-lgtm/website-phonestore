# -*- coding: utf-8 -*-
"""Word: Chương 3 — Thiết kế hệ thống (3.1, 3.2, 3.3)."""

from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor

OUT_DOCS = Path(__file__).resolve().parents[1] / "docs" / "Chuong3_Thiet_ke_he_thong_PhoneStore.docx"
OUT_ROOT = Path(__file__).resolve().parents[2] / "Chuong3_Thiet_ke_he_thong_PhoneStore.docx"
_CH = 3
_n = 0
_f = 0


def _tbl(t):
    global _n
    _n += 1
    return f"Bảng {_CH}.{_n}. {t}"


def _fig(t):
    global _f
    _f += 1
    return f"Hình {_CH}.{_f}. {t}"


# (Tên bảng, mô tả, [(cột, kiểu, ràng buộc, mô tả)])
TABLES = [
    (
        "TaiKhoan",
        "Lưu tài khoản đăng nhập (Admin, Staff, Customer).",
        [
            ("MaTK", "INT", "PK, IDENTITY", "Khóa chính"),
            ("Username", "NVARCHAR(50)", "NOT NULL, UNIQUE", "Tên đăng nhập"),
            ("PasswordHash", "NVARCHAR(255)", "NOT NULL", "Mật khẩu hash BCrypt"),
            ("Role", "NVARCHAR(20)", "NOT NULL", "Customer | Staff | Admin"),
            ("TrangThai", "BIT", "NOT NULL, DEFAULT 1", "1=hoạt động, 0=khóa"),
            ("NgayTao", "DATETIME", "NOT NULL", "Ngày tạo (UTC)"),
        ],
    ),
    (
        "KhachHang",
        "Hồ sơ khách hàng, liên kết một tài khoản Customer.",
        [
            ("MaKH", "INT", "PK, IDENTITY", "Khóa chính"),
            ("HoTen", "NVARCHAR(100)", "NULL", "Họ tên"),
            ("SDT", "NVARCHAR(15)", "NULL", "Số điện thoại"),
            ("Email", "NVARCHAR(100)", "NULL", "Email"),
            ("DiaChi", "NVARCHAR(255)", "NULL", "Địa chỉ mặc định"),
            ("MaTK", "INT", "FK → TaiKhoan", "Tài khoản đăng nhập"),
        ],
    ),
    (
        "NhanVien",
        "Hồ sơ nhân viên bán hàng / vận hành.",
        [
            ("MaNV", "INT", "PK, IDENTITY", "Khóa chính"),
            ("HoTen", "NVARCHAR(100)", "NULL", "Họ tên"),
            ("SDT", "NVARCHAR(15)", "NULL", "Số điện thoại"),
            ("ChucVu", "NVARCHAR(50)", "NULL", "Chức vụ"),
            ("Luong", "DECIMAL(18,2)", "NULL", "Lương (tham khảo)"),
            ("MaTK", "INT", "FK → TaiKhoan", "Tài khoản Staff"),
        ],
    ),
    (
        "DanhMuc",
        "Danh mục sản phẩm (Điện thoại, Linh kiện…).",
        [
            ("MaDM", "INT", "PK, IDENTITY", "Khóa chính"),
            ("TenDM", "NVARCHAR(100)", "NULL", "Tên danh mục"),
        ],
    ),
    (
        "HangSanXuat",
        "Hãng sản xuất (Apple, Samsung, Xiaomi…).",
        [
            ("MaHang", "INT", "PK, IDENTITY", "Khóa chính"),
            ("TenHang", "NVARCHAR(100)", "NULL", "Tên hãng"),
            ("QuocGia", "NVARCHAR(100)", "NULL", "Quốc gia"),
        ],
    ),
    (
        "SanPham",
        "Sản phẩm / biến thể (ROM, RAM, màu); lõi catalog.",
        [
            ("MaSP", "INT", "PK, IDENTITY", "Khóa chính"),
            ("TenSP", "NVARCHAR(255)", "NULL", "Tên sản phẩm"),
            ("Gia", "DECIMAL(18,2)", "NOT NULL", "Giá bán"),
            ("GiaGoc", "DECIMAL(18,2)", "NULL", "Giá niêm yết (khuyến mãi)"),
            ("SoLuong", "INT", "NOT NULL", "Tồn kho"),
            ("RAM", "NVARCHAR(20)", "NULL", "Dung lượng RAM"),
            ("ROM", "NVARCHAR(20)", "NULL", "Bộ nhớ trong"),
            ("Pin", "NVARCHAR(50)", "NULL", "Dung lượng pin"),
            ("Camera", "NVARCHAR(255)", "NULL", "Thông số camera"),
            ("ManHinh", "NVARCHAR(100)", "NULL", "Kích thước/công nghệ màn hình"),
            ("CPU", "NVARCHAR(100)", "NULL", "Chip xử lý"),
            ("MauSac", "NVARCHAR(100)", "NULL", "Màu sắc"),
            ("Sku", "NVARCHAR(80)", "NULL", "Mã SKU"),
            ("HienThi", "BIT", "DEFAULT 1", "Hiển thị trên web"),
            ("HinhAnh", "NVARCHAR(255)", "NULL", "URL ảnh"),
            ("MoTa", "NVARCHAR(MAX)", "NULL", "Mô tả HTML"),
            ("MaDM", "INT", "FK → DanhMuc", "Danh mục"),
            ("MaHang", "INT", "FK → HangSanXuat", "Hãng"),
        ],
    ),
    (
        "GioHang",
        "Giỏ hàng theo khách (một SP một dòng, unique MaKH+MaSP).",
        [
            ("MaGH", "INT", "PK, IDENTITY", "Khóa chính"),
            ("MaKH", "INT", "FK → KhachHang", "Khách"),
            ("MaSP", "INT", "FK → SanPham", "Sản phẩm"),
            ("SoLuong", "INT", "NOT NULL", "Số lượng"),
        ],
    ),
    (
        "DonHang",
        "Đơn hàng — trạng thái vận hành và thanh toán.",
        [
            ("MaDH", "INT", "PK, IDENTITY", "Khóa chính"),
            ("MaKH", "INT", "FK → KhachHang", "Khách đặt"),
            ("NgayDat", "DATETIME", "NOT NULL", "Thời điểm đặt"),
            ("TongTien", "DECIMAL(18,2)", "NOT NULL", "Tổng thanh toán"),
            ("PhiVanChuyen", "DECIMAL(18,2)", "NOT NULL", "Phí ship"),
            ("PhuongThucThanhToan", "NVARCHAR(50)", "NOT NULL", "COD | BankTransfer | EWallet"),
            ("TrangThai", "NVARCHAR(50)", "NOT NULL", "Chờ xác nhận | Đang giao | Hoàn thành | Đã hủy"),
            ("HoTenNhan", "NVARCHAR(100)", "NULL", "Người nhận"),
            ("DiaChiNhan", "NVARCHAR(255)", "NULL", "Địa chỉ giao"),
            ("SDTNhan", "NVARCHAR(15)", "NULL", "SĐT nhận"),
            ("GhiChu", "NVARCHAR(500)", "NULL", "Ghi chú"),
            ("MaGG", "INT", "FK → MaGiamGia, NULL", "Voucher áp dụng"),
            ("TienGiamGia", "DECIMAL(18,2)", "NOT NULL", "Số tiền giảm"),
            ("MaCodeGiamGia", "NVARCHAR(40)", "NULL", "Snapshot mã voucher"),
        ],
    ),
    (
        "ChiTietDonHang",
        "Chi tiết từng dòng sản phẩm trong đơn.",
        [
            ("MaCTDH", "INT", "PK, IDENTITY", "Khóa chính"),
            ("MaDH", "INT", "FK → DonHang", "Đơn hàng"),
            ("MaSP", "INT", "FK → SanPham", "Sản phẩm"),
            ("SoLuong", "INT", "NOT NULL", "Số lượng"),
            ("DonGia", "DECIMAL(18,2)", "NOT NULL", "Đơn giá tại thời điểm mua"),
        ],
    ),
    (
        "MaGiamGia",
        "Mã giảm giá / voucher.",
        [
            ("MaGG", "INT", "PK, IDENTITY", "Khóa chính"),
            ("MaCode", "NVARCHAR(40)", "NOT NULL, UNIQUE", "Mã nhập khi checkout"),
            ("LaPhanTram", "BIT", "NOT NULL", "1=% ; 0=số tiền VND"),
            ("GiaTri", "DECIMAL(18,2)", "NOT NULL", "Giá trị giảm"),
            ("DonToiThieu", "DECIMAL(18,2)", "NOT NULL", "Đơn tối thiểu"),
            ("NgayBatDauUtc", "DATETIME", "NOT NULL", "Bắt đầu hiệu lực"),
            ("NgayKetThucUtc", "DATETIME", "NOT NULL", "Kết thúc"),
            ("SoLanToiDa", "INT", "NULL", "Giới hạn lượt dùng"),
            ("SoLanDaDung", "INT", "NOT NULL", "Đã sử dụng"),
            ("HoatDong", "BIT", "NOT NULL", "Bật/tắt"),
            ("GhiChu", "NVARCHAR(200)", "NULL", "Ghi chú nội bộ"),
        ],
    ),
    (
        "DanhGia",
        "Đánh giá sao sản phẩm.",
        [
            ("MaDG", "INT", "PK, IDENTITY", "Khóa chính"),
            ("MaKH", "INT", "FK → KhachHang", "Khách đánh giá"),
            ("MaSP", "INT", "FK → SanPham", "Sản phẩm"),
            ("SoSao", "INT", "NOT NULL", "1–5"),
            ("NoiDung", "NVARCHAR(500)", "NULL", "Nội dung"),
            ("NgayDG", "DATETIME", "NOT NULL", "Ngày đánh giá"),
        ],
    ),
    (
        "YeuCauThuCu",
        "Yêu cầu thu cũ đổi mới.",
        [
            ("MaYC", "INT", "PK, IDENTITY", "Khóa chính"),
            ("MaKH", "INT", "FK → KhachHang", "Khách gửi"),
            ("TenMayCu", "NVARCHAR(200)", "NOT NULL", "Model máy cũ"),
            ("HangMay", "NVARCHAR(40)", "NOT NULL", "Apple/Samsung/Khác"),
            ("TinhTrang", "NVARCHAR(40)", "NOT NULL", "Tốt | Trung bình | Kém"),
            ("MoTaThem", "NVARCHAR(MAX)", "NULL", "Mô tả thêm"),
            ("NgayGuiUtc", "DATETIME", "NOT NULL", "Ngày gửi"),
            ("TrangThai", "NVARCHAR(40)", "NOT NULL", "Chờ xác nhận | Đã duyệt | Từ chối"),
            ("GiaUocTinhTam", "DECIMAL(18,2)", "NOT NULL", "Giá ước tính"),
            ("GiaThuXacNhan", "DECIMAL(18,2)", "NULL", "Giá thu sau duyệt"),
            ("GhiChuAdmin", "NVARCHAR(500)", "NULL", "Ghi chú admin"),
            ("NgayXuLyUtc", "DATETIME", "NULL", "Ngày xử lý"),
        ],
    ),
    (
        "CauHinhSite",
        "Cấu hình website (singleton).",
        [
            ("MaCH", "INT", "PK, IDENTITY", "Khóa chính"),
            ("TenHienThi", "NVARCHAR(200)", "NOT NULL", "Tên shop"),
            ("Hotline", "NVARCHAR(40)", "NULL", "Hotline"),
            ("EmailLienHe", "NVARCHAR(200)", "NULL", "Email"),
            ("LogoUrl", "NVARCHAR(500)", "NULL", "URL logo"),
            ("CheDoBaoTri", "BIT", "NOT NULL", "Bật trang bảo trì"),
            ("ThongBaoBanner", "NVARCHAR(1000)", "NULL", "Dòng thông báo header"),
            ("NgayCapNhatUtc", "DATETIME", "NOT NULL", "Lần cập nhật cuối"),
        ],
    ),
    (
        "BannerQC",
        "Banner quảng cáo đa vị trí.",
        [
            ("MaBanner", "INT", "PK, IDENTITY", "Khóa chính"),
            ("ViTri", "NVARCHAR(40)", "NOT NULL", "HOME_TOP | HOME_SUB | CATEGORY"),
            ("TieuDe", "NVARCHAR(300)", "NOT NULL", "Tiêu đề quản trị"),
            ("TrangThai", "NVARCHAR(40)", "NOT NULL", "Đang chạy | Nháp | Tắt"),
            ("TuNgayUtc", "DATETIME", "NULL", "Ngày bắt đầu"),
            ("DenNgayUtc", "DATETIME", "NULL", "Ngày kết thúc"),
            ("UrlAnh", "NVARCHAR(500)", "NULL", "Đường dẫn ảnh"),
            ("UrlLienKet", "NVARCHAR(500)", "NULL", "Link khi click"),
            ("ThuTu", "INT", "NOT NULL", "Thứ tự hiển thị"),
        ],
    ),
    (
        "ChiNhanh",
        "Chi nhánh / cửa hàng.",
        [
            ("MaCN", "INT", "PK, IDENTITY", "Khóa chính"),
            ("MaChiNhanh", "NVARCHAR(40)", "NOT NULL, UNIQUE", "Mã chi nhánh"),
            ("TenChiNhanh", "NVARCHAR(200)", "NOT NULL", "Tên hiển thị"),
            ("KhuVuc", "NVARCHAR(120)", "NULL", "Khu vực"),
            ("HoatDong", "BIT", "NOT NULL", "Đang hoạt động"),
        ],
    ),
    (
        "FAQ",
        "Câu hỏi thường gặp (bảng FaqMuc).",
        [
            ("MaFAQ", "INT", "PK, IDENTITY", "Khóa chính"),
            ("CauHoi", "NVARCHAR(500)", "NOT NULL", "Câu hỏi"),
            ("TraLoi", "NVARCHAR(MAX)", "NOT NULL", "Câu trả lời"),
            ("HienThi", "BIT", "NOT NULL", "Hiển thị trên web"),
            ("ThuTu", "INT", "NOT NULL", "Thứ tự"),
        ],
    ),
    (
        "TinNhanLienHe",
        "Tin nhắn form liên hệ.",
        [
            ("MaTN", "INT", "PK, IDENTITY", "Khóa chính"),
            ("HoTen", "NVARCHAR(120)", "NOT NULL", "Người gửi"),
            ("Email", "NVARCHAR(200)", "NOT NULL", "Email"),
            ("TieuDe", "NVARCHAR(300)", "NOT NULL", "Chủ đề"),
            ("NoiDung", "NVARCHAR(MAX)", "NOT NULL", "Nội dung"),
            ("NgayGuiUtc", "DATETIME", "NOT NULL", "Ngày gửi"),
            ("TrangThai", "NVARCHAR(40)", "NOT NULL", "Chưa đọc | Đang xử lý | Đã xử lý"),
        ],
    ),
    (
        "DanhMucBaiViet",
        "Danh mục tin tức.",
        [
            ("MaDMBV", "INT", "PK, IDENTITY", "Khóa chính"),
            ("TenDanhMuc", "NVARCHAR(120)", "NOT NULL", "Tên danh mục"),
            ("Slug", "NVARCHAR(160)", "NULL, UNIQUE", "Slug URL"),
            ("ThuTu", "INT", "NOT NULL", "Thứ tự"),
        ],
    ),
    (
        "BaiViet",
        "Bài viết tin tức CMS.",
        [
            ("MaBV", "INT", "PK, IDENTITY", "Khóa chính"),
            ("MaDMBV", "INT", "FK → DanhMucBaiViet", "Danh mục"),
            ("TieuDe", "NVARCHAR(300)", "NOT NULL", "Tiêu đề"),
            ("Slug", "NVARCHAR(200)", "NOT NULL, UNIQUE", "Slug chi tiết"),
            ("TomTat", "NVARCHAR(500)", "NULL", "Tóm tắt"),
            ("NoiDung", "NVARCHAR(MAX)", "NOT NULL", "Nội dung HTML"),
            ("TrangThai", "NVARCHAR(40)", "NOT NULL", "Nháp | Đăng"),
            ("NgayTaoUtc", "DATETIME", "NOT NULL", "Ngày tạo"),
            ("NgayXuatBanUtc", "DATETIME", "NULL", "Ngày xuất bản"),
        ],
    ),
    (
        "TapTinMedia",
        "Thư viện file upload.",
        [
            ("MaTapTin", "INT", "PK, IDENTITY", "Khóa chính"),
            ("TenFile", "NVARCHAR(260)", "NOT NULL", "Tên file"),
            ("DuongDan", "NVARCHAR(1000)", "NOT NULL", "Đường dẫn web"),
            ("LoaiMime", "NVARCHAR(120)", "NULL", "MIME type"),
            ("KichThuocByte", "BIGINT", "NOT NULL", "Kích thước"),
            ("NgayTaiUtc", "DATETIME", "NOT NULL", "Ngày upload"),
        ],
    ),
]


def build():
    global _n, _f
    _n = _f = 0
    doc = Document()
    s = doc.styles["Normal"]
    s.font.name = "Times New Roman"
    s.font.size = Pt(13)
    s.paragraph_format.line_spacing = 1.15
    s.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")

    def h(text, lv=2):
        hd = doc.add_heading(text, level=lv)
        for r in hd.runs:
            r.font.name = "Times New Roman"
            r._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
            r.font.color.rgb = RGBColor(0, 0, 0)

    def p(text):
        pr = doc.add_paragraph()
        r = pr.add_run(text)
        r.font.name = "Times New Roman"
        r._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
        r.font.size = Pt(13)

    def cap(text):
        pr = doc.add_paragraph()
        pr.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = pr.add_run(text)
        r.font.name = "Times New Roman"
        r._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
        r.font.size = Pt(12)
        r.bold = True

    def table(headers, rows, title):
        cap(_tbl(title))
        t = doc.add_table(rows=1 + len(rows), cols=len(headers))
        t.style = "Table Grid"
        for i, hd in enumerate(headers):
            t.rows[0].cells[i].text = hd
        for ri, row in enumerate(rows):
            for ci, v in enumerate(row):
                t.rows[ri + 1].cells[ci].text = v
        doc.add_paragraph()

    # Title
    t = doc.add_paragraph()
    t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = t.add_run("CHƯƠNG 3. THIẾT KẾ HỆ THỐNG")
    r.bold = True
    r.font.size = Pt(16)
    r.font.name = "Times New Roman"

    # 3.1
    h("3.1. Kiến trúc hệ thống")
    p("PhoneStore được xây dựng theo mô hình **đa lớp (N-tier)** trên nền **ASP.NET Core MVC 9**, "
      "tách Presentation – Business Logic – Data Access, giao tiếp cơ sở dữ liệu qua **Entity Framework Core** "
      "với **Microsoft SQL Server**.")

    h("3.1.1. Mô hình phân lớp", 3)
    table(
        ["Lớp", "Thư mục / thành phần", "Trách nhiệm"],
        [
            ["Presentation", "Controllers/, Views/, wwwroot/", "Nhận HTTP, hiển thị Razor, session"],
            ["Business (BLL)", "BLL/", "Nghiệp vụ: đặt hàng, voucher, báo cáo"],
            ["Data (DAL)", "DAL/, Models/Entities/", "EF Core DbContext, truy vấn SQL"],
            ["Hạ tầng", "Infrastructure/, Services/", "Ship, payment demo, seed, middleware"],
        ],
        "Các lớp kiến trúc PhoneStore",
    )

    h("3.1.2. Luồng xử lý yêu cầu", 3)
    p("Yêu cầu HTTP → Routing → Middleware (Session, bảo trì) → Controller → BLL → DAL → SQL Server. "
      "Phản hồi: View (HTML) hoặc Redirect. Tài nguyên tĩnh (CSS, JS, ảnh) phục vụ từ wwwroot.")

    cap(_fig("Kiến trúc triển khai hệ thống PhoneStore"))
    p("File PlantUML: docs/plantuml/21-architecture-trien-khai.puml")
    p("Ảnh: docs/plantuml/output/PhoneStore_Architecture_Deployment.png")
    p("File bổ sung: 09-class-kien-truc-lop.puml (biểu đồ lớp phân lớp).")

    h("3.1.3. Công nghệ và triển khai", 3)
    table(
        ["Thành phần", "Công nghệ"],
        [
            ["Runtime", ".NET 9"],
            ["Web framework", "ASP.NET Core MVC"],
            ["ORM", "Entity Framework Core 9"],
            ["CSDL", "SQL Server / LocalDB (dev)"],
            ["UI framework", "Bootstrap 5, Razor"],
            ["Auth", "Session + BCrypt"],
            ["Migration", "EF Migrations + DbSeeder"],
        ],
        "Stack công nghệ",
    )

    # 3.2
    h("3.2. Thiết kế giao diện")
    h("3.2.1. Nguyên tắc thiết kế", 3)
    bullets_text = [
        "Màu chủ đạo đỏ PhoneStore **#d70018** — header, nút CTA, nhấn khuyến mãi.",
        "Nền trắng/xám nhạt cho nội dung; tương phản cao, dễ đọc.",
        "Responsive: Bootstrap grid (col-*, row) — mobile 2 cột SP, desktop 4 cột.",
        "Header dính (sticky): luôn truy cập tìm kiếm, giỏ, đăng nhập.",
        "Thẻ sản phẩm thống nhất (_ProductCard): ảnh, tên, giá, giá gốc gạch ngang.",
    ]
    for b in bullets_text:
        pr = doc.add_paragraph(b, style="List Bullet")
        for r in pr.runs:
            r.font.name = "Times New Roman"
            r.font.size = Pt(13)

    h("3.2.2. Bố cục cửa hàng (Storefront)", 3)
    cap(_fig("Bố cục giao diện cửa hàng PhoneStore"))
    p("File: docs/plantuml/23-ui-layout.puml")
    table(
        ["Vùng giao diện", "Mô tả", "View / file"],
        [
            ["Header đỏ", "Hotline, thông báo, logo, search, giỏ, account", "_Layout.cshtml"],
            ["Catalog strip", "Menu tab danh mục + panel SP", "_CatalogStripMenu.cshtml"],
            ["Trang chủ", "Hero, mini promo, flash sale, SP", "Home/Index + _HomeHeroMega"],
            ["Danh mục", "Banner, filter, lưới SP", "Product/Index"],
            ["Chi tiết SP", "Ảnh, thông số, biến thể, đánh giá", "Product/Details"],
            ["Giỏ / Checkout", "Bảng giỏ, form đặt hàng", "Cart/Index, Order/Checkout"],
            ["Footer", "Chính sách, tin tức", "_Layout footer"],
        ],
        "Các màn hình chính — Storefront",
    )

    h("3.2.3. Bố cục quản trị (Admin)", 3)
    table(
        ["Thành phần", "Mô tả"],
        [
            ["Sidebar trái", "Menu collapse: Dashboard, SP, đơn, CMS, báo cáo"],
            ["Topbar", "Tiêu đề trang, badge Admin/Staff, đăng xuất"],
            ["Nội dung", "Form CRUD, bảng danh sách, biểu đồ Dashboard"],
            ["Phân quyền UI", "Staff: menu thu gọn; Admin: full"],
        ],
        "Giao diện Admin Panel",
    )

    h("3.2.4. Kích thước ảnh khuyến nghị", 3)
    table(
        ["Loại", "Kích thước (px)", "Vị trí"],
        [
            ["Banner hero", "1920 × 640", "HOME_TOP"],
            ["Mini promo", "480 × 160", "HOME_SUB"],
            ["Banner danh mục", "1200 × 460", "CATEGORY"],
            ["Ảnh sản phẩm", "1000 × 1000", "SanPham.HinhAnh"],
        ],
        "Kích thước ảnh upload",
    )

    # 3.3
    h("3.3. Thiết kế cơ sở dữ liệu")
    p("Cơ sở dữ liệu **PhoneStoreDB** trên SQL Server gồm **20 bảng** chính, thiết kế chuẩn hóa "
      "mức 3NF cho nghiệp vụ bán hàng: tách danh mục/hãng, chi tiết đơn hàng, voucher, CMS.")

    h("3.3.1. Thiết kế sơ đồ thực thể (ERD)", 3)
    cap(_fig("Sơ đồ thực thể liên kết (ERD)"))
    p("File: docs/plantuml/22-erd-so-do-thuc-the.puml")
    p("Ảnh: docs/plantuml/output/PhoneStore_ERD_Chapter3.png")
    p("Các quan hệ chính:")
    bullets2 = [
        "TaiKhoan 1—0..1 KhachHang / NhanVien",
        "DanhMuc, HangSanXuat 1—n SanPham",
        "KhachHang 1—n GioHang, DonHang, DanhGia, YeuCauThuCu",
        "DonHang 1—n ChiTietDonHang; MaGiamGia 0..1—n DonHang",
        "DanhMucBaiViet 1—n BaiViet",
    ]
    for b in bullets2:
        pr = doc.add_paragraph(b, style="List Bullet")
        for r in pr.runs:
            r.font.name = "Times New Roman"

    table(
        ["Quan hệ", "Cardinality", "Ghi chú"],
        [
            ["KhachHang – DonHang", "1 : N", "Một khách nhiều đơn"],
            ["DonHang – ChiTietDonHang", "1 : N", "Một đơn nhiều dòng SP"],
            ["SanPham – ChiTietDonHang", "1 : N", "DonGia lưu snapshot"],
            ["KhachHang – GioHang", "1 : N", "Unique (MaKH, MaSP)"],
        ],
        "Tóm tắt quan hệ ERD",
    )

    h("3.3.2. Thiết kế chi tiết các bảng", 3)
    p(f"Hệ thống có {len(TABLES)} bảng. Dưới đây là đặc tả từng bảng (ánh xạ Entity Framework).")

    for tbl_name, desc, cols in TABLES:
        h(f"Bảng {tbl_name}", 4)
        p(desc)
        cap(_tbl(f"Cấu trúc bảng {tbl_name}"))
        t = doc.add_table(rows=1 + len(cols), cols=4)
        t.style = "Table Grid"
        headers = ["Cột", "Kiểu dữ liệu", "Ràng buộc", "Mô tả"]
        for i, hd in enumerate(headers):
            t.rows[0].cells[i].text = hd
        for ri, row in enumerate(cols):
            for ci, v in enumerate(row):
                t.rows[ri + 1].cells[ci].text = v
        doc.add_paragraph()

    h("3.3.3. Chỉ mục và ràng buộc toàn vẹn", 3)
    table(
        ["Bảng", "Index / ràng buộc đặc biệt"],
        [
            ["TaiKhoan", "UNIQUE(Username)"],
            ["GioHang", "UNIQUE(MaKH, MaSP)"],
            ["MaGiamGia", "UNIQUE(MaCode)"],
            ["BaiViet", "UNIQUE(Slug)"],
            ["DanhMucBaiViet", "UNIQUE(Slug)"],
            ["ChiNhanh", "UNIQUE(MaChiNhanh)"],
            ["YeuCauThuCu", "INDEX(MaKH), INDEX(TrangThai)"],
        ],
        "Chỉ mục và unique",
    )

    h("3.3.4. Migration và seed", 3)
    p("Schema được quản lý bởi EF Core Migrations (thư mục Data/Migrations/). "
      "Khi ứng dụng khởi động: Database.Migrate() và DbSeeder.Seed() — tạo bảng, "
      "dữ liệu mẫu (admin, SP, voucher, banner) nếu DB trống.")

    p(f"Tài liệu gồm {_n} bảng mô tả CSDL, {_f} chú thích hình. "
      f"PlantUML chương 3: 21-architecture, 22-erd, 23-ui-layout.")

    OUT_DOCS.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT_DOCS)
    try:
        doc.save(OUT_ROOT)
        root = OUT_ROOT
    except PermissionError:
        root = OUT_ROOT.parent / f"{OUT_ROOT.stem}_moi.docx"
        doc.save(root)
    print(f"Word ({len(TABLES)} tables spec):\n  {OUT_DOCS}\n  {root}")


if __name__ == "__main__":
    build()
