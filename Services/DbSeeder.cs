using Microsoft.EntityFrameworkCore;
using PhoneStore.DAL;
using PhoneStore.Infrastructure;
using PhoneStore.Models.Entities;

namespace PhoneStore.Services;

public static class DbSeeder
{
    public static void Seed(IApplicationBuilder app)
    {
        using var scope = app.ApplicationServices.CreateScope();
        var db = scope.ServiceProvider.GetRequiredService<PhoneStoreDbContext>();
        db.Database.Migrate();

        if (!db.TaiKhoans.Any())
            SeedFreshDatabase(db);
        else
            EnsureDemoCustomerAccounts(db);

        MigrateCatalogToPhoneAndAccessoriesOnly(db);
        EnsurePhoneAccessoriesCatalog(db);
        EnsureRichCatalog(db);
        EnsureRichMoTaSamples(db);
        EnsureDemoReviews(db);
        EnsurePromotionPrices(db);
        EnsureProductPhotos(db);
        EnsureVouchers(db);
        EnsureDemoOrdersForReports(db);
        EnsureSiteContentSeed(db);
    }

    private static void EnsureSiteContentSeed(PhoneStoreDbContext db)
    {
        if (!db.CauHinhSites.Any())
        {
            db.CauHinhSites.Add(new CauHinhSite
            {
                TenHienThi = "PhoneStore",
                Hotline = "1800 2097",
                EmailLienHe = "support@phonestore.vn",
                CheDoBaoTri = false,
                ThongBaoBanner = "Miễn phí ship đơn từ 300k — khuyến mãi cuối tuần.",
                NgayCapNhatUtc = DateTime.UtcNow
            });
        }

        if (!db.ChiNhanhs.Any())
        {
            db.ChiNhanhs.AddRange(
                new ChiNhanh { MaChiNhanh = "CN001", TenChiNhanh = "PhoneStore · Sense City Quận 1", KhuVuc = "TP.HCM — 09:30–22:00", HoatDong = true },
                new ChiNhanh { MaChiNhanh = "CN002", TenChiNhanh = "PhoneStore · Vincom Phạm Ngọc Thạch", KhuVuc = "Hà Nội — 09:00–21:30", HoatDong = true },
                new ChiNhanh { MaChiNhanh = "CN003", TenChiNhanh = "PhoneStore · Indochina Riverside", KhuVuc = "Đà Nẵng — 09:00–21:00", HoatDong = true });
        }

        if (!db.BannerQCs.Any())
        {
            db.BannerQCs.AddRange(
                new BannerQC { ViTri = "HOME_TOP", TieuDe = "Flash sale — iPhone & Galaxy", TrangThai = "Đang chạy", ThuTu = 1, TuNgayUtc = DateTime.UtcNow.Date },
                new BannerQC { ViTri = "HOME_SUB", TieuDe = "Trả góp 0% — thẻ tín dụng liên kết", TrangThai = "Nháp", ThuTu = 2 });
        }

        if (!db.FaqMucs.Any())
        {
            db.FaqMucs.AddRange(
                new FaqMuc { CauHoi = "Đơn giao mất khoảng bao lâu?", TraLoi = "Nội thành TP.HCM/Hà Nội thường 24–48 giờ; tỉnh khác 2–5 ngày làm việc sau khi đơn được xác nhận.", HienThi = true, ThuTu = 1 },
                new FaqMuc { CauHoi = "Đổi / trả trong bao lâu?", TraLoi = "Sản phẩm nguyên seal đổi trong 7 ngày nếu đủ điều kiện chính sách; chi tiết xem trang Đổi trả.", HienThi = true, ThuTu = 2 },
                new FaqMuc { CauHoi = "Thu cũ đổi mới như thế nào?", TraLoi = "Đăng nhập, gửi thông tin máy cũ để nhận báo giá sơ bộ; mang máy đến showroom để nhân viên kiểm tra và khấu trừ vào máy mới.", HienThi = true, ThuTu = 3 },
                new FaqMuc { CauHoi = "Bảo hành chính hãng là gì?", TraLoi = "Theo tem và serial nhà sản xuất; PhoneStore hỗ trợ tiếp nhận và chuyển trung tâm bảo hành ủy quyền.", HienThi = true, ThuTu = 4 },
                new FaqMuc { CauHoi = "Miễn phí ship khi nào?", TraLoi = "Nội thành miễn phí đơn từ 300.000 đ; toàn quốc miễn phí đơn từ 500.000 đ trước khuyến mãi.", HienThi = true, ThuTu = 5 },
                new FaqMuc { CauHoi = "Thanh toán online có an toàn không?", TraLoi = "Thanh toán qua QR và ngân hàng liên kết; chỉ chuyển khoản đúng nội dung và số tiền trên đơn hàng của bạn.", HienThi = true, ThuTu = 6 });
        }

        EnsureSupportPolicyFaqs(db);

        var dmBv = db.DanhMucBaiViets.FirstOrDefault();
        if (dmBv == null)
        {
            dmBv = new DanhMucBaiViet { TenDanhMuc = "Tin công nghệ", Slug = "tin-cong-nghe", ThuTu = 1 };
            db.DanhMucBaiViets.Add(dmBv);
            db.SaveChanges();
        }

        if (!db.BaiViets.Any())
        {
            db.BaiViets.Add(new BaiViet
            {
                MaDMBV = dmBv.MaDMBV,
                TieuDe = "Chính sách bảo hành mới",
                Slug = "chinh-sach-bao-hanh-moi",
                TomTat = "Cập nhật chính sách bảo hành chính hãng.",
                NoiDung = "<p><strong>Áp dụng từ 01/06/2026:</strong> Mọi máy mới kích hoạt điện tử được hưởng bảo hành chính hãng đầy đủ theo serial.</p><ul><li>iPhone / iPad: 12 tháng hoặc theo AppleCare nếu mua thêm.</li><li>Samsung / Xiaomi / OPPO / vivo: tem BH Việt Nam và phiếu điện tử.</li></ul><p>Tại showroom PhoneStore bạn được hỗ trợ tiếp nhận máy, in phiếu và tra cứu tiến độ BH.</p>",
                TrangThai = "Đăng",
                NgayTaoUtc = DateTime.UtcNow,
                NgayXuatBanUtc = DateTime.UtcNow
            });
        }

        if (!db.TinNhanLienHes.Any())
        {
            db.TinNhanLienHes.Add(new TinNhanLienHe
            {
                HoTen = "Nguyễn Văn A",
                Email = "nguyenvana@example.com",
                TieuDe = "Hỏi về bảo hành iPhone",
                NoiDung = "Cho em hỏi thời gian bảo hành iPhone chính hãng?",
                NgayGuiUtc = DateTime.UtcNow.AddDays(-1),
                TrangThai = "Chưa đọc"
            });
        }

        db.SaveChanges();
    }

