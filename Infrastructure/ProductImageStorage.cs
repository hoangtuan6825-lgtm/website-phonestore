using Microsoft.AspNetCore.Hosting;
using Microsoft.AspNetCore.Http;

namespace PhoneStore.Infrastructure;

/// <summary>Lưu ảnh sản phẩm upload vào wwwroot/uploads/products.</summary>
public static class ProductImageStorage
{
    private static readonly HashSet<string> AllowedExt = new(StringComparer.OrdinalIgnoreCase)
    {
        ".jpg", ".jpeg", ".png", ".webp"
    };

    private const long MaxBytes = 5 * 1024 * 1024;

    public static string? TrySave(IWebHostEnvironment env, IFormFile? file)
    {
        if (file == null || file.Length == 0)
            return null;

        if (file.Length > MaxBytes)
            throw new InvalidOperationException("Ảnh tối đa 5MB.");

        var ext = Path.GetExtension(file.FileName);
        if (string.IsNullOrEmpty(ext) || !AllowedExt.Contains(ext))
            throw new InvalidOperationException("Chỉ chấp nhận JPG, PNG hoặc WebP.");

        var dir = Path.Combine(env.WebRootPath, "uploads", "products");
        Directory.CreateDirectory(dir);
        var name = $"{Guid.NewGuid():n}{ext.ToLowerInvariant()}";
        var full = Path.Combine(dir, name);
        using (var fs = File.Create(full))
            file.CopyTo(fs);

        return $"/uploads/products/{name}";
    }
}
