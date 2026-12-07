using System.Globalization;

namespace PhoneStore.Infrastructure.Payments;

internal static class HostedDemoTicket
{
    public static string Sign(string signingKey, string provider, string orderRef, decimal amount, long expUnix)
    {
        var raw = Canonical(provider, orderRef, amount, expUnix);
        return PaymentCrypto.HmacSha256Hex(signingKey, raw);
    }

    public static bool TryValidate(
        string signingKey,
        string? provider,
        string? orderRef,
        string? amountRaw,
        string? expRaw,
        string? sig,
        out decimal amount)
    {
        amount = 0;
        if (string.IsNullOrWhiteSpace(provider) || string.IsNullOrWhiteSpace(orderRef) ||
            string.IsNullOrWhiteSpace(amountRaw) || string.IsNullOrWhiteSpace(expRaw) || string.IsNullOrWhiteSpace(sig))
            return false;
        if (!decimal.TryParse(amountRaw, NumberStyles.Number, CultureInfo.InvariantCulture, out amount))
            return false;
        if (!long.TryParse(expRaw, out var exp))
            return false;
        if (exp < DateTimeOffset.UtcNow.ToUnixTimeSeconds())
            return false;
        var check = Sign(signingKey, provider, orderRef, amount, exp);
        return PaymentCrypto.FixedEquals(check, sig);
    }

    public static string Canonical(string provider, string orderRef, decimal amount, long expUnix) =>
        $"{provider}|{orderRef}|{amount.ToString("0.##", CultureInfo.InvariantCulture)}|{expUnix}";
}