    private static void EnsureSupportPolicyFaqs(PhoneStoreDbContext db)
    {
        void Add(string q, string a, int thuTu)
        {
            if (db.FaqMucs.Any(x => x.CauHoi == q))
                return;
            db.FaqMucs.Add(new FaqMuc { CauHoi = q, TraLoi = a, HienThi = true, ThuTu = thuTu });
        }

        Add(
            "Tôi có được kiểm tra máy khi nhận hàng không?",
            "Với COD bạn được kiểm tra ngoại quan và khởi động nhanh theo hướng dẫn shipper; đơn chuyển khoản đã đóng gói nguyên seal như showroom.",
            11);
        Add(
            "Mất hộp có được bảo hành không?",
            "Bảo hành chính hãng căn cứ serial và tem điện tử trên máy; hộp và phụ kiện đầy đủ giúp đổi trả trong 7 ngày thuận tiện hơn.",
            12);
        Add(
            "Hoàn tiền đổi trả mất bao lâu?",
            "Sau khi cửa hàng nhận và kiểm tra máy đạt điều kiện, hoàn tiền trong 7–14 ngày làm việc qua đúng kênh thanh toán ban đầu.",
            13);
        Add(
            "Pin chai có được bảo hành không?",
            "Pin là linh kiện hao mòn; trong thời hạn BH chính hãng nếu pin đạt ngưỡng lỗi kỹ thuật theo tiêu chí hãng sẽ được xử lý miễn phí.",
            14);
    }

    private static void SeedFreshDatabase(PhoneStoreDbContext db)
    {
        var adminTk = new TaiKhoan
        {
            Username = "admin",
            PasswordHash = BCrypt.Net.BCrypt.HashPassword("Admin@123"),
            Role = "Admin",
            TrangThai = true,
            NgayTao = DateTime.UtcNow
        };
        db.TaiKhoans.Add(adminTk);

        var staffTk = new TaiKhoan
        {
            Username = "staff",
            PasswordHash = BCrypt.Net.BCrypt.HashPassword("Staff@123"),
            Role = "Staff",
            TrangThai = true,
            NgayTao = DateTime.UtcNow
        };
        db.TaiKhoans.Add(staffTk);

        var khachDemo = new TaiKhoan
        {
            Username = "khachdemo",
            PasswordHash = BCrypt.Net.BCrypt.HashPassword("User@123"),
            Role = "Customer",
            TrangThai = true,
            NgayTao = DateTime.UtcNow
        };
        var khachA = new TaiKhoan
        {
            Username = "nguyenvana",
            PasswordHash = BCrypt.Net.BCrypt.HashPassword("User@123"),
            Role = "Customer",
            TrangThai = true,
            NgayTao = DateTime.UtcNow
        };
        var khachB = new TaiKhoan
        {
            Username = "tranthib",
            PasswordHash = BCrypt.Net.BCrypt.HashPassword("User@123"),
            Role = "Customer",
            TrangThai = true,
            NgayTao = DateTime.UtcNow
        };
        db.TaiKhoans.AddRange(khachDemo, khachA, khachB);
        db.SaveChanges();

        db.NhanViens.Add(new NhanVien
        {
            HoTen = "Nhân viên mẫu",
            SDT = "0900000001",
            ChucVu = "Bán hàng",
            Luong = 10000000,
            MaTK = staffTk.MaTK
        });

        db.KhachHangs.AddRange(
            new KhachHang
            {
                MaTK = khachDemo.MaTK,
                HoTen = "Khách Demo",
                SDT = "0911111111",
                Email = "khachdemo@example.com",
                DiaChi = "TP.HCM"
            },
            new KhachHang
            {
                MaTK = khachA.MaTK,
                HoTen = "Nguyễn Văn A",
                SDT = "0922222222",
                Email = "nguyenvana@example.com",
                DiaChi = "Hà Nội"
            },
            new KhachHang
            {
                MaTK = khachB.MaTK,
                HoTen = "Trần Thị B",
                SDT = "0933333333",
                Email = "tranthib@example.com",
                DiaChi = "Đà Nẵng"
            });

        var dmDt = new DanhMuc { TenDM = StaffSalesScope.PhoneCategoryTenDm };
        var dmLk = new DanhMuc { TenDM = "Linh kiện điện thoại" };
        db.DanhMucs.AddRange(dmDt, dmLk);

        var hApple = new HangSanXuat { TenHang = "Apple", QuocGia = "Mỹ" };
        var hSamsung = new HangSanXuat { TenHang = "Samsung", QuocGia = "Hàn Quốc" };
        var hXiaomi = new HangSanXuat { TenHang = "Xiaomi", QuocGia = "Trung Quốc" };
        var hPk = new HangSanXuat { TenHang = "Phụ kiện", QuocGia = "Đa nhãn" };
        db.HangSanXuats.AddRange(hApple, hSamsung, hXiaomi, hPk);
        db.SaveChanges();

        void AddSp(string ten, decimal gia, int sl, string ram, string rom, int maHang, string cpu, string? hinh = null)
        {
            db.SanPhams.Add(new SanPham
            {
                TenSP = ten,
                Gia = gia,
                SoLuong = sl,
                RAM = ram,
                ROM = rom,
                Pin = "5000mAh",
                Camera = "50MP",
                ManHinh = "6.7 inch",
                CPU = cpu,
                MauSac = "Đen",
                HinhAnh = hinh ?? ProductCatalogImages.UrlForProductName(ten),
                MoTa = "Điện thoại chính hãng — thông tin chi tiết tại tab mô tả và thông số kỹ thuật.",
                MaDM = dmDt.MaDM,
                MaHang = maHang
            });
        }

        AddSp("iPhone 15 Pro Max", 32_000_000, 25, "8GB", "256GB", hApple.MaHang, "A17 Pro");
        AddSp("iPhone 15", 22_000_000, 30, "6GB", "128GB", hApple.MaHang, "A16 Bionic");
        AddSp("Samsung Galaxy S24 Ultra", 29_000_000, 20, "12GB", "256GB", hSamsung.MaHang, "Snapdragon 8 Gen 3");
        AddSp("Samsung Galaxy A55", 9_500_000, 40, "8GB", "128GB", hSamsung.MaHang, "Exynos 1480");
        AddSp("Xiaomi 14", 16_000_000, 35, "12GB", "256GB", hXiaomi.MaHang, "Snapdragon 8 Gen 3");
        AddSp("Xiaomi Redmi Note 13", 5_500_000, 50, "8GB", "128GB", hXiaomi.MaHang, "Snapdragon 685");
        AddSp("iPhone 14 Pro", 24_000_000, 15, "6GB", "128GB", hApple.MaHang, "A16 Bionic");
        AddSp("Samsung Galaxy Z Flip5", 18_000_000, 12, "8GB", "256GB", hSamsung.MaHang, "Snapdragon 8 Gen 2");

        void AddLk(string ten, decimal gia, int sl, string? hinh = null)
        {
            db.SanPhams.Add(new SanPham
            {
                TenSP = ten,
                Gia = gia,
                SoLuong = sl,
                RAM = "-",
                ROM = "-",
                Pin = "-",
                Camera = "-",
                ManHinh = "-",
                CPU = "-",
                MauSac = "Đen",
                HinhAnh = hinh ?? ProductCatalogImages.UrlForProductName(ten),
                MoTa = "Phụ kiện và linh kiện điện thoại chính hãng hoặc tương thích thiết bị.",
                MaDM = dmLk.MaDM,
                MaHang = hPk.MaHang
            });
        }

        AddLk("Củ sạc nhanh USB-C 20W", 490_000, 120);
        AddLk("Cáp USB-C sang Lightning 1m", 290_000, 200);
        AddLk("Ốp lưng silicone trong cho iPhone 15", 350_000, 150);
        AddLk("Kính cường lực full màn điện thoại", 190_000, 300);
        AddLk("Pin dự phòng 10000mAh (USB-C)", 790_000, 80);

        db.SaveChanges();
    }

