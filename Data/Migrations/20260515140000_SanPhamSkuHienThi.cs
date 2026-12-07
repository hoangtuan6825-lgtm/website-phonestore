using Microsoft.EntityFrameworkCore.Migrations;

#nullable disable

namespace PhoneStore.Data.Migrations;

/// <summary>SKU + cờ hiển thị cửa hàng cho sản phẩm (quản trị phiên bản).</summary>
public partial class SanPhamSkuHienThi : Migration
{
    protected override void Up(MigrationBuilder migrationBuilder)
    {
        migrationBuilder.AddColumn<bool>(
            name: "HienThi",
            table: "SanPham",
            type: "bit",
            nullable: false,
            defaultValue: true);

        migrationBuilder.AddColumn<string>(
            name: "Sku",
            table: "SanPham",
            type: "nvarchar(80)",
            maxLength: 80,
            nullable: true);
    }

    protected override void Down(MigrationBuilder migrationBuilder)
    {
        migrationBuilder.DropColumn(name: "HienThi", table: "SanPham");
        migrationBuilder.DropColumn(name: "Sku", table: "SanPham");
    }
}
