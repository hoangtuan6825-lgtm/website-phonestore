using PhoneStore.UITests.Helpers;
using PhoneStore.UITests.Pages;

namespace PhoneStore.UITests.Tests;

[TestFixture]
[Category("Catalog")]
[Category("Smoke")]
public class CatalogTests : UiTestBase
{
    [Test]
    [Description("Smoke — Trang chủ load thành công")]
    public void Home_Loads()
    {
        new HomePage(Driver).Open();
        Assert.That(Driver.Title, Is.Not.Null.And.Not.Empty);
        Assert.That(Driver.PageSource.Length, Is.GreaterThan(500));
    }

    [Test]
    [Description("IT — Tìm kiếm sản phẩm theo từ khóa iPhone")]
    public void Search_IPhone_ShowsResults()
    {
        var home = new HomePage(Driver).Open();
        home.Search("iPhone");

        Assert.That(WaitHelpers.UrlContains(Driver, "Search=") || Driver.Url.Contains("/Product", StringComparison.OrdinalIgnoreCase), Is.True);
        Assert.That(
            Driver.PageSource.Contains("iPhone", StringComparison.OrdinalIgnoreCase)
            || Driver.PageSource.Contains("Product/Details", StringComparison.OrdinalIgnoreCase),
            Is.True);
    }

    [Test]
    [Description("IT — Mở chi tiết sản phẩm từ danh mục")]
    public void Catalog_OpenFirstProduct_Details()
    {
        var product = new ProductPage(Driver).OpenCatalog();
        product.OpenFirstProduct();

        Assert.That(Driver.Url, Does.Contain("/Product/Details/"));
        Assert.That(product.PageHeading(), Is.Not.Empty);
    }

    [Test]
    [Description("IT — Chi tiết SP có chọn màu (nếu seed đa màu)")]
    public void Details_ColorSwatches_WhenAvailable()
    {
        // Tìm SP có màu trong tên (seed “… (Trắng)”) rồi mở Details
        var product = new ProductPage(Driver).OpenCatalog("Trắng");
        product.OpenFirstProduct();

        var count = product.ColorSwatchCount();
        if (count < 2)
        {
            product.OpenCatalog("iPhone");
            product.OpenFirstProduct();
            count = product.ColorSwatchCount();
        }
        if (count < 2)
            Assert.Ignore("SP hiện tại chưa có ≥2 màu — bỏ qua (seed màu).");

        product.ClickSecondColorIfAny();
        Assert.That(Driver.Url, Does.Contain("/Product/Details/"));
        Assert.That(product.ColorSwatchCount(), Is.GreaterThanOrEqualTo(2));
    }
}
