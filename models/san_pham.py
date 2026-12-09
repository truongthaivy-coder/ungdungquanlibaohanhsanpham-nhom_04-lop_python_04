from dataclasses import dataclass, asdict


@dataclass
class SanPham:
    ma_sp: str
    ten_sp: str
    hang_sx: str
    bao_hanh_thang: int

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "SanPham":
        return cls(
            ma_sp=data.get("ma_sp", ""),
            ten_sp=data.get("ten_sp", ""),
            hang_sx=data.get("hang_sx", ""),
            bao_hanh_thang=int(data.get("bao_hanh_thang", 12)),
        )
