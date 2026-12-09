from dataclasses import dataclass, asdict


@dataclass
class KyThuatVien:
    ma_ktv: str
    ho_ten: str
    chuyen_mon: str

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "KyThuatVien":
        return cls(
            ma_ktv=data.get("ma_ktv", ""),
            ho_ten=data.get("ho_ten", ""),
            chuyen_mon=data.get("chuyen_mon", ""),
        )
