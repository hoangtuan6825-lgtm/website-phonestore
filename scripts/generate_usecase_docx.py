# -*- coding: utf-8 -*-
"""Word: Biểu đồ Use case tổng quát + Bảng đặc tả use case — PhoneStore."""

from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

OUT_DOCS = Path(__file__).resolve().parents[1] / "docs" / "2.1_Use_case_va_dac_ta_PhoneStore.docx"
OUT_ROOT = Path(__file__).resolve().parents[2] / "2.1_Use_case_va_dac_ta_PhoneStore.docx"
_CHAPTER = 2
_tbl_n = 0


def _reset_tables():
    global _tbl_n
    _tbl_n = 0


def _caption(title: str) -> str:
    global _tbl_n
    _tbl_n += 1
    return f"Bảng {_CHAPTER}.{_tbl_n}. {title}"


def _font(run, bold=False, size=13):
    run.font.name = "Times New Roman"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    run.font.size = Pt(size)
    run.bold = bold


def set_defaults(doc: Document):
    s = doc.styles["Normal"]
    s.font.name = "Times New Roman"
    s.font.size = Pt(13)
    s.paragraph_format.line_spacing = 1.15
    s.paragraph_format.space_after = Pt(6)
    s.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")


def heading(doc, text, level=1):
    h = doc.add_heading(text, level=level)
    for r in h.runs:
        _font(r)
        r.font.color.rgb = RGBColor(0, 0, 0)


def para(doc, text, bold=False, center=False):
    p = doc.add_paragraph()
    if center:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(text)
    _font(r, bold=bold)


def bullets(doc, items):
    for it in items:
        p = doc.add_paragraph(it, style="List Bullet")
        for r in p.runs:
            _font(r)


def numbered(doc, items):
    for it in items:
        p = doc.add_paragraph(it, style="List Number")
        for r in p.runs:
            _font(r)


def table(doc, headers, rows, caption: str):
    label = _caption(caption)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    _font(p.add_run(label), bold=True, size=12)

    t = doc.add_table(rows=1 + len(rows), cols=len(headers))
    t.style = "Table Grid"
    for i, h in enumerate(headers):
        t.rows[0].cells[i].text = h
        for pr in t.rows[0].cells[i].paragraphs:
            for r in pr.runs:
                _font(r, bold=True, size=12)
    for ri, row in enumerate(rows):
        for ci, val in enumerate(row):
            t.rows[ri + 1].cells[ci].text = val
            for pr in t.rows[ri + 1].cells[ci].paragraphs:
                for r in pr.runs:
                    _font(r, size=12)
    doc.add_paragraph()


def uc_spec(
    doc,
    code: str,
    name: str,
    actor: str,
    desc: str,
    pre: str,
    post: str,
    main: list[str],
    alt: list[str] | None = None,
    exc: list[str] | None = None,
    include_fr: str = "",
):
    heading(doc, f"{code}. {name}", level=3)
    rows = [
        ("Mã use case", code),
        ("Tên use case", name),
        ("Tác nhân chính", actor),
        ("Mô tả", desc),
        ("Tiền điều kiện", pre),
        ("Hậu điều kiện", post),
    ]
    if include_fr:
        rows.append(("Yêu cầu chức năng liên quan", include_fr))
    table(doc, ["Thuộc tính", "Nội dung"], rows, caption=f"Đặc tả use case {code} – thông tin chung")

    flow_rows = [["Luồng chính", "\n".join(f"{i}. {s}" for i, s in enumerate(main, 1))]]
    if alt:
        flow_rows.append(["Luồng thay thế", "\n".join(f"• {s}" for s in alt)])
    if exc:
        flow_rows.append(["Ngoại lệ", "\n".join(f"• {s}" for s in exc)])
    table(doc, ["Loại luồng", "Các bước"], flow_rows, caption=f"Đặc tả use case {code} – luồng xử lý")


