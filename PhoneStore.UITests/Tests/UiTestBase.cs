using OpenQA.Selenium;
using PhoneStore.UITests.Config;
using PhoneStore.UITests.Helpers;
using PhoneStore.UITests.Pages;

namespace PhoneStore.UITests.Tests;

public abstract class UiTestBase
{
    protected IWebDriver Driver { get; private set; } = null!;

    [SetUp]
    public void SetUp()
    {
        Driver = DriverFactory.CreateChrome();
    }

    [TearDown]
    public void TearDown()
    {
        try { Driver?.Quit(); } catch { /* ignore */ }
        Driver?.Dispose();
    }

    protected LoginPage LoginAsCustomer()
    {
        var login = new LoginPage(Driver).Open();
        login.Login(TestSettings.Accounts.CustomerUser, TestSettings.Accounts.CustomerPass);
        Assert.That(WaitHelpers.UrlContains(Driver, "/"), Is.True);
        Assert.That(login.IsOnLoginPage(), Is.False, "Vẫn ở trang login — kiểm tra app đang chạy và account seed.");
        return login;
    }
}
