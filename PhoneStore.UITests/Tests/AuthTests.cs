using PhoneStore.UITests.Config;
using PhoneStore.UITests.Helpers;
using PhoneStore.UITests.Pages;

namespace PhoneStore.UITests.Tests;

[TestFixture]
[Category("Auth")]
[Category("Smoke")]
public class AuthTests : UiTestBase
{
    [Test]
    [Description("UT/ST — Đăng nhập khách hàng thành công với tài khoản demo")]
    public void Customer_Login_Success()
    {
        var login = new LoginPage(Driver).Open();
        login.Login(TestSettings.Accounts.CustomerUser, TestSettings.Accounts.CustomerPass);

        Assert.That(login.IsOnLoginPage(), Is.False);
        Assert.That(Driver.Url, Does.Contain("localhost").IgnoreCase);
        Assert.That(new HomePage(Driver).IsLoggedInAsCustomer(), Is.True);
    }

    [Test]
    [Description("UT/ST — Sai mật khẩu không đăng nhập được")]
    public void Customer_Login_WrongPassword_Fails()
    {
        var login = new LoginPage(Driver).Open();
        login.Login(TestSettings.Accounts.CustomerUser, "SaiMatKhau@999");

        Assert.That(login.IsOnLoginPage(), Is.True);
        Assert.That(login.HasValidationError() || login.IsOnLoginPage(), Is.True);
    }

    [Test]
    [Description("IT — Admin đăng nhập vào /Admin")]
    public void Admin_Login_RedirectsToAdmin()
    {
        var login = new LoginPage(Driver).Open();
        login.Login(TestSettings.Accounts.AdminUser, TestSettings.Accounts.AdminPass);

        Assert.That(WaitHelpers.UrlContains(Driver, "/Admin"), Is.True,
            $"Expected Admin redirect, actual URL: {Driver.Url}");
    }

    [Test]
    [Description("IT — Guest vào /Cart bị chuyển login")]
    public void Guest_Cart_RequiresLogin()
    {
        Driver.Navigate().GoToUrl(TestSettings.BaseUrl + "/Cart");
        Assert.That(WaitHelpers.UrlContains(Driver, "/Account/Login"), Is.True,
            $"Guest cart should redirect login. URL={Driver.Url}");
    }
}
