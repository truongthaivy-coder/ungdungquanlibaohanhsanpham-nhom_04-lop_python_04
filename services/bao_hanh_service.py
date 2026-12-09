from datetime import date, datetime


class BaoHanhService:
    @staticmethod
    def tinh_ngay_het_han(ngay_mua_str: str, so_thang: int) -> str:
        dt = datetime.strptime(ngay_mua_str, "%Y-%m-%d").date()
        year = dt.year + (dt.month - 1 + int(so_thang)) // 12
        month = (dt.month - 1 + int(so_thang)) % 12 + 1
        max_days = [
            31,
            29 if (year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)) else 28,
            31, 30, 31, 30, 31, 31, 30, 31, 30, 31,
        ][month - 1]
        day = min(dt.day, max_days)
        return date(year, month, day).strftime("%Y-%m-%d")

    @staticmethod
    def kiem_tra_han(ngay_het_han_str: str) -> str:
        het_han = datetime.strptime(ngay_het_han_str, "%Y-%m-%d").date()
        return "Còn bảo hành" if het_han >= date.today() else "Hết hạn"

    @classmethod
    def cap_nhat_danh_sach(cls, ds_phieu: list[dict]) -> list[dict]:
        for p in ds_phieu:
            p["trang_thai"] = cls.kiem_tra_han(p["ngay_het_han"])
        return ds_phieu

    @staticmethod
    def tinh_chi_phi_sua_chua(chi_phi_nhap: float, con_bao_hanh: bool) -> float:
        return 0.0 if con_bao_hanh else max(0.0, float(chi_phi_nhap))
