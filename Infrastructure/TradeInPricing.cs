namespace PhoneStore.Infrastructure;

/// <summary>Ước giá thu demo theo hãng + tình trạng (không thay thế thẩm định thực tế).</summary>
public static class TradeInPricing
{
    public static readonly string[] HangOptions = ["Apple", "Samsung", "Khác"];
    public static readonly string[] TinhTrangOptions = ["Tốt", "Trung bình", "Kém"];

    public static decimal Estimate(string hangMay, string tinhTrang, string? tenMayCu)
    {
        hangMay = hangMay?.Trim() ?? "Khác";
        tinhTrang = tinhTrang?.Trim() ?? "Trung bình";

        var basePrice = hangMay switch
        {
            "Apple" => 3_800_000m,
            "Samsung" => 2_900_000m,
            _ => 1_400_000m
        };

        var mul = tinhTrang switch
        {
            "Tốt" => 1m,
            "Trung bình" => 0.72m,
            "Kém" => 0.48m,
            _ => 0.72m
        };

        var len = string.IsNullOrWhiteSpace(tenMayCu) ? 0 : tenMayCu.Trim().Length;
        var bonus = Math.Min(len * 12_000m, 480_000m);
        var raw = basePrice * mul + bonus;
        return Math.Round(raw / 50_000m, 0, MidpointRounding.AwayFromZero) * 50_000m;
    }
}
