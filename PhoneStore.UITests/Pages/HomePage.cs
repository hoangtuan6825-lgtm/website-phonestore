using OpenQA.Selenium;
using PhoneStore.UITests.Helpers;

namespace PhoneStore.UITests.Pages;

public sealed class HomePage(IWebDriver driver) : BasePage(driver)
{
    private static readonly By SearchInput = By.Id("cpsGlobalSearchInput");
    private static readonly By LogoutLink = By.CssSelector("a[href*='Account/Logout']");

    public HomePage Open()
    {
        Go("/");
        Find(SearchInput);
        return this;
    }

    public void Search(string keyword)
    {
        Type(SearchInput, keyword);
        Find(SearchInput).SendKeys(Keys.Enter);
    }

    public bool IsLoggedInAsCustomer() =>
        Driver.FindElements(LogoutLink).Count > 0
        || Driver.PageSource.Contains("Đơn hàng", StringComparison.Ordinal);
}
