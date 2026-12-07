namespace PhoneStore.Infrastructure;

public static class OrderWorkflow
{
    public const string AwaitingPayment = "Chờ thanh toán";
    public const string AwaitingConfirm = "Chờ xác nhận";
    public const string Shipping = "Đang giao";
    public const string Completed = "Hoàn thành";
    public const string Cancelled = "Đã hủý";

    public static bool IsUnpaidGateway(string? status) =>
        string.Equals(status, AwaitingPayment, StringComparison.OrdinalIgnoreCase);

    public static bool CustomerCanCancel(string? status) =>
        string.Equals(status, AwaitingConfirm, StringComparison.OrdinalIgnoreCase)
        || string.Equals(status, AwaitingPayment, StringComparison.OrdinalIgnoreCase);
}
