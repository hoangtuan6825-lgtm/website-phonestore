using OpenQA.Selenium;
using PhoneStore.UITests.Config;
using PhoneStore.UITests.Helpers;

namespace PhoneStore.UITests.Pages;

public abstract class BasePage(IWebDriver driver)
{
    protected IWebDriver Driver { get; } = driver;

    protected void Go(string relativePath)
    {
        var path = relativePath.StartsWith('/') ? relativePath : "/" + relativePath;
        Driver.Navigate().GoToUrl(TestSettings.BaseUrl + path);
    }

    protected IWebElement Find(By by) => WaitHelpers.Visible(Driver, by);

    protected void Type(By by, string text)
    {
        var el = WaitHelpers.Clickable(Driver, by);
        el.Clear();
        el.SendKeys(text);
    }

    protected void Click(By by) => WaitHelpers.Clickable(Driver, by).Click();
}
