using OpenQA.Selenium;
using OpenQA.Selenium.Support.UI;
using PhoneStore.UITests.Config;

namespace PhoneStore.UITests.Helpers;

public static class WaitHelpers
{
    public static WebDriverWait Create(IWebDriver driver, TimeSpan? timeout = null) =>
        new(driver, timeout ?? TestSettings.DefaultTimeout) { PollingInterval = TimeSpan.FromMilliseconds(200) };

    public static IWebElement Visible(IWebDriver driver, By by, TimeSpan? timeout = null) =>
        Create(driver, timeout).Until(d =>
        {
            try
            {
                var el = d.FindElement(by);
                return el.Displayed ? el : null;
            }
            catch (NoSuchElementException)
            {
                return null;
            }
            catch (StaleElementReferenceException)
            {
                return null;
            }
        })!;

    public static IWebElement Clickable(IWebDriver driver, By by, TimeSpan? timeout = null) =>
        Create(driver, timeout).Until(d =>
        {
            try
            {
                var el = d.FindElement(by);
                return el.Displayed && el.Enabled ? el : null;
            }
            catch (NoSuchElementException)
            {
                return null;
            }
            catch (StaleElementReferenceException)
            {
                return null;
            }
        })!;

    public static bool UrlContains(IWebDriver driver, string fragment, TimeSpan? timeout = null)
    {
        try
        {
            return Create(driver, timeout).Until(d =>
                d.Url.Contains(fragment, StringComparison.OrdinalIgnoreCase));
        }
        catch (WebDriverTimeoutException)
        {
            return false;
        }
    }
}