    /// <summary>Bổ sung tài khoản khách mẫu nếu DB đã có admin từ trước nhưng chưa có user demo.</summary>
    private static void EnsureDemoCustomerAccounts(PhoneStoreDbContext db)
    {
        void AddIfMissing(string username, string password, string hoTen, string sdt, string email, string? diaChi)
        {
            if (db.TaiKhoans.Any(t => t.Username == username))
                return;

            var tk = new TaiKhoan
            {
                Username = username,
                PasswordHash = BCrypt.Net.BCrypt.HashPassword(password),
                Role = "Customer",
                TrangThai = true,
                NgayTao = DateTime.UtcNow
            };
            db.TaiKhoans.Add(tk);
            db.SaveChanges();

            db.KhachHangs.Add(new KhachHang
            {
                MaTK = tk.MaTK,
                HoTen = hoTen,
                SDT = sdt,
                Email = email,
                DiaChi = diaChi
            });
            db.SaveChanges();
        }

        AddIfMissing("khachdemo", "User@123", "Nguyễn Minh Tuấn", "0911111111", "khachdemo@example.com", "TP.HCM");
        AddIfMissing("nguyenvana", "User@123", "Nguyễn Văn A", "0922222222", "nguyenvana@example.com", "Hà Nội");
        AddIfMissing("tranthib", "User@123", "Trần Thị B", "0933333333", "tranthib@example.com", "Đà Nẵng");
    }

    private const string LinhKienCategoryName = "Linh kiện điện thoại";

    /// <summary>Đổi Tablet → linh kiện; gỡ danh mục Âm thanh / Đồng hồ (DB cũ).</summary>
    private static void MigrateCatalogToPhoneAndAccessoriesOnly(PhoneStoreDbContext db)
    {
        var dmLk = ResolveLinhKienCategory(db);

        foreach (var ten in new[] { "Âm thanh", "Đồng hồ" })
        {
            var cat = db.DanhMucs.FirstOrDefault(d => d.TenDM == ten);
            if (cat == null)
                continue;

            foreach (var sp in db.SanPhams.Where(p => p.MaDM == cat.MaDM).ToList())
            {
                if (db.ChiTietDonHangs.Any(c => c.MaSP == sp.MaSP))
                {
                    sp.MaDM = dmLk.MaDM;
                    sp.SoLuong = 0;
                    continue;
                }

                db.GioHangs.RemoveRange(db.GioHangs.Where(g => g.MaSP == sp.MaSP).ToList());
                db.DanhGias.RemoveRange(db.DanhGias.Where(d => d.MaSP == sp.MaSP).ToList());
                db.SanPhams.Remove(sp);
            }

            db.SaveChanges();

            cat = db.DanhMucs.FirstOrDefault(d => d.TenDM == ten);
            if (cat != null && !db.SanPhams.Any(p => p.MaDM == cat.MaDM))
            {
                db.DanhMucs.Remove(cat);
                db.SaveChanges();
            }
        }
    }

    /// <summary>Gộp Tablet vào Linh kiện hoặc tạo danh mục khi DB còn sót bản seed cũ.</summary>
    private static DanhMuc ResolveLinhKienCategory(PhoneStoreDbContext db)
    {
        var lk = db.DanhMucs.FirstOrDefault(x => x.TenDM == LinhKienCategoryName);
        var tablet = db.DanhMucs.FirstOrDefault(x => x.TenDM == "Tablet");

        if (lk != null && tablet == null)
            return lk;

        if (lk == null && tablet != null)
        {
            tablet.TenDM = LinhKienCategoryName;
            db.SaveChanges();
            return tablet;
        }

        if (lk != null && tablet != null)
        {
            foreach (var sp in db.SanPhams.Where(p => p.MaDM == tablet.MaDM).ToList())
                sp.MaDM = lk.MaDM;
            db.DanhMucs.Remove(tablet);
            db.SaveChanges();
            return lk;
        }

        var created = new DanhMuc { TenDM = LinhKienCategoryName };
        db.DanhMucs.Add(created);
        db.SaveChanges();
        return created;
    }

