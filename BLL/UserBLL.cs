using PhoneStore.DAL;
using PhoneStore.Models.Entities;

namespace PhoneStore.BLL;

public class UserBLL
{
    private readonly UserDAL _dal;

    public UserBLL(UserDAL dal) => _dal = dal;

    public TaiKhoan? Login(string username, string password)
    {
        var u = _dal.GetByUsername(username);
        if (u == null || !u.TrangThai)
            return null;
        if (!BCrypt.Net.BCrypt.Verify(password, u.PasswordHash))
            return null;
        return u;
    }

    public void Register(string username, string password, string? hoTen, string? sdt, string? email)
    {
        if (_dal.GetByUsername(username) != null)
            throw new InvalidOperationException("Tên đăng nhập đã tồn tại.");

        var tk = new TaiKhoan
        {
            Username = username,
            PasswordHash = BCrypt.Net.BCrypt.HashPassword(password),
            Role = "Customer",
            TrangThai = true,
            NgayTao = DateTime.UtcNow
        };
        _dal.InsertTaiKhoan(tk);

        var kh = new KhachHang
        {
            MaTK = tk.MaTK,
            HoTen = hoTen,
            SDT = sdt,
            Email = email
        };
        _dal.InsertKhachHang(kh);
    }

    public void ChangePassword(int maTk, string oldPassword, string newPassword)
    {
        var u = _dal.GetById(maTk);
        if (u == null)
            throw new InvalidOperationException("Tài khoản không tồn tại.");
        if (!BCrypt.Net.BCrypt.Verify(oldPassword, u.PasswordHash))
            throw new InvalidOperationException("Mật khẩu cũ không đúng.");

        u.PasswordHash = BCrypt.Net.BCrypt.HashPassword(newPassword);
        _dal.UpdateTaiKhoan(u);
    }

    public bool CheckPermission(string role, params string[] allowed) =>
        allowed.Contains(role, StringComparer.OrdinalIgnoreCase);

    public List<TaiKhoan> GetAllAccounts() => _dal.GetAll();

    public TaiKhoan? GetAccountById(int maTk) => _dal.GetById(maTk);

    public void ToggleAccountStatus(int maTk)
    {
        var u = _dal.GetById(maTk) ?? throw new InvalidOperationException("Tài khoản không tồn tại.");
        u.TrangThai = !u.TrangThai;
        _dal.UpdateTaiKhoan(u);
    }

    public KhachHang? GetKhachHangByTaiKhoan(int maTk) => _dal.GetKhachHangByTaiKhoan(maTk);

    public KhachHang? GetKhachHangByMaKh(int maKh) => _dal.GetKhachHangByMaKh(maKh);

    public List<KhachHang> ListKhachHangForDropdown() => _dal.ListKhachHangForDropdown();

    public List<TaiKhoan> GetStaffAccounts() =>
        _dal.GetAll().Where(a => string.Equals(a.Role, "Staff", StringComparison.OrdinalIgnoreCase)).ToList();

    public void CreateStaffAccount(string username, string password, string? hoTen, string? sdt, string? chucVu)
    {
        var u = username.Trim();
        if (_dal.GetByUsername(u) != null)
            throw new InvalidOperationException("Tên đăng nhập đã tồn tại.");
        if (password.Length < 6)
            throw new InvalidOperationException("Mật khẩu tối thiểu 6 ký tự.");

        var tk = new TaiKhoan
        {
            Username = u,
            PasswordHash = BCrypt.Net.BCrypt.HashPassword(password),
            Role = "Staff",
            TrangThai = true,
            NgayTao = DateTime.UtcNow
        };
        _dal.InsertTaiKhoan(tk);

        var nv = new NhanVien
        {
            MaTK = tk.MaTK,
            HoTen = string.IsNullOrWhiteSpace(hoTen) ? null : hoTen.Trim(),
            SDT = string.IsNullOrWhiteSpace(sdt) ? null : sdt.Trim(),
            ChucVu = string.IsNullOrWhiteSpace(chucVu) ? "Nhân viên" : chucVu.Trim()
        };
        _dal.InsertNhanVien(nv);
    }

    public void UpdateStaffAccount(int maTk, string? hoTen, string? sdt, string? chucVu, bool trangThai, string? newPassword)
    {
        var u = _dal.GetById(maTk) ?? throw new InvalidOperationException("Không tìm thấy tài khoản.");
        if (!string.Equals(u.Role, "Staff", StringComparison.OrdinalIgnoreCase))
            throw new InvalidOperationException("Chỉ chỉnh được tài khoản nhân viên.");

        u.TrangThai = trangThai;
        if (!string.IsNullOrWhiteSpace(newPassword))
        {
            if (newPassword.Length < 6)
                throw new InvalidOperationException("Mật khẩu mới tối thiểu 6 ký tự.");
            u.PasswordHash = BCrypt.Net.BCrypt.HashPassword(newPassword);
        }

        _dal.UpdateTaiKhoan(u);

        var nv = _dal.GetNhanVienByMaTk(maTk);
        if (nv == null)
        {
            nv = new NhanVien
            {
                MaTK = maTk,
                HoTen = string.IsNullOrWhiteSpace(hoTen) ? null : hoTen.Trim(),
                SDT = string.IsNullOrWhiteSpace(sdt) ? null : sdt.Trim(),
                ChucVu = string.IsNullOrWhiteSpace(chucVu) ? "Nhân viên" : chucVu.Trim()
            };
            _dal.InsertNhanVien(nv);
        }
        else
        {
            nv.HoTen = string.IsNullOrWhiteSpace(hoTen) ? null : hoTen.Trim();
            nv.SDT = string.IsNullOrWhiteSpace(sdt) ? null : sdt.Trim();
            nv.ChucVu = string.IsNullOrWhiteSpace(chucVu) ? "Nhân viên" : chucVu.Trim();
            _dal.UpdateNhanVien(nv);
        }
    }

    public void DeleteStaffAccount(int maTk, int actingMaTk)
    {
        if (maTk == actingMaTk)
            throw new InvalidOperationException("Không thể xóa chính tài khoản đang đăng nhập.");

        var u = _dal.GetById(maTk) ?? throw new InvalidOperationException("Không tìm thấy tài khoản.");
        if (!string.Equals(u.Role, "Staff", StringComparison.OrdinalIgnoreCase))
            throw new InvalidOperationException("Chỉ được xóa tài khoản nhân viên.");

        _dal.DeleteStaffTaiKhoan(maTk);
    }
}
