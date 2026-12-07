using PhoneStore.DAL;
using PhoneStore.Models.DTOs;

namespace PhoneStore.BLL;

public class ReportBLL
{
    private readonly ReportDAL _dal;

    public ReportBLL(ReportDAL dal) => _dal = dal;

    public List<MonthlyRevenueRow> GetMonthlyRevenueCompleted() =>
        _dal.GetMonthlyRevenueCompleted();

    public DashboardStatsDto GetDashboardStats() =>
        _dal.GetDashboardStats();
}
