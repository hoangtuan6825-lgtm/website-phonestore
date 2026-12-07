using PhoneStore.UITests.Config;
using PhoneStore.UITests.Helpers;
using PhoneStore.UITests.Pages;

namespace PhoneStore.UITests.Tests;

[TestFixture]
[Category("Cart")]
[Category("Checkout")]
[Category("E2E")]
public class CartCheckoutTests : UiTestBase
{
    [Test]
    [Description("IT — Guest thấy CTA đăng nhập trên Details, không add cart trực tiếp")]
    public void Guest_Details_ShowsLoginCta()
    {
        var product = new ProductPage(Driver).OpenCatalog();
        product.OpenFirstProduct();
        Assert.That(product.GuestSeesLoginCta(), Is.True);
    }

    [Test]
    [Description("E2E — Login → thêm giỏ → checkout COD → xác nhận đơn")]
    public void Customer_AddToCart_Checkout_COD_Success()
    {
        LoginAsCustomer();

        var product = new ProductPage(Driver).OpenCatalog("iPhone");
        product.OpenFirstProduct();
        product.AddToCartQty(1);

        Assert.That(
            WaitHelpers.UrlContains(Driver, "/Cart")
            || Driver.PageSource.Contains("giỏ", StringComparison.OrdinalIgnoreCase),
            Is.True,
            $"Sau Add kỳ vọng vào giỏ. URL={Driver.Url}");

        var cart = new CartPage(Driver).Open();
        Assert.That(cart.HasItems(), Is.True, "Giỏ hàng trống sau khi thêm SP.");
        cart.GoToCheckout();

        Assert.That(WaitHelpers.UrlContains(Driver, "/Order/Checkout"), Is.True);

        var checkout = new CheckoutPage(Driver);
        // Số dạng quốc tế dễ pass [Phone]; địa chỉ rõ ràng
        checkout.FillShipping("Nguyen Van Demo", "+84901234567", "12 Nguyen Hue, Quan 1, TP Ho Chi Minh");
        checkout.ChooseUrbanCod();
        checkout.PlaceOrder();

        var ok = WaitHelpers.UrlContains(Driver, "OrderConfirmed", TimeSpan.FromSeconds(25))
                 || checkout.IsOrderConfirmed();
        Assert.That(ok, Is.True,
            $"Checkout COD thất bại. URL={Driver.Url}; Validation={checkout.ValidationText()}");
    }

    [Test]
    [Description("IT — Admin không dùng giỏ khách (không có MaKH)")]
    public void Admin_CannotUseCustomerCart()
    {
        var login = new LoginPage(Driver).Open();
        login.Login(TestSettings.Accounts.AdminUser, TestSettings.Accounts.AdminPass);
        WaitHelpers.UrlContains(Driver, "/Admin");

        Driver.Navigate().GoToUrl(TestSettings.BaseUrl + "/Cart");
        // Kỳ vọng redirect login hoặc không vào được giỏ khách
        var blocked = Driver.Url.Contains("/Account/Login", StringComparison.OrdinalIgnoreCase)
                      || Driver.Url.Contains("/Admin", StringComparison.OrdinalIgnoreCase)
                      || !Driver.PageSource.Contains("Thanh toán / Đặt hàng", StringComparison.Ordinal);
        Assert.That(blocked, Is.True, $"Admin không được dùng cart khách. URL={Driver.Url}");
    }
}
