using PhoneStore.DAL;
using PhoneStore.Models.Entities;

namespace PhoneStore.BLL;

public class ReviewBLL
{
    private readonly ReviewDAL _dal;

    public ReviewBLL(ReviewDAL dal) => _dal = dal;

    public List<DanhGia> GetByProduct(int maSp) => _dal.GetByProduct(maSp);

    public (double AverageStars, int Count) GetRatingSummary(int maSp) => _dal.GetRatingSummary(maSp);

    public void AddReview(int maKh, int maSp, int soSao, string? noiDung)
    {
        if (soSao is < 1 or > 5)
            soSao = 5;

        _dal.Insert(new DanhGia
        {
            MaKH = maKh,
            MaSP = maSp,
            SoSao = soSao,
            NoiDung = noiDung,
            NgayDG = DateTime.UtcNow
        });
    }
}
