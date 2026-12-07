using Microsoft.AspNetCore.Hosting;
using Microsoft.AspNetCore.Http;

namespace PhoneStore.Infrastructure;

/// <summary>Upload media vào wwwroot/uploads/media.</summary>
public static class MediaStorage
{
    private static readonly HashSet<string> AllowedExt = new(StringComparer.OrdinalIgnoreCase)
    {
        ".jpg", ".jpeg", ".png", ".webp", ".gif", ".svg"
    };

    private const long MaxBytes = 15 * 1024 * 1024;

    /// <returns>(đường dẫn web /uploads/media/..., tên hiển thị, mime, kích thước)</returns>
    public static (string Url, string FileName, string? Mime, long Size)? TrySave(IWebHostEnvironment env, IFormFile? file)
    {
        if (file == null || file.Length == 0)
            return null;

        if (file.Length > MaxBytes)
            throw new InvalidOperationException("File tối đa 15MB.");

        var ext = Path.GetExtension(file.FileName);
        if (string.IsNullOrEmpty(ext) || !AllowedExt.Contains(ext))
            throw new InvalidOperationException("Định dạng không được hỗ trợ.");

        var dir = Path.Combine(env.WebRootPath, "uploads", "media");
        Directory.CreateDirectory(dir);
        var name = $"{Guid.NewGuid():n}{ext.ToLowerInvariant()}";
        var full = Path.Combine(dir, name);
        using (var fs = File.Create(full))
            file.CopyTo(fs);

        var url = $"/uploads/media/{name}";
        return (url, Path.GetFileName(file.FileName), file.ContentType, file.Length);
    }
}
