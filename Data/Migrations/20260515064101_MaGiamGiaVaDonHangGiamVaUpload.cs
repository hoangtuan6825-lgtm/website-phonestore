using System;
using Microsoft.EntityFrameworkCore.Migrations;

#nullable disable

namespace PhoneStore.Data.Migrations
{
    /// <inheritdoc />
    public partial class MaGiamGiaVaDonHangGiamVaUpload : Migration
    {
        /// <inheritdoc />
        protected override void Up(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.AddColumn<string>(
                name: "MaCodeGiamGia",
                table: "DonHang",
                type: "nvarchar(40)",
                maxLength: 40,
                nullable: true);

            migrationBuilder.AddColumn<int>(
                name: "MaGG",
                table: "DonHang",
                type: "int",
                nullable: true);

            migrationBuilder.AddColumn<decimal>(
                name: "TienGiamGia",
                table: "DonHang",
                type: "decimal(18,2)",
                nullable: false,
                defaultValue: 0m);

            migrationBuilder.CreateTable(
                name: "MaGiamGia",
                columns: table => new
                {
                    MaGG = table.Column<int>(type: "int", nullable: false)
                        .Annotation("SqlServer:Identity", "1, 1"),
                    MaCode = table.Column<string>(type: "nvarchar(40)", maxLength: 40, nullable: false),
                    LaPhanTram = table.Column<bool>(type: "bit", nullable: false),
                    GiaTri = table.Column<decimal>(type: "decimal(18,2)", nullable: false),
                    DonToiThieu = table.Column<decimal>(type: "decimal(18,2)", nullable: false),
                    NgayBatDauUtc = table.Column<DateTime>(type: "datetime2", nullable: false),
                    NgayKetThucUtc = table.Column<DateTime>(type: "datetime2", nullable: false),
                    SoLanToiDa = table.Column<int>(type: "int", nullable: true),
                    SoLanDaDung = table.Column<int>(type: "int", nullable: false),
                    HoatDong = table.Column<bool>(type: "bit", nullable: false),
                    GhiChu = table.Column<string>(type: "nvarchar(200)", maxLength: 200, nullable: true)
                },
                constraints: table =>
                {
                    table.PrimaryKey("PK_MaGiamGia", x => x.MaGG);
                });

            migrationBuilder.CreateIndex(
                name: "IX_DonHang_MaGG",
                table: "DonHang",
                column: "MaGG");

            migrationBuilder.CreateIndex(
                name: "IX_MaGiamGia_MaCode",
                table: "MaGiamGia",
                column: "MaCode",
                unique: true);

            migrationBuilder.AddForeignKey(
                name: "FK_DonHang_MaGiamGia_MaGG",
                table: "DonHang",
                column: "MaGG",
                principalTable: "MaGiamGia",
                principalColumn: "MaGG",
                onDelete: ReferentialAction.SetNull);
        }

        /// <inheritdoc />
        protected override void Down(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.DropForeignKey(
                name: "FK_DonHang_MaGiamGia_MaGG",
                table: "DonHang");

            migrationBuilder.DropTable(
                name: "MaGiamGia");

            migrationBuilder.DropIndex(
                name: "IX_DonHang_MaGG",
                table: "DonHang");

            migrationBuilder.DropColumn(
                name: "MaCodeGiamGia",
                table: "DonHang");

            migrationBuilder.DropColumn(
                name: "MaGG",
                table: "DonHang");

            migrationBuilder.DropColumn(
                name: "TienGiamGia",
                table: "DonHang");
        }
    }
}
