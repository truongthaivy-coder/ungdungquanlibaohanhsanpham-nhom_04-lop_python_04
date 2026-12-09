from dataclasses import dataclass, asdict


@dataclass
class KhachHang:
    ma_kh: str
    ho_ten: str
    sdt: str
    email: str

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "KhachHang":
        return cls(
            ma_kh=data.get("ma_kh", ""),
            ho_ten=data.get("ho_ten", ""),
            sdt=data.get("sdt", ""),
            email=data.get("email", ""),
        )
