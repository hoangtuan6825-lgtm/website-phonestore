using System.Globalization;
using System.Text;
using System.Text.RegularExpressions;

namespace PhoneStore.Infrastructure;

public static class TextSlug
{
    private static readonly Regex NonSlug = new(@"[^a-z0-9\s-]", RegexOptions.Compiled);

    public static string Slugify(string? title, string fallbackPrefix = "bai-viet")
    {
        if (string.IsNullOrWhiteSpace(title))
            return $"{fallbackPrefix}-{Guid.NewGuid():n[..8]}";

        var norm = title.Trim().ToLowerInvariant().Normalize(NormalizationForm.FormD);
        var sb = new StringBuilder(norm.Length);
        foreach (var ch in norm)
        {
            var uc = CharUnicodeInfo.GetUnicodeCategory(ch);
            if (uc != UnicodeCategory.NonSpacingMark)
                sb.Append(ch);
        }

        var s = sb.ToString().Normalize(NormalizationForm.FormC);
        s = NonSlug.Replace(s, "");
        s = Regex.Replace(s, @"\s+", "-", RegexOptions.Compiled);
        s = Regex.Replace(s, "-{2,}", "-", RegexOptions.Compiled).Trim('-');
        if (string.IsNullOrEmpty(s))
            s = $"{fallbackPrefix}-{Guid.NewGuid():n[..8]}";
        if (s.Length > 180)
            s = s[..180].Trim('-');
        return s;
    }

    public static string EnsureUniqueSlug(string baseSlug, Func<string, bool> exists)
    {
        var slug = baseSlug;
        var n = 2;
        while (exists(slug))
            slug = $"{baseSlug}-{n++}";
        return slug;
    }
}
