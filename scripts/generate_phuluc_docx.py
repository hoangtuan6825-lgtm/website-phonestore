# -*- coding: utf-8 -*-
"""Word: PHỤ LỤC — Báo cáo PhoneStore."""

from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor

OUT_DOCS = Path(__file__).resolve().parents[1] / "docs" / "Phu_luc_PhoneStore.docx"
OUT_ROOT = Path(__file__).resolve().parents[2] / "Phu_luc_PhoneStore.docx"


def build():
    doc = Document()
    s = doc.styles["Normal"]
    s.font.name = "Times New Roman"
    s.font.size = Pt(13)
    s.paragraph_format.line_spacing = 1.15
    s.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")

    def h(text, lv=1):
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

    def tbl(headers, rows):
        t = doc.add_table(rows=1 + len(rows), cols=len(headers))
        t.style = "Table Grid"
        for i, hd in enumerate(headers):
            t.rows[0].cells[i].text = hd
        for ri, row in enumerate(rows):
            for ci, v in enumerate(row):
                t.rows[ri + 1].cells[ci].text = v
        doc.add_paragraph()

    def bullets(items):
        for it in items:
            pr = doc.add_paragraph(it, style="List Bullet")
            for r in pr.runs:
                r.font.name = "Times New Roman"
                r.font.size = Pt(13)

    # Title
    t = doc.add_paragraph()
    t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = t.add_run("PHỤ LỤC")
    r.bold = True
    r.font.size = Pt(16)
    r.font.name = "Times New Roman"

    p("Các phụ lục sau bổ sung cho nội dung chính của báo cáo đồ án website PhoneStore — "
      "hệ thống bán điện thoại và phụ kiện trực tuyến.")

    h("MỤC LỤC PHỤ LỤC", 2)
    bullets([
        "Phụ lục A — Cấu trúc thư mục dự án",
        "Phụ lục B — Danh sách địa chỉ (URL) chức năng chính",
        "Phụ lục C — Tài khoản và dữ liệu mẫu",
        "Phụ lục D — Hướng dẫn cài đặt, chạy thử và triển khai",
        "Phụ lục E — Lịch sử migration cơ sở dữ liệu",
        "Phụ lục F — Danh mục sơ đồ PlantUML và tài liệu kèm theo",
        "Phụ lục G — Từ viết tắt và thuật ngữ",
        "Phụ lục H — Mẫu mã nguồn tiêu biểu",
        "Phụ lục I — Danh sách màn hình giao diện (minh họa báo cáo)",
    ])

    # A
    h("PHỤ LỤC A\nCẤU TRÚC THƯ MỤC DỰ ÁN", 1)
    p("Dự án PhoneStore (ASP.NET Core MVC) có cấu trúc thư mục chính như sau:")
    tbl(
        ["Thư mục / file", "Mô tả"],
        [
            ["Controllers/", "Điều khiển HTTP: Home, Product, Cart, Order, Account, Admin, TinTuc"],
            ["Views/", "Giao diện Razor (.cshtml) theo controller"],
            ["BLL/", "Business Logic Layer — nghiệp vụ"],
            ["DAL/", "Data Access — DbContext, *DAL"],
            ["Models/Entities/", "20 thực thể EF Core"],
            ["Models/ViewModels/", "View model cho form và danh sách"],
            ["Infrastructure/", "Session keys, shipping, payment demo, middleware"],
            ["Services/", "DbSeeder, ProductCatalogImages"],
            ["Data/Migrations/", "EF Core migrations"],
            ["wwwroot/", "css, js, images, lib Bootstrap"],
            ["docs/plantuml/", "Sơ đồ UML (.puml) và ảnh PNG"],
            ["scripts/", "Script sinh file Word báo cáo"],
            ["Program.cs", "Khởi tạo DI, pipeline, seed DB"],
            ["appsettings.json", "Connection string, cấu hình"],
        ],
    )

    # B
    h("PHỤ LỤC B\nDANH SÁCH ĐỊA CHỈ (URL) CHỨC NĂNG CHÍNH", 1)
    h("B.1. Cửa hàng (Storefront)", 2)
    tbl(
        ["STT", "URL / Route", "Mô tả"],
        [
            ["1", "/Home/Index", "Trang chủ"],
            ["2", "/Product/Index", "Danh mục sản phẩm"],
            ["3", "/Product/Promotion", "Sản phẩm khuyến mãi"],
            ["4", "/Product/Details/{id}", "Chi tiết sản phẩm"],
            ["5", "/Product/SearchSuggest", "API gợi ý tìm kiếm"],
            ["6", "/Account/Login", "Đăng nhập"],
            ["7", "/Account/Register", "Đăng ký"],
            ["8", "/Cart/Index", "Giỏ hàng"],
            ["9", "/Order/Checkout", "Thanh toán"],
            ["10", "/Order/PaymentSimulation", "Mô phỏng TT online"],
            ["11", "/Order/MyOrders", "Đơn của tôi"],
            ["12", "/Home/Contact", "Liên hệ"],
            ["13", "/Home/TradeIn", "Thu cũ đổi mới"],
            ["14", "/TinTuc/Index", "Tin tức"],
            ["15", "/Home/GiaoHang, DoiTra, BaoHanh", "Chính sách"],
        ],
    )
    h("B.2. Quản trị (Admin)", 2)
    tbl(
        ["STT", "URL / Route", "Mô tả"],
        [
            ["1", "/Admin/Index", "Dashboard"],
            ["2", "/Admin/ProductList", "Quản lý sản phẩm"],
            ["3", "/Admin/CatalogManage", "Danh mục & hãng"],
            ["4", "/Admin/OrdersList", "Đơn hàng"],
            ["5", "/Admin/RevenueReport", "Báo cáo doanh thu"],
            ["6", "/Admin/VoucherList", "Mã giảm giá"],
            ["7", "/Admin/BannerManage", "Banner"],
            ["8", "/Admin/SystemSettings", "Cấu hình hệ thống"],
            ["9", "/Admin/MediaLibrary", "Thư viện media"],
            ["10", "/Admin/PostsManage", "Tin tức CMS"],
            ["11", "/Admin/TradeInManage", "Thu cũ"],
            ["12", "/Admin/ContactInbox", "Hộp thư liên hệ"],
        ],
    )

    # C
    h("PHỤ LỤC C\nTÀI KHOẢN VÀ DỮ LIỆU MẪU", 1)
    h("C.1. Tài khoản đăng nhập (seed)", 2)
    tbl(
        ["Vai trò", "Username", "Mật khẩu", "Ghi chú"],
        [
            ["Admin", "admin", "Admin@123", "Toàn quyền hệ thống"],
            ["Nhân viên", "staff", "Staff@123", "Đơn hàng, SP điện thoại, thu cũ"],
            ["Khách", "khachdemo", "User@123", "Mua hàng, giỏ, đơn"],
            ["Khách", "nguyenvana", "User@123", "Dữ liệu demo"],
            ["Khách", "tranthib", "User@123", "Dữ liệu demo"],
        ],
    )
    p("Khách có thể đăng ký tài khoản mới qua /Account/Register. Mật khẩu lưu hash BCrypt trong bảng TaiKhoan.")

    h("C.2. Dữ liệu mẫu khác (seed)", 2)
    bullets([
        "Danh mục: Điện thoại, Linh kiện điện thoại; nhiều sản phẩm iPhone, Samsung, Xiaomi, phụ kiện.",
        "Voucher: WELCOME10 và các mã demo (có hạn, đơn tối thiểu).",
        "Banner: HOME_TOP, HOME_SUB, CATEGORY (một số trạng thái Đang chạy / Nháp).",
        "Đơn hàng demo ở các trạng thái: Chờ xác nhận, Đang giao, Hoàn thành.",
        "FAQ, chi nhánh, bài viết tin tức mẫu.",
    ])

    h("C.3. Mã voucher mẫu", 2)
    tbl(
        ["Mã", "Loại", "Ghi chú"],
        [
            ["WELCOME10", "Giảm % (demo)", "Seed mặc định — kiểm tra trong Admin/VoucherList"],
        ],
    )

    # D
    h("PHỤ LỤC D\nHƯỚNG DẪN CÀI ĐẶT, CHẠY THỬ VÀ TRIỂN KHAI", 1)
    h("D.1. Yêu cầu phần mềm", 2)
    tbl(
        ["Thành phần", "Phiên bản / ghi chú"],
        [
            [".NET SDK", "9.0 trở lên"],
            ["SQL Server", "LocalDB (dev) hoặc SQL Server Express/Full"],
            ["IDE (tùy chọn)", "Visual Studio 2022 / VS Code / Cursor"],
            ["EF Core CLI", "dotnet tool install --global dotnet-ef"],
        ],
    )
    h("D.2. Các bước chạy lần đầu", 2)
    steps = [
        "Giải nén / clone mã nguồn vào thư mục làm việc.",
        "Mở terminal tại thư mục PhoneStore (chứa file PhoneStore.csproj).",
        "Kiểm tra connection string trong appsettings.json (mặc định LocalDB).",
        "Chạy: dotnet restore",
        "Chạy: dotnet ef database update (hoặc để app tự Migrate khi start).",
        "Chạy: dotnet run --launch-profile http",
        "Mở trình duyệt: http://localhost:5077",
        "Đăng nhập admin / staff / khachdemo theo Phụ lục C.",
    ]
    for i, s_step in enumerate(steps, 1):
        p(f"Bước {i}. {s_step}")

    h("D.3. Xử lý sự cố thường gặp", 2)
    tbl(
        ["Lỗi", "Cách xử lý"],
        [
            ["File PhoneStore.exe đang bị khóa", "Tắt app đang chạy rồi build lại"],
            ["Object already exists (migration)", "dotnet ef database drop --force rồi update (chỉ dev)"],
            ["Không kết nối SQL", "Kiểm tra LocalDB/SQL Server đang chạy; sửa connection string"],
        ],
    )

    h("D.4. Connection string mẫu", 2)
    p("appsettings.json — Development (LocalDB):")
    code = doc.add_paragraph()
    r = code.add_run(
        '"PhoneStoreDB": "Server=(localdb)\\\\mssqllocaldb;Database=PhoneStoreDB;'
        'Trusted_Connection=True;MultipleActiveResultSets=true;TrustServerCertificate=True"'
    )
    r.font.name = "Courier New"
    r.font.size = Pt(11)

    # E
    h("PHỤ LỤC E\nLỊCH SỬ MIGRATION CƠ SỞ DỮ LIỆU", 1)
    tbl(
        ["STT", "Migration", "Nội dung chính"],
        [
            ["1", "20260515032728_SqlServerInitial", "Schema ban đầu: tài khoản, SP, đơn, giỏ…"],
            ["2", "20260515040638_CheckoutPromotionsCatalog", "Checkout, khuyến mãi, catalog"],
            ["3", "20260515064101_MaGiamGiaVaDonHangGiamVaUpload", "Voucher, giảm giá đơn, upload"],
            ["4", "20260515110000_AddYeuCauThuCu", "Bảng YeuCauThuCu"],
            ["5", "20260515140000_SanPhamSkuHienThi", "SKU, HienThi sản phẩm"],
            ["6", "20260516040000_AdminSiteContentTables", "CMS: banner, FAQ, tin tức, cấu hình…"],
        ],
    )

    # F
    h("PHỤ LỤC F\nDANH MỤC SƠ ĐỒ PLANTUML VÀ TÀI LIỆU KÈM THEO", 1)
    tbl(
        ["Nhóm", "File .puml", "Ảnh PNG (output/)"],
        [
            ["Use case", "01–03", "PhoneStore_UseCase_*.png"],
            ["Class / ERD", "08, 09, 22", "PhoneStore_Class_*, PhoneStore_ERD_Chapter3.png"],
            ["State", "11–14", "PhoneStore_State_*.png"],
            ["Sequence", "15–20", "PhoneStore_Seq_*.png"],
            ["Kiến trúc / UI", "21, 23", "PhoneStore_Architecture_*, PhoneStore_UI_Layout.png"],
        ],
    )
    p("Tài liệu Word kèm theo trong thư mục docs/:")
    bullets([
        "2.1_Dac_ta_yeu_cau_chuc_nang_PhoneStore.docx",
        "2.1_Use_case_va_dac_ta_PhoneStore.docx",
        "2.2_Bieu_do_lop_va_trang_thai_PhoneStore.docx",
        "2.3_Bieu_do_tuan_tu_PhoneStore.docx",
        "Chuong3_Thiet_ke_he_thong_PhoneStore.docx",
    ])

    # G
    h("PHỤ LỤC G\nTỪ VIẾT TẮT VÀ THUẬT NGỮ", 1)
    tbl(
        ["Viết tắt", "Tiếng Anh / nghĩa", "Giải thích"],
        [
            ["MVC", "Model-View-Controller", "Mô hình trình bày ASP.NET Core"],
            ["BLL", "Business Logic Layer", "Lớp nghiệp vụ"],
            ["DAL", "Data Access Layer", "Lớp truy cập dữ liệu"],
            ["EF Core", "Entity Framework Core", "ORM truy vấn SQL Server"],
            ["ERD", "Entity Relationship Diagram", "Sơ đồ thực thể"],
            ["UC", "Use Case", "Trường hợp sử dụng"],
            ["FR", "Functional Requirement", "Yêu cầu chức năng"],
            ["COD", "Cash On Delivery", "Thanh toán khi nhận hàng"],
            ["CMS", "Content Management System", "Quản trị nội dung"],
            ["SKU", "Stock Keeping Unit", "Mã sản phẩm"],
            ["API", "Application Programming Interface", "Giao diện lập trình (AJAX)"],
            ["DI", "Dependency Injection", "Tiêm phụ thuộc trong Program.cs"],
        ],
    )

    # H
    h("PHỤ LỤC H\nMẪU MÃ NGUỒN TIÊU BIỂU", 1)
    p("H.1. Đăng ký DbContext và BLL (Program.cs)")
    code2 = doc.add_paragraph()
    r2 = code2.add_run(
        "builder.Services.AddDbContext<PhoneStoreDbContext>(options =>\n"
        "    options.UseSqlServer(builder.Configuration.GetConnectionString(\"PhoneStoreDB\")));\n"
        "builder.Services.AddScoped<OrderBLL>();\n"
        "// ... các DAL/BLL khác"
    )
    r2.font.name = "Courier New"
    r2.font.size = Pt(10)

    p("H.2. Seed database khi khởi động (Program.cs)")
    code3 = doc.add_paragraph()
    r3 = code3.add_run("DbSeeder.Seed(app);  // Migrate + dữ liệu mẫu")
    r3.font.name = "Courier New"
    r3.font.size = Pt(10)

    p("H.3. Entity sản phẩm (rút gọn — Models/Entities/SanPham.cs)")
    code4 = doc.add_paragraph()
    r4 = code4.add_run(
        "public class SanPham {\n"
        "  public int MaSP { get; set; }\n"
        "  public string? TenSP { get; set; }\n"
        "  public decimal Gia { get; set; }\n"
        "  public int SoLuong { get; set; }\n"
        "  public bool HienThi { get; set; } = true;\n"
        "  // RAM, ROM, MaDM, MaHang...\n"
        "}"
    )
    r4.font.name = "Courier New"
    r4.font.size = Pt(10)

    p("Toàn bộ mã nguồn đính kèm đĩa CD/USB hoặc nộp theo quy định của khoa.")

    # I
    h("PHỤ LỤC I\nDANH SÁCH MÀN HÌNH GIAO DIỆN (MINH HỌA BÁO CÁO)", 1)
    p("Gợi ý chụp màn hình đính kèm báo cáo (Hình minh họa):")
    tbl(
        ["STT", "Màn hình", "URL", "Vai trò"],
        [
            ["1", "Trang chủ", "/Home/Index", "Khách"],
            ["2", "Danh mục sản phẩm", "/Product/Index", "Khách"],
            ["3", "Chi tiết sản phẩm", "/Product/Details", "Khách"],
            ["4", "Giỏ hàng", "/Cart/Index", "Khách"],
            ["5", "Checkout", "/Order/Checkout", "Khách"],
            ["6", "Đăng nhập", "/Account/Login", "Tất cả"],
            ["7", "Dashboard Admin", "/Admin/Index", "Admin"],
            ["8", "Quản lý sản phẩm", "/Admin/ProductList", "Admin/Staff"],
            ["9", "Quản lý đơn hàng", "/Admin/OrdersList", "Admin/Staff"],
            ["10", "Quản lý banner", "/Admin/BannerManage", "Admin"],
            ["11", "Báo cáo doanh thu", "/Admin/RevenueReport", "Admin"],
            ["12", "Thanh toán QR (demo)", "/Order/PaymentSimulation", "Khách"],
        ],
    )

    p("— Hết phụ lục —")

    OUT_DOCS.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT_DOCS)
    try:
        doc.save(OUT_ROOT)
        root = OUT_ROOT
    except PermissionError:
        root = OUT_ROOT.parent / f"{OUT_ROOT.stem}_moi.docx"
        doc.save(root)
    print(f"Created:\n  {OUT_DOCS}\n  {root}")


if __name__ == "__main__":
    build()
