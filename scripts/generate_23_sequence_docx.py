# -*- coding: utf-8 -*-
"""Word: 2.3 Biểu đồ tuần tự — PhoneStore."""

from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor

OUT_DOCS = Path(__file__).resolve().parents[1] / "docs" / "2.3_Bieu_do_tuan_tu_PhoneStore.docx"
OUT_ROOT = Path(__file__).resolve().parents[2] / "2.3_Bieu_do_tuan_tu_PhoneStore.docx"
_CH = 2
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

    t = doc.add_paragraph()
    t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = t.add_run("2.3 BIỂU ĐỒ TUẦN TỰ")
    r.bold = True
    r.font.size = Pt(16)
    r.font.name = "Times New Roman"

    p("Biểu đồ tuần tự (Sequence Diagram) mô tả trình tự tương tác theo thời gian giữa "
      "tác nhân và các thành phần phần mềm (Controller, BLL, DAL, CSDL, Session) "
      "khi thực hiện một kịch bản nghiệp vụ.")

    h("2.3.1. Ký hiệu và quy ước")
    table(
        ["Ký hiệu", "Ý nghĩa"],
        [
            ["Actor (hình người)", "Người dùng bên ngoài hệ thống"],
            ["Participant", "Thành phần phần mềm (lớp/lớp điều khiển)"],
            ["Mũi tên →", "Gọi hàm / gửi message theo thứ tự thời gian"],
            ["alt / else / opt", "Nhánh điều kiện (thành công / thất bại / tùy chọn)"],
            ["activate / deactivate", "Phạm vi xử lý trong một phương thức (transaction)"],
            ["database", "Thao tác SQL Server qua EF Core"],
        ],
        "Ký hiệu biểu đồ tuần tự",
    )

    h("2.3.2. Danh mục biểu đồ tuần tự")
    table(
        ["STT", "File PlantUML", "Kịch bản", "Use case"],
        [
            ["1", "15-seq-dang-nhap.puml", "Đăng nhập, ghi Session", "UC-06"],
            ["2", "16-seq-dat-hang-cod.puml", "Thêm giỏ + Checkout COD", "UC-08, UC-09"],
            ["3", "17-seq-thanh-toan-online.puml", "Checkout online + QR demo", "UC-10"],
            ["4", "18-seq-admin-don-hang.puml", "Admin cập nhật trạng thái đơn", "UC-22"],
            ["5", "19-seq-thu-cu-va-danh-gia.puml", "Thu cũ + đánh giá SP", "UC-12, UC-14, UC-33"],
            ["6", "20-seq-tong-quat-dat-hang.puml", "Tổng quát luồng mua hàng", "UC-08…UC-10"],
        ],
        "Danh mục file biểu đồ tuần tự",
    )

    h("2.3.3. Mô tả chi tiết từng biểu đồ")

    h("2.3.3.1. Đăng nhập", 3)
    cap(_fig("Biểu đồ tuần tự — Đăng nhập"))
    p("File: docs/plantuml/15-seq-dang-nhap.puml — Ảnh: output/PhoneStore_Seq_DangNhap.png")
    p("Luồng: người dùng gửi POST Login → AccountController gọi UserBLL.Login → UserDAL truy vấn "
      "TaiKhoan → BCrypt.Verify. Thành công: ghi Session (Username, Role, MaTK; Customer thêm MaKH). "
      "Phân nhánh redirect: returnUrl, /Admin (Staff/Admin), /Home (Customer). Thất bại: trả View kèm lỗi.")
    table(
        ["Bước", "Thành phần", "Mô tả"],
        [
            ["1", "AccountController", "Nhận POST, kiểm tra ModelState và anti-forgery"],
            ["2", "UserBLL / UserDAL", "Tìm username, verify hash, kiểm tra TrangThai"],
            ["3", "Session", "Lưu thông tin phiên đăng nhập"],
            ["4", "AccountController", "Redirect theo Role"],
        ],
        "Các bước chính — Đăng nhập",
    )

    h("2.3.3.2. Đặt hàng COD", 3)
    cap(_fig("Biểu đồ tuần tự — Đặt hàng COD"))
    p("File: 16-seq-dat-hang-cod.puml")
    p("Gồm hai giai đoạn: (1) Thêm giỏ — CartController → CartBLL → INSERT/UPDATE GioHang; "
      "(2) Checkout — OrderController tính ship và voucher, OrderBLL.CreateOrder → OrderDAL "
      "trong transaction: INSERT DonHang (Chờ xác nhận), ChiTietDonHang, trừ SoLuong, xóa giỏ, "
      "cập nhật lượt dùng voucher. Kết thúc: redirect OrderConfirmed.")
    table(
        ["Bước", "Nghiệp vụ", "CSDL"],
        [
            ["AddToCart", "Cộng dồn số lượng", "GioHang"],
            ["CreateOrder", "Tạo đơn", "DonHang, ChiTietDonHang"],
            ["CreateOrder", "Trừ tồn", "SanPham.SoLuong"],
            ["CreateOrder", "Dọn giỏ", "DELETE GioHang"],
        ],
        "Tác động CSDL — Đặt hàng COD",
    )

    h("2.3.3.3. Thanh toán online (mô phỏng)", 3)
    cap(_fig("Biểu đồ tuần tự — Thanh toán online"))
    p("File: 17-seq-thanh-toan-online.puml")
    p("Khác COD: sau POST Checkout không tạo đơn ngay mà lưu PendingCheckoutDto vào Session "
      "(JSON). PaymentSimulation: đọc pending, tính tổng, PaymentQrDemo tạo URL ảnh QR. "
      "ConfirmOnlinePayment mới gọi CreateOrder. CancelOnlinePayment xóa session và quay Checkout.")

    h("2.3.3.4. Admin quản lý đơn hàng", 3)
    cap(_fig("Biểu đồ tuần tự — Cập nhật trạng thái đơn"))
    p("File: 18-seq-admin-don-hang.puml")
    p("Admin/Staff xem OrdersList → OrderDetail → POST OrderStatus. OrderDAL.UpdateStatus: "
      "nếu chuyển sang «Đã hủy» từ «Chờ xác nhận» hoặc «Đang giao» thì hoàn tồn kho và "
      "hoàn lượt voucher (ShouldUndoInventoryAndVoucher).")

    h("2.3.3.5. Thu cũ và đánh giá", 3)
    cap(_fig("Biểu đồ tuần tự — Thu cũ & đánh giá"))
    p("File: 19-seq-thu-cu-va-danh-gia.puml")
    p("Thu cũ: khách POST TradeIn → TradeInBLL → INSERT YeuCauThuCu; admin TradeInApprove → "
      "UPDATE trạng thái và giá thu. Đánh giá: ProductController.AddReview → ReviewBLL → INSERT DanhGia.")

    h("2.3.3.6. Tổng quát mua hàng", 3)
    cap(_fig("Biểu đồ tuần tự tổng quát — Mua hàng"))
    p("File: 20-seq-tong-quat-dat-hang.puml — Rút gọn toàn bộ luồng: duyệt SP → đăng nhập → "
      "giỏ → checkout → nhánh COD hoặc online.")

    h("2.3.4. Hướng dẫn render")
    p("cd docs/plantuml && java -jar plantuml.jar -tpng -o output 15*.puml 16*.puml 17*.puml 18*.puml 19*.puml 20*.puml")
    p(f"Tài liệu: {_n} bảng, {_f} chú thích hình mẫu. Ảnh PNG trong docs/plantuml/output/.")

    OUT_DOCS.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT_DOCS)
    try:
        doc.save(OUT_ROOT)
        root = OUT_ROOT
    except PermissionError:
        root = OUT_ROOT.parent / f"{OUT_ROOT.stem}_moi.docx"
        doc.save(root)
    print(f"Word:\n  {OUT_DOCS}\n  {root}")


if __name__ == "__main__":
    build()
