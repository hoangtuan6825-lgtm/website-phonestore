namespace PhoneStore.UITests.Config;

public static class TestSettings
{
    /// <summary>Base URL — override bằng env PHONESTORE_BASE_URL.</summary>
    public static string BaseUrl =>
        Environment.GetEnvironmentVariable("PHONESTORE_BASE_URL")?.TrimEnd('/')
        ?? "http://localhost:5077";

    public static bool Headless =>
        !string.Equals(Environment.GetEnvironmentVariable("PHONESTORE_HEADED"), "1", StringComparison.Ordinal);

    public static TimeSpan DefaultTimeout { get; } = TimeSpan.FromSeconds(15);

    public static class Accounts
    {
        public const string CustomerUser = "khachdemo";
        public const string CustomerPass = "User@123";
        public const string AdminUser = "admin";
        public const string AdminPass = "Admin@123";
        public const string StaffUser = "staff";
        public const string StaffPass = "Staff@123";
    }
}