    /// <summary>Bổ sung linh kiện mẫu nếu danh mục linh kiện đang trống (DB cũ).</summary>
    private static void EnsurePhoneAccessoriesCatalog(PhoneStoreDbContext db)
    {
        DanhMuc EnsureDm(string ten)
        {
            var x = db.DanhMucs.FirstOrDefault(d => d.TenDM == ten);
            if (x != null)
                return x;
            x = new DanhMuc { TenDM = ten };
            db.DanhMucs.Add(x);
            db.SaveChanges();
            return x;
        }

        HangSanXuat EnsureHang(string ten, string qg)
        {
            var h = db.HangSanXuats.FirstOrDefault(z => z.TenHang == ten);
            if (h != null)
                return h;
            h = new HangSanXuat { TenHang = ten, QuocGia = qg };
            db.HangSanXuats.Add(h);
            db.SaveChanges();
            return h;
        }

        var dmLk = EnsureDm(LinhKienCategoryName);
        if (db.SanPhams.Any(p => p.MaDM == dmLk.MaDM))
            return;

        var hPk = EnsureHang("Phụ kiện", "Đa nhãn");

        db.SanPhams.AddRange(
            new SanPham
            {
                TenSP = "Củ sạc nhanh USB-C 20W",
                Gia = 490_000,
                SoLuong = 120,
                RAM = "-",
                ROM = "-",
                Pin = "-",
                Camera = "-",
                ManHinh = "-",
                CPU = "-",
                MauSac = "Trắng",
                HinhAnh = ProductCatalogImages.UrlForProductName("Củ sạc nhanh USB-C 20W"),
                MoTa = "Phụ kiện và linh kiện điện thoại chính hãng hoặc tương thích.",
                MaDM = dmLk.MaDM,
                MaHang = hPk.MaHang
            },
            new SanPham
            {
                TenSP = "Cáp USB-C sang Lightning 1m",
                Gia = 290_000,
                SoLuong = 200,
                RAM = "-",
                ROM = "-",
                Pin = "-",
                Camera = "-",
                ManHinh = "-",
                CPU = "-",
                MauSac = "Trắng",
                HinhAnh = ProductCatalogImages.UrlForProductName("Cáp USB-C sang Lightning 1m"),
                MoTa = "Phụ kiện và linh kiện điện thoại chính hãng hoặc tương thích.",
                MaDM = dmLk.MaDM,
                MaHang = hPk.MaHang
            },
            new SanPham
            {
                TenSP = "Ốp lưng silicone trong cho iPhone 15",
                Gia = 350_000,
                SoLuong = 150,
                RAM = "-",
                ROM = "-",
                Pin = "-",
                Camera = "-",
                ManHinh = "-",
                CPU = "-",
                MauSac = "Trong",
                HinhAnh = ProductCatalogImages.UrlForProductName("Ốp lưng silicone trong cho iPhone 15"),
                MoTa = "Phụ kiện và linh kiện điện thoại chính hãng hoặc tương thích.",
                MaDM = dmLk.MaDM,
                MaHang = hPk.MaHang
            },
            new SanPham
            {
                TenSP = "Kính cường lực full màn điện thoại",
                Gia = 190_000,
                SoLuong = 300,
                RAM = "-",
                ROM = "-",
                Pin = "-",
                Camera = "-",
                ManHinh = "-",
                CPU = "-",
                MauSac = "Trong",
                HinhAnh = ProductCatalogImages.UrlForProductName("Kính cường lực full màn điện thoại"),
                MoTa = "Phụ kiện và linh kiện điện thoại chính hãng hoặc tương thích.",
                MaDM = dmLk.MaDM,
                MaHang = hPk.MaHang
            },
            new SanPham
            {
                TenSP = "Pin dự phòng 10000mAh (USB-C)",
                Gia = 790_000,
                SoLuong = 80,
                RAM = "-",
                ROM = "-",
                Pin = "10000mAh",
                Camera = "-",
                ManHinh = "-",
                CPU = "-",
                MauSac = "Đen",
                HinhAnh = ProductCatalogImages.UrlForProductName("Pin dự phòng 10000mAh (USB-C)"),
                MoTa = "Phụ kiện và linh kiện điện thoại chính hãng hoặc tương thích.",
                MaDM = dmLk.MaDM,
                MaHang = hPk.MaHang
            });

        db.SaveChanges();
    }

