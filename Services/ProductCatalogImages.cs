namespace PhoneStore.Services;

/// <summary>Ảnh sản phẩm thực tế trong wwwroot/images/products (AI / studio).</summary>
public static class ProductCatalogImages
{
    private const string Base = "/images/products";

    public static bool LooksLikePlaceholder(string? h) =>
        string.IsNullOrWhiteSpace(h)
        || h.Contains("placeholder", StringComparison.OrdinalIgnoreCase);

    public static bool ShouldAssignCatalogPhoto(string? h) =>
        LooksLikePlaceholder(h)
        || (h != null && (
            h.Contains("/images/catalog/", StringComparison.OrdinalIgnoreCase)
            || h.EndsWith(".svg", StringComparison.OrdinalIgnoreCase)));

    /// <summary>Chọn ảnh theo tên SP — file PNG trong wwwroot/images/products.</summary>
    public static string UrlForProductName(string? tenSp)
    {
        if (string.IsNullOrEmpty(tenSp))
            return $"{Base}/product-general.png";

        var t = tenSp.ToLowerInvariant();

        if (t.Contains("ốp") || t.Contains("sạc") || t.Contains("củ sạc") || t.Contains("cáp")
            || t.Contains("kính cường lực") || t.Contains("pin dự phòng") || t.Contains("linh kiện"))
            return $"{Base}/product-accessory.png";

        if (t.Contains("watch") || t.Contains("garmin") || t.Contains("đồng hồ"))
            return $"{Base}/product-watch.png";

        if (t.Contains("airpods") || t.Contains("tai nghe") || t.Contains("loa")
            || t.Contains("sony") || t.Contains("jbl") || t.Contains("earbuds"))
            return $"{Base}/product-audio.png";

        if (t.Contains("ipad") || t.Contains("tablet") || t.Contains("máy tính bảng"))
            return $"{Base}/product-tablet.png";

        if (t.Contains("pixel") || t.Contains("google"))
            return $"{Base}/product-general.png";

        if (t.Contains("oppo") || t.Contains("find x") || t.Contains("reno")
            || t.Contains("realme") || t.Contains("vivo") || t.Contains("nothing"))
            return $"{Base}/product-general.png";

        if (t.Contains("iphone"))
            return $"{Base}/product-iphone.png";

        if (t.Contains("galaxy") || t.Contains("samsung"))
            return $"{Base}/product-galaxy.png";

        if (t.Contains("xiaomi") || t.Contains("redmi") || t.Contains("poco"))
            return $"{Base}/product-xiaomi.png";

        return $"{Base}/product-general.png";
    }

    public static string DefaultPlaceholder => $"{Base}/product-general.png";
}
