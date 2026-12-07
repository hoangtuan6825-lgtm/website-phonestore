using OpenQA.Selenium;
using PhoneStore.UITests.Helpers;

namespace PhoneStore.UITests.Pages;

public sealed class ProductPage(IWebDriver driver) : BasePage(driver)
{
    private static readonly By ProductCards = By.CssSelector("a[href*='/Product/Details/']");
    private static readonly By ColorSwatches = By.CssSelector(".cps-color-swatch");
    private static readonly By AddToCart = By.XPath("//button[contains(.,'Thêm vào giỏ hàng')]");
    private static readonly By LoginToBuy = By.XPath("//a[contains(.,'Mua ngay') and contains(.,'Đăng nhập')]");
    private static readonly By Title = By.CssSelector("h1, .cps-pdp-title, .product-title");

    public ProductPage OpenCatalog(string? search = null)
    {
        Go(string.IsNullOrWhiteSpace(search) ? "/Product" : "/Product?Search=" + Uri.EscapeDataString(search));
        return this;
    }

    public ProductPage OpenDetails(int id)
    {
        Go($"/Product/Details/{id}");
        return this;
    }

    public int OpenFirstProduct()
    {
        var link = WaitHelpers.Clickable(Driver, ProductCards);
        var href = link.GetAttribute("href") ?? "";
        link.Click();
        WaitHelpers.UrlContains(Driver, "/Product/Details/");
        var parts = href.TrimEnd('/').Split('/');
        return int.TryParse(parts.Last(), out var id) ? id : 0;
    }

    public int ColorSwatchCount() => Driver.FindElements(ColorSwatches).Count;

    public void ClickSecondColorIfAny()
    {
        var swatches = Driver.FindElements(ColorSwatches);
        if (swatches.Count < 2) return;
        var href = swatches[1].GetAttribute("href");
        swatches[1].Click();
        if (!string.IsNullOrEmpty(href))
            WaitHelpers.UrlContains(Driver, "/Product/Details/");
    }

    public void AddToCartQty(int qty = 1)
    {
        var qtyInput = Driver.FindElements(By.Name("qty")).FirstOrDefault();
        if (qtyInput != null)
        {
            qtyInput.Clear();
            qtyInput.SendKeys(qty.ToString());
        }
        Click(AddToCart);
    }

    public bool GuestSeesLoginCta() => Driver.FindElements(LoginToBuy).Count > 0;

    public string PageHeading()
    {
        var h = Driver.FindElements(By.TagName("h1")).FirstOrDefault();
        return h?.Text?.Trim() ?? "";
    }
}