    /// <summary>Bổ sung thêm điện thoại và linh kiện khi catalog còn ít (DB cũ / thiếu SP).</summary>
    private static void EnsureRichCatalog(PhoneStoreDbContext db)
    {
        var dmDt = db.DanhMucs.FirstOrDefault(d => d.TenDM == StaffSalesScope.PhoneCategoryTenDm);
        var dmLk = db.DanhMucs.FirstOrDefault(d => d.TenDM == LinhKienCategoryName);
        if (dmDt == null || dmLk == null)
            return;

        HangSanXuat EnsureHang(string ten, string qg)
        {
            var h = db.HangSanXuats.FirstOrDefault(z => z.TenHang == ten);
            if (h != null)
                return h;
            h = new HangSanXuat { TenHang = ten, QuocGia = qg };
            db.HangSanXuats.Add(h);
            db.SaveChanges();
            return h;
        }

        var hApple = EnsureHang("Apple", "Mỹ");
        var hSamsung = EnsureHang("Samsung", "Hàn Quốc");
        var hXiaomi = EnsureHang("Xiaomi", "Trung Quốc");
        var hGoogle = EnsureHang("Google", "Mỹ");
        var hOppo = EnsureHang("OPPO", "Trung Quốc");
        var hRealme = EnsureHang("realme", "Trung Quốc");
        var hPk = EnsureHang("Phụ kiện", "Đa nhãn");

        void AddPhoneIfMissing(
            string ten,
            decimal gia,
            int sl,
            string ram,
            string rom,
            int maHang,
            string cpu,
            string pin = "5000mAh",
            string camera = "50MP",
            string manHinh = "6.7 inch",
            string mau = "Đen",
            string? moTa = null,
            string? sku = null)
        {
            if (db.SanPhams.Any(p => p.TenSP == ten))
                return;
            db.SanPhams.Add(new SanPham
            {
                TenSP = ten,
                Gia = gia,
                SoLuong = sl,
                RAM = ram,
                ROM = rom,
                Pin = pin,
                Camera = camera,
                ManHinh = manHinh,
                CPU = cpu,
                MauSac = mau,
                Sku = sku,
                HinhAnh = ProductCatalogImages.UrlForProductName(ten),
                MoTa = moTa ?? "Điện thoại chính hãng — bảo hành theo serial và chính sách cửa hàng.",
                MaDM = dmDt.MaDM,
                MaHang = maHang,
                HienThi = true
            });
        }

        void AddLkIfMissing(string ten, decimal gia, int sl, int maHang, string pin = "-", string mau = "Đen")
        {
            if (db.SanPhams.Any(p => p.TenSP == ten))
                return;
            db.SanPhams.Add(new SanPham
            {
                TenSP = ten,
                Gia = gia,
                SoLuong = sl,
                RAM = "-",
                ROM = "-",
                Pin = pin,
                Camera = "-",
                ManHinh = "-",
                CPU = "-",
                MauSac = mau,
                HinhAnh = ProductCatalogImages.UrlForProductName(ten),
                MoTa = "Phụ kiện và linh kiện điện thoại chính hãng hoặc tương thích.",
                MaDM = dmLk.MaDM,
                MaHang = maHang,
                HienThi = true
            });
        }

        AddPhoneIfMissing("iPhone 13 128GB", 14_990_000, 28, "4GB", "128GB", hApple.MaHang, "A15 Bionic");
        AddPhoneIfMissing("iPhone 13 256GB", 17_490_000, 22, "4GB", "256GB", hApple.MaHang, "A15 Bionic");
        AddPhoneIfMissing("iPhone SE (2022)", 9_990_000, 22, "4GB", "64GB", hApple.MaHang, "A15 Bionic");
        AddPhoneIfMissing("Samsung Galaxy A54 5G", 8_490_000, 36, "8GB", "128GB", hSamsung.MaHang, "Exynos 1380");
        AddPhoneIfMissing("Samsung Galaxy S23 FE", 11_490_000, 26, "8GB", "128GB", hSamsung.MaHang, "Snapdragon 8 Gen 1");
        AddPhoneIfMissing("Samsung Galaxy Z Fold5", 36_990_000, 10, "12GB", "256GB", hSamsung.MaHang, "Snapdragon 8 Gen 2");
        AddPhoneIfMissing("Xiaomi Redmi Note 13 Pro", 7_290_000, 42, "8GB", "256GB", hXiaomi.MaHang, "Snapdragon 7s Gen 2");
        AddPhoneIfMissing("Xiaomi POCO X6 Pro", 9_290_000, 38, "12GB", "256GB", hXiaomi.MaHang, "Dimensity 8300-Ultra");
        AddPhoneIfMissing("iPhone 16 128GB", 19_990_000, 40, "8GB", "128GB", hApple.MaHang, "A18", "3561mAh", "48MP Fusion", "6.1 inch", "Đen", sku: "IP16-128");
        AddPhoneIfMissing("iPhone 16 Plus 256GB", 24_990_000, 28, "8GB", "256GB", hApple.MaHang, "A18", "4674mAh", "48MP Fusion", "6.7 inch", "Xanh lưu ly", sku: "IP16P-256");
        AddPhoneIfMissing("iPhone 16 Pro 256GB", 28_990_000, 24, "8GB", "256GB", hApple.MaHang, "A18 Pro", "3582mAh", "48MP + 48MP Ultra Wide", "6.3 inch", "Titan tự nhiên", sku: "IP16PR-256");
        AddPhoneIfMissing("iPhone 16 Pro Max 256GB", 32_990_000, 22, "8GB", "256GB", hApple.MaHang, "A18 Pro", "4685mAh", "48MP Fusion + 5x Tele", "6.9 inch", "Titan sa mạc", sku: "IP16PM-256");
        AddPhoneIfMissing("iPhone 17 256GB", 22_990_000, 36, "8GB", "256GB", hApple.MaHang, "A19", "3700mAh", "48MP", "6.3 inch", "Trắng", sku: "IP17-256");
        AddPhoneIfMissing("iPhone 17 Pro 256GB", 31_990_000, 20, "12GB", "256GB", hApple.MaHang, "A19 Pro", "3900mAh", "48MP Pro", "6.3 inch", "Cam", sku: "IP17PR-256");
        AddPhoneIfMissing("iPhone 17 Pro Max 512GB", 38_990_000, 16, "12GB", "512GB", hApple.MaHang, "A19 Pro", "5000mAh", "48MP Pro + Tele 5x", "6.9 inch", "Xanh dương", sku: "IP17PM-512");
        AddPhoneIfMissing("Samsung Galaxy S25 256GB", 18_490_000, 30, "12GB", "256GB", hSamsung.MaHang, "Snapdragon 8 Elite", "4000mAh", "50MP", "6.2 inch", "Xanh navy", sku: "S25-256");
        AddPhoneIfMissing("Samsung Galaxy S25 Ultra 512GB", 34_990_000, 18, "12GB", "512GB", hSamsung.MaHang, "Snapdragon 8 Elite", "5000mAh", "200MP", "6.9 inch", "Titan xám", sku: "S25U-512");
        AddPhoneIfMissing("Samsung Galaxy S25 FE", 13_490_000, 34, "8GB", "256GB", hSamsung.MaHang, "Exynos 2400", "4700mAh", "50MP", "6.7 inch", "Xanh mint", sku: "S25FE-256");
        AddPhoneIfMissing("Samsung Galaxy Z Fold6 256GB", 39_990_000, 10, "12GB", "256GB", hSamsung.MaHang, "Snapdragon 8 Gen 3", "4400mAh", "50MP", "7.6 inch gập", "Xanh navy", sku: "ZFOLD6-256");
        AddPhoneIfMissing("Samsung Galaxy Z Flip6 256GB", 21_990_000, 14, "12GB", "256GB", hSamsung.MaHang, "Snapdragon 8 Gen 3", "4000mAh", "50MP", "6.7 inch gập", "Vàng", sku: "ZFLIP6-256");
        AddPhoneIfMissing("Samsung Galaxy A56 5G", 10_490_000, 48, "8GB", "256GB", hSamsung.MaHang, "Exynos 1580", "5000mAh", "50MP OIS", "6.7 inch", "Đen", sku: "A56-256");
        AddPhoneIfMissing("Xiaomi 15 256GB", 17_990_000, 32, "12GB", "256GB", hXiaomi.MaHang, "Snapdragon 8 Elite", "5400mAh", "50MP Leica", "6.36 inch", "Đen", sku: "MI15-256");
        AddPhoneIfMissing("Xiaomi 15 Ultra", 26_990_000, 14, "16GB", "512GB", hXiaomi.MaHang, "Snapdragon 8 Elite", "5410mAh", "50MP Leica 1 inch", "6.73 inch", "Đen", sku: "MI15U-512");
        AddPhoneIfMissing("Xiaomi Redmi Note 14 Pro 5G", 8_490_000, 50, "12GB", "256GB", hXiaomi.MaHang, "Dimensity 7300-Ultra", "5110mAh", "200MP", "6.67 inch", "Xanh", sku: "RN14P-256");
        AddPhoneIfMissing("POCO F7 Pro", 11_490_000, 40, "12GB", "256GB", hXiaomi.MaHang, "Snapdragon 8s Gen 4", "6000mAh", "50MP", "6.67 inch", "Đen", sku: "POCOF7P-256");
        AddPhoneIfMissing("Google Pixel 9 Pro", 24_490_000, 16, "16GB", "256GB", hGoogle.MaHang, "Google Tensor G4", "4700mAh", "50MP", "6.3 inch", "Hazel", sku: "PIX9P-256");
        AddPhoneIfMissing("OPPO Find X8", 19_490_000, 20, "12GB", "256GB", hOppo.MaHang, "Dimensity 9400", "5630mAh", "50MP Hasselblad", "6.59 inch", "Xám", sku: "FNDX8-256");
        AddPhoneIfMissing("realme GT 7 Pro", 14_990_000, 26, "12GB", "256GB", hRealme.MaHang, "Snapdragon 8 Elite", "6500mAh", "50MP Sony LYT-808", "6.78 inch", "Cam", sku: "GT7P-256");

        // Màu sắc cùng dung lượng — tên dạng "… (Màu)" để gom đúng dòng máy trên PDP
        AddPhoneIfMissing("iPhone 16 128GB (Trắng)", 19_990_000, 30, "8GB", "128GB", hApple.MaHang, "A18", "3561mAh", "48MP Fusion", "6.1 inch", "Trắng", sku: "IP16-128-W");
        AddPhoneIfMissing("iPhone 16 128GB (Xanh lưu ly)", 19_990_000, 28, "8GB", "128GB", hApple.MaHang, "A18", "3561mAh", "48MP Fusion", "6.1 inch", "Xanh lưu ly", sku: "IP16-128-B");
        AddPhoneIfMissing("iPhone 16 128GB (Hồng)", 19_990_000, 26, "8GB", "128GB", hApple.MaHang, "A18", "3561mAh", "48MP Fusion", "6.1 inch", "Hồng", sku: "IP16-128-P");
        AddPhoneIfMissing("iPhone 16 256GB (Đen)", 22_490_000, 22, "8GB", "256GB", hApple.MaHang, "A18", "3561mAh", "48MP Fusion", "6.1 inch", "Đen", sku: "IP16-256-BK");
        AddPhoneIfMissing("iPhone 16 256GB (Trắng)", 22_490_000, 20, "8GB", "256GB", hApple.MaHang, "A18", "3561mAh", "48MP Fusion", "6.1 inch", "Trắng", sku: "IP16-256-W");
        AddPhoneIfMissing("iPhone 16 Pro 256GB (Đen)", 28_990_000, 20, "8GB", "256GB", hApple.MaHang, "A18 Pro", "3582mAh", "48MP + 48MP Ultra Wide", "6.3 inch", "Đen", sku: "IP16PR-256-BK");
        AddPhoneIfMissing("iPhone 16 Pro 256GB (Trắng)", 28_990_000, 18, "8GB", "256GB", hApple.MaHang, "A18 Pro", "3582mAh", "48MP + 48MP Ultra Wide", "6.3 inch", "Trắng", sku: "IP16PR-256-W");
        AddPhoneIfMissing("iPhone 17 256GB (Đen)", 22_990_000, 30, "8GB", "256GB", hApple.MaHang, "A19", "3700mAh", "48MP", "6.3 inch", "Đen", sku: "IP17-256-BK");
        AddPhoneIfMissing("iPhone 17 256GB (Xanh dương)", 22_990_000, 24, "8GB", "256GB", hApple.MaHang, "A19", "3700mAh", "48MP", "6.3 inch", "Xanh dương", sku: "IP17-256-BL");
        AddPhoneIfMissing("iPhone 17 Pro Max 512GB (Đen)", 38_990_000, 12, "12GB", "512GB", hApple.MaHang, "A19 Pro", "5000mAh", "48MP Pro + Tele 5x", "6.9 inch", "Đen", sku: "IP17PM-512-BK");
        AddPhoneIfMissing("iPhone 17 Pro Max 512GB (Trắng)", 38_990_000, 12, "12GB", "512GB", hApple.MaHang, "A19 Pro", "5000mAh", "48MP Pro + Tele 5x", "6.9 inch", "Trắng", sku: "IP17PM-512-W");
        AddPhoneIfMissing("Samsung Galaxy S25 256GB (Đen)", 18_490_000, 26, "12GB", "256GB", hSamsung.MaHang, "Snapdragon 8 Elite", "4000mAh", "50MP", "6.2 inch", "Đen", sku: "S25-256-BK");
        AddPhoneIfMissing("Samsung Galaxy S25 256GB (Bạc)", 18_490_000, 22, "12GB", "256GB", hSamsung.MaHang, "Snapdragon 8 Elite", "4000mAh", "50MP", "6.2 inch", "Bạc", sku: "S25-256-SV");
        AddPhoneIfMissing("Samsung Galaxy S25 Ultra 512GB (Đen)", 34_990_000, 14, "12GB", "512GB", hSamsung.MaHang, "Snapdragon 8 Elite", "5000mAh", "200MP", "6.9 inch", "Đen", sku: "S25U-512-BK");
        AddPhoneIfMissing("Samsung Galaxy S25 Ultra 512GB (Trắng)", 34_990_000, 12, "12GB", "512GB", hSamsung.MaHang, "Snapdragon 8 Elite", "5000mAh", "200MP", "6.9 inch", "Trắng", sku: "S25U-512-W");
        AddPhoneIfMissing("Xiaomi 15 256GB (Trắng)", 17_990_000, 24, "12GB", "256GB", hXiaomi.MaHang, "Snapdragon 8 Elite", "5400mAh", "50MP Leica", "6.36 inch", "Trắng", sku: "MI15-256-W");
        AddPhoneIfMissing("Xiaomi 15 256GB (Xanh)", 17_990_000, 20, "12GB", "256GB", hXiaomi.MaHang, "Snapdragon 8 Elite", "5400mAh", "50MP Leica", "6.36 inch", "Xanh", sku: "MI15-256-GN");
        AddPhoneIfMissing("Google Pixel 9 Pro (Đen)", 24_490_000, 12, "16GB", "256GB", hGoogle.MaHang, "Google Tensor G4", "4700mAh", "50MP", "6.3 inch", "Đen", sku: "PIX9P-256-BK");
        AddPhoneIfMissing("Google Pixel 9 Pro (Trắng)", 24_490_000, 10, "16GB", "256GB", hGoogle.MaHang, "Google Tensor G4", "4700mAh", "50MP", "6.3 inch", "Trắng", sku: "PIX9P-256-W");

        AddLkIfMissing("Ốp MagSafe iPhone 16 Pro", 590_000, 80, hApple.MaHang, mau: "Trong");
        AddLkIfMissing("Ốp MagSafe iPhone 17 Pro", 650_000, 70, hApple.MaHang, mau: "Trong");
        AddLkIfMissing("Củ sạc USB-C 30W", 690_000, 90, hApple.MaHang, mau: "Trắng");
        AddLkIfMissing("Cáp USB-C 240W 1m", 450_000, 110, hPk.MaHang, mau: "Đen");
        AddLkIfMissing("Pin dự phòng MagSafe 10000mAh", 1_290_000, 55, hPk.MaHang, "10000mAh", "Trắng");
        AddLkIfMissing("Giá đỡ MagSafe bàn làm việc", 490_000, 60, hPk.MaHang, mau: "Xám");
        AddLkIfMissing("Kính cường lực iPhone 16 / 17", 250_000, 200, hPk.MaHang, mau: "Trong");
        AddLkIfMissing("Adapter USB-C sang HDMI 4K", 390_000, 70, hPk.MaHang);
        AddLkIfMissing("Quạt tản nhiệt gaming cho điện thoại", 320_000, 85, hPk.MaHang);
        AddLkIfMissing("Tai nghe TWS USB-C (sạc case)", 890_000, 75, hPk.MaHang, "Case sạc");
        AddLkIfMissing("Cáp USB-C 2m", 220_000, 180, hPk.MaHang);
        AddLkIfMissing("Củ sạc GaN 65W 3 cổng", 890_000, 60, hPk.MaHang, mau: "Trắng");
        AddLkIfMissing("Ốp lưng Samsung Galaxy S24 Ultra", 420_000, 90, hSamsung.MaHang);
        AddLkIfMissing("Ốp lưng Samsung Galaxy S25 Ultra", 450_000, 80, hSamsung.MaHang);
        AddLkIfMissing("Giá đỡ điện thoại ô tô từ tính", 350_000, 75, hPk.MaHang);
        AddLkIfMissing("Tai nghe có dây USB-C", 290_000, 140, hPk.MaHang);
        AddLkIfMissing("Loa Bluetooth mini", 1_290_000, 45, hPk.MaHang, "Bluetooth");
        AddLkIfMissing("Bộ vệ sinh màn hình điện thoại", 120_000, 220, hPk.MaHang);
        AddLkIfMissing("Miếng dán camera cho iPhone", 150_000, 260, hPk.MaHang, mau: "Trong");

        db.SaveChanges();
    }

