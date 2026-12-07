using Microsoft.EntityFrameworkCore;
using PhoneStore.Models.Entities;

namespace PhoneStore.DAL;

public class PhoneStoreDbContext : DbContext
{
    public PhoneStoreDbContext(DbContextOptions<PhoneStoreDbContext> options)
        : base(options)
    {
    }

    public DbSet<TaiKhoan> TaiKhoans => Set<TaiKhoan>();
    public DbSet<KhachHang> KhachHangs => Set<KhachHang>();
    public DbSet<NhanVien> NhanViens => Set<NhanVien>();
    public DbSet<DanhMuc> DanhMucs => Set<DanhMuc>();
    public DbSet<HangSanXuat> HangSanXuats => Set<HangSanXuat>();
    public DbSet<SanPham> SanPhams => Set<SanPham>();
    public DbSet<GioHang> GioHangs => Set<GioHang>();
    public DbSet<DonHang> DonHangs => Set<DonHang>();
    public DbSet<ChiTietDonHang> ChiTietDonHangs => Set<ChiTietDonHang>();
    public DbSet<DanhGia> DanhGias => Set<DanhGia>();
    public DbSet<MaGiamGia> MaGiamGias => Set<MaGiamGia>();
    public DbSet<YeuCauThuCu> YeuCauThuCus => Set<YeuCauThuCu>();
    public DbSet<CauHinhSite> CauHinhSites => Set<CauHinhSite>();
    public DbSet<TapTinMedia> TapTinMedias => Set<TapTinMedia>();
    public DbSet<ChiNhanh> ChiNhanhs => Set<ChiNhanh>();
    public DbSet<BannerQC> BannerQCs => Set<BannerQC>();
    public DbSet<FaqMuc> FaqMucs => Set<FaqMuc>();
    public DbSet<TinNhanLienHe> TinNhanLienHes => Set<TinNhanLienHe>();
    public DbSet<DanhMucBaiViet> DanhMucBaiViets => Set<DanhMucBaiViet>();
    public DbSet<BaiViet> BaiViets => Set<BaiViet>();

    protected override void OnModelCreating(ModelBuilder modelBuilder)
    {
        modelBuilder.Entity<TaiKhoan>(e =>
        {
            e.ToTable("TaiKhoan");
            e.HasIndex(x => x.Username).IsUnique();
        });

        modelBuilder.Entity<KhachHang>(e => e.ToTable("KhachHang"));
        modelBuilder.Entity<NhanVien>(e => e.ToTable("NhanVien"));
        modelBuilder.Entity<DanhMuc>(e => e.ToTable("DanhMuc"));
        modelBuilder.Entity<HangSanXuat>(e => e.ToTable("HangSanXuat"));

        modelBuilder.Entity<SanPham>(e =>
        {
            e.ToTable("SanPham");
            e.Property(p => p.MoTa).HasColumnType("nvarchar(max)");
            e.Property(p => p.HienThi).HasDefaultValue(true);
        });

        modelBuilder.Entity<GioHang>(e =>
        {
            e.ToTable("GioHang");
            e.HasIndex(x => new { x.MaKH, x.MaSP }).IsUnique();
        });

        modelBuilder.Entity<DonHang>(e =>
        {
            e.ToTable("DonHang");
            e.HasOne(d => d.MaGiamGia)
                .WithMany()
                .HasForeignKey(d => d.MaGG)
                .IsRequired(false)
                .OnDelete(DeleteBehavior.SetNull);
        });

        modelBuilder.Entity<MaGiamGia>(e =>
        {
            e.ToTable("MaGiamGia");
            e.HasIndex(x => x.MaCode).IsUnique();
        });
        modelBuilder.Entity<ChiTietDonHang>(e => e.ToTable("ChiTietDonHang"));
        modelBuilder.Entity<DanhGia>(e => e.ToTable("DanhGia"));

        modelBuilder.Entity<YeuCauThuCu>(e =>
        {
            e.ToTable("YeuCauThuCu");
            e.Property(x => x.MoTaThem).HasColumnType("nvarchar(max)");
            e.Property(x => x.GhiChuAdmin).HasColumnType("nvarchar(500)");
            e.HasOne(x => x.KhachHang)
                .WithMany(k => k.YeuCauThuCus)
                .HasForeignKey(x => x.MaKH)
                .OnDelete(DeleteBehavior.Restrict);
            e.HasIndex(x => x.MaKH);
            e.HasIndex(x => x.TrangThai);
            e.HasIndex(x => x.NgayGuiUtc);
        });

        modelBuilder.Entity<CauHinhSite>(e => e.ToTable("CauHinhSite"));

        modelBuilder.Entity<TapTinMedia>(e =>
        {
            e.ToTable("TapTinMedia");
            e.Property(x => x.TenFile).HasMaxLength(260);
            e.Property(x => x.DuongDan).HasMaxLength(1000);
        });

        modelBuilder.Entity<ChiNhanh>(e =>
        {
            e.ToTable("ChiNhanh");
            e.HasIndex(x => x.MaChiNhanh).IsUnique();
        });

        modelBuilder.Entity<BannerQC>(e => e.ToTable("BannerQC"));

        modelBuilder.Entity<FaqMuc>(e =>
        {
            e.ToTable("FAQ");
            e.Property(x => x.TraLoi).HasColumnType("nvarchar(max)");
        });

        modelBuilder.Entity<TinNhanLienHe>(e =>
        {
            e.ToTable("TinNhanLienHe");
            e.Property(x => x.NoiDung).HasColumnType("nvarchar(max)");
            e.HasIndex(x => x.TrangThai);
            e.HasIndex(x => x.NgayGuiUtc);
        });

        modelBuilder.Entity<DanhMucBaiViet>(e =>
        {
            e.ToTable("DanhMucBaiViet");
            e.HasIndex(x => x.Slug).IsUnique();
        });

        modelBuilder.Entity<BaiViet>(e =>
        {
            e.ToTable("BaiViet");
            e.Property(x => x.NoiDung).HasColumnType("nvarchar(max)");
            e.HasOne(x => x.DanhMucBaiViet)
                .WithMany(d => d.BaiViets)
                .HasForeignKey(x => x.MaDMBV)
                .OnDelete(DeleteBehavior.Restrict);
            e.HasIndex(x => x.Slug).IsUnique();
            e.HasIndex(x => x.TrangThai);
        });
    }
}
