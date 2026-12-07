using System;
using Microsoft.EntityFrameworkCore.Migrations;

#nullable disable

namespace PhoneStore.Data.Migrations
{
    /// <inheritdoc />
    public partial class AdminSiteContentTables : Migration
    {
        /// <inheritdoc />
        protected override void Up(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.CreateTable(
                name: "CauHinhSite",
                columns: table => new
                {
                    MaCH = table.Column<int>(type: "int", nullable: false)
                        .Annotation("SqlServer:Identity", "1, 1"),
                    TenHienThi = table.Column<string>(type: "nvarchar(200)", maxLength: 200, nullable: false),
                    Hotline = table.Column<string>(type: "nvarchar(40)", maxLength: 40, nullable: true),
                    EmailLienHe = table.Column<string>(type: "nvarchar(200)", maxLength: 200, nullable: true),
                    LogoUrl = table.Column<string>(type: "nvarchar(500)", maxLength: 500, nullable: true),
                    CheDoBaoTri = table.Column<bool>(type: "bit", nullable: false),
                    ThongBaoBanner = table.Column<string>(type: "nvarchar(1000)", maxLength: 1000, nullable: true),
                    NgayCapNhatUtc = table.Column<DateTime>(type: "datetime2", nullable: false)
                },
                constraints: table =>
                {
                    table.PrimaryKey("PK_CauHinhSite", x => x.MaCH);
                });

            migrationBuilder.CreateTable(
                name: "TapTinMedia",
                columns: table => new
                {
                    MaTapTin = table.Column<int>(type: "int", nullable: false)
                        .Annotation("SqlServer:Identity", "1, 1"),
                    TenFile = table.Column<string>(type: "nvarchar(260)", maxLength: 260, nullable: false),
                    DuongDan = table.Column<string>(type: "nvarchar(1000)", maxLength: 1000, nullable: false),
                    LoaiMime = table.Column<string>(type: "nvarchar(120)", maxLength: 120, nullable: true),
                    KichThuocByte = table.Column<long>(type: "bigint", nullable: false),
                    NgayTaiUtc = table.Column<DateTime>(type: "datetime2", nullable: false)
                },
                constraints: table =>
                {
                    table.PrimaryKey("PK_TapTinMedia", x => x.MaTapTin);
                });

            migrationBuilder.CreateTable(
                name: "ChiNhanh",
                columns: table => new
                {
                    MaCN = table.Column<int>(type: "int", nullable: false)
                        .Annotation("SqlServer:Identity", "1, 1"),
                    MaChiNhanh = table.Column<string>(type: "nvarchar(40)", maxLength: 40, nullable: false),
                    TenChiNhanh = table.Column<string>(type: "nvarchar(200)", maxLength: 200, nullable: false),
                    KhuVuc = table.Column<string>(type: "nvarchar(120)", maxLength: 120, nullable: true),
                    HoatDong = table.Column<bool>(type: "bit", nullable: false)
                },
                constraints: table =>
                {
                    table.PrimaryKey("PK_ChiNhanh", x => x.MaCN);
                });

            migrationBuilder.CreateTable(
                name: "BannerQC",
                columns: table => new
                {
                    MaBanner = table.Column<int>(type: "int", nullable: false)
                        .Annotation("SqlServer:Identity", "1, 1"),
                    ViTri = table.Column<string>(type: "nvarchar(40)", maxLength: 40, nullable: false),
                    TieuDe = table.Column<string>(type: "nvarchar(300)", maxLength: 300, nullable: false),
                    TrangThai = table.Column<string>(type: "nvarchar(40)", maxLength: 40, nullable: false),
                    TuNgayUtc = table.Column<DateTime>(type: "datetime2", nullable: true),
                    DenNgayUtc = table.Column<DateTime>(type: "datetime2", nullable: true),
                    UrlAnh = table.Column<string>(type: "nvarchar(500)", maxLength: 500, nullable: true),
                    UrlLienKet = table.Column<string>(type: "nvarchar(500)", maxLength: 500, nullable: true),
                    ThuTu = table.Column<int>(type: "int", nullable: false)
                },
                constraints: table =>
                {
                    table.PrimaryKey("PK_BannerQC", x => x.MaBanner);
                });

            migrationBuilder.CreateTable(
                name: "FAQ",
                columns: table => new
                {
                    MaFAQ = table.Column<int>(type: "int", nullable: false)
                        .Annotation("SqlServer:Identity", "1, 1"),
                    CauHoi = table.Column<string>(type: "nvarchar(500)", maxLength: 500, nullable: false),
                    TraLoi = table.Column<string>(type: "nvarchar(max)", nullable: false),
                    HienThi = table.Column<bool>(type: "bit", nullable: false),
                    ThuTu = table.Column<int>(type: "int", nullable: false)
                },
                constraints: table =>
                {
                    table.PrimaryKey("PK_FAQ", x => x.MaFAQ);
                });

            migrationBuilder.CreateTable(
                name: "TinNhanLienHe",
                columns: table => new
                {
                    MaTN = table.Column<int>(type: "int", nullable: false)
                        .Annotation("SqlServer:Identity", "1, 1"),
                    HoTen = table.Column<string>(type: "nvarchar(120)", maxLength: 120, nullable: false),
                    Email = table.Column<string>(type: "nvarchar(200)", maxLength: 200, nullable: false),
                    TieuDe = table.Column<string>(type: "nvarchar(300)", maxLength: 300, nullable: false),
                    NoiDung = table.Column<string>(type: "nvarchar(max)", nullable: false),
                    NgayGuiUtc = table.Column<DateTime>(type: "datetime2", nullable: false),
                    TrangThai = table.Column<string>(type: "nvarchar(40)", maxLength: 40, nullable: false)
                },
                constraints: table =>
                {
                    table.PrimaryKey("PK_TinNhanLienHe", x => x.MaTN);
                });

            migrationBuilder.CreateTable(
                name: "DanhMucBaiViet",
                columns: table => new
                {
                    MaDMBV = table.Column<int>(type: "int", nullable: false)
                        .Annotation("SqlServer:Identity", "1, 1"),
                    TenDanhMuc = table.Column<string>(type: "nvarchar(120)", maxLength: 120, nullable: false),
                    Slug = table.Column<string>(type: "nvarchar(160)", maxLength: 160, nullable: true),
                    ThuTu = table.Column<int>(type: "int", nullable: false)
                },
                constraints: table =>
                {
                    table.PrimaryKey("PK_DanhMucBaiViet", x => x.MaDMBV);
                });

            migrationBuilder.CreateTable(
                name: "BaiViet",
                columns: table => new
                {
                    MaBV = table.Column<int>(type: "int", nullable: false)
                        .Annotation("SqlServer:Identity", "1, 1"),
                    MaDMBV = table.Column<int>(type: "int", nullable: false),
                    TieuDe = table.Column<string>(type: "nvarchar(300)", maxLength: 300, nullable: false),
                    Slug = table.Column<string>(type: "nvarchar(200)", maxLength: 200, nullable: false),
                    TomTat = table.Column<string>(type: "nvarchar(500)", maxLength: 500, nullable: true),
                    NoiDung = table.Column<string>(type: "nvarchar(max)", nullable: false),
                    TrangThai = table.Column<string>(type: "nvarchar(40)", maxLength: 40, nullable: false),
                    NgayTaoUtc = table.Column<DateTime>(type: "datetime2", nullable: false),
                    NgayXuatBanUtc = table.Column<DateTime>(type: "datetime2", nullable: true)
                },
                constraints: table =>
                {
                    table.PrimaryKey("PK_BaiViet", x => x.MaBV);
                    table.ForeignKey(
                        name: "FK_BaiViet_DanhMucBaiViet_MaDMBV",
                        column: x => x.MaDMBV,
                        principalTable: "DanhMucBaiViet",
                        principalColumn: "MaDMBV",
                        onDelete: ReferentialAction.Restrict);
                });

            migrationBuilder.CreateIndex(
                name: "IX_BaiViet_MaDMBV",
                table: "BaiViet",
                column: "MaDMBV");

            migrationBuilder.CreateIndex(
                name: "IX_BaiViet_Slug",
                table: "BaiViet",
                column: "Slug",
                unique: true);

            migrationBuilder.CreateIndex(
                name: "IX_BaiViet_TrangThai",
                table: "BaiViet",
                column: "TrangThai");

            migrationBuilder.CreateIndex(
                name: "IX_ChiNhanh_MaChiNhanh",
                table: "ChiNhanh",
                column: "MaChiNhanh",
                unique: true);

            migrationBuilder.CreateIndex(
                name: "IX_DanhMucBaiViet_Slug",
                table: "DanhMucBaiViet",
                column: "Slug",
                unique: true,
                filter: "[Slug] IS NOT NULL");

            migrationBuilder.CreateIndex(
                name: "IX_TinNhanLienHe_NgayGuiUtc",
                table: "TinNhanLienHe",
                column: "NgayGuiUtc");

            migrationBuilder.CreateIndex(
                name: "IX_TinNhanLienHe_TrangThai",
                table: "TinNhanLienHe",
                column: "TrangThai");
        }

        /// <inheritdoc />
        protected override void Down(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.DropTable(name: "BaiViet");
            migrationBuilder.DropTable(name: "DanhMucBaiViet");
            migrationBuilder.DropTable(name: "TinNhanLienHe");
            migrationBuilder.DropTable(name: "FAQ");
            migrationBuilder.DropTable(name: "BannerQC");
            migrationBuilder.DropTable(name: "ChiNhanh");
            migrationBuilder.DropTable(name: "TapTinMedia");
            migrationBuilder.DropTable(name: "CauHinhSite");
        }
    }
}
