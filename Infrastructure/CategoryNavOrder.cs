using PhoneStore.Models.Entities;

namespace PhoneStore.Infrastructure;

/// <summary>Thứ tự hiển thị danh mục trên menu (Điện thoại trước, Linh kiện sau).</summary>
public static class CategoryNavOrder
{
    public static readonly string[] PriorityNames =
    [
        "Điện thoại",
        "Linh kiện điện thoại"
    ];

    public static IEnumerable<DanhMuc> Sort(IEnumerable<DanhMuc> categories)
    {
        return categories
            .OrderBy(c =>
            {
                var idx = Array.IndexOf(PriorityNames, c.TenDM ?? "");
                return idx >= 0 ? idx : 100;
            })
            .ThenBy(c => c.MaDM);
    }
}
