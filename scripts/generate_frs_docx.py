# -*- coding: utf-8 -*-
"""Generate Word: 2.1 Đặc tả yêu cầu chức năng (chi tiết, không phần giới thiệu)."""

from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

OUT_DOCS = Path(__file__).resolve().parents[1] / "docs" / "2.1_Dac_ta_yeu_cau_chuc_nang_PhoneStore.docx"
OUT_ROOT = Path(__file__).resolve().parents[2] / "2.1_Dac_ta_yeu_cau_chuc_nang_PhoneStore.docx"

# Đánh số bảng theo chương 2 (mục 2.1): Bảng 2.1, Bảng 2.2, ...
_TABLE_CHAPTER = 2
_table_index = 0


def _reset_table_counter() -> None:
    global _table_index
    _table_index = 0


def _next_table_caption(title: str) -> str:
    """Chuẩn báo cáo: Bảng {chương}.{thứ tự}. {tên bảng}"""
    global _table_index
    _table_index += 1
    return f"Bảng {_TABLE_CHAPTER}.{_table_index}. {title}"


def set_doc_defaults(doc: Document) -> None:
    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(13)
    style.paragraph_format.line_spacing = 1.15
    style.paragraph_format.space_after = Pt(6)
    style.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")


def _font_run(run, bold=False, size=13):
    run.font.name = "Times New Roman"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    run.font.size = Pt(size)
    run.bold = bold


def add_heading(doc: Document, text: str, level: int = 1) -> None:
    h = doc.add_heading(text, level=level)
    for run in h.runs:
        _font_run(run)
        run.font.color.rgb = RGBColor(0, 0, 0)


def add_para(doc: Document, text: str, bold: bool = False, indent: bool = False) -> None:
    p = doc.add_paragraph()
    if indent:
        p.paragraph_format.left_indent = Cm(1)
    run = p.add_run(text)
    _font_run(run, bold=bold)


def add_bullets(doc: Document, items: list[str]) -> None:
    for item in items:
        p = doc.add_paragraph(item, style="List Bullet")
        for run in p.runs:
            _font_run(run)


def add_numbered(doc: Document, items: list[str]) -> None:
    for item in items:
        p = doc.add_paragraph(item, style="List Number")
        for run in p.runs:
            _font_run(run)


def add_table_caption(doc: Document, title: str) -> str:
    """Ghi chú thích bảng phía trên (chuẩn TCVN / đồ án). Trả về nhãn đã gán."""
    label = _next_table_caption(title)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run(label)
    _font_run(run, bold=True, size=12)
    return label


def add_table(
    doc: Document,
    headers: list[str],
    rows: list[list[str]],
    *,
    caption: str,
) -> None:
    add_table_caption(doc, caption)
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = h
        for p in cell.paragraphs:
            for run in p.runs:
                _font_run(run, bold=True, size=12)
    for r_idx, row in enumerate(rows):
        for c_idx, val in enumerate(row):
            cell = table.rows[r_idx + 1].cells[c_idx]
            cell.text = val
            for p in cell.paragraphs:
                for run in p.runs:
                    _font_run(run, size=12)
    doc.add_paragraph()


def add_fr(
    doc: Document,
    code: str,
    name: str,
    *,
    mo_ta: str,
    tac_nhan: str,
    uu_tien: str = "Cao",
    tien_dieu_kien: str = "—",
    hau_dieu_kien: str = "—",
    dau_vao: str = "—",
    dau_ra: str = "—",
    luong_chinh: list[str] | None = None,
    luong_thay_the: list[str] | None = None,
    quy_tac: list[str] | None = None,
) -> None:
    add_heading(doc, f"{code}. {name}", level=3)
    rows = [
        ("Mã yêu cầu", code),
        ("Tên chức năng", name),
        ("Mô tả", mo_ta),
        ("Tác nhân", tac_nhan),
        ("Mức ưu tiên", uu_tien),
        ("Tiền điều kiện", tien_dieu_kien),
        ("Hậu điều kiện", hau_dieu_kien),
        ("Dữ liệu đầu vào", dau_vao),
        ("Dữ liệu đầu ra", dau_ra),
    ]
    add_table(
        doc,
        ["Hạng mục", "Chi tiết"],
        [[a, b] for a, b in rows],
        caption=f"Đặc tả yêu cầu chức năng {code} – {name}",
    )
    if luong_chinh:
        add_para(doc, "Luồng xử lý chính:", bold=True)
        add_numbered(doc, luong_chinh)
    if luong_thay_the:
        add_para(doc, "Luồng thay thế / ngoại lệ:", bold=True)
        add_numbered(doc, luong_thay_the)
    if quy_tac:
        add_para(doc, "Quy tắc nghiệp vụ:", bold=True)
        add_bullets(doc, quy_tac)
    doc.add_paragraph()


