# PhoneStore

Giao diện cửa hàng điện thoại (màu đỏ #d70018, header, menu, thẻ sản phẩm). **ASP.NET Core MVC** theo mô hình phân lớp.

## Kiến trúc (luồng xử lý)

```
Người dùng (trình duyệt)
    → Presentation (Views + Controllers)
    → Business Layer (BLL)
    → Data Access Layer (DAL + EF Core)
    → SQL Server
```

- **Presentation:** nhận HTTP, gọi BLL, trả view/redirect.  
- **BLL:** nghiệp vụ, gọi DAL.  
- **DAL:** `DbContext`, truy vấn cập nhật SQL Server.  
- **SQL Server:** lưu trữ (mặc định LocalDB, cấu hình trong `appsettings*.json`).

## Yêu cầu

- [.NET 9 SDK](https://dotnet.microsoft.com/download)
- SQL Server (khuyến nghị **LocalDB** cho dev) — connection string `ConnectionStrings:PhoneStoreDB`

## Cơ sở dữ liệu

Lần đầu hoặc sau khi đổi migration:

```bash
cd PhoneStore
dotnet ef database update
```

Ứng dụng khi chạy cũng gọi `Database.Migrate()` trong seed (tạo DB/schema nếu chưa có).

Nếu gặp lỗi kiểu **“There is already an object named …”** (DB cũ không khớp lịch sử migration), có thể xóa DB dev rồi tạo lại:

```bash
dotnet ef database drop --force
dotnet ef database update
```

*(Chỉ dùng trên môi trường dev; production cần chiến lược migration/backup riêng.)*

## Chạy

```bash
cd PhoneStore
dotnet run --launch-profile http
```

Mở: **http://localhost:5077**

### Tài khoản mẫu (seed)

| Vai trò   | Username    | Mật khẩu   |
|-----------|---------------|------------|
| Admin     | `admin`       | `Admin@123` |
| Nhân viên | `staff`       | `Staff@123` |
| Khách     | `khachdemo`   | `User@123` |
| Khách     | `nguyenvana`  | `User@123` |
| Khách     | `tranthib`    | `User@123` |

Khách cũng có thể **Đăng ký** tài khoản mới trên website. Mỗi lần chạy app, seed sẽ bổ sung các user khách trên nếu chưa tồn tại (DB đã có sẵn admin từ trước).

Trang **Admin** gộp trên một bảng điều khiển (tổng quan, sản phẩm, danh mục & hãng, đơn hàng, tài khoản, báo cáo).
