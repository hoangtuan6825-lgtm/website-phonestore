# -*- coding: utf-8 -*-
"""Điền bảng DANH MỤC CÁC TỪ VIẾT TẮT trong word chính.docx."""

from pathlib import Path

from docx import Document

ROOT = Path(__file__).resolve().parents[2]
DOC_PATH = next(ROOT.glob("word*.docx"))

# STT, Chữ viết tắt, Giải thích (tiếng Việt, khớp nội dung báo cáo PhoneStore)
ABBREVIATIONS = [
    ("ASP.NET Core MVC", "Framework web đa nền tảng của Microsoft; mô hình Model – View – Controller"),
    ("MVC", "Model – View – Controller: tách lớp dữ liệu, giao diện và điều khiển"),
    ("BLL", "Business Logic Layer — lớp xử lý nghiệp vụ (OrderBLL, ProductBLL, …)"),
    ("DAL", "Data Access Layer — lớp truy cập dữ liệu qua Entity Framework Core"),
    ("EF Core", "Entity Framework Core — ORM ánh xạ lớp C# sang bảng SQL Server"),
    ("ORM", "Object Relational Mapping — ánh xạ đối tượng lập trình sang quan hệ CSDL"),
    ("SQL Server", "Hệ quản trị cơ sở dữ liệu quan hệ lưu trữ dữ liệu hệ thống"),
    ("LocalDB", "SQL Server Express LocalDB — môi trường phát triển và demo"),
    ("CSDL", "Cơ sở dữ liệu — tập hợp bảng, khóa và quan hệ dữ liệu"),
    ("ERD", "Entity Relationship Diagram — sơ đồ thực thể – quan hệ (Chương 3)"),
    ("UML", "Unified Modeling Language — ngôn ngữ mô hình hóa (use case, lớp, tuần tự…)"),
    ("UC", "Use Case — trường hợp sử dụng (UC-01 … UC-34)"),
    ("FR", "Functional Requirement — yêu cầu chức năng (FR-01 … FR-38)"),
    ("TMĐT", "Thương mại điện tử — mua bán trực tuyến qua website"),
    ("COD", "Cash On Delivery — thanh toán khi nhận hàng (tiền mặt)"),
    ("CMS", "Content Management System — quản trị banner, tin tức, FAQ trên Admin"),
    ("SKU", "Stock Keeping Unit — mã định danh/biến thể sản phẩm"),
    ("API", "Application Programming Interface — giao diện lập trình (ví dụ SearchSuggest)"),
    ("AJAX", "Asynchronous JavaScript and XML — cập nhật dữ liệu không tải lại trang"),
    ("HTML", "HyperText Markup Language — ngôn ngữ đánh dấu cấu trúc trang web"),
    ("CSS", "Cascading Style Sheets — định dạng giao diện (Bootstrap 5, site.css)"),
    ("JS", "JavaScript — xử lý tương tác phía trình duyệt (cps-storefront.js)"),
    ("Razor", "View Engine của ASP.NET Core — file giao diện .cshtml"),
    ("DI", "Dependency Injection — đăng ký DbContext, BLL/DAL trong Program.cs"),
    ("BCrypt", "Thuật toán băm mật khẩu một chiều cho bảng TaiKhoan"),
    ("URL", "Uniform Resource Locator — địa chỉ tài nguyên trên web"),
    ("HTTP/HTTPS", "Giao thức truyền siêu văn bản (bảo mật SSL/TLS)"),
    ("UI", "User Interface — giao diện người dùng"),
    ("UX", "User Experience — trải nghiệm người dùng khi thao tác website"),
    ("FAQ", "Frequently Asked Questions — câu hỏi thường gặp"),
    ("RAM", "Random Access Memory — dung lượng bộ nhớ tạm (thuộc tính sản phẩm)"),
    ("ROM", "Read Only Memory — dung lượng bộ nhớ trong (thuộc tính sản phẩm)"),
    ("QR", "Quick Response — mã QR trong màn hình thanh toán mô phỏng"),
    ("VNPay", "Cổng thanh toán trực tuyến Việt Nam (định hướng tích hợp tương lai)"),
    ("MoMo", "Ví điện tử / cổng thanh toán (định hướng tích hợp tương lai)"),
    ("SSMS", "SQL Server Management Studio — công cụ quản trị CSDL"),
    ("CRUD", "Create, Read, Update, Delete — thao tác cơ bản trên dữ liệu"),
    ("PK", "Primary Key — khóa chính định danh bản ghi"),
    ("FK", "Foreign Key — khóa ngoại liên kết giữa các bảng"),
]


def fill_table(table, rows_data):
    """Ghi dữ liệu vào bảng; thêm dòng nếu thiếu."""
    needed = 1 + len(rows_data)  # header + data
    while len(table.rows) < needed:
        table.add_row()
    # header
    hdr = table.rows[0].cells
    hdr[0].text = "STT"
    hdr[1].text = "Chữ viết tắt"
    hdr[2].text = "Giải thích"
    for i, (abbr, expl) in enumerate(rows_data, start=1):
        row = table.rows[i].cells
        row[0].text = str(i)
        row[1].text = abbr
        row[2].text = expl
        # Một số mẫu Word báo thêm ô do merge — xóa cột thừa
        for j in range(3, len(row)):
            row[j].text = ""


def main():
    doc = Document(DOC_PATH)
    # Table 1 = Danh mục từ viết tắt (theo extract)
    if len(doc.tables) < 1:
        raise SystemExit("Không tìm thấy bảng từ viết tắt trong file Word.")
    fill_table(doc.tables[0], ABBREVIATIONS)
    out = DOC_PATH
    try:
        doc.save(out)
    except PermissionError:
        out = DOC_PATH.with_name(f"{DOC_PATH.stem}_viet_tat.docx")
        doc.save(out)
    print(f"Updated: {out}")
    print(f"Rows: {len(ABBREVIATIONS)}")


if __name__ == "__main__":
    main()
