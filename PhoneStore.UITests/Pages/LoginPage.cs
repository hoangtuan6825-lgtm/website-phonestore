using OpenQA.Selenium;
using PhoneStore.UITests.Helpers;

namespace PhoneStore.UITests.Pages;

public sealed class LoginPage(IWebDriver driver) : BasePage(driver)
{
    private static readonly By Username = By.Id("Username");
    private static readonly By Password = By.Id("Password");
    private static readonly By Submit = By.CssSelector("form[action*='Login'] button[type='submit']");
    private static readonly By Validation = By.CssSelector(".validation-summary-errors, .text-danger");

    public LoginPage Open(string? returnUrl = null)
    {
        var q = string.IsNullOrWhiteSpace(returnUrl)
            ? "/Account/Login"
            : "/Account/Login?ReturnUrl=" + Uri.EscapeDataString(returnUrl);
        Go(q);
        Find(Username);
        return this;
    }

    public void Login(string username, string password)
    {
        Type(Username, username);
        Type(Password, password);
        Click(Submit);
    }

    public bool HasValidationError()
    {
        try
        {
            return Driver.FindElements(Validation).Any(e => e.Displayed && !string.IsNullOrWhiteSpace(e.Text));
        }
        catch
        {
            return false;
        }
    }

    public bool IsOnLoginPage() =>
        Driver.Url.Contains("/Account/Login", StringComparison.OrdinalIgnoreCase);
}
