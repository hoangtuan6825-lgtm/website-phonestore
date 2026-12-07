using Microsoft.EntityFrameworkCore;
using PhoneStore.DAL;

namespace PhoneStore.Infrastructure;

public sealed class MaintenanceMiddleware
{
    private readonly RequestDelegate _next;

    public MaintenanceMiddleware(RequestDelegate next) => _next = next;

    public async Task InvokeAsync(HttpContext ctx)
    {
        var path = ctx.Request.Path.Value ?? "";
        if (path.StartsWith("/Admin", StringComparison.OrdinalIgnoreCase) ||
            path.StartsWith("/Account", StringComparison.OrdinalIgnoreCase) ||
            path.StartsWith("/Payment", StringComparison.OrdinalIgnoreCase) ||
            path.StartsWith("/Home/Maintenance", StringComparison.OrdinalIgnoreCase) ||
            path.StartsWith("/Home/Contact", StringComparison.OrdinalIgnoreCase))
        {
            await _next(ctx);
            return;
        }

        using var scope = ctx.RequestServices.CreateScope();
        var db = scope.ServiceProvider.GetRequiredService<PhoneStoreDbContext>();
        var cfg = await db.CauHinhSites.AsNoTracking().OrderBy(x => x.MaCH).FirstOrDefaultAsync(ctx.RequestAborted);
        if (cfg?.CheDoBaoTri == true)
        {
            ctx.Response.Redirect("/Home/Maintenance");
            return;
        }

        await _next(ctx);
    }
}

public static class MaintenanceMiddlewareExtensions
{
    public static IApplicationBuilder UseSiteMaintenance(this IApplicationBuilder app) =>
        app.UseMiddleware<MaintenanceMiddleware>();
}