# (code, name, actor, desc, pre, post, main, alt, exc, fr)
USE_CASES: list[tuple] = [
    (
        "UC-01", "Duyệt trang chủ", "Khách vãng lai, Khách hàng",
        "Người dùng xem trang chủ với banner, flash sale, sản phẩm nổi bật và thương hiệu.",
        "Website không bật chế độ bảo trì (hoặc người dùng là Admin/Staff).",
        "Trang chủ hiển thị đầy đủ nội dung theo cấu hình và banner đang chạy.",
        [
            "Người dùng truy cập URL trang chủ (/Home/Index).",
            "Hệ thống tải banner HOME_TOP, HOME_SUB, danh sách sản phẩm khuyến mãi và gợi ý.",
            "Hệ thống hiển thị giao diện trang chủ.",
        ],
        ["Không có banner → hiển thị layout mặc định/gradient."],
        None, "FR-01, FR-02, FR-03",
    ),
    (
        "UC-02", "Tra cứu và lọc sản phẩm", "Khách vãng lai, Khách hàng",
        "Xem danh sách sản phẩm theo danh mục, hãng, giá, RAM, ROM, từ khóa; phân trang.",
        "—",
        "Danh sách sản phẩm thỏa điều kiện lọc được hiển thị.",
        [
            "Người dùng mở trang danh mục (/Product/Index) hoặc dùng menu catalog.",
            "Người dùng chọn bộ lọc (danh mục, hãng, giá, RAM, ROM) hoặc nhập từ khóa.",
            "Hệ thống truy vấn sản phẩm HienThi=true và phân trang (8 SP/trang).",
            "Hệ thống hiển thị lưới sản phẩm và banner CATEGORY (nếu có).",
        ],
        ["Tìm kiếm gợi ý AJAX trên header (SearchSuggest) khi gõ từ khóa."],
        ["Không có kết quả → thông báo danh sách trống."],
        "FR-04, FR-05, FR-08",
    ),
    (
        "UC-03", "Xem chi tiết sản phẩm", "Khách vãng lai, Khách hàng",
        "Xem thông tin đầy đủ sản phẩm, chọn biến thể ROM/RAM/màu, xem đánh giá.",
        "Sản phẩm tồn tại và HienThi=true.",
        "Trang chi tiết hiển thị đúng sản phẩm/biến thể được chọn.",
        [
            "Người dùng chọn một sản phẩm từ danh sách.",
            "Hệ thống hiển thị ảnh, giá, thông số, mô tả và đánh giá.",
            "Người dùng chọn chip biến thể (nếu có).",
            "Hệ thống tải thông tin biến thể tương ứng (VariantChips).",
        ],
        None,
        ["Sản phẩm không tồn tại → lỗi 404."],
        "FR-07",
    ),
    (
        "UC-04", "Xem sản phẩm khuyến mãi", "Khách vãng lai, Khách hàng",
        "Xem trang tập hợp sản phẩm đang giảm giá (GiaGoc > Gia).",
        "—",
        "Danh sách sản phẩm khuyến mãi được hiển thị.",
        [
            "Người dùng truy cập /Product/Promotion.",
            "Hệ thống lọc sản phẩm có giá khuyến mãi và phân trang.",
            "Hiển thị kết quả (có nhãn ưu đãi HS/SV/GV nếu session đã xác minh).",
        ],
        None, None, "FR-06, FR-17",
    ),
    (
        "UC-05", "Đăng ký tài khoản", "Khách vãng lai",
        "Tạo tài khoản khách hàng mới để mua hàng.",
        "Username chưa tồn tại trong hệ thống.",
        "Tài khoản Customer và hồ sơ KhachHang được tạo.",
        [
            "Người dùng mở form đăng ký.",
            "Nhập username, mật khẩu, họ tên, SĐT, email, địa chỉ.",
            "Hệ thống validate dữ liệu.",
            "Hệ thống hash mật khẩu BCrypt và lưu DB.",
            "Chuyển hướng trang đăng nhập kèm thông báo thành công.",
        ],
        None,
        ["Username trùng → hiển thị lỗi, không tạo tài khoản."],
        "FR-09",
    ),
    (
        "UC-06", "Đăng nhập / Đăng xuất", "Khách, Nhân viên, Admin",
        "Xác thực người dùng và thiết lập phiên làm việc (Session).",
        "Đối với đăng nhập: có tài khoản hợp lệ.",
        "Session chứa MaTK, Role, Username; Customer có MaKH.",
        [
            "Người dùng nhập username và mật khẩu.",
            "Hệ thống xác thực BCrypt và kiểm tra TrangThai.",
            "Ghi Session và chuyển hướng (trang chủ, admin hoặc returnUrl).",
            "Đăng xuất: xóa Session, về trang chủ.",
        ],
        ["Staff/Admin → Dashboard; Customer → trang trước đó."],
        ["Sai mật khẩu; tài khoản bị khóa."],
        "FR-10",
    ),
    (
        "UC-07", "Đổi mật khẩu", "Khách hàng, Nhân viên, Admin",
        "Người dùng đã đăng nhập thay đổi mật khẩu.",
        "Đã đăng nhập.",
        "Mật khẩu mới được lưu (hash).",
        [
            "Người dùng mở form đổi mật khẩu.",
            "Nhập mật khẩu cũ, mật khẩu mới và xác nhận.",
            "Hệ thống kiểm tra mật khẩu cũ.",
            "Cập nhật PasswordHash và thông báo thành công.",
        ],
        None,
        ["Mật khẩu cũ sai → không cập nhật."],
        "FR-11",
    ),
    (
        "UC-08", "Quản lý giỏ hàng", "Khách hàng",
        "Thêm, sửa số lượng, xóa sản phẩm trong giỏ.",
        "Đã đăng nhập với vai trò Customer.",
        "Giỏ hàng phản ánh đúng thao tác người dùng; badge header cập nhật.",
        [
            "Khách chọn «Thêm vào giỏ» từ thẻ SP hoặc trang chi tiết.",
            "Hệ thống kiểm tra tồn kho và HienThi.",
            "Cộng dồn dòng giỏ hoặc tạo dòng mới.",
            "Khách có thể sửa qty hoặc xóa dòng tại /Cart/Index.",
        ],
        None,
        ["Hết hàng / SP ẩn → thông báo lỗi."],
        "FR-12",
    ),
    (
        "UC-09", "Đặt hàng (Checkout)", "Khách hàng",
        "Xác nhận thông tin giao hàng, phí ship, voucher và tạo đơn.",
        "Giỏ hàng không rỗng; đã đăng nhập.",
        "Đơn hàng được tạo (COD) hoặc chuyển bước thanh toán online.",
        [
            "Khách mở trang Checkout.",
            "Hệ thống tính tạm tính, phí ship, giảm giá voucher.",
            "Khách nhập/chỉnh thông tin nhận hàng, chọn khu vực ship và PTTT.",
            "Khách xác nhận đặt hàng.",
            "Nếu COD: tạo DonHang, trừ kho → OrderConfirmed.",
            "Nếu online: lưu PendingCheckout → chuyển UC-10.",
        ],
        ["Áp dụng mã giảm giá hợp lệ."],
        ["Giỏ trống; voucher không hợp lệ → báo lỗi."],
        "FR-13",
    ),
    (
        "UC-10", "Thanh toán online (mô phỏng)", "Khách hàng",
        "Mô phỏng quét QR/chuyển khoản trước khi tạo đơn.",
        "Session có PendingCheckout hợp lệ.",
        "Đơn được tạo sau xác nhận, hoặc hủy và quay Checkout.",
        [
            "Hệ thống hiển thị PaymentSimulation với tổng tiền.",
            "Khách xác nhận đã thanh toán.",
            "Hệ thống tạo đơn, xóa pending, hiển thị OrderConfirmed.",
        ],
        ["Khách hủy → xóa pending, quay Checkout."],
        None, "FR-14",
    ),
    (
        "UC-11", "Theo dõi và hủy đơn hàng", "Khách hàng",
        "Xem lịch sử đơn, chi tiết; hủy đơn khi còn chờ xác nhận.",
        "Đã đăng nhập; đơn thuộc khách hiện tại.",
        "Thông tin đơn hiển thị; hủy thành công thì trạng thái Đã hủy và hoàn kho.",
        [
            "Khách mở MyOrders.",
            "Chọn đơn xem MyOrderDetail.",
            "Nếu trạng thái «Chờ xác nhận», khách có thể hủy.",
            "Hệ thống cập nhật trạng thái và hoàn SoLuong.",
        ],
        None,
        ["Hủy đơn đã xử lý → từ chối."],
        "FR-15",
    ),
    (
        "UC-12", "Đánh giá sản phẩm", "Khách hàng",
        "Gửi điểm sao và nội dung đánh giá trên trang chi tiết.",
        "Đã đăng nhập.",
        "Bản ghi DanhGia được lưu và hiển thị.",
        [
            "Khách nhập số sao và nội dung (tùy chọn).",
            "Submit form đánh giá.",
            "Hệ thống lưu và refresh danh sách đánh giá.",
        ],
        None, None, "FR-16",
    ),
    (
        "UC-13", "Gửi tin liên hệ", "Khách vãng lai, Khách hàng",
        "Gửi câu hỏi/khiếu nại qua form Contact.",
        "—",
        "TinNhanLienHe lưu DB; admin xử lý sau.",
        [
            "Người dùng điền form liên hệ.",
            "Hệ thống validate.",
            "Lưu tin nhắn và hiển thị thông báo thành công.",
        ],
        None, None, "FR-18",
    ),
    (
        "UC-14", "Gửi yêu cầu thu cũ đổi mới", "Khách hàng",
        "Khách mô tả máy cũ để cửa hàng báo giá thu.",
        "Đã đăng nhập (khi gửi).",
        "YeuCauThuCu trạng thái Chờ xác nhận; có giá ước tính tạm.",
        [
            "Khách điền form TradeIn (model, hãng, tình trạng).",
            "Hệ thống tính GiaUocTinhTam (demo).",
            "Lưu yêu cầu và thông báo đã tiếp nhận.",
        ],
        None, None, "FR-19",
    ),
    (
        "UC-15", "Đọc nội dung hỗ trợ và tin tức", "Khách vãng lai, Khách hàng",
        "Xem chính sách (giao hàng, đổi trả, bảo hành), FAQ, chi nhánh, bài viết.",
        "—",
        "Nội dung CMS/tĩnh được hiển thị.",
        [
            "Người dùng chọn mục menu tương ứng.",
            "Hệ thống load FAQ, ChiNhanh hoặc BaiViet.",
            "Hiển thị trang.",
        ],
        None, None, "FR-20",
    ),
    (
        "UC-16", "Xác minh ưu đãi HS/SV/GV", "Khách hàng",
        "Xác minh vai trò sinh viên/giáo viên (demo) để nhãn khuyến mãi.",
        "Đã đăng nhập.",
        "Session EduDiscountVerified được ghi.",
        [
            "Khách chọn vai trò và nhập mã trường.",
            "Hệ thống đối chiếu mã demo.",
            "Ghi session và thông báo thành công.",
        ],
        None,
        ["Mã sai → từ chối."],
        "FR-17",
    ),
    (
        "UC-17", "Xem Dashboard quản trị", "Nhân viên, Admin",
        "Tổng quan KPI đơn hàng; Admin thêm doanh thu và biểu đồ.",
        "Đã đăng nhập Staff hoặc Admin.",
        "Dashboard hiển thị số liệu thống kê.",
        [
            "Người dùng truy cập /Admin/Index.",
            "Hệ thống tổng hợp đơn theo trạng thái và doanh thu (Admin).",
            "Hiển thị biểu đồ và thẻ KPI.",
        ],
        None, None, "FR-22",
    ),
    (
        "UC-18", "Xem báo cáo doanh thu", "Admin",
        "Xem doanh thu theo tháng từ đơn hoàn thành.",
        "Đăng nhập Admin.",
        "Bảng/biểu đồ doanh thu theo tháng.",
        [
            "Admin mở RevenueReport.",
            "Hệ thống truy vấn đơn Hoàn thành theo tháng.",
            "Hiển thị báo cáo.",
        ],
        None, None, "FR-23",
    ),
    (
        "UC-19", "Quản lý sản phẩm", "Nhân viên, Admin",
        "CRUD sản phẩm; upload ảnh; Staff giới hạn danh mục Điện thoại.",
        "Đăng nhập Staff/Admin.",
        "Dữ liệu SanPham được cập nhật trên DB.",
        [
            "Người dùng mở danh sách sản phẩm.",
            "Thêm/Sửa/Xóa qua form; upload ảnh tùy chọn.",
            "Hệ thống validate và lưu.",
        ],
        ["Staff chỉ thao tác SP danh mục Điện thoại."],
        ["Xóa SP có ràng buộc đơn hàng → báo lỗi."],
        "FR-24",
    ),
    (
        "UC-20", "Quản lý biến thể sản phẩm", "Nhân viên, Admin",
        "Quản lý các phiên bản ROM/RAM/màu của một dòng sản phẩm.",
        "SP gốc tồn tại.",
        "Biến thể được tạo/ẩn/hiện theo thao tác.",
        [
            "Mở ProductVariants từ SP gốc.",
            "Bật/tắt hiển thị, nhân bản hoặc thêm biến thể mới.",
            "Hệ thống lưu thay đổi.",
        ],
        None, None, "FR-25",
    ),
    (
        "UC-21", "Quản lý danh mục và hãng", "Admin",
        "CRUD DanhMuc và HangSanXuat.",
        "Đăng nhập Admin.",
        "Danh mục/hãng cập nhật trên catalog.",
        [
            "Admin mở CatalogManage.",
            "Thêm/sửa/xóa danh mục hoặc hãng.",
            "Hệ thống lưu và phản ánh menu cửa hàng.",
        ],
        None,
        ["Xóa danh mục đang có SP → chặn hoặc báo lỗi."],
        "FR-26",
    ),
    (
        "UC-22", "Quản lý đơn hàng", "Nhân viên, Admin",
        "Xem danh sách, chi tiết, cập nhật trạng thái đơn.",
        "Đăng nhập Staff/Admin.",
        "Trạng thái đơn được cập nhật theo nghiệp vụ.",
        [
            "Mở OrdersList, lọc theo trạng thái.",
            "Xem OrderDetail.",
            "Chọn trạng thái mới (Chờ xác nhận → Đang giao → Hoàn thành / Đã hủy).",
            "Hệ thống Validate chuyển trạng thái và lưu.",
        ],
        None, None, "FR-27",
    ),
    (
        "UC-23", "Lập đơn tại quầy", "Nhân viên, Admin",
        "Tạo/sửa/xóa đơn thay khách tại cửa hàng.",
        "Tạo: có khách và SP; Sửa: đơn Chờ xác nhận.",
        "Đơn và tồn kho đồng bộ với chi tiết mới.",
        [
            "Staff mở StaffOrderCreate, chọn khách và SP.",
            "Nhập ship, voucher, PTTT; xác nhận.",
            "Hệ thống tạo đơn và trừ kho.",
            "Sửa đơn: hoàn kho cũ → áp chi tiết mới.",
        ],
        None,
        ["Sửa đơn không ở trạng thái Chờ xác nhận → từ chối."],
        "FR-28",
    ),
    (
        "UC-24", "Quản lý mã giảm giá", "Admin",
        "CRUD voucher, bật/tắt, theo dõi lượt dùng.",
        "Admin đăng nhập.",
        "MaGiamGia cập nhật; áp dụng khi checkout.",
        [
            "Admin mở VoucherList.",
            "Thêm/sửa/xóa/bật/tắt voucher.",
            "Khách áp dụng tại Checkout theo quy tắc.",
        ],
        None, None, "FR-29",
    ),
    (
        "UC-25", "Quản lý tài khoản người dùng", "Admin",
        "Quản lý khách, admin, nhân viên.",
        "Admin đăng nhập.",
        "Tài khoản được tạo/khóa/cập nhật.",
        [
            "Xem danh sách theo loại tài khoản.",
            "Toggle khóa/mở hoặc CRUD nhân viên.",
            "Gắn hồ sơ NhanVien khi tạo staff.",
        ],
        None, None, "FR-30",
    ),
    (
        "UC-26", "Cấu hình hệ thống website", "Admin",
        "Sửa tên shop, hotline, bảo trì, thông báo header.",
        "Admin đăng nhập.",
        "CauHinhSite cập nhật; có hiệu lực ngay (cache).",
        [
            "Admin mở SystemSettings.",
            "Chỉnh các trường cấu hình.",
            "Lưu và áp dụng (kể cả CheDoBaoTri).",
        ],
        None, None, "FR-31",
    ),
    (
        "UC-27", "Quản lý thư viện Media", "Admin",
        "Upload và quản lý file ảnh/tài nguyên.",
        "Admin đăng nhập.",
        "TapTinMedia được thêm/xóa.",
        [
            "Upload file qua MediaLibrary.",
            "Tìm kiếm, xóa file.",
            "Chế độ pick: chọn URL cho form SP/banner.",
        ],
        None, None, "FR-32",
    ),
    (
        "UC-28", "Quản lý chi nhánh", "Admin",
        "CRUD thông tin cửa hàng/chi nhánh.",
        "Admin đăng nhập.",
        "ChiNhanh hiển thị trên trang Stores.",
        [
            "Mở BranchesManage.",
            "Thêm/sửa/xóa chi nhánh.",
            "Lưu DB.",
        ],
        None, None, "FR-33",
    ),
    (
        "UC-29", "Quản lý Banner quảng cáo", "Admin",
        "CRUD banner HOME_TOP, HOME_SUB, CATEGORY.",
        "Admin đăng nhập.",
        "Banner hiển thị trên storefront theo vị trí và lịch.",
        [
            "Mở BannerManage.",
            "Nhập vị trí, ảnh, link, thứ tự, ngày, trạng thái.",
            "Lưu; cửa hàng load banner Đang chạy.",
        ],
        None, None, "FR-34",
    ),
    (
        "UC-30", "Quản lý FAQ", "Admin",
        "CRUD câu hỏi thường gặp.",
        "Admin đăng nhập.",
        "FAQ hiển thị trên trang chính sách.",
        ["Mở FaqManage.", "Thêm/sửa/xóa FAQ.", "Lưu."],
        None, None, "FR-35",
    ),
    (
        "UC-31", "Xử lý hộp thư liên hệ", "Admin",
        "Đọc và cập nhật trạng thái tin nhắn khách.",
        "Admin đăng nhập.",
        "TinNhanLienHe được đánh dấu xử lý hoặc xóa.",
        [
            "Mở ContactInbox.",
            "Xem ContactDetail.",
            "Đổi trạng thái hoặc xóa.",
        ],
        None, None, "FR-36",
    ),
    (
        "UC-32", "Quản lý tin tức / bài viết", "Admin",
        "CRUD danh mục và bài viết CMS.",
        "Admin đăng nhập.",
        "BaiViet xuất bản hiển thị TinTuc.",
        [
            "Quản lý danh mục bài viết.",
            "Soạn/sửa bài (tiêu đề, slug, nội dung, ảnh).",
            "Xuất bản hoặc nháp.",
        ],
        None, None, "FR-37",
    ),
    (
        "UC-33", "Duyệt yêu cầu thu cũ", "Nhân viên, Admin",
        "Xác nhận giá thu hoặc từ chối yêu cầu khách.",
        "Có YeuCauThuCu trạng thái Chờ xác nhận.",
        "Trạng thái Đã duyệt (có giá thu) hoặc Từ chối.",
        [
            "Mở TradeInManage.",
            "Chọn yêu cầu.",
            "Nhập giá thu và duyệt, hoặc từ chối kèm lý do.",
            "Hệ thống cập nhật trạng thái và ngày xử lý.",
        ],
        None, None, "FR-38",
    ),
    (
        "UC-34", "Vận hành hệ thống (migration, seed, bảo trì)", "Hệ thống, Admin",
        "Khởi tạo DB, seed dữ liệu mẫu; middleware chế độ bảo trì.",
        "App khởi động; Admin có thể bật bảo trì.",
        "Schema DB đồng bộ; dữ liệu seed; khách thấy trang bảo trì nếu bật.",
        [
            "Khi start app: Database.Migrate() và DbSeeder.Seed().",
            "Admin bật CheDoBaoTri trong cấu hình.",
            "Middleware chuyển khách sang Maintenance.",
        ],
        None, None, "FR-21, FR-34 (hệ thống)",
    ),
]


