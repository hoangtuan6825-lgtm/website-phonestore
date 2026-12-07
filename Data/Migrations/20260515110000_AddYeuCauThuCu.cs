using System;
using Microsoft.EntityFrameworkCore.Migrations;

#nullable disable

namespace PhoneStore.Data.Migrations
{
    /// <inheritdoc />
    public partial class AddYeuCauThuCu : Migration
    {
        /// <inheritdoc />
        protected override void Up(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.CreateTable(
                name: "YeuCauThuCu",
                columns: table => new
                {
                    MaYC = table.Column<int>(type: "int", nullable: false)
                        .Annotation("SqlServer:Identity", "1, 1"),
                    MaKH = table.Column<int>(type: "int", nullable: false),
                    TenMayCu = table.Column<string>(type: "nvarchar(200)", maxLength: 200, nullable: false),
                    HangMay = table.Column<string>(type: "nvarchar(40)", maxLength: 40, nullable: false),
                    TinhTrang = table.Column<string>(type: "nvarchar(40)", maxLength: 40, nullable: false),
                    MoTaThem = table.Column<string>(type: "nvarchar(max)", nullable: true),
                    NgayGuiUtc = table.Column<DateTime>(type: "datetime2", nullable: false),
                    TrangThai = table.Column<string>(type: "nvarchar(40)", maxLength: 40, nullable: false),
                    GiaUocTinhTam = table.Column<decimal>(type: "decimal(18,2)", nullable: false),
                    GiaThuXacNhan = table.Column<decimal>(type: "decimal(18,2)", nullable: true),
                    GhiChuAdmin = table.Column<string>(type: "nvarchar(500)", maxLength: 500, nullable: true),
                    NgayXuLyUtc = table.Column<DateTime>(type: "datetime2", nullable: true)
                },
                constraints: table =>
                {
                    table.PrimaryKey("PK_YeuCauThuCu", x => x.MaYC);
                    table.ForeignKey(
                        name: "FK_YeuCauThuCu_KhachHang_MaKH",
                        column: x => x.MaKH,
                        principalTable: "KhachHang",
                        principalColumn: "MaKH",
                        onDelete: ReferentialAction.Restrict);
                });

            migrationBuilder.CreateIndex(
                name: "IX_YeuCauThuCu_MaKH",
                table: "YeuCauThuCu",
                column: "MaKH");

            migrationBuilder.CreateIndex(
                name: "IX_YeuCauThuCu_NgayGuiUtc",
                table: "YeuCauThuCu",
                column: "NgayGuiUtc");

            migrationBuilder.CreateIndex(
                name: "IX_YeuCauThuCu_TrangThai",
                table: "YeuCauThuCu",
                column: "TrangThai");
        }

        /// <inheritdoc />
        protected override void Down(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.DropTable(
                name: "YeuCauThuCu");
        }
    }
}
