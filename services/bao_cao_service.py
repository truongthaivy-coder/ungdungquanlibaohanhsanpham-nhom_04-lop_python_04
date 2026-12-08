import csv
from datetime import datetime
import io
import json
import urllib.request


class BaoCaoService:
    @staticmethod
    def thong_ke_tong_hop(
        ds_kh: list[dict],
        ds_sp: list[dict],
        ds_pbh: list[dict],
        ds_sc: list[dict],
    ) -> dict:
        con_han = sum(1 for x in ds_pbh if x.get("trang_thai") == "Còn bảo hành")
        het_han = sum(1 for x in ds_pbh if x.get("trang_thai") != "Còn bảo hành")
        dang_sua = sum(1 for x in ds_sc if x.get("tien_do") != "Hoàn tất")
        tong_chi_phi = sum(float(x.get("chi_phi", 0)) for x in ds_sc)
        return {
            "tong_khach_hang": len(ds_kh),
            "tong_san_pham": len(ds_sp),
            "tong_phieu": len(ds_pbh),
            "con_bao_hanh": con_han,
            "het_han": het_han,
            "dang_sua": dang_sua,
            "tong_chi_phi": tong_chi_phi,
        }

    @staticmethod
    def lay_ty_gia_tham_khao() -> dict:
        url = "https://open.er-api.com/v6/latest/USD"
        try:
            with urllib.request.urlopen(url, timeout=3) as resp:
                raw = json.loads(resp.read().decode("utf-8"))
                vnd = raw.get("rates", {}).get("VND")
                return {
                    "nguon": "open.er-api.com",
                    "trang_thai": "Trực tuyến",
                    "usd_to_vnd": vnd,
                }
        except Exception:
            return {
                "nguon": "Dự phòng",
                "trang_thai": "Dự phòng",
                "usd_to_vnd": 25450,
            }

    @classmethod
    def tao_bao_cao_json(cls, ds_kh, ds_sp, ds_pbh, ds_ktv, ds_sc) -> dict:
        return {
            "tieu_de": "Báo cáo quản lý bảo hành sản phẩm",
            "ngay_xuat": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "thong_ke": cls.thong_ke_tong_hop(ds_kh, ds_sp, ds_pbh, ds_sc),
            "khach_hang": ds_kh,
            "san_pham": ds_sp,
            "phieu_bao_hanh": ds_pbh,
            "ky_thuat_vien": ds_ktv,
            "sua_chua": ds_sc,
        }

    @staticmethod
    def tao_bao_cao_csv(ds_pbh: list[dict]) -> str:
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["Ma PBH", "Ma KH", "Ma SP", "Ngay mua", "Ngay het han", "Trang thai"])
        for p in ds_pbh:
            writer.writerow([
                p.get("ma_pbh", ""),
                p.get("ma_kh", ""),
                p.get("ma_sp", ""),
                p.get("ngay_mua", ""),
                p.get("ngay_het_han", ""),
                p.get("trang_thai", ""),
            ])
        return output.getvalue()
