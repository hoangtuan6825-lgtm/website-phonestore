namespace PhoneStore.Infrastructure;

/// <summary>Phạm vi nghiệp vụ nhân viên — đồng bộ với seed danh mục trong DB.</summary>
public static class StaffSalesScope
{
    /// <summary>Nhân viên chỉ được CRUD sản phẩm thuộc danh mục có tên này.</summary>
    public const string PhoneCategoryTenDm = "Điện thoại";
}
