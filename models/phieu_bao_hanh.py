from dataclasses import dataclass, asdict


@dataclass
class PhieuBaoHanh:
    ma_pbh: str
    ma_kh: str
    ma_sp: str
    ngay_mua: str
    ngay_het_han: str
    trang_thai: str

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "PhieuBaoHanh":
        return cls(
            ma_pbh=data.get("ma_pbh", ""),
            ma_kh=data.get("ma_kh", ""),
            ma_sp=data.get("ma_sp", ""),
            ngay_mua=data.get("ngay_mua", ""),
            ngay_het_han=data.get("ngay_het_han", ""),
            trang_thai=data.get("trang_thai", ""),
        )