def build() -> None:
    _reset_table_counter()
    doc = Document()
    set_doc_defaults(doc)

    t = doc.add_paragraph()
    t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = t.add_run("2.1 ĐẶC TẢ YÊU CẦU CHỨC NĂNG")
    _font_run(r, bold=True, size=16)

    add_para(
        doc,
        "Phần này mô tả chi tiết các yêu cầu chức năng của hệ thống PhoneStore theo từng nhóm nghiệp vụ, "
        "phục vụ phân tích, thiết kế và kiểm thử. Mỗi yêu cầu được đánh mã FR-xx (Functional Requirement).",
    )

    # --- Actors & rules (minimal, needed for FRS) ---
    add_heading(doc, "2.1.1. Tác nhân tham gia", level=2)
    add_table(
        doc,
        ["Mã", "Tác nhân", "Trách nhiệm chính"],
        [
            ["A1", "Khách vãng lai", "Xem sản phẩm, tin tức, chính sách; không thao tác giỏ/đơn."],
            ["A2", "Khách hàng", "Đăng ký, đăng nhập, giỏ hàng, đặt hàng, đánh giá, thu cũ, liên hệ."],
            ["A3", "Nhân viên", "Xử lý đơn, thu cũ; quản lý SP danh mục Điện thoại."],
            ["A4", "Quản trị viên", "Toàn quyền: CMS, báo cáo, voucher, tài khoản, danh mục."],
            ["A5", "Hệ thống", "Migration DB, seed, tính phí ship, kiểm tra voucher, bảo trì."],
        ],
        caption="Danh sách tác nhân tham gia hệ thống",
    )

    add_heading(doc, "2.1.2. Ràng buộc nghiệp vụ áp dụng chung", level=2)
    add_bullets(
        doc,
        [
            "BR-01: Mật khẩu lưu hash BCrypt; không lưu plain text.",
            "BR-02: Phân quyền Session theo Role: Customer, Staff, Admin.",
            "BR-03: Sản phẩm HienThi = false không xuất hiện catalog và không đặt hàng.",
            "BR-04: Tạo đơn thành công → trừ SoLuong; hủy đơn «Chờ xác nhận» → hoàn kho.",
            "BR-05: Banner hiển thị khi TrangThai = Đang chạy, có ảnh, trong khoảng ngày hiệu lực.",
            "BR-06: Phí ship nội thành 29.000đ (miễn phí từ 300.000đ); toàn quốc 39.000đ (miễn phí từ 500.000đ).",
            "BR-07: Trạng thái đơn hàng: Chờ xác nhận → Đang giao → Hoàn thành; hoặc Đã hủy.",
        ],
    )

    # ========== STOREFRONT ==========
    add_heading(doc, "2.1.3. Nhóm chức năng cửa hàng trực tuyến", level=2)

    add_heading(doc, "2.1.3.1. Trang chủ và hiển thị quảng bá", level=3)

    add_fr(
        doc, "FR-01", "Hiển thị trang chủ",
        mo_ta="Hệ thống hiển thị trang chủ tổng hợp: hero banner, mini promo, flash sale, thương hiệu, khối sản phẩm khuyến mãi và gợi ý.",
        tac_nhan="A1, A2, A5",
        tien_dieu_kien="Website không ở chế độ bảo trì (hoặc người dùng là Admin/Staff).",
        hau_dieu_kien="Trang chủ render đầy đủ các khối nội dung theo dữ liệu DB và banner đang chạy.",
        dau_vao="HTTP GET /Home/Index",
        dau_ra="View Home/Index với HomeIndexViewModel.",
        luong_chinh=[
            "Hệ thống load banner HOME_TOP (tối đa 5 slide theo ThuTu 1–5).",
            "Load banner HOME_SUB cho 3 ô mini (ThuTu 1–3).",
            "Lấy sản phẩm flash sale (ưu tiên có khuyến mãi), promo, featured, danh sách hãng.",
            "Trả view cho trình duyệt.",
        ],
        quy_tac=["Slide hero thiếu ảnh được bỏ qua; banner dư gán vào slot trống theo thứ tự."],
    )

    add_fr(
        doc, "FR-02", "Điều hướng banner hero và mini promo",
        mo_ta="Người dùng click ảnh/nút trên banner → chuyển đến UrlLienKet do quản trị cấu hình.",
        tac_nhan="A1, A2",
        dau_vao="UrlLienKet từ bảng BannerQC.",
        dau_ra="HTTP redirect hoặc mở URL ngoài/trong site.",
        luong_chinh=["Người dùng click vùng liên kết trên slide/ô mini.", "Trình duyệt điều hướng theo URL."],
        quy_tac=["Chỉ banner Đang chạy và trong khung ngày mới hiển thị."],
    )

    add_fr(
        doc, "FR-03", "Flash Sale và đếm ngược",
        mo_ta="Khối Flash Sale hiển thị danh sách sản phẩm giảm giá kèm đồng hồ đếm ngược.",
        tac_nhan="A1, A2, A5",
        dau_ra="Tối đa 8 sản phẩm; link «Xem thêm» tới /Product/Promotion.",
        luong_chinh=[
            "Lấy sản phẩm có chương trình khuyến mãi (GiaGoc > Gia).",
            "Hiển thị countdown JavaScript đến thời điểm kết thúc ngày.",
        ],
        quy_tac=["Thanh «đã bán %» mang tính minh họa giao diện, không phải dữ liệu kho thực."],
    )

    add_heading(doc, "2.1.3.2. Danh mục, tìm kiếm và chi tiết sản phẩm", level=3)

    add_fr(
        doc, "FR-04", "Xem danh sách sản phẩm có lọc và phân trang",
        mo_ta="Trang catalog cho phép lọc theo danh mục, hãng, khoảng giá, RAM, ROM, từ khóa; phân trang 8 sản phẩm/trang.",
        tac_nhan="A1, A2",
        dau_vao="maDm, maHang, giaMin, giaMax, RAM, ROM, search, page (query string).",
        dau_ra="ProductListViewModel: danh sách SP, tổng số, tùy chọn RAM/ROM, banner CATEGORY.",
        luong_chinh=[
            "Người dùng mở /Product/Index (có hoặc không tham số lọc).",
            "BLL gọi DAL FilterProduct với điều kiện; chỉ SP HienThi = true.",
            "Load banner vị trí CATEGORY nếu đang publish.",
            "Hiển thị lưới thẻ sản phẩm (_ProductCard) và thanh phân trang.",
        ],
        luong_thay_the=["Không có SP → hiển thị thông báo trống.", "search rỗng → tiêu đề «Tất cả sản phẩm»."],
    )

    add_fr(
        doc, "FR-05", "Tìm kiếm gợi ý trên header",
        mo_ta="Khi gõ từ khóa, hệ thống trả về danh sách gợi ý sản phẩm (AJAX) không tải lại trang.",
        tac_nhan="A1, A2",
        dau_vao="Tham số q (chuỗi tìm kiếm).",
        dau_ra="JSON/HTML gợi ý: tên, giá, ảnh, link chi tiết.",
        luong_chinh=["Người dùng nhập ≥ ký tự kích hoạt.", "GET /Product/SearchSuggest?q=...", "Client render dropdown."],
    )

    add_fr(
        doc, "FR-06", "Xem trang sản phẩm khuyến mãi",
        mo_ta="Trang /Product/Promotion liệt kê sản phẩm đang giảm giá (GiaGoc > Gia), phân trang.",
        tac_nhan="A1, A2",
        dau_vao="page",
        quy_tac=["Nếu khách đã xác minh HS/SV/GV (session), hiển thị nhãn ưu đãi tương ứng."],
    )

    add_fr(
        doc, "FR-07", "Xem chi tiết sản phẩm và chọn biến thể",
        mo_ta="Hiển thị đầy đủ thông tin SP; chọn ROM/RAM/màu chuyển sang mã SP biến thể tương ứng.",
        tac_nhan="A1, A2",
        dau_vao="id (MaSP)",
        dau_ra="Ảnh, giá, giá gốc, thông số (RAM, ROM, pin, camera, màn hình, CPU, màu), mô tả HTML, danh sách đánh giá.",
        luong_chinh=[
            "GET /Product/Details/{id}.",
            "Load SP + reviews; gọi VariantChips AJAX khi đổi cấu hình.",
            "Người dùng chọn chip biến thể → URL/details cập nhật theo MaSP mới.",
        ],
        luong_thay_the=["SP không tồn tại hoặc ẩn → 404 hoặc thông báo lỗi."],
        quy_tac=["Ảnh trống dùng ảnh mặc định theo nhóm tên sản phẩm (/images/products/)."],
    )

    add_fr(
        doc, "FR-08", "Menu catalog strip (mega menu)",
        mo_ta="Menu ngang trên header: tab theo danh mục, Khuyến mãi, Thu cũ, Toàn bộ SP; panel SP khi hover.",
        tac_nhan="A1, A2",
        luong_chinh=[
            "Layout build stripTabs từ danh mục + top SP mỗi danh mục.",
            "Hover tab → đổi ảnh SP trong panel; click → trang danh mục/tính năng tương ứng.",
        ],
    )

    add_heading(doc, "2.1.3.3. Tài khoản khách hàng", level=3)

    add_fr(
        doc, "FR-09", "Đăng ký tài khoản khách hàng",
        mo_ta="Khách tạo tài khoản mới để mua hàng và theo dõi đơn.",
        tac_nhan="A1",
        dau_vao="Username, mật khẩu, họ tên, SĐT, email, địa chỉ.",
        hau_dieu_kien="Bản ghi TaiKhoan (Role=Customer) và KhachHang được tạo.",
        luong_chinh=[
            "Mở /Account/Register, nhập form, submit.",
            "Validate: username chưa tồn tại, độ dài mật khẩu, trường bắt buộc.",
            "Hash mật khẩu BCrypt; lưu DB; chuyển trang đăng nhập kèm thông báo.",
        ],
        luong_thay_the=["Username trùng → ModelState lỗi, giữ lại dữ liệu form."],
    )

    add_fr(
        doc, "FR-10", "Đăng nhập và đăng xuất",
        mo_ta="Xác thực người dùng; ghi Session; phân luồng Customer / Staff / Admin.",
        tac_nhan="A1, A2, A3, A4",
        dau_vao="Username, password; returnUrl (tùy chọn).",
        hau_dieu_kien="Session có MaTK, Role, Username; Customer có thêm MaKH.",
        luong_chinh=[
            "POST /Account/Login.",
            "So khớp username + BCrypt.Verify; kiểm tra TrangThai = true.",
            "Ghi Session; redirect returnUrl hoặc Home / Admin.",
        ],
        luong_thay_the=[
            "Sai mật khẩu → thông báo lỗi.",
            "Tài khoản khóa → từ chối đăng nhập.",
        ],
    )

    add_fr(
        doc, "FR-11", "Đổi mật khẩu",
        mo_ta="Người dùng đã đăng nhập đổi mật khẩu sau khi xác nhận mật khẩu cũ.",
        tac_nhan="A2, A3, A4",
        dau_vao="Mật khẩu cũ, mật khẩu mới, xác nhận.",
        luong_thay_the=["Mật khẩu cũ sai → không cập nhật."],
    )

    add_heading(doc, "2.1.3.4. Giỏ hàng", level=3)

    add_fr(
        doc, "FR-12", "Quản lý giỏ hàng",
        mo_ta="Khách đã đăng nhập thêm, sửa số lượng, xóa sản phẩm trong giỏ; badge header cập nhật tổng số lượng.",
        tac_nhan="A2",
        tien_dieu_kien="Đã đăng nhập (CustomerLoginRequired).",
        dau_vao="MaSP, qty (Add/Update); MaSP (Remove).",
        luong_chinh=[
            "Add: POST /Cart/Add → cộng dồn nếu đã có dòng, kiểm tra tồn kho.",
            "Update: POST /Cart/Update → qty ≥ 1, không vượt SoLuong.",
            "Remove: POST /Cart/Remove.",
            "Index: GET /Cart/Index → bảng giỏ + tổng tiền.",
        ],
        luong_thay_the=["SP ẩn hoặc hết hàng → TempData/ModelState lỗi."],
    )

    add_heading(doc, "2.1.3.5. Đặt hàng và thanh toán", level=3)

    add_fr(
        doc, "FR-13", "Thanh toán (Checkout)",
        mo_ta="Khách xác nhận thông tin giao hàng, khu vực ship, phương thức thanh toán, mã giảm giá và đặt hàng.",
        tac_nhan="A2, A5",
        tien_dieu_kien="Giỏ hàng không rỗng; đã đăng nhập.",
        dau_vao="HoTen, SDT, DiaChi, GhiChu, ShippingZone (Urban/Nationwide), PaymentMethod (COD/BankTransfer/EWallet), MaGiamGia.",
        dau_ra="Đơn hàng mới hoặc session PendingCheckout (online).",
        luong_chinh=[
            "GET /Order/Checkout → prefill từ hồ sơ KhachHang; tính tạm tính, ship, giảm giá.",
            "POST validate form + voucher + phí ship server-side.",
            "Nếu COD → CreateOrder → redirect OrderConfirmed.",
            "Nếu BankTransfer/EWallet → lưu PendingCheckout JSON vào Session → PaymentSimulation.",
        ],
        quy_tac=[
            "Tổng tiền = tạm tính hàng − giảm voucher + phí ship.",
            "Voucher: kiểm tra hạn, đơn tối thiểu, số lần dùng, % hoặc VND.",
        ],
    )

    add_fr(
        doc, "FR-14", "Mô phỏng thanh toán online",
        mo_ta="Màn hình QR/hướng dẫn demo sau khi chọn chuyển khoản hoặc ví; xác nhận mới tạo đơn.",
        tac_nhan="A2",
        tien_dieu_kien="Session có PendingCheckout hợp lệ.",
        luong_chinh=[
            "GET PaymentSimulation hiển thị tổng và hướng dẫn.",
            "ConfirmOnlinePayment → CreateOrder → xóa pending → OrderConfirmed.",
            "CancelOnlinePayment → xóa pending → quay Checkout.",
        ],
        quy_tac=["Chưa tích hợp cổng thanh toán thật; mang tính mô phỏng đồ án."],
    )

    add_fr(
        doc, "FR-15", "Xác nhận đơn và quản lý đơn của khách",
        mo_ta="Sau đặt hàng hiển thị mã đơn; khách xem lịch sử, chi tiết và hủy đơn khi còn chờ xác nhận.",
        tac_nhan="A2",
        luong_chinh=[
            "OrderConfirmed/{id}: tóm tắt đơn vừa tạo.",
            "MyOrders: danh sách đơn của MaKH session.",
            "MyOrderDetail: chi tiết dòng hàng + trạng thái.",
            "CancelMyOrder: chỉ khi TrangThai = Chờ xác nhận → Đã hủy + hoàn kho.",
        ],
        luong_thay_the=["Hủy đơn sai trạng thái → TempData lỗi."],
    )

    add_heading(doc, "2.1.3.6. Đánh giá, khuyến mãi đặc biệt và nội dung", level=3)

    add_fr(
        doc, "FR-16", "Đánh giá sản phẩm",
        mo_ta="Khách đã đăng nhập gửi đánh giá sao và nội dung trên trang chi tiết SP.",
        tac_nhan="A2",
        dau_vao="MaSP, điểm 1–5, nội dung (tùy chọn).",
        hau_dieu_kien="Bản ghi DanhGia lưu DB; hiển thị trên Details.",
    )

    add_fr(
        doc, "FR-17", "Xác minh ưu đãi HS/SV/GV",
        mo_ta="Khách nhập vai trò và mã trường (demo) để kích hoạt session giảm giá trên trang khuyến mãi.",
        tac_nhan="A2",
        tien_dieu_kien="Đã đăng nhập.",
        hau_dieu_kien="Session EduDiscountVerified lưu mã vai trò.",
    )

    add_fr(
        doc, "FR-18", "Gửi form liên hệ",
        mo_ta="Khách gửi tin nhắn hỗ trợ; lưu vào TinNhanLienHe cho admin xử lý.",
        tac_nhan="A1, A2",
        dau_vao="Họ tên, email, SĐT, chủ đề, nội dung.",
        luong_chinh=["Validate → lưu DB → thông báo thành công trên Contact."],
    )

    add_fr(
        doc, "FR-19", "Gửi yêu cầu thu cũ đổi mới",
        mo_ta="Khách mô tả máy cũ; hệ thống ước tính giá tạm và tạo YeuCauThuCu chờ admin duyệt.",
        tac_nhan="A2",
        dau_vao="TenMayCu, HangMay, TinhTrang, MoTaThem.",
        hau_dieu_kien="TrangThai = Chờ xác nhận; GiaUocTinhTam được tính.",
    )

    add_fr(
        doc, "FR-20", "Xem chính sách, chi nhánh và tin tức",
        mo_ta="Trang tĩnh GiaoHang/DoiTra/BaoHanh kèm FAQ; Stores liệt kê chi nhánh; TinTuc đọc bài viết CMS.",
        tac_nhan="A1, A2",
        luong_chinh=[
            "FAQ load từ FaqMuc (admin quản lý).",
            "Stores: ChiNhanh từ DB.",
            "TinTuc/Index, TinTuc/ChiTiet/{slug}: bài đã xuất bản.",
        ],
    )

    add_fr(
        doc, "FR-21", "Chế độ bảo trì website",
        mo_ta="Khi Admin bật CheDoBaoTri, khách bị chuyển Maintenance; Admin/Staff vẫn truy cập.",
        tac_nhan="A5, A4",
        luong_chinh=["Middleware đọc CauHinhSite → redirect /Home/Maintenance nếu bật."],
    )

    # ========== ADMIN ==========
    add_heading(doc, "2.1.4. Nhóm chức năng quản trị", level=2)

    add_heading(doc, "2.1.4.1. Phân quyền truy cập", level=3)
    add_table(
        doc,
        ["Filter", "Đối tượng", "Hành vi khi vi phạm"],
        [
            ["AdminOnly", "Admin", "Staff redirect Dashboard + thông báo; chưa login → Login."],
            ["StaffOrAdmin", "Staff, Admin", "Khách redirect Login."],
            ["CustomerLoginRequired", "Khách đăng nhập", "Redirect Login kèm returnUrl."],
        ],
        caption="Phân quyền truy cập theo bộ lọc (filter)",
    )
    add_para(doc, "Staff chỉ CRUD sản phẩm thuộc danh mục «Điện thoại»; không truy cập CMS, voucher, báo cáo, bài viết, banner.", indent=True)

    add_heading(doc, "2.1.4.2. Dashboard và báo cáo", level=3)

    add_fr(
        doc, "FR-22", "Dashboard tổng quan",
        mo_ta="Màn hình đầu Admin/Staff: thống kê đơn theo trạng thái; Admin thêm doanh thu tháng và biểu đồ.",
        tac_nhan="A3, A4",
        dau_ra="AdminDashboardViewModel: DonCho, DonDangGiao, DonHoanThanh, TongDoanhThuThang (Admin), ThuCuCho (Staff).",
    )

    add_fr(
        doc, "FR-23", "Báo cáo doanh thu theo tháng",
        mo_ta="Admin xem doanh thu các tháng từ đơn Hoàn thành.",
        tac_nhan="A4",
        dau_ra="Danh sách MonthlyRevenueRow trên RevenueReport.",
        quy_tac=["Chỉ đơn TrangThai = Hoàn thành được tính doanh thu."],
    )

    add_heading(doc, "2.1.4.3. Quản lý sản phẩm", level=3)

    add_fr(
        doc, "FR-24", "Danh sách và CRUD sản phẩm",
        mo_ta="Admin/Staff xem, thêm, sửa, xóa sản phẩm; upload ảnh hoặc nhập URL; gán danh mục và hãng.",
        tac_nhan="A3, A4",
        dau_vao="Thông tin SanPham + file hinhTaiLen (tùy chọn).",
        luong_chinh=[
            "ProductList: bảng SP + lọc.",
            "ProductCreate/ProductEdit: form + validate + lưu.",
            "ProductDelete: xóa theo MaSP (ràng buộc đơn hàng nếu có).",
        ],
        quy_tac=["Staff: danh mục bị giới hạn Điện thoại."],
    )

    add_fr(
        doc, "FR-25", "Quản lý biến thể sản phẩm",
        mo_ta="Từ SP gốc quản lý các phiên bản ROM/RAM/màu: bật/tắt hiển thị, nhân bản, thêm mới.",
        tac_nhan="A3, A4",
        dau_vao="anchorId, bộ lọc q/rom/mau/tt.",
        luong_chinh=[
            "ProductVariants: danh sách biến thể.",
            "ProductVariantToggle: đổi HienThi.",
            "ProductVariantDuplicate / ProductVariantAddNew.",
        ],
    )

    add_fr(
        doc, "FR-26", "Quản lý danh mục và hãng sản xuất",
        mo_ta="Admin CRUD DanhMuc và HangSanXuat trên CatalogManage.",
        tac_nhan="A4",
        luong_thay_the=["Xóa danh mục đang có SP → báo lỗi hoặc chặn xóa."],
    )

    add_heading(doc, "2.1.4.4. Quản lý đơn hàng", level=3)

    add_fr(
        doc, "FR-27", "Danh sách và cập nhật trạng thái đơn",
        mo_ta="Admin/Staff xem đơn, lọc trạng thái, xem chi tiết, đổi trạng thái vận hành.",
        tac_nhan="A3, A4",
        dau_vao="st (lọc trạng thái); id; status mới.",
        luong_chinh=[
            "OrdersList: danh sách + tab/lọc Chờ xác nhận, Đang giao, Hoàn thành, Đã hủy.",
            "OrderDetail: chi tiết + form đổi trạng thái.",
            "OrderStatus POST → UpdateOrderStatus (kiểm tra chuyển trạng thái hợp lệ).",
        ],
    )

    add_fr(
        doc, "FR-28", "Tạo và sửa đơn tại quầy",
        mo_ta="Nhân viên/Admin lập đơn thay khách: chọn khách, SP, số lượng, ship, voucher, PTTT.",
        tac_nhan="A3, A4",
        tien_dieu_kien="StaffOrderEdit: đơn phải Chờ xác nhận.",
        luong_chinh=[
            "StaffOrderCreate: form editor → tạo đơn, trừ kho, áp voucher.",
            "StaffOrderEdit: hoàn kho cũ → áp chi tiết mới.",
            "StaffOrderDelete: xóa đơn (theo quy tắc hoàn kho).",
        ],
    )

    add_heading(doc, "2.1.4.5. Khuyến mãi và tài khoản", level=3)

    add_fr(
        doc, "FR-29", "Quản lý mã giảm giá",
        mo_ta="Admin CRUD MaGiamGia: mã, % hoặc tiền, đơn tối thiểu, hạn, giới hạn lượt, bật/tắt.",
        tac_nhan="A4",
        quy_tac=["Mỗi đơn áp dụng thành công tăng SoLanDaDung."],
    )

    add_fr(
        doc, "FR-30", "Quản lý tài khoản người dùng",
        mo_ta="Admin quản lý khách (toggle khóa), admin, nhân viên (CRUD Staff + gắng NhanVien).",
        tac_nhan="A4",
        luong_chinh=[
            "CustomerAccounts, Administrators: danh sách + UserToggle.",
            "StaffAccounts: StaffAccountCreate/Edit/Delete.",
        ],
    )

    add_heading(doc, "2.1.4.6. Quản trị nội dung (CMS)", level=3)

    add_fr(
        doc, "FR-31", "Cấu hình hệ thống",
        mo_ta="Admin sửa tên shop, hotline, email, logo, bật bảo trì, thông báo banner header.",
        tac_nhan="A4",
        dau_vao="CauHinhSite model.",
    )

    add_fr(
        doc, "FR-32", "Thư viện Media",
        mo_ta="Upload, tìm kiếm, xóa file; chế độ pick=true để chọn ảnh cho form SP/banner/bài viết.",
        tac_nhan="A4",
    )

    add_fr(
        doc, "FR-33", "Quản lý chi nhánh",
        mo_ta="CRUD ChiNhanh hiển thị trang Stores.",
        tac_nhan="A4",
    )

    add_fr(
        doc, "FR-34", "Quản lý Banner quảng cáo",
        mo_ta="CRUD BannerQC: vị trí HOME_TOP, HOME_SUB, CATEGORY; trạng thái, ngày, ảnh, link, thứ tự.",
        tac_nhan="A4",
        quy_tac=["ViTri HOME_TOP: carousel; HOME_SUB: 3 ô mini; CATEGORY: đầu trang Product."],
    )

    add_fr(
        doc, "FR-35", "Quản lý FAQ",
        mo_ta="CRUD FaqMuc cho accordion trang chính sách.",
        tac_nhan="A4",
    )

    add_fr(
        doc, "FR-36", "Hộp thư liên hệ",
        mo_ta="Admin xem tin Contact, lọc, đổi trạng thái xử lý, xóa.",
        tac_nhan="A4",
    )

    add_fr(
        doc, "FR-37", "Quản lý tin tức / bài viết",
        mo_ta="CRUD DanhMucBaiViet và BaiViet (tiêu đề, slug, ảnh, nội dung, trạng thái xuất bản).",
        tac_nhan="A4",
    )

    add_fr(
        doc, "FR-38", "Duyệt yêu cầu thu cũ đổi mới",
        mo_ta="Admin/Staff duyệt giá thu hoặc từ chối yêu cầu khách gửi.",
        tac_nhan="A3, A4",
        dau_vao="maYc, giaThu, ghiChuAdmin hoặc lyDo từ chối.",
        luong_chinh=[
            "TradeInManage: danh sách YeuCauThuCu.",
            "TradeInApprove → Đã duyệt + GiaThuXacNhan.",
            "TradeInReject → Từ chối + ghi chú.",
        ],
    )

    # ========== Matrix & flows ==========
    add_heading(doc, "2.1.5. Ma trận phân quyền chức năng", level=2)
    add_table(
        doc,
        ["Chức năng", "Khách", "Staff", "Admin"],
        [
            ["Duyệt / tìm SP", "✓", "✓", "✓"],
            ["Giỏ hàng & Checkout", "✓", "—", "—"],
            ["Đánh giá SP", "✓", "—", "—"],
            ["Thu cũ / Liên hệ", "✓", "—", "—"],
            ["Quản lý đơn", "—", "✓", "✓"],
            ["Quản lý SP", "—", "✓ (*)", "✓"],
            ["Đơn tại quầy", "—", "✓", "✓"],
            ["Voucher / Báo cáo / CMS", "—", "—", "✓"],
        ],
        caption="Ma trận phân quyền chức năng theo vai trò",
    )
    add_para(doc, "(*) Staff: chỉ danh mục Điện thoại.", indent=True)

    add_heading(doc, "2.1.6. Tóm tắt luồng nghiệp vụ chính", level=2)

    add_heading(doc, "2.1.6.1. Luồng đặt hàng COD", level=3)
    add_numbered(
        doc,
        [
            "Khách đăng nhập.",
            "Thêm sản phẩm vào giỏ (FR-12).",
            "Vào Checkout, nhập thông tin giao hàng, chọn khu vực ship và mã giảm (FR-13).",
            "Chọn COD và xác nhận.",
            "Hệ thống tạo DonHang (Chờ xác nhận), ChiTietDonHang, trừ tồn kho.",
            "Hiển thị OrderConfirmed.",
            "Staff/Admin cập nhật trạng thái: Đang giao → Hoàn thành (FR-27).",
        ],
    )

    add_heading(doc, "2.1.6.2. Luồng thanh toán online (mô phỏng)", level=3)
    add_numbered(
        doc,
        [
            "Bước 1–3 như luồng COD.",
            "Chọn BankTransfer hoặc EWallet.",
            "Lưu PendingCheckout vào Session; chuyển PaymentSimulation (FR-14).",
            "Khách xác nhận đã thanh toán → tạo đơn; hoặc hủy → quay Checkout.",
        ],
    )

    add_heading(doc, "2.1.6.3. Luồng thu cũ đổi mới", level=3)
    add_numbered(
        doc,
        [
            "Khách gửi form TradeIn (FR-19).",
            "Hệ thống tạo YeuCauThuCu: Chờ xác nhận, GiaUocTinhTam.",
            "Staff/Admin xem TradeInManage (FR-38).",
            "Duyệt giá thu hoặc từ chối.",
            "Khách được thông báo qua giao diện (trạng thái yêu cầu).",
        ],
    )

    add_heading(doc, "2.1.7. Bảng tổng hợp mã yêu cầu chức năng", level=2)
    rows = []
    fr_list = [
        ("FR-01", "Hiển thị trang chủ", "Cửa hàng"),
        ("FR-02", "Điều hướng banner", "Cửa hàng"),
        ("FR-03", "Flash Sale", "Cửa hàng"),
        ("FR-04", "Danh sách SP lọc/phân trang", "Cửa hàng"),
        ("FR-05", "Tìm kiếm gợi ý", "Cửa hàng"),
        ("FR-06", "Trang khuyến mãi", "Cửa hàng"),
        ("FR-07", "Chi tiết SP & biến thể", "Cửa hàng"),
        ("FR-08", "Menu catalog strip", "Cửa hàng"),
        ("FR-09", "Đăng ký", "Cửa hàng"),
        ("FR-10", "Đăng nhập/xuất", "Cửa hàng"),
        ("FR-11", "Đổi mật khẩu", "Cửa hàng"),
        ("FR-12", "Giỏ hàng", "Cửa hàng"),
        ("FR-13", "Checkout", "Cửa hàng"),
        ("FR-14", "Thanh toán online demo", "Cửa hàng"),
        ("FR-15", "Quản lý đơn khách", "Cửa hàng"),
        ("FR-16", "Đánh giá SP", "Cửa hàng"),
        ("FR-17", "Ưu đãi HS/SV/GV", "Cửa hàng"),
        ("FR-18", "Liên hệ", "Cửa hàng"),
        ("FR-19", "Thu cũ", "Cửa hàng"),
        ("FR-20", "Chính sách & tin tức", "Cửa hàng"),
        ("FR-21", "Bảo trì", "Hệ thống"),
        ("FR-22", "Dashboard", "Quản trị"),
        ("FR-23", "Báo cáo doanh thu", "Quản trị"),
        ("FR-24", "CRUD sản phẩm", "Quản trị"),
        ("FR-25", "Biến thể SP", "Quản trị"),
        ("FR-26", "Danh mục & hãng", "Quản trị"),
        ("FR-27", "Quản lý đơn", "Quản trị"),
        ("FR-28", "Đơn tại quầy", "Quản trị"),
        ("FR-29", "Voucher", "Quản trị"),
        ("FR-30", "Tài khoản", "Quản trị"),
        ("FR-31", "Cấu hình hệ thống", "CMS"),
        ("FR-32", "Media", "CMS"),
        ("FR-33", "Chi nhánh", "CMS"),
        ("FR-34", "Banner", "CMS"),
        ("FR-35", "FAQ", "CMS"),
        ("FR-36", "Hộp thư liên hệ", "CMS"),
        ("FR-37", "Tin tức", "CMS"),
        ("FR-38", "Duyệt thu cũ", "Quản trị"),
    ]
    for code, name, group in fr_list:
        rows.append([code, name, group])
    add_table(
        doc,
        ["Mã FR", "Tên chức năng", "Nhóm"],
        rows,
        caption="Tổng hợp mã yêu cầu chức năng (FR)",
    )

    add_heading(doc, "2.1.8. Danh mục bảng biểu (mục 2.1)", level=2)
    add_para(
        doc,
        f"Tài liệu mục 2.1 có tổng cộng {_table_index} bảng, đánh số liên tục từ "
        f"Bảng {_TABLE_CHAPTER}.1 đến Bảng {_TABLE_CHAPTER}.{_table_index} theo thứ tự xuất hiện.",
    )

    OUT_DOCS.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT_DOCS)
    try:
        doc.save(OUT_ROOT)
        root_path = OUT_ROOT
    except PermissionError:
        root_path = OUT_ROOT.parent / f"{OUT_ROOT.stem}_moi.docx"
        doc.save(root_path)
    print(f"Created ({_table_index} numbered tables):\n  {OUT_DOCS}\n  {root_path}")


if __name__ == "__main__":
    build()
