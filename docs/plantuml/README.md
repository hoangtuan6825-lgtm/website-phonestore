# PlantUML — PhoneStore

## Danh sách sơ đồ

| File | Mô tả |
|------|--------|
| `01-usecase-tong-quat.puml` | **Use case tổng quát** (34 UC, 4 actor) |
| `02-usecase-cua-hang.puml` | Use case cửa hàng (UC-01…16) |
| `03-usecase-quan-tri.puml` | Use case quản trị (UC-17…33) |
| `04-activity-dat-hang.puml` | **Activity** — Luồng đặt hàng / thanh toán |
| `05-activity-dang-nhap.puml` | Activity — Đăng nhập |
| `06-activity-thu-cu.puml` | Activity — Thu cũ đổi mới |
| `07-component-kien-truc.puml` | Component — Kiến trúc 3 lớp |

## Mục 2.2 — Biểu đồ lớp & trạng thái

| File | Mô tả |
|------|--------|
| `08-class-erd-tong-quan.puml` | **Class/ERD** — thực thể & quan hệ DB |
| `09-class-kien-truc-lop.puml` | **Class** — MVC + BLL + DAL |
| `11-state-don-hang.puml` | **State** — đơn hàng |
| `12-state-thu-cu.puml` | **State** — thu cũ đổi mới |
| `13-state-lien-he-banner-baiviet.puml` | **State** — CMS |
| `14-state-tai-khoan-gio.puml` | **State** — tài khoản & checkout online |

Word mô tả: `docs/2.2_Bieu_do_lop_va_trang_thai_PhoneStore.docx`

## Mục 2.3 — Biểu đồ tuần tự

| File | Mô tả |
|------|--------|
| `15-seq-dang-nhap.puml` | Đăng nhập + Session |
| `16-seq-dat-hang-cod.puml` | Thêm giỏ + Checkout COD |
| `17-seq-thanh-toan-online.puml` | Thanh toán online (QR demo) |
| `18-seq-admin-don-hang.puml` | Admin cập nhật đơn |
| `19-seq-thu-cu-va-danh-gia.puml` | Thu củ + đánh giá |
| `20-seq-tong-quat-dat-hang.puml` | Tổng quát mua hàng |

Word mô tả: `docs/2.3_Bieu_do_tuan_tu_PhoneStore.docx`

## Chương 3 — Thiết kế hệ thống

| File | Mô tả |
|------|--------|
| `21-architecture-trien-khai.puml` | 3.1 Kiến trúc triển khai |
| `22-erd-so-do-thuc-the.puml` | 3.3 ERD (sơ đồ thực thể) |
| `23-ui-layout.puml` | 3.2 Bố cục giao diện |

Word: `docs/Chuong3_Thiet_ke_he_thong_PhoneStore.docx`

## Cách xuất ảnh (PNG/SVG)

### Cách 1: VS Code / Cursor
Cài extension **PlantUML**, mở file `.puml` → `Alt+D` xem trước → Export PNG.

### Cách 2: PlantUML Online
Copy nội dung file → https://www.plantuml.com/plantuml/uml/

### Cách 3: Dòng lệnh (Java)
```powershell
cd "d:\NGUYEN AN\cong nghe phan mem\PhoneStore\docs\plantuml"
# Tải jar (một lần):
# Invoke-WebRequest -Uri "https://github.com/plantuml/plantuml/releases/download/v1.2024.8/plantuml-1.2024.8.jar" -OutFile plantuml.jar
java -jar plantuml.jar -tpng *.puml
java -jar plantuml.jar -tsvg *.puml
```
Ảnh xuất cùng thư mục với file `.puml`.

### Cách 4: npm
```bash
npx node-plantuml-cli -o output *.puml
```

## Chèn vào Word
Xuất PNG → **Chèn → Hình ảnh** → chú thích «Hình 2.1. Biểu đồ Use case tổng quát».
