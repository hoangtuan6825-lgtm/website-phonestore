# PhoneStore UI Automation (Selenium + NUnit)

Kiểm thử tự động giao diện website **PhoneStore** bằng **Selenium WebDriver** + **NUnit**, theo mô hình **Page Object**.

## Yêu cầu

- .NET 10 SDK  
- Google Chrome  
- Website đang chạy: `http://localhost:5077`  
  ```bash
  cd C:\Users\Admin\Documents\PhoneStore
  dotnet run --launch-profile http
  ```

## Chạy test

```bash
cd C:\Users\Admin\Documents\PhoneStore\PhoneStore.UITests
dotnet test
```

Xem trình duyệt (không headless):

```powershell
$env:PHONESTORE_HEADED = "1"
dotnet test
```

Đổi URL:

```powershell
$env:PHONESTORE_BASE_URL = "http://localhost:5077"
dotnet test
```

Chạy theo category:

```bash
dotnet test --filter "Category=Smoke"
dotnet test --filter "Category=E2E"
dotnet test --filter "FullyQualifiedName~AuthTests"
```

## Tài khoản demo (DbSeeder)

| Role     | Username   | Password   |
|----------|------------|------------|
| Customer | khachdemo  | User@123   |
| Admin    | admin      | Admin@123  |
| Staff    | staff      | Staff@123  |

## Test đã có

| Class              | Nội dung |
|--------------------|----------|
| `AuthTests`        | Login KH/Admin, sai MK, guest `/Cart` |
| `CatalogTests`     | Home, Search, Details, màu sắc |
| `CartCheckoutTests`| Guest CTA, E2E COD, Admin không dùng cart |

## Cấu trúc

```
PhoneStore.UITests/
  Config/TestSettings.cs
  Helpers/DriverFactory.cs, WaitHelpers.cs
  Pages/   (Page Object)
  Tests/   (NUnit)
```

Selenium Manager (Selenium 4.6+) tự tải ChromeDriver phù hợp với Chrome đã cài.