    /// <summary>Bổ sung mô tả dài hơn cho vài SKU demo (không ghi đè nếu admin đã sửa tay).</summary>
    private static void EnsureRichMoTaSamples(PhoneStoreDbContext db)
    {
        void SetIfStillDemo(string tenSpExact, string body)
        {
            var sp = db.SanPhams.FirstOrDefault(p => p.TenSP == tenSpExact);
            if (sp == null)
                return;
            if (string.IsNullOrWhiteSpace(sp.MoTa) ||
                sp.MoTa.Contains("(demo)", StringComparison.OrdinalIgnoreCase) ||
                sp.MoTa.Contains("demo PhoneStore", StringComparison.OrdinalIgnoreCase) ||
                sp.MoTa.Contains("bảo hành theo serial", StringComparison.OrdinalIgnoreCase))
                sp.MoTa = body;
        }

        SetIfStillDemo(
            "iPhone 13 128GB",
            "iPhone 13 được trang bị chip A15 Bionic cho hiệu năng mượt và tiết kiệm điện. Camera kép 12MP hỗ trợ chế độ Ban đêm và quay video cinematic. Màn hình Super Retina XDR cao cấp, kháng nước IP68.\n\n"
                + "Phiên bản 128GB phù hợp người dùng cần cân bằng giữa chi phí và dung lượng cho ảnh và ứng dụng.");

        SetIfStillDemo(
            "iPhone 17 Pro Max 512GB",
            "iPhone 17 Pro Max dùng chip A19 Pro, khung titan và cụm camera 48MP với tele 5x. Pin lớn hơn thế hệ trước, màn 6.9 inch Super Retina XDR.\n\n"
                + "Bản 512GB phù hợp quay video ProRes và lưu trữ lâu dài.");

        SetIfStillDemo(
            "Samsung Galaxy S25 Ultra 512GB",
            "Galaxy S25 Ultra trang bị Snapdragon 8 Elite, camera 200MP và S Pen. Khung titan, kháng nước IP68, màn 6.9 inch QHD+ 120Hz.\n\n"
                + "Phiên bản 512GB cho người dùng cần nhiều dung lượng ảnh và ứng dụng.");

        SetIfStillDemo(
            "Xiaomi 15 Ultra",
            "Xiaomi 15 Ultra hợp tác Leica, cảm biến 1 inch, sạc nhanh và pin trên 5400mAh. Snapdragon 8 Elite cho hiệu năng flagship.\n\n"
                + "Phù hợp người thích chụp đêm và zoom xa.");

        db.SaveChanges();
    }

