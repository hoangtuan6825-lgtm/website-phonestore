using System.ComponentModel.DataAnnotations;
using System.Text.RegularExpressions;
using Microsoft.AspNetCore.Mvc.ModelBinding.Validation;

namespace PhoneStore.Infrastructure;

/// <summary>Chuẩn SĐT Việt Nam: đúng 10 số, bắt đầu 03/05/07/08/09.</summary>
public static class VietnamesePhone
{
    public const string Pattern = @"^0[35789]\d{8}$";
    public const string ErrorMessage = "SĐT phải đúng 10 số (bắt đầu bằng 03, 05, 07, 08 hoặc 09).";

    public static bool IsValid(string? raw)
    {
        if (string.IsNullOrWhiteSpace(raw))
            return false;
        var digits = Regex.Replace(raw.Trim(), @"[\s.\-]", "");
        return Regex.IsMatch(digits, VietnamesePhone.Pattern);
    }
}

[AttributeUsage(AttributeTargets.Property | AttributeTargets.Field, AllowMultiple = false)]
public sealed class VietnamesePhoneAttribute : ValidationAttribute, IClientModelValidator
{
    public bool AllowEmpty { get; set; }

    public VietnamesePhoneAttribute()
        : base(VietnamesePhone.ErrorMessage)
    {
    }

    public override bool IsValid(object? value)
    {
        if (value is null)
            return AllowEmpty;

        var s = value.ToString()?.Trim() ?? "";
        if (s.Length == 0)
            return AllowEmpty;

        var digits = Regex.Replace(s, @"[\s.\-]", "");
        return Regex.IsMatch(digits, VietnamesePhone.Pattern);
    }

    public void AddValidation(ClientModelValidationContext context)
    {
        ArgumentNullException.ThrowIfNull(context);
        Merge(context.Attributes, "data-val", "true");
        Merge(context.Attributes, "data-val-vnphone", ErrorMessage ?? VietnamesePhone.ErrorMessage);
        Merge(context.Attributes, "data-val-vnphone-allowempty", AllowEmpty ? "true" : "false");
        Merge(context.Attributes, "maxlength", "10");
        Merge(context.Attributes, "inputmode", "numeric");
    }

    private static void Merge(IDictionary<string, string> attrs, string key, string value) =>
        attrs[key] = value;
}
