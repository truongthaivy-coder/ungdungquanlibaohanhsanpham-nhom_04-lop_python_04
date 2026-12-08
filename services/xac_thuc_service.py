class XacThucService:
    VALID_ROLES = ["admin", "staff", "customer"]

    @staticmethod
    def dang_nhap(users: list[dict], username: str, password: str) -> dict | None:
        for u in users:
            if u.get("username") == username and u.get("password") == password:
                return {
                    "username": u["username"],
                    "role": u.get("role", "customer"),
                    "ho_ten": u.get("ho_ten", u["username"]),
                    "ma_kh": u.get("ma_kh", ""),
                }
        return None

    @staticmethod
    def kiem_tra_quyen(user: dict | None, allowed_roles: list[str]) -> bool:
        if not user:
            return False
        return user.get("role") in allowed_roles

    @classmethod
    def tao_tai_khoan(
        cls,
        users: list[dict],
        username: str,
        password: str,
        role: str,
        ho_ten: str,
        ma_kh: str = "",
    ) -> tuple[bool, str]:
        username = (username or "").strip()
        password = (password or "").strip()
        role = (role or "customer").strip().lower()
        ho_ten = (ho_ten or "").strip()
        ma_kh = (ma_kh or "").strip()

        if not username or not password or not ho_ten:
            return False, "Vui lòng nhập đầy đủ tên đăng nhập, mật khẩu và họ tên."
        if role not in cls.VALID_ROLES:
            return False, f"Vai trò không hợp lệ. Chỉ hỗ trợ: {', '.join(cls.VALID_ROLES)}."
        if any(u.get("username") == username for u in users):
            return False, f"Tên đăng nhập '{username}' đã tồn tại."

        users.append({
            "username": username,
            "password": password,
            "role": role,
            "ho_ten": ho_ten,
            "ma_kh": ma_kh if role == "customer" else "",
        })
        return True, f"Đã tạo tài khoản '{username}' ({role})."

    @staticmethod
    def cap_nhat_tai_khoan(
        users: list[dict],
        username: str,
        new_password: str = "",
        new_role: str = "",
        ma_kh: str = "",
    ) -> bool:
        for u in users:
            if u.get("username") == username:
                if new_password.strip():
                    u["password"] = new_password.strip()
                if new_role.strip() in XacThucService.VALID_ROLES:
                    u["role"] = new_role.strip()
                u["ma_kh"] = ma_kh.strip() if u.get("role") == "customer" else ""
                return True
        return False

    @staticmethod
    def xoa_tai_khoan(users: list[dict], username: str, current_username: str = "") -> tuple[bool, str]:
        if username == "admin":
            return False, "Không thể xóa tài khoản quản trị mặc định 'admin'."
        if username == current_username:
            return False, "Không thể tự xóa tài khoản đang đăng nhập."
        before = len(users)
        users[:] = [u for u in users if u.get("username") != username]
        if len(users) == before:
            return False, f"Không tìm thấy tài khoản '{username}'."
        return True, f"Đã xóa tài khoản '{username}'."
