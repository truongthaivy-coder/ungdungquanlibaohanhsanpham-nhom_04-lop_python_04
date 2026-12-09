from dataclasses import dataclass, asdict


@dataclass
class SuaChua:
    ma_sc: str
    ma_pbh: str
    ma_ktv: str
    mo_ta_loi: str
    tien_do: str
    chi_phi: float
    ngay_cap_nhat: str

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "SuaChua":
        return cls(
            ma_sc=data.get("ma_sc", ""),
            ma_pbh=data.get("ma_pbh", ""),
            ma_ktv=data.get("ma_ktv", ""),
            mo_ta_loi=data.get("mo_ta_loi", ""),
            tien_do=data.get("tien_do", "Tiếp nhận"),
            chi_phi=float(data.get("chi_phi", 0)),
            ngay_cap_nhat=data.get("ngay_cap_nhat", ""),
        )
