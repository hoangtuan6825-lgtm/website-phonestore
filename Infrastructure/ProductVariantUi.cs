using System.Text.RegularExpressions;
using PhoneStore.Models.Entities;

namespace PhoneStore.Infrastructure;

/// <summary>Nhóm phiên bản (dung lượng / màu) và palette màu cho trang chi tiết.</summary>
public static class ProductVariantUi
{
    /// <summary>Bỏ dung lượng GB/TB và hậu tố màu dạng (Đen) để gom cùng dòng máy.</summary>
    public static string BuildVariantKey(string? tenSp)
    {
        if (string.IsNullOrWhiteSpace(tenSp))
            return "";
        var s = tenSp.Trim();
        s = Regex.Replace(s, @"\s*\([^)]*\)\s*$", "");
        s = Regex.Replace(s, @"\s+\d+\s*GB\b", "", RegexOptions.IgnoreCase);
        s = Regex.Replace(s, @"\s+\d+\s*TB\b", "", RegexOptions.IgnoreCase);
        return Regex.Replace(s, @"\s+", " ").Trim();
    }

    public static string DisplayTitle(string? tenSp)
    {
        if (string.IsNullOrWhiteSpace(tenSp))
            return "";
        return Regex.Replace(tenSp.Trim(), @"\s*\([^)]*\)\s*$", "").Trim();
    }

    public static bool HasRealColor(string? mau) =>
        !string.IsNullOrWhiteSpace(mau) && mau != "-";

    /// <summary>Một SKU đại diện cho mỗi dung lượng (ưu tiên cùng màu đang chọn).</summary>
    public static List<SanPham> CapacityOptions(IReadOnlyList<SanPham> group, SanPham current)
    {
        if (group.Count == 0)
            return new List<SanPham>();

        var preferMau = HasRealColor(current.MauSac) ? current.MauSac!.Trim() : null;
        return group
            .Where(p => !string.IsNullOrWhiteSpace(p.ROM) && p.ROM != "-")
            .GroupBy(p => p.ROM!, StringComparer.OrdinalIgnoreCase)
            .Select(g =>
            {
                if (preferMau != null)
                {
                    var match = g.FirstOrDefault(x =>
                        HasRealColor(x.MauSac) &&
                        string.Equals(x.MauSac!.Trim(), preferMau, StringComparison.OrdinalIgnoreCase));
                    if (match != null)
                        return match;
                }

                return g.OrderBy(x => x.Gia).ThenBy(x => x.MaSP).First();
            })
            .OrderBy(p => RomSortKey(p.ROM))
            .ThenBy(p => p.Gia)
            .ToList();
    }

    /// <summary>Các màu cùng dung lượng (ROM) với SKU hiện tại.</summary>
    public static List<SanPham> ColorOptions(IReadOnlyList<SanPham> group, SanPham current)
    {
        IEnumerable<SanPham> pool = group;
        if (!string.IsNullOrWhiteSpace(current.ROM) && current.ROM != "-")
            pool = pool.Where(p => string.Equals(p.ROM, current.ROM, StringComparison.OrdinalIgnoreCase));

        var colors = pool
            .Where(p => HasRealColor(p.MauSac))
            .GroupBy(p => p.MauSac!.Trim(), StringComparer.OrdinalIgnoreCase)
            .Select(g => g.OrderBy(x => x.Gia).ThenBy(x => x.MaSP).First())
            .OrderBy(p => p.MauSac)
            .ToList();

        if (colors.Count == 0 && HasRealColor(current.MauSac))
            colors.Add(current);

        return colors;
    }

    public static string CssHex(string? mauSac)
    {
        if (string.IsNullOrWhiteSpace(mauSac))
            return "#9ca3af";

        var t = mauSac.Trim().ToLowerInvariant();
        if (t.Contains("titan sa mạc") || t.Contains("sa mạc")) return "#c4a484";
        if (t.Contains("titan tự nhiên") || t.Contains("tự nhiên")) return "#8b8680";
        if (t.Contains("titan xám") || (t.Contains("titan") && t.Contains("xám"))) return "#6b6e73";
        if (t.Contains("xanh lưu ly") || t.Contains("ultramarine")) return "#3b5bdb";
        if (t.Contains("xanh navy") || t.Contains("navy")) return "#1e3a5f";
        if (t.Contains("xanh mint") || t.Contains("mint")) return "#7dd3c0";
        if (t.Contains("xanh dương") || t.Contains("blue")) return "#2563eb";
        if (t.Contains("xanh lá") || t.Contains("green")) return "#16a34a";
        if (t.Contains("xanh")) return "#0ea5e9";
        if (t.Contains("hồng") || t.Contains("pink")) return "#ec4899";
        if (t.Contains("tím") || t.Contains("purple") || t.Contains("violet")) return "#8b5cf6";
        if (t.Contains("vàng") || t.Contains("gold") || t.Contains("yellow")) return "#eab308";
        if (t.Contains("cam") || t.Contains("orange") || t.Contains("coral")) return "#f97316";
        if (t.Contains("đỏ") || t.Contains("red")) return "#dc2626";
        if (t.Contains("bạc") || t.Contains("silver")) return "#c0c0c0";
        if (t.Contains("xám") || t.Contains("gray") || t.Contains("grey") || t.Contains("graphite") || t.Contains("hazel")) return "#6b7280";
        if (t.Contains("trắng") || t.Contains("white") || t.Contains("kem") || t.Contains("cream")) return "#f3f4f6";
        if (t.Contains("đen") || t.Contains("black") || t.Contains("midnight")) return "#111827";
        if (t.Contains("trong") || t.Contains("clear")) return "#e5e7eb";
        return "#9ca3af";
    }

    public static bool IsLightSwatch(string? mauSac)
    {
        var hex = CssHex(mauSac);
        if (hex.Length < 7) return false;
        var r = Convert.ToInt32(hex.Substring(1, 2), 16);
        var g = Convert.ToInt32(hex.Substring(3, 2), 16);
        var b = Convert.ToInt32(hex.Substring(5, 2), 16);
        return (r * 299 + g * 587 + b * 114) / 1000 > 170;
    }

    private static int RomSortKey(string? rom)
    {
        if (string.IsNullOrWhiteSpace(rom)) return int.MaxValue;
        var m = Regex.Match(rom, @"(\d+)");
        return m.Success && int.TryParse(m.Groups[1].Value, out var n) ? n : int.MaxValue;
    }
}
