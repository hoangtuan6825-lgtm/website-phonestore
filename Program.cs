using Microsoft.EntityFrameworkCore;
using PhoneStore.BLL;
using PhoneStore.DAL;
using PhoneStore.Infrastructure;
using PhoneStore.Infrastructure.Payments;
using PhoneStore.Services;

var builder = WebApplication.CreateBuilder(args);

builder.Services.Configure<PaymentGatewayOptions>(
    builder.Configuration.GetSection(PaymentGatewayOptions.SectionName));
builder.Services.AddHttpClient(nameof(MoMoPaymentClient), client =>
{
    client.Timeout = TimeSpan.FromSeconds(30);
});
builder.Services.AddSingleton<VnPayPaymentClient>();
builder.Services.AddSingleton<MoMoPaymentClient>();
builder.Services.AddScoped<OnlinePaymentCoordinator>();

builder.Services.AddDistributedMemoryCache();
builder.Services.AddMemoryCache();
builder.Services.AddSession(options =>
{
    options.IdleTimeout = TimeSpan.FromHours(4);
    options.Cookie.HttpOnly = true;
    options.Cookie.IsEssential = true;
});

builder.Services.AddDbContext<PhoneStoreDbContext>(options =>
    options.UseSqlServer(builder.Configuration.GetConnectionString("PhoneStoreDB")));

builder.Services.AddScoped<ProductDAL>();
builder.Services.AddScoped<UserDAL>();
builder.Services.AddScoped<CartDAL>();
builder.Services.AddScoped<OrderDAL>();
builder.Services.AddScoped<CategoryDAL>();
builder.Services.AddScoped<BrandDAL>();
builder.Services.AddScoped<ReviewDAL>();
builder.Services.AddScoped<ReportDAL>();
builder.Services.AddScoped<VoucherDAL>();
builder.Services.AddScoped<TradeInDAL>();
builder.Services.AddScoped<AdminSiteDAL>();

builder.Services.AddScoped<ProductBLL>();
builder.Services.AddScoped<UserBLL>();
builder.Services.AddScoped<CartBLL>();
builder.Services.AddScoped<OrderBLL>();
builder.Services.AddScoped<ReportBLL>();
builder.Services.AddScoped<CategoryBLL>();
builder.Services.AddScoped<BrandBLL>();
builder.Services.AddScoped<ReviewBLL>();
builder.Services.AddScoped<VoucherBLL>();
builder.Services.AddScoped<TradeInBLL>();
builder.Services.AddScoped<AdminSiteBLL>();

builder.Services.AddControllersWithViews();

var app = builder.Build();

if (!app.Environment.IsDevelopment())
{
    app.UseExceptionHandler("/Home/Error");
    app.UseHsts();
}

app.UseHttpsRedirection();
app.UseRouting();
app.UseSession();
app.UseSiteMaintenance();
app.UseAuthorization();
app.MapStaticAssets();

app.MapControllerRoute(
        name: "default",
        pattern: "{controller=Home}/{action=Index}/{id?}")
    .WithStaticAssets();

try
{
    DbSeeder.Seed(app);
}
catch (Exception ex)
{
    Console.ForegroundColor = ConsoleColor.Red;
    Console.Error.WriteLine("Lỗi database: " + ex.GetBaseException().Message);
    Console.ResetColor();
    throw;
}

app.Run();
