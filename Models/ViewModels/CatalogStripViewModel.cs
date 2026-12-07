using PhoneStore.Models.Entities;

namespace PhoneStore.Models.ViewModels;

public enum CatalogStripTabKind
{
    Category,
    Promotion,
    TradeIn,
    AllProducts
}

/// <summary>Một tab trên thanh danh mục (hover hiển thị submenu SP).</summary>
public sealed class CatalogStripTabVm
{
    public required string Id { get; init; }
    public required string Label { get; init; }
    public int? MaDm { get; init; }
    public CatalogStripTabKind Kind { get; init; }
    public List<SanPham> Products { get; init; } = new();
}