    /// <summary>Vài đánh giá mẫu để trang chi tiết có điểm trung bình (demo).</summary>
    private static void EnsureDemoReviews(PhoneStoreDbContext db)
    {
        var customers = db.KhachHangs.OrderBy(k => k.MaKH).Take(3).ToList();
        if (customers.Count == 0)
            return;

        void SeedReviews(string tenSpExact, params (int stars, string text)[] rows)
        {
            var sp = db.SanPhams.FirstOrDefault(p => p.TenSP == tenSpExact);
            if (sp == null)
                return;
            if (db.DanhGias.Any(d => d.MaSP == sp.MaSP))
                return;

            for (var i = 0; i < rows.Length && i < customers.Count; i++)
            {
                db.DanhGias.Add(new DanhGia
                {
                    MaKH = customers[i].MaKH,
                    MaSP = sp.MaSP,
                    SoSao = rows[i].stars,
                    NoiDung = rows[i].text,
                    NgayDG = DateTime.UtcNow.AddDays(-i * 3)
                });
            }

            db.SaveChanges();
        }

        SeedReviews(
            "iPhone 13 128GB",
            (5, "Máy chạy rất mượt, pin đủ dùng cả ngày."),
            (4, "Đóng gói kỹ, giao trong hai ngày."),
            (5, "Đúng chính hàng, khuyến mãi hợp lý."));

        SeedReviews(
            "iPhone 17 Pro Max 512GB",
            (5, "Máy mới, màn sáng, camera tele rất đáng tiền."),
            (5, "Giao nhanh, đúng bản 512GB."),
            (4, "Nặng hơn một chút nhưng pin dùng cả ngày."));

        SeedReviews(
            "Samsung Galaxy S25 Ultra 512GB",
            (5, "S Pen vẫn tiện, màn 6.9 inch đã mắt."),
            (4, "Giá cao nhưng cấu hình đúng flagship."));
    }

    private static void EnsurePromotionPrices(PhoneStoreDbContext db)
    {
        var candidates = db.SanPhams
            .Where(p => !p.GiaGoc.HasValue && p.TenSP != null &&
                        ((p.TenSP.Contains("iPhone")) ||
                         (p.TenSP.Contains("Galaxy S") && !p.TenSP.Contains("Watch"))))
            .OrderByDescending(p => p.MaSP)
            .Take(6)
            .ToList();

        foreach (var sp in candidates)
        {
            var bumped = sp.Gia * 1.06m;
            // Làm tròn chục nghìn (decimal.Round chỉ cho phép decimals 0..28)
            sp.GiaGoc = Math.Round(bumped / 10000m, 0, MidpointRounding.AwayFromZero) * 10000m;
        }

        if (candidates.Count > 0)
            db.SaveChanges();
    }

    /// <summary>Gán ảnh thực tế cho SP còn placeholder / SVG catalog cũ.</summary>
    private static void EnsureProductPhotos(PhoneStoreDbContext db)
    {
        var updated = false;
        foreach (var sp in db.SanPhams.ToList())
        {
            if (!ProductCatalogImages.ShouldAssignCatalogPhoto(sp.HinhAnh))
                continue;
            sp.HinhAnh = ProductCatalogImages.UrlForProductName(sp.TenSP);
            updated = true;
        }

        if (updated)
            db.SaveChanges();
    }

