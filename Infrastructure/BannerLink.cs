namespace PhoneStore.Infrastructure;

/// <summary>Chuẩn hoá URL click cho banner (đường dẫn site hoặc http/https).</summary>
public static class BannerLink
{
    public static string? ResolveHref(string? raw)
    {
        if (string.IsNullOrWhiteSpace(raw))
            return null;
        var u = raw.Trim();
        if (u.StartsWith("http://", StringComparison.OrdinalIgnoreCase) ||
            u.StartsWith("https://", StringComparison.OrdinalIgnoreCase))
            return u;
        if (u.StartsWith("//"))
            return null;
        if (u.StartsWith('/'))
            return u;
        return "/" + u.TrimStart('/');
    }

    public static bool IsExternal(string? raw)
    {
        if (string.IsNullOrWhiteSpace(raw))
            return false;
        var u = raw.Trim();
        return u.StartsWith("http://", StringComparison.OrdinalIgnoreCase) ||
               u.StartsWith("https://", StringComparison.OrdinalIgnoreCase);
    }
}
