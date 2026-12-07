# -*- coding: utf-8 -*-
"""Sinh sơ đồ minh họa đẹp hơn cho báo cáo BTL."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT = Path(r"C:\Users\Admin\Documents\PhoneStore\docs\baocao_figures")
OUT.mkdir(parents=True, exist_ok=True)

W, H = 1200, 700
BG = (248, 250, 252)
NAVY = (31, 78, 121)
ACCENT = (192, 57, 43)
TEAL = (22, 160, 133)
GRAY = (52, 73, 94)
LIGHT = (236, 240, 241)
WHITE = (255, 255, 255)


def font(size, bold=False):
    candidates = [
        r"C:\Windows\Fonts\timesbd.ttf" if bold else r"C:\Windows\Fonts\times.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\tahomabd.ttf" if bold else r"C:\Windows\Fonts\tahoma.ttf",
    ]
    for c in candidates:
        try:
            return ImageFont.truetype(c, size)
        except OSError:
            continue
    return ImageFont.load_default()


def rounded(draw, box, fill, outline=None, width=2, radius=14):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def title(draw, text, y=24):
    f = font(28, True)
    bbox = draw.textbbox((0, 0), text, font=f)
    tw = bbox[2] - bbox[0]
    draw.text(((W - tw) / 2, y), text, fill=NAVY, font=f)


def box_text(draw, xy, wh, lines, fill=LIGHT, outline=NAVY, title_line=None):
    x, y = xy
    w, h = wh
    rounded(draw, (x, y, x + w, y + h), fill=fill, outline=outline, width=2)
    ty = y + 14
    if title_line:
        draw.text((x + 14, ty), title_line, fill=NAVY, font=font(18, True))
        ty += 32
    for line in lines:
        draw.text((x + 14, ty), line, fill=GRAY, font=font(15))
        ty += 24


def arrow(draw, start, end, color=NAVY):
    draw.line([start, end], fill=color, width=3)
    # simple arrow head
    x2, y2 = end
    draw.polygon([(x2, y2), (x2 - 10, y2 - 7), (x2 - 10, y2 + 7)], fill=color)


def save(img, name):
    path = OUT / name
    img.save(path, "PNG")
    print("wrote", path)


def fig_architecture():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    title(d, "Kien truc tong quan PhoneStore")
    layers = [
        (60, 90, 1080, 110, "Trinh duyet (Chrome/Edge) — UI Storefront & Admin", (232, 245, 233)),
        (60, 230, 1080, 110, "ASP.NET Core MVC — Controllers / Views / Session / Antiforgery", (227, 242, 253)),
        (60, 370, 500, 120, "Nghiep vu\nCart · Order · Voucher\nPayment · Phan quyen", (255, 243, 224)),
        (640, 370, 500, 120, "Tich hop\nVNPay/MoMo Demo\nBank QR · CMS", (252, 228, 236)),
        (60, 520, 1080, 110, "Entity Framework Core + SQL Server (SanPham, DonHang, TaiKhoan...)", (243, 229, 245)),
    ]
    for x, y, w, h, text, fill in layers:
        rounded(d, (x, y, x + w, y + h), fill=fill, outline=NAVY, width=2)
        lines = text.split("\n")
        ty = y + (h - 24 * len(lines)) / 2
        for line in lines:
            bbox = d.textbbox((0, 0), line, font=font(17, True))
            tw = bbox[2] - bbox[0]
            d.text((x + (w - tw) / 2, ty), line, fill=NAVY, font=font(17, True))
            ty += 26
    for y in (200, 340, 490):
        d.line([(600, y), (600, y + 28)], fill=ACCENT, width=3)
    save(img, "fig01_kien_truc.png")


def fig_cod_flow():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    title(d, "Luong E2E mua hang COD")
    steps = [
        (40, "Dang nhap"),
        (190, "Chon SP\n+ mau/ROM"),
        (340, "Them gio"),
        (490, "Checkout\n(form)"),
        (640, "Chon COD"),
        (790, "Tao don\ntru kho"),
        (940, "Order\nConfirmed"),
    ]
    y = 280
    for i, (x, label) in enumerate(steps):
        rounded(d, (x, y, x + 130, y + 100), fill=WHITE, outline=NAVY, width=2)
        lines = label.split("\n")
        ty = y + 30
        for line in lines:
            bbox = d.textbbox((0, 0), line, font=font(14, True))
            tw = bbox[2] - bbox[0]
            d.text((x + (130 - tw) / 2, ty), line, fill=NAVY, font=font(14, True))
            ty += 22
        if i < len(steps) - 1:
            d.line([(x + 130, y + 50), (steps[i + 1][0], y + 50)], fill=ACCENT, width=3)
            d.polygon(
                [
                    (steps[i + 1][0], y + 50),
                    (steps[i + 1][0] - 10, y + 44),
                    (steps[i + 1][0] - 10, y + 56),
                ],
                fill=ACCENT,
            )
    d.text((60, 450), "Hau dieu kien: DonHang = Cho xac nhan; ton kho giam; hien thi MyOrders.", fill=GRAY, font=font(16))
    d.text((60, 490), "Moi truong: http://localhost:5077 | Tai khoan: khachdemo / User@123", fill=GRAY, font=font(15))
    save(img, "fig02_luong_cod.png")


def fig_pyramid():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    title(d, "Kim tu thap kiem thu PhoneStore")
    # triangles as trapezoids
    bands = [
        (420, 120, 360, 110, "System / E2E + Automation smoke\n320 ST + Selenium", (252, 228, 236)),
        (300, 240, 600, 130, "Integration Test\n320 IT — Auth↔Cart↔Checkout↔Payment↔Admin", (227, 242, 253)),
        (160, 380, 880, 160, "Unit Test\n360 UT — EP/BVA validate, ship, voucher, variant key", (232, 245, 233)),
    ]
    for x, y, w, h, text, fill in bands:
        rounded(d, (x, y, x + w, y + h), fill=fill, outline=NAVY, width=2, radius=8)
        lines = text.split("\n")
        ty = y + h / 2 - 16
        for line in lines:
            bbox = d.textbbox((0, 0), line, font=font(16, True))
            tw = bbox[2] - bbox[0]
            d.text((x + (w - tw) / 2, ty), line, fill=NAVY, font=font(16, True))
            ty += 28
    d.text((80, 580), "Nhieu test nhanh o tang duoi; it nhung gia tri cao o tang E2E (dung tinh than kim tu thap).", fill=GRAY, font=font(15))
    save(img, "fig03_kim_tu_thap.png")


def fig_roles():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    title(d, "Phan quyen vai tro tren PhoneStore")
    roles = [
        (50, "Guest", ["Xem catalog", "Tim kiem", "Khong /Cart", "Login bat buoc"], (236, 240, 241)),
        (340, "Customer", ["Gio hang", "Checkout", "MyOrders", "Danh gia SP"], (232, 245, 233)),
        (630, "Staff", ["Quan ly SP", "Xu ly don", "Gioi han AdminOnly", "Khong voucher list"], (227, 242, 253)),
        (920, "Admin", ["Toan quyen", "Voucher/CMS", "Bao cao", "Bao tri web"], (252, 228, 236)),
    ]
    for x, name, items, fill in roles:
        rounded(d, (x, 140, x + 230, 520), fill=fill, outline=NAVY, width=2)
        bbox = d.textbbox((0, 0), name, font=font(22, True))
        tw = bbox[2] - bbox[0]
        d.text((x + (230 - tw) / 2, 170), name, fill=NAVY, font=font(22, True))
        ty = 230
        for it in items:
            d.text((x + 24, ty), "• " + it, fill=GRAY, font=font(15))
            ty += 40
    save(img, "fig04_vai_tro.png")


def fig_payment():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    title(d, "Cac nhanh thanh toan PhoneStore")
    rounded(d, (480, 100, 720, 180), fill=WHITE, outline=NAVY, width=2)
    d.text((530, 125), "Checkout", fill=NAVY, font=font(20, True))
    branches = [
        (40, 280, "COD", "Tao don ngay\nCho xac nhan\nTru kho", TEAL),
        (320, 280, "BankTransfer", "Pending session\nQR / Confirm\nRoi moi tao don", NAVY),
        (600, 280, "VNPay Demo", "Cho thanh toan\n/Payment/Demo\npaid=true/false", ACCENT),
        (880, 280, "MoMo Demo", "Cho thanh toan\nHosted demo\nPay again / Huy", (142, 68, 173)),
    ]
    for x, y, name, desc, color in branches:
        d.line([(600, 180), (x + 110, y)], fill=color, width=2)
        rounded(d, (x, y, x + 220, y + 220), fill=WHITE, outline=color, width=3)
        d.text((x + 30, y + 24), name, fill=color, font=font(18, True))
        ty = y + 70
        for line in desc.split("\n"):
            d.text((x + 20, ty), line, fill=GRAY, font=font(14))
            ty += 28
    save(img, "fig05_thanh_toan.png")


def fig_selenium():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    title(d, "Mo hinh Automation Selenium + NUnit")
    boxes = [
        (80, 140, 280, 160, "Tests\nAuth / Catalog\nCartCheckout", (252, 228, 236)),
        (420, 140, 280, 160, "Page Objects\nLogin / Home\nProduct / Cart", (227, 242, 253)),
        (760, 140, 280, 160, "WebDriver\nChrome\nSelenium Manager", (232, 245, 233)),
        (250, 380, 300, 160, "Config\nBaseUrl · Headless\nTai khoan demo", (255, 243, 224)),
        (620, 380, 300, 160, "SUT\nlocalhost:5077\nPhoneStore MVC", (243, 229, 245)),
    ]
    for x, y, w, h, text, fill in boxes:
        rounded(d, (x, y, x + w, y + h), fill=fill, outline=NAVY, width=2)
        lines = text.split("\n")
        ty = y + 35
        for line in lines:
            bbox = d.textbbox((0, 0), line, font=font(16, True))
            tw = bbox[2] - bbox[0]
            d.text((x + (w - tw) / 2, ty), line, fill=NAVY, font=font(16, True))
            ty += 28
    d.line([(360, 220), (420, 220)], fill=ACCENT, width=3)
    d.line([(700, 220), (760, 220)], fill=ACCENT, width=3)
    d.line([(560, 300), (560, 380)], fill=ACCENT, width=3)
    d.line([(770, 300), (770, 380)], fill=ACCENT, width=3)
    save(img, "fig06_selenium.png")


def fig_test_process():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    title(d, "Quy trinh kiem thu ap dung trong BTL")
    steps = ["Phan tich\nyeu cau", "Thiet ke\nTC", "Chuan bi\ndu lieu", "Thuc thi", "Bao cao\n& retest"]
    for i, label in enumerate(steps):
        x = 70 + i * 220
        rounded(d, (x, 250, x + 180, 360), fill=WHITE, outline=NAVY, width=2)
        lines = label.split("\n")
        ty = 285
        for line in lines:
            bbox = d.textbbox((0, 0), line, font=font(16, True))
            tw = bbox[2] - bbox[0]
            d.text((x + (180 - tw) / 2, ty), line, fill=NAVY, font=font(16, True))
            ty += 28
        if i < len(steps) - 1:
            d.line([(x + 180, 305), (x + 220, 305)], fill=ACCENT, width=3)
    d.text((80, 450), "Vong lap: Defect → Fix → Retest (vi du BUG-01 MaGiamGia).", fill=GRAY, font=font(16))
    save(img, "fig07_quy_trinh.png")


if __name__ == "__main__":
    fig_architecture()
    fig_cod_flow()
    fig_pyramid()
    fig_roles()
    fig_payment()
    fig_selenium()
    fig_test_process()
    print("diagrams ok")
