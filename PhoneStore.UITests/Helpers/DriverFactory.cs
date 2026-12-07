using OpenQA.Selenium;
using OpenQA.Selenium.Chrome;
using PhoneStore.UITests.Config;

namespace PhoneStore.UITests.Helpers;

public static class DriverFactory
{
    public static IWebDriver CreateChrome()
    {
        var options = new ChromeOptions();
        options.AddArgument("--window-size=1366,900");
        options.AddArgument("--disable-gpu");
        options.AddArgument("--no-sandbox");
        options.AddArgument("--disable-dev-shm-usage");
        options.AddArgument("--lang=vi-VN");
        if (TestSettings.Headless)
            options.AddArgument("--headless=new");

        var driver = new ChromeDriver(options);
        driver.Manage().Timeouts().ImplicitWait = TimeSpan.FromSeconds(0);
        driver.Manage().Timeouts().PageLoad = TimeSpan.FromSeconds(60);
        return driver;
    }
}
