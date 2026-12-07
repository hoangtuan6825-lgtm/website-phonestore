using System.Globalization;
using System.Security.Cryptography;
using System.Text;

namespace PhoneStore.Infrastructure.Payments;

internal static class PaymentCrypto
{
    public static string HmacSha512Hex(string key, string data)
    {
        var keyBytes = Encoding.UTF8.GetBytes(key);
        var input = Encoding.UTF8.GetBytes(data);
        var hash = HMACSHA512.HashData(keyBytes, input);
        return Convert.ToHexString(hash).ToLowerInvariant();
    }

    public static string HmacSha256Hex(string key, string data)
    {
        var keyBytes = Encoding.UTF8.GetBytes(key);
        var input = Encoding.UTF8.GetBytes(data);
        var hash = HMACSHA256.HashData(keyBytes, input);
        return Convert.ToHexString(hash).ToLowerInvariant();
    }

    public static bool FixedEquals(string? a, string? b)
    {
        var left = Encoding.UTF8.GetBytes((a ?? "").ToLowerInvariant());
        var right = Encoding.UTF8.GetBytes((b ?? "").ToLowerInvariant());
        if (left.Length != right.Length)
            return false;
        return CryptographicOperations.FixedTimeEquals(left, right);
    }

    public sealed class OrdinalKeyComparer : IComparer<string>
    {
        public int Compare(string? x, string? y)
        {
            if (x == y) return 0;
            if (x is null) return -1;
            if (y is null) return 1;
            return CompareInfo.GetCompareInfo("en-US").Compare(x, y, CompareOptions.Ordinal);
        }
    }
}

internal static class GatewayTxnRef
{
    public static string Create(int maDh) => $"{maDh}-{Guid.NewGuid():N}";

    public static bool TryParseOrderId(string? txnRef, out int maDh)
    {
        maDh = 0;
        if (string.IsNullOrWhiteSpace(txnRef))
            return false;
        var dash = txnRef.IndexOf('-');
        var head = dash < 0 ? txnRef : txnRef[..dash];
        return int.TryParse(head, out maDh) && maDh > 0;
    }
}