    private static void EnsureVouchers(PhoneStoreDbContext db)
    {
        if (db.MaGiamGias.Any())
            return;

        var start = DateTime.UtcNow.Date;
        var end = start.AddYears(3);
        db.MaGiamGias.AddRange(
            new MaGiamGia
            {
                MaCode = "WELCOME10",
                LaPhanTram = true,
                GiaTri = 10m,
                DonToiThieu = 300_000m,
                NgayBatDauUtc = start,
                NgayKetThucUtc = end,
                SoLanToiDa = null,
                HoatDong = true,
                GhiChu = "Giảm 10% cho đơn từ 300.000 đ"
            },
            new MaGiamGia
            {
                MaCode = "GIAM300K",
                LaPhanTram = false,
                GiaTri = 300_000m,
                DonToiThieu = 5_000_000m,
                NgayBatDauUtc = start,
                NgayKetThucUtc = end,
                SoLanToiDa = 5000,
                HoatDong = true,
                GhiChu = "Giảm 300.000 đ cho đơn từ 5.000.000 đ — giới hạn 5000 lượt"
            });

        db.SaveChanges();
    }

    /// <summary>Đơn hàng demo có chi tiết &amp; nhiều tháng để báo cáo doanh thu có dữ liệu.</summary>
    private static void EnsureDemoOrdersForReports(PhoneStoreDbContext db)
    {
        const int minCompleted = 12;
        if (db.DonHangs.Count(d => d.TrangThai == "Hoàn thành") >= minCompleted)
            return;

        var khIds = db.KhachHangs.OrderBy(k => k.MaKH).Select(k => k.MaKH).Take(5).ToList();
        if (khIds.Count == 0)
            return;

        using var tx = db.Database.BeginTransaction();
        try
        {
            var prodIds = db.SanPhams
                .Where(p => p.SoLuong >= 12)
                .OrderByDescending(p => p.MaSP)
                .Select(p => p.MaSP)
                .Take(12)
                .ToList();

            if (prodIds.Count < 4)
            {
                tx.Rollback();
                return;
            }

            int MaSp(int ix) => prodIds[(ix + prodIds.Count * 100) % prodIds.Count];

            bool TryPlaceOrder(int khIx, DateTime utc, string status, decimal ship, params (int ix, int qty)[] lines)
            {
                foreach (var (ix, qty) in lines)
                {
                    var id = MaSp(ix);
                    var sp = db.SanPhams.First(s => s.MaSP == id);
                    if (sp.SoLuong < qty)
                        return false;
                }

                decimal tam = lines.Sum(t =>
                {
                    var id = MaSp(t.ix);
                    var sp = db.SanPhams.First(s => s.MaSP == id);
                    return sp.Gia * t.qty;
                });

                var dh = new DonHang
                {
                    MaKH = khIds[(khIx + khIds.Count * 50) % khIds.Count],
                    NgayDat = utc,
                    TongTien = tam + ship,
                    PhiVanChuyen = ship,
                    PhuongThucThanhToan = utc.Day % 2 == 0
                        ? CheckoutShipping.Payments.Cod
                        : CheckoutShipping.Payments.BankTransfer,
                    TrangThai = status,
                    HoTenNhan = "Nguyễn Văn Minh",
                    DiaChiNhan = "123 Đường Demo — TP.HCM",
                    SDTNhan = "0912345678",
                    GhiChu = "Đơn minh họa báo cáo (seed)."
                };
                db.DonHangs.Add(dh);
                db.SaveChanges();

                foreach (var (ix, qty) in lines)
                {
                    var id = MaSp(ix);
                    var sp = db.SanPhams.First(s => s.MaSP == id);
                    db.ChiTietDonHangs.Add(new ChiTietDonHang
                    {
                        MaDH = dh.MaDH,
                        MaSP = id,
                        SoLuong = qty,
                        DonGia = sp.Gia
                    });
                    sp.SoLuong -= qty;
                }

                db.SaveChanges();
                return true;
            }

            var ship = 30_000m;

            TryPlaceOrder(0, new DateTime(2025, 12, 4, 8, 10, 0, DateTimeKind.Utc), "Hoàn thành", ship, (0, 1), (2, 1));
            TryPlaceOrder(1, new DateTime(2025, 12, 21, 14, 30, 0, DateTimeKind.Utc), "Hoàn thành", ship, (1, 1));
            TryPlaceOrder(2, new DateTime(2026, 1, 7, 11, 0, 0, DateTimeKind.Utc), "Hoàn thành", ship, (0, 2));
            TryPlaceOrder(0, new DateTime(2026, 1, 25, 16, 45, 0, DateTimeKind.Utc), "Hoàn thành", ship, (3, 1), (4, 1));
            TryPlaceOrder(3, new DateTime(2026, 2, 11, 9, 15, 0, DateTimeKind.Utc), "Hoàn thành", ship, (2, 2));
            TryPlaceOrder(1, new DateTime(2026, 3, 2, 10, 20, 0, DateTimeKind.Utc), "Hoàn thành", ship, (5, 1));
            TryPlaceOrder(4, new DateTime(2026, 3, 17, 13, 0, 0, DateTimeKind.Utc), "Hoàn thành", ship, (1, 1), (6, 1));
            TryPlaceOrder(2, new DateTime(2026, 3, 29, 15, 40, 0, DateTimeKind.Utc), "Hoàn thành", ship, (0, 1));
            TryPlaceOrder(0, new DateTime(2026, 4, 6, 9, 0, 0, DateTimeKind.Utc), "Hoàn thành", ship, (7, 1), (8, 1));
            TryPlaceOrder(3, new DateTime(2026, 4, 18, 12, 30, 0, DateTimeKind.Utc), "Hoàn thành", ship, (3, 2));
            TryPlaceOrder(1, new DateTime(2026, 4, 27, 17, 10, 0, DateTimeKind.Utc), "Hoàn thành", ship, (4, 1));
            TryPlaceOrder(4, new DateTime(2026, 5, 3, 8, 50, 0, DateTimeKind.Utc), "Hoàn thành", ship, (2, 1), (9, 1));
            TryPlaceOrder(2, new DateTime(2026, 5, 9, 14, 25, 0, DateTimeKind.Utc), "Hoàn thành", ship, (5, 2));

            TryPlaceOrder(3, new DateTime(2026, 5, 13, 11, 5, 0, DateTimeKind.Utc), "Chờ xác nhận", ship, (6, 1));
            TryPlaceOrder(0, new DateTime(2026, 5, 12, 10, 0, 0, DateTimeKind.Utc), "Đang giao", ship, (8, 1));

            tx.Commit();
        }
        catch
        {
            tx.Rollback();
        }
    }
}