def build():
    _reset_tables()
    doc = Document()
    set_defaults(doc)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _font(p.add_run("2.1 ĐẶC TẢ YÊU CẦU CHỨC NĂNG"), bold=True, size=16)
    p2 = doc.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _font(p2.add_run("(Phần: Biểu đồ Use case tổng quát và Bảng đặc tả Use case)"), size=13)

    # --- Diagram section ---
    heading(doc, "2.1.1. Biểu đồ Use case tổng quát", level=2)
    para(
        doc,
        "Biểu đồ Use case tổng quát mô tả các chức năng chính của hệ thống PhoneStore và mối quan hệ "
        "giữa tác nhân (Actor) với từng chức năng (Use case). Hệ thống gồm bốn tác nhân chính: "
        "Khách vãng lai, Khách hàng, Nhân viên, Quản trị viên; tác nhân Hệ thống hỗ trợ các xử lý tự động.",
    )

    heading(doc, "2.1.1.1. Ký hiệu và quy ước", level=3)
    bullets(
        doc,
        [
            "Hình người que: Actor (tác nhân).",
            "Hình elip: Use case (chức năng).",
            "Khung hệ thống (boundary): «Hệ thống PhoneStore».",
            "Đường liên kết: Actor tham gia Use case.",
            "«include» / «extend»: UC-09 include UC-10 khi thanh toán online; UC-02 include tìm kiếm gợi ý.",
        ],
    )

    heading(doc, "2.1.1.2. Mô tả cấu trúc biểu đồ", level=3)
    table(
        doc,
        ["Gói (Package)", "Use case tiêu biểu", "Tác nhân"],
        [
            ["Cửa hàng trực tuyến", "UC-01…UC-16", "Khách vãng lai, Khách hàng"],
            ["Quản trị & vận hành", "UC-17…UC-33", "Nhân viên, Admin"],
            ["Hệ thống", "UC-34", "Hệ thống, Admin"],
        ],
        caption="Phân nhóm use case trên biểu đồ tổng quát",
    )

    heading(doc, "2.1.1.3. Sơ đồ Use case (mô tả dạng văn bản)", level=3)
    para(doc, "Sơ đồ tổng quát được mô tả như sau (có thể vẽ lại bằng StarUML, Visual Paradigm hoặc draw.io):", bold=True)

    diagram_text = """
    ┌────────────────────────── HỆ THỐNG PHONESTORE ──────────────────────────┐
    │  CỬA HÀNG:  Duyệt trang chủ | Tra cứu SP | Chi tiết SP | Khuyến mãi      │
    │             Đăng ký | Đăng nhập | Giỏ hàng | Đặt hàng | Thanh toán demo  │
    │             Theo dõi đơn | Đánh giá | Liên hệ | Thu cũ | Tin tức/chính sách│
    │  QUẢN TRỊ:  Dashboard | Báo cáo | QL SP/biến thể | QL đơn | Đơn quầy      │
    │             Voucher | Tài khoản | CMS (cấu hình, media, banner, FAQ, tin) │
    │             Duyệt thu cũ                                                   │
    │  HỆ THỐNG:  Migration/Seed | Chế độ bảo trì                               │
    └──────────────────────────────────────────────────────────────────────────┘
         ▲              ▲                    ▲                 ▲
         │              │                    │                 │
    Khách vãng lai  Khách hàng          Nhân viên          Admin
    """
    p = doc.add_paragraph()
    run = p.add_run(diagram_text.strip())
    _font(run, size=11)
    run.font.name = "Courier New"

    heading(doc, "2.1.1.4. Ma trận Actor – Use case", level=3)
    matrix_rows = []
    for code, name, actor, *_ in USE_CASES:
        matrix_rows.append([code, name, actor])
    table(
        doc,
        ["Mã UC", "Tên use case", "Tác nhân tham gia"],
        matrix_rows,
        caption="Ma trận liên kết tác nhân và use case",
    )

    # --- Summary table ---
    heading(doc, "2.1.2. Bảng danh sách Use case", level=2)
    summary = []
    for i, (code, name, actor, desc, *_rest) in enumerate(USE_CASES, 1):
        pkg = "Cửa hàng" if int(code.split("-")[1]) <= 16 else ("Quản trị" if int(code.split("-")[1]) <= 33 else "Hệ thống")
        summary.append([str(i), code, name, pkg, actor])
    table(
        doc,
        ["STT", "Mã UC", "Tên use case", "Nhóm", "Tác nhân"],
        summary,
        caption="Danh sách tổng hợp các use case của hệ thống",
    )

    # --- Detailed specs ---
    heading(doc, "2.1.3. Bảng đặc tả chi tiết các Use case", level=2)
    para(
        doc,
        "Mỗi use case được đặc tả theo mẫu thống nhất: thông tin chung (bảng thuộc tính) "
        "và luồng xử lý (bảng các bước). Mã UC liên kết với mã FR trong đặc tả yêu cầu chức năng.",
    )

    heading(doc, "2.1.3.1. Nhóm cửa hàng trực tuyến", level=3)
    for uc in USE_CASES[:16]:
        uc_spec(doc, *uc)

    heading(doc, "2.1.3.2. Nhóm quản trị", level=3)
    for uc in USE_CASES[16:33]:
        uc_spec(doc, *uc)

    heading(doc, "2.1.3.3. Nhóm hệ thống", level=3)
    for uc in USE_CASES[33:]:
        uc_spec(doc, *uc)

    # Relations table
    heading(doc, "2.1.4. Quan hệ giữa các Use case", level=2)
    table(
        doc,
        ["Use case nguồn", "Quan hệ", "Use case đích", "Giải thích"],
        [
            ["UC-09 Đặt hàng", "«include»", "UC-10 Thanh toán online", "Khi PTTT là chuyển khoản/ví."],
            ["UC-02 Tra cứu SP", "«extend»", "UC-05 Tìm kiếm gợi ý", "Gợi ý AJAX trên header."],
            ["UC-06 Đăng nhập", "«include»", "UC-08…UC-11", "Các UC khách phải đăng nhập trước."],
            ["UC-19 QL SP", "«include»", "UC-20 QL biến thể", "Từ danh sách SP vào variants."],
            ["UC-34 Hệ thống", "«include»", "Tất cả UC", "Migration/seed khi khởi động app."],
        ],
        caption="Quan hệ include/extend giữa các use case",
    )

    heading(doc, "2.1.5. Danh mục bảng biểu", level=2)
    para(
        doc,
        f"Tài liệu gồm {_tbl_n} bảng, đánh số liên tục Bảng {_CHAPTER}.1 đến Bảng {_CHAPTER}.{_tbl_n}.",
    )

    OUT_DOCS.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT_DOCS)
    try:
        doc.save(OUT_ROOT)
        root = OUT_ROOT
    except PermissionError:
        root = OUT_ROOT.parent / f"{OUT_ROOT.stem}_moi.docx"
        doc.save(root)
    print(f"Created ({_tbl_n} tables, {len(USE_CASES)} use cases):\n  {OUT_DOCS}\n  {root}")


if __name__ == "__main__":
    build()
