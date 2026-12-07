using OpenQA.Selenium;
using OpenQA.Selenium.Support.UI;
using PhoneStore.UITests.Helpers;

namespace PhoneStore.UITests.Pages;

public sealed class CartPage(IWebDriver driver) : BasePage(driver)
{
    private static readonly By CheckoutBtn = By.CssSelector("a[href*='Order/Checkout']");
    private static readonly By CartRows = By.CssSelector("table tbody tr, .cart-line, .cps-cart-item");

    public CartPage Open()
    {
        Go("/Cart");
        return this;
    }

    public bool HasItems() =>
        Driver.FindElements(CartRows).Count > 0
        || Driver.PageSource.Contains("Thanh toán", StringComparison.Ordinal);

    public void GoToCheckout() => Click(CheckoutBtn);
}

public sealed class CheckoutPage(IWebDriver driver) : BasePage(driver)
{
    private static readonly By HoTen = By.Id("HoTen");
    private static readonly By SDT = By.Id("SDT");
    private static readonly By DiaChi = By.Id("DiaChi");
    private static readonly By ShippingZone = By.Id("checkoutShippingZone");
    private static readonly By CodRadio = By.CssSelector("input[name='PaymentMethod'][value='COD']");
    private static readonly By Submit = By.CssSelector("#checkout-form button[type='submit']");

    public CheckoutPage Open()
    {
        Go("/Order/Checkout");
        Find(HoTen);
        return this;
    }

    public void FillShipping(string name, string phone, string address)
    {
        SetValue(HoTen, name);
        SetValue(SDT, phone);
        SetValue(DiaChi, address);
    }

    public void ChooseUrbanCod()
    {
        var select = new SelectElement(Find(ShippingZone));
        select.SelectByValue("Urban");
        JsClick(CodRadio);
    }

    public void PlaceOrder()
    {
        JsClick(Submit);
    }

    public string ValidationText()
    {
        var bits = Driver.FindElements(By.CssSelector(
                ".validation-summary-errors, .text-danger, .field-validation-error, .alert-danger"))
            .Where(e => e.Displayed && !string.IsNullOrWhiteSpace(e.Text))
            .Select(e => e.Text.Trim())
            .Distinct();
        return string.Join(" | ", bits);
    }

    public bool IsOrderConfirmed() =>
        Driver.Url.Contains("OrderConfirmed", StringComparison.OrdinalIgnoreCase)
        || Driver.PageSource.Contains("đặt hàng thành công", StringComparison.OrdinalIgnoreCase)
        || Driver.PageSource.Contains("Đặt hàng thành công", StringComparison.OrdinalIgnoreCase)
        || Driver.PageSource.Contains("Cảm ơn", StringComparison.OrdinalIgnoreCase);

    private void SetValue(By by, string text)
    {
        var el = WaitHelpers.Clickable(Driver, by);
        ((IJavaScriptExecutor)Driver).ExecuteScript(
            "arguments[0].value=''; arguments[0].dispatchEvent(new Event('input',{bubbles:true}));", el);
        el.Clear();
        el.SendKeys(text);
        ((IJavaScriptExecutor)Driver).ExecuteScript(
            "arguments[0].dispatchEvent(new Event('change',{bubbles:true}));", el);
    }

    private void JsClick(By by)
    {
        var el = WaitHelpers.Clickable(Driver, by);
        ((IJavaScriptExecutor)Driver).ExecuteScript(
            "arguments[0].scrollIntoView({block:'center'}); arguments[0].click();", el);
    }
}
