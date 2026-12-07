namespace PhoneStore.Models.DTOs;

/// <summary>Gợi ý tìm kiếm nhanh trên header (JSON).</summary>
public sealed class ProductSuggestDto
{
    public int MaSP { get; init; }
    public string TenSP { get; init; } = "";
    public decimal Gia { get; init; }
    public string? HinhAnh { get; init; }
}
