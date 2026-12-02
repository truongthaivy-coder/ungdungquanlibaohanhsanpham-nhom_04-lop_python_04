"""
QUẢN LÝ SỬA CHỮA VÀ KỸ THUẬT VIÊN (Thành viên 3)

- Lớp Kỹ thuật viên, Lỗi sản phẩm, Lịch sử sửa chữa
- Phân công kỹ thuật viên, cập nhật tiến độ
- Tính chi phí ngoài bảo hành
- Giao diện theo dõi sửa chữa và trả sản phẩm

"""

import tkinter as tk
from abc import ABC, abstractmethod
from datetime import date, datetime
from tkinter import messagebox, ttk

DINH_DANG_NGAY = "%d/%m/%Y"

# Các trạng thái của phiếu sửa chữa
CHO_PHAN_CONG = "Chờ phân công"
CHO_SUA = "Chờ sửa chữa"
DANG_SUA = "Đang sửa chữa"
CHO_LINH_KIEN = "Chờ linh kiện"
HOAN_THANH = "Hoàn thành"
DA_TRA = "Đã trả sản phẩm"
TAT_CA_TRANG_THAI = [CHO_PHAN_CONG, CHO_SUA, DANG_SUA,
                     CHO_LINH_KIEN, HOAN_THANH, DA_TRA]

# Từ trạng thái hiện tại được phép chuyển sang trạng thái nào.
# "Chờ phân công" đổi bằng chức năng phân công, "Đã trả" đổi bằng chức năng trả.
CHUYEN_TRANG_THAI = {
    CHO_PHAN_CONG: [],
    CHO_SUA: [DANG_SUA],
    DANG_SUA: [CHO_LINH_KIEN, HOAN_THANH],
    CHO_LINH_KIEN: [DANG_SUA],
    HOAN_THANH: [DANG_SUA],  # sửa lại nếu kiểm tra chưa đạt
    DA_TRA: [],
}


def dinh_dang_tien(so_tien):
    return f"{so_tien:,.0f}".replace(",", ".") + " VNĐ"


def doc_so_tien(chuoi, ten_truong):
    """Chấp nhận 250000, 250.000 hoặc 250,000."""
    chuoi = str(chuoi).strip().replace(".", "").replace(",", "")
    if not chuoi.isdecimal():
        raise ValueError(f"{ten_truong} phải là số nguyên không âm!")
    return int(chuoi)


# ====================== CÁC LỚP NGHIỆP VỤ ======================
# ==============================================================================
# 1. LỚP KỸ THUẬT VIÊN
# ==============================================================================
class KyThuatVien:
    SO_VIEC_TOI_DA = 3

    def __init__(self, ma_ktv, ho_ten, so_dien_thoai, chuyen_mon):
        if ma_ktv == "":
            raise ValueError("Mã kỹ thuật viên không được để trống!")
        self.ma_ktv = ma_ktv.upper()
        self.cong_viec = set()  # mã các phiếu đang đảm nhận
        self.cap_nhat_thong_tin(ho_ten, so_dien_thoai, chuyen_mon)

    def cap_nhat_thong_tin(self, ho_ten, so_dien_thoai, chuyen_mon):
        if ho_ten == "":
            raise ValueError("Họ tên không được để trống!")
        if so_dien_thoai == "":
            raise ValueError("Số điện thoại không được để trống!")
        if chuyen_mon == "":
            raise ValueError("Chuyên môn không được để trống!")
        if not (so_dien_thoai.isdecimal() and len(so_dien_thoai) == 10
                and so_dien_thoai.startswith("0")):
            raise ValueError("Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0!")
        self.ho_ten = ho_ten
        self.so_dien_thoai = so_dien_thoai
        self.chuyen_mon = chuyen_mon

    @property
    def trang_thai(self):
        if not self.cong_viec:
            return "Rảnh"
        if self.con_nhan_viec():
            return "Đang làm việc"
        return "Đã đủ việc"

    def con_nhan_viec(self):
        return len(self.cong_viec) < self.SO_VIEC_TOI_DA

    # --- Nhận phiếu sửa chữa ---
    def nhan_viec(self, ma_sua_chua):
        if ma_sua_chua not in self.cong_viec and not self.con_nhan_viec():
            raise ValueError(
                self.ho_ten + " đã nhận tối đa "
                + str(self.SO_VIEC_TOI_DA) + " phiếu!")
        self.cong_viec.add(ma_sua_chua)

    def ket_thuc_viec(self, ma_sua_chua):
        self.cong_viec.discard(ma_sua_chua)

    # --- Hiển thị thông tin kỹ thuật viên ---
    def hien_thi_thong_tin(self):
        return ("Mã KTV: " + str(self.ma_ktv) + "\n" +
                "Họ tên: " + str(self.ho_ten) + "\n" +
                "Số điện thoại: " + str(self.so_dien_thoai) + "\n" +
                "Chuyên môn: " + str(self.chuyen_mon) + "\n" +
                "Trạng thái: " + str(self.trang_thai) +
                " (" + str(len(self.cong_viec)) + " phiếu)")


# ==============================================================================
# 2. LỚP LỖI SẢN PHẨM
# ==============================================================================
class LoiSanPham:
    def __init__(self, ma_loi, ten_loi, chi_phi_linh_kien, tien_cong,
                 duoc_bao_hanh):
        if ma_loi == "":
            raise ValueError("Mã lỗi không được để trống!")
        if ten_loi == "":
            raise ValueError("Tên lỗi không được để trống!")
        if chi_phi_linh_kien < 0 or tien_cong < 0:
            raise ValueError("Chi phí không được âm!")

        self.ma_loi = ma_loi.upper()
        self.ten_loi = ten_loi
        self.chi_phi_linh_kien = chi_phi_linh_kien
        self.tien_cong = tien_cong
        self.duoc_bao_hanh = duoc_bao_hanh

    def tong_chi_phi(self):
        return self.chi_phi_linh_kien + self.tien_cong

    def chi_phi_khach_tra(self, con_bao_hanh):
        """Miễn phí khi còn hạn VÀ lỗi thuộc diện bảo hành."""
        if con_bao_hanh and self.duoc_bao_hanh:
            return 0
        return self.tong_chi_phi()


# ==============================================================================
# 3. LỚP LỊCH SỬ SỬA CHỮA
# ==============================================================================
class BanGhiLichSu:
    def __init__(self, thoi_gian, ma_sua_chua, hanh_dong, trang_thai,
                 nguoi_thuc_hien, ghi_chu=""):
        self.thoi_gian = thoi_gian
        self.ma_sua_chua = ma_sua_chua
        self.hanh_dong = hanh_dong
        self.trang_thai = trang_thai
        self.nguoi_thuc_hien = nguoi_thuc_hien
        self.ghi_chu = ghi_chu


class LichSuSuaChua:
    def __init__(self):
        self._ban_ghi = []

    def them(self, phieu, hanh_dong, ghi_chu=""):
        ktv = phieu.ky_thuat_vien
        self._ban_ghi.append(BanGhiLichSu(
            datetime.now(), phieu.ma_sua_chua, hanh_dong, phieu.trang_thai,
            ktv.ho_ten if ktv else "", ghi_chu.strip()))

    def tra_cuu(self, ma_sua_chua=""):
        """Để trống mã để lấy toàn bộ lịch sử."""
        ma = ma_sua_chua.strip().upper()
        return [b for b in self._ban_ghi if not ma or b.ma_sua_chua == ma]


class SuaChua(ABC):
    """Lớp trừu tượng cho một nghiệp vụ sửa chữa."""

    @abstractmethod
    def cap_nhat_tien_do(self, trang_thai):
        pass

    @abstractmethod
    def tinh_chi_phi(self):
        pass

    @abstractmethod
    def hien_thi_thong_tin(self):
        pass


class PhieuSuaChua(SuaChua):
    def __init__(self, ma_sua_chua, ma_phieu_bao_hanh, ten_san_pham,
                 mo_ta_loi, ngay_het_han_bh, ngay_tiep_nhan=None):
        self.ma_sua_chua = ma_sua_chua
        if ma_phieu_bao_hanh == "":
            raise ValueError("Mã phiếu bảo hành không được để trống!")
        if ten_san_pham == "":
            raise ValueError("Tên sản phẩm không được để trống!")
        if mo_ta_loi == "":
            raise ValueError("Mô tả lỗi không được để trống!")

        self.ma_phieu_bao_hanh = ma_phieu_bao_hanh.upper()
        self.ten_san_pham = ten_san_pham
        self.mo_ta_loi = mo_ta_loi
        self.ngay_het_han_bh = ngay_het_han_bh
        self.ngay_tiep_nhan = ngay_tiep_nhan or date.today()
        self.ky_thuat_vien = None
        self.trang_thai = CHO_PHAN_CONG
        self.danh_sach_loi = []
        self.ngay_tra = None
        self.nguoi_nhan = ""

    @property
    def con_bao_hanh(self):
        # Xét tại ngày tiếp nhận, sửa lâu không làm khách mất quyền bảo hành
        return self.ngay_tiep_nhan <= self.ngay_het_han_bh

    def _kiem_tra_duoc_sua_loi(self):
        if self.trang_thai in (HOAN_THANH, DA_TRA):
            raise ValueError("Phiếu đã hoàn thành, không thể thay đổi lỗi!")

    def them_loi(self, loi):
        self._kiem_tra_duoc_sua_loi()
        if loi in self.danh_sach_loi:
            raise ValueError("Lỗi này đã có trong phiếu!")
        self.danh_sach_loi.append(loi)

    def xoa_loi(self, loi):
        self._kiem_tra_duoc_sua_loi()
        if loi not in self.danh_sach_loi:
            raise ValueError("Lỗi này không có trong phiếu!")
        self.danh_sach_loi.remove(loi)

    def phan_cong(self, ktv):
        if self.trang_thai in (HOAN_THANH, DA_TRA):
            raise ValueError("Phiếu đã hoàn thành, không thể phân công!")
        if ktv is self.ky_thuat_vien:
            raise ValueError("Kỹ thuật viên này đang phụ trách phiếu!")
        ktv.nhan_viec(self.ma_sua_chua)  # báo lỗi trước khi bỏ người cũ
        if self.ky_thuat_vien:
            self.ky_thuat_vien.ket_thuc_viec(self.ma_sua_chua)
        self.ky_thuat_vien = ktv
        if self.trang_thai == CHO_PHAN_CONG:
            self.trang_thai = CHO_SUA

    # --- Cập nhật tiến độ sửa chữa ---
    def cap_nhat_tien_do(self, trang_thai):
        if self.ky_thuat_vien is None:
            raise ValueError("Vui lòng phân công kỹ thuật viên trước!")

        if trang_thai not in CHUYEN_TRANG_THAI[self.trang_thai]:
            raise ValueError("Không thể chuyển từ '" + self.trang_thai +
                             "' sang '" + trang_thai + "'!")

        if trang_thai == HOAN_THANH:
            if not self.danh_sach_loi:
                raise ValueError("Hãy ghi nhận ít nhất một lỗi trước khi hoàn thành!")
            self.ky_thuat_vien.ket_thuc_viec(self.ma_sua_chua)
        else:
            self.ky_thuat_vien.nhan_viec(self.ma_sua_chua)

        self.trang_thai = trang_thai

    def tinh_chi_phi(self):
        """Số tiền khách phải trả (phần ngoài bảo hành)."""
        return sum(loi.chi_phi_khach_tra(self.con_bao_hanh)
                   for loi in self.danh_sach_loi)

    def tra_san_pham(self, nguoi_nhan, tien_khach_dua):
        """Trả sản phẩm cho khách, trả về tiền thừa."""
        if self.trang_thai != HOAN_THANH:
            raise ValueError("Chỉ trả được sản phẩm đã sửa 'Hoàn thành'!")
        if nguoi_nhan == "":
            raise ValueError("Người nhận không được để trống!")
        chi_phi = self.tinh_chi_phi()
        if tien_khach_dua < chi_phi:
            raise ValueError(
                "Khách còn thiếu "
                + dinh_dang_tien(chi_phi - tien_khach_dua) + "!")
        self.nguoi_nhan = nguoi_nhan
        self.ngay_tra = date.today()
        self.trang_thai = DA_TRA
        return tien_khach_dua - chi_phi

    # --- Hiển thị chi tiết phiếu sửa chữa ---
    def hien_thi_thong_tin(self):
        dong = [
            "Mã sửa chữa: " + str(self.ma_sua_chua),
            "Mã phiếu bảo hành: " + str(self.ma_phieu_bao_hanh),
            "Sản phẩm: " + str(self.ten_san_pham),
            "Khách báo lỗi: " + str(self.mo_ta_loi),
            "Ngày tiếp nhận: " + self.ngay_tiep_nhan.strftime(DINH_DANG_NGAY),
            "Hạn bảo hành: " + self.ngay_het_han_bh.strftime(DINH_DANG_NGAY)
            + (" (còn hạn)" if self.con_bao_hanh else " (hết hạn)"),
            "Kỹ thuật viên: " + (self.ky_thuat_vien.ho_ten
                                 if self.ky_thuat_vien else "Chưa phân công"),
            "Trạng thái: " + str(self.trang_thai),
            "Lỗi được ghi nhận:"
        ]

        # --- Hiển thị danh sách lỗi ---
        for loi in self.danh_sach_loi:
            phi = loi.chi_phi_khach_tra(self.con_bao_hanh)

            dong.append(
                "  - " + loi.ten_loi
                + ": linh kiện " + dinh_dang_tien(loi.chi_phi_linh_kien)
                + " + công " + dinh_dang_tien(loi.tien_cong)
                + " -> "
                + ("khách trả " + dinh_dang_tien(phi) if phi else "miễn phí")
            )

        if not self.danh_sach_loi:
            dong.append("  (chưa có)")

        # --- Tính tổng tiền khách phải trả ---
        dong.append(
            "TỔNG KHÁCH PHẢI TRẢ: "
            + dinh_dang_tien(self.tinh_chi_phi())
        )

        # --- Hiển thị thông tin trả sản phẩm ---
        if self.ngay_tra:
            dong.append(
                "Đã trả ngày " + self.ngay_tra.strftime(DINH_DANG_NGAY)
                + " cho: " + self.nguoi_nhan
            )

        return "\n".join(dong)


class QuanLySuaChua:
    """Quản lý toàn bộ dữ liệu; mọi thao tác thành công đều được ghi lịch sử."""

    def __init__(self):
        self.ky_thuat_viens = {}
        self.lois = {}
        self.phieus = {}
        self.lich_su = LichSuSuaChua()

    # --- Tìm kiếm thông tin ---
    @staticmethod
    def _tim(kho, ma, ten):
        ma = ma.strip().upper()
        if ma not in kho:
            raise ValueError("Vui lòng chọn " + ten + " hợp lệ!")
        return kho[ma]

    def tim_phieu(self, ma):
        return self._tim(self.phieus, ma, "phiếu sửa chữa")

    def tim_ktv(self, ma):
        return self._tim(self.ky_thuat_viens, ma, "kỹ thuật viên")

    def tim_loi(self, ma):
        return self._tim(self.lois, ma, "lỗi sản phẩm")

    # ----- Kỹ thuật viên -----
    def them_ktv(self, ma, ho_ten, sdt, chuyen_mon):
        ktv = KyThuatVien(ma, ho_ten, sdt, chuyen_mon)
        if ktv.ma_ktv in self.ky_thuat_viens:
            raise ValueError("Mã kỹ thuật viên đã tồn tại!")
        self.ky_thuat_viens[ktv.ma_ktv] = ktv
        return ktv

    def sua_ktv(self, ma, ho_ten, sdt, chuyen_mon):
        self.tim_ktv(ma).cap_nhat_thong_tin(ho_ten, sdt, chuyen_mon)

    def xoa_ktv(self, ma):
        ktv = self.tim_ktv(ma)
        # Không xóa người đã có tên trên phiếu chưa trả (có thể phải sửa lại)
        if any(p.ky_thuat_vien is ktv and p.trang_thai != DA_TRA
               for p in self.phieus.values()):
            raise ValueError("Kỹ thuật viên còn phụ trách phiếu chưa trả!")
        del self.ky_thuat_viens[ktv.ma_ktv]

    # ----- Lỗi sản phẩm -----
    def them_danh_muc_loi(self, ma, ten, linh_kien, cong, duoc_bao_hanh):
        loi = LoiSanPham(ma.strip().upper(), ten.strip(),
                         linh_kien, cong, duoc_bao_hanh)
        if loi.ma_loi in self.lois:
            raise ValueError("Mã lỗi đã tồn tại!")
        self.lois[loi.ma_loi] = loi
        return loi

    # ----- Sửa chữa -----
    def tiep_nhan(self, ma_bh, ten_sp, mo_ta, han_bh, ngay_tiep_nhan=None):
        ma = "SC" + str(len(self.phieus) + 1).zfill(3)
        phieu = PhieuSuaChua(ma, ma_bh, ten_sp, mo_ta, han_bh, ngay_tiep_nhan)
        if any(p.ma_phieu_bao_hanh == phieu.ma_phieu_bao_hanh
               and p.trang_thai != DA_TRA for p in self.phieus.values()):
            raise ValueError("Phiếu bảo hành này đang có sản phẩm chưa trả!")
        self.phieus[ma] = phieu
        self.lich_su.them(phieu, "Tiếp nhận sản phẩm", mo_ta)
        return phieu

    def them_loi(self, ma_sc, ma_loi):
        phieu, loi = self.tim_phieu(ma_sc), self.tim_loi(ma_loi)
        phieu.them_loi(loi)
        self.lich_su.them(phieu, "Thêm lỗi", loi.ten_loi)

    def xoa_loi(self, ma_sc, ma_loi):
        phieu, loi = self.tim_phieu(ma_sc), self.tim_loi(ma_loi)
        phieu.xoa_loi(loi)
        self.lich_su.them(phieu, "Xóa lỗi", loi.ten_loi)

    def phan_cong(self, ma_sc, ma_ktv):
        phieu, ktv = self.tim_phieu(ma_sc), self.tim_ktv(ma_ktv)
        phieu.phan_cong(ktv)
        self.lich_su.them(phieu, "Phân công", "Giao cho " + ktv.ho_ten)

    def cap_nhat_tien_do(self, ma_sc, trang_thai, ghi_chu=""):
        phieu = self.tim_phieu(ma_sc)
        phieu.cap_nhat_tien_do(trang_thai)
        self.lich_su.them(phieu, "Cập nhật tiến độ", ghi_chu)

    def tra_san_pham(self, ma_sc, nguoi_nhan, tien_khach_dua):
        phieu = self.tim_phieu(ma_sc)
        tien_thua = phieu.tra_san_pham(nguoi_nhan, tien_khach_dua)
        self.lich_su.them(
            phieu, "Trả sản phẩm",
            "Người nhận: " + phieu.nguoi_nhan + "; " + "đã thu " + dinh_dang_tien(phieu.tinh_chi_phi()))
        return tien_thua

    def tim_kiem(self, tu_khoa="", trang_thai=None):
        tu_khoa = tu_khoa.strip().lower()
        ket_qua = []
        for p in self.phieus.values():
            noi_dung = (p.ma_sua_chua + " " + p.ma_phieu_bao_hanh + " " + p.ten_san_pham).lower()
            if tu_khoa in noi_dung and trang_thai in (None, p.trang_thai):
                ket_qua.append(p)
        return ket_qua


# ========================== GIAO DIỆN ==========================

def tao_bang(cha, cot, cao=8):
    """Tạo bảng Treeview có thanh cuộn. cot = [(tiêu đề, độ rộng), ...]"""
    khung = ttk.Frame(cha)
    bang = ttk.Treeview(khung, columns=[c[0] for c in cot], show="headings",
                        height=cao, selectmode="browse")
    for ten, rong in cot:
        bang.heading(ten, text=ten)
        bang.column(ten, width=rong, minwidth=50)
    cuon = ttk.Scrollbar(khung, orient="vertical", command=bang.yview)
    bang.configure(yscrollcommand=cuon.set)
    bang.pack(side="left", fill="both", expand=True)
    cuon.pack(side="right", fill="y")
    return khung, bang


def nap_bang(bang, cac_dong):
    """Nạp lại dữ liệu và giữ dòng đang chọn. Mỗi dòng: (mã định danh, giá trị)."""
    dang_chon = bang.selection()
    bang.delete(*bang.get_children())
    for ma, gia_tri in cac_dong:
        bang.insert("", "end", iid=ma, values=gia_tri)
    if dang_chon and bang.exists(dang_chon[0]):
        bang.selection_set(dang_chon[0])


def ghi_van_ban(o_chu, noi_dung):
    o_chu.configure(state="normal")
    o_chu.delete("1.0", "end")
    o_chu.insert("1.0", noi_dung)
    o_chu.configure(state="disabled")


def o_nhap(cha, nhan, dong, cot, rong=22):
    ttk.Label(cha, text=nhan).grid(row=dong, column=cot, sticky="w", padx=4, pady=3)
    o = ttk.Entry(cha, width=rong)
    o.grid(row=dong, column=cot + 1, sticky="we", padx=4, pady=3)
    return o


def hop_chon(cha, nhan, dong, rong=34):
    ttk.Label(cha, text=nhan).grid(row=dong, column=0, sticky="w", padx=4, pady=3)
    o = ttk.Combobox(cha, state="readonly", width=rong)
    o.grid(row=dong, column=1, sticky="we", padx=4, pady=3)
    return o


class UngDung(tk.Tk):
    def __init__(self, ql):
        super().__init__()
        self.ql = ql
        self.title("Quản lý sửa chữa và kỹ thuật viên")
        self.geometry("1180x740")
        self.minsize(1000, 680)

        self.so_tab = ttk.Notebook(self)
        self.so_tab.pack(fill="both", expand=True, padx=6, pady=6)
        self._tab_theo_doi()
        self._tab_tra_san_pham()
        self._tab_ky_thuat_vien()
        self._tab_loi()
        self._tab_lich_su()
        self.lam_moi()

    def _them_tab(self, tieu_de):
        tab = ttk.Frame(self.so_tab, padding=8)
        self.so_tab.add(tab, text=tieu_de)
        return tab

    def thuc_hien(self, hanh_dong):
        """Chạy một thao tác, báo lỗi nếu có và làm mới giao diện nếu thành công."""
        try:
            hanh_dong()
        except ValueError as loi:
            messagebox.showwarning("Không thực hiện được", str(loi))
            return False
        self.lam_moi()
        return True

    @staticmethod
    def _ma_chon(bang):
        chon = bang.selection()
        return chon[0] if chon else ""

    @staticmethod
    def _ma_hop(hop):
        """Lấy mã từ chuỗi dạng 'MÃ - Tên'."""
        return hop.get().split(" - ")[0]

    # ---------------- Tab theo dõi sửa chữa ----------------
    def _tab_theo_doi(self):
        tab = self._them_tab("Theo dõi sửa chữa")

        form = ttk.LabelFrame(tab, text="Tiếp nhận sản phẩm", padding=6)
        form.pack(fill="x")
        self.e_ma_bh = o_nhap(form, "Mã phiếu BH:", 0, 0)
        self.e_ten_sp = o_nhap(form, "Tên sản phẩm:", 0, 2)
        self.e_han_bh = o_nhap(form, "Hạn BH (dd/mm/yyyy):", 1, 0)
        self.e_mo_ta = o_nhap(form, "Khách báo lỗi:", 1, 2)
        ttk.Button(form, text="Tiếp nhận", command=self.xu_ly_tiep_nhan).grid(
            row=0, column=4, rowspan=2, sticky="ns", padx=8, pady=3)
        form.columnconfigure(3, weight=1)

        loc = ttk.Frame(tab)
        loc.pack(fill="x", pady=6)
        ttk.Label(loc, text="Tìm (mã / sản phẩm):").pack(side="left")
        self.e_tim = ttk.Entry(loc, width=26)
        self.e_tim.pack(side="left", padx=5)
        self.e_tim.bind("<KeyRelease>", lambda _: self.lam_moi())
        ttk.Label(loc, text="Trạng thái:").pack(side="left", padx=(12, 0))
        self.cb_loc = ttk.Combobox(loc, state="readonly", width=20,
                                   values=["Tất cả"] + TAT_CA_TRANG_THAI)
        self.cb_loc.set("Tất cả")
        self.cb_loc.pack(side="left", padx=5)
        self.cb_loc.bind("<<ComboboxSelected>>", lambda _: self.lam_moi())

        khung, self.bang_phieu = tao_bang(tab, [
            ("Mã SC", 70), ("Phiếu BH", 80), ("Sản phẩm", 180),
            ("Kỹ thuật viên", 150), ("Trạng thái", 130),
            ("Bảo hành", 80), ("Khách trả", 120)], cao=7)
        khung.pack(fill="both", expand=True)
        self.bang_phieu.bind("<<TreeviewSelect>>", lambda _: self.hien_chi_tiet())

        duoi = ttk.Frame(tab)
        duoi.pack(fill="both", expand=True, pady=(8, 0))
        thao_tac = ttk.LabelFrame(duoi, text="Xử lý phiếu đang chọn", padding=6)
        thao_tac.pack(side="left", fill="y")

        self.cb_loi = hop_chon(thao_tac, "Lỗi sản phẩm:", 0)
        nut = ttk.Frame(thao_tac)
        nut.grid(row=1, column=1, sticky="e")
        ttk.Button(nut, text="Thêm lỗi", command=lambda: self.thuc_hien(
            lambda: self.ql.them_loi(self._ma_chon(self.bang_phieu),
                                     self._ma_hop(self.cb_loi)))
        ).pack(side="left", padx=4)
        ttk.Button(nut, text="Xóa lỗi", command=lambda: self.thuc_hien(
            lambda: self.ql.xoa_loi(self._ma_chon(self.bang_phieu),
                                    self._ma_hop(self.cb_loi)))
        ).pack(side="left", padx=4)

        self.cb_ktv = hop_chon(thao_tac, "Kỹ thuật viên:", 2)
        ttk.Button(thao_tac, text="Phân công", command=lambda: self.thuc_hien(
            lambda: self.ql.phan_cong(self._ma_chon(self.bang_phieu),
                                      self._ma_hop(self.cb_ktv)))
        ).grid(row=3, column=1, sticky="e", padx=4)

        self.cb_tien_do = hop_chon(thao_tac, "Tiến độ mới:", 4)
        self.e_ghi_chu = o_nhap(thao_tac, "Ghi chú:", 5, 0, 36)
        ttk.Button(thao_tac, text="Cập nhật tiến độ",
                   command=self.xu_ly_tien_do).grid(row=6, column=1,
                                                    sticky="e", padx=4)

        chi_tiet = ttk.LabelFrame(duoi, text="Chi tiết và chi phí", padding=6)
        chi_tiet.pack(side="left", fill="both", expand=True, padx=(8, 0))
        self.txt_chi_tiet = tk.Text(chi_tiet, wrap="word", height=14, width=50)
        cuon = ttk.Scrollbar(chi_tiet, command=self.txt_chi_tiet.yview)
        self.txt_chi_tiet.configure(yscrollcommand=cuon.set)
        self.txt_chi_tiet.pack(side="left", fill="both", expand=True)
        cuon.pack(side="right", fill="y")

    def xu_ly_tiep_nhan(self):
        def hanh_dong():
            try:
                han = datetime.strptime(self.e_han_bh.get().strip(),
                                        DINH_DANG_NGAY).date()
            except ValueError:
                raise ValueError("Hạn bảo hành phải đúng dạng dd/mm/yyyy!")
            phieu = self.ql.tiep_nhan(self.e_ma_bh.get(), self.e_ten_sp.get(),
                                      self.e_mo_ta.get(), han)
            for o in (self.e_ma_bh, self.e_ten_sp, self.e_han_bh, self.e_mo_ta):
                o.delete(0, "end")
            # Bỏ bộ lọc để thấy và chọn phiếu mới
            self.e_tim.delete(0, "end")
            self.cb_loc.set("Tất cả")
            self.lam_moi()
            self.bang_phieu.selection_set(phieu.ma_sua_chua)
            self.bang_phieu.see(phieu.ma_sua_chua)
        self.thuc_hien(hanh_dong)

    def xu_ly_tien_do(self):
        def hanh_dong():
            if not self.cb_tien_do.get():
                raise ValueError("Vui lòng chọn phiếu và tiến độ mới!")
            self.ql.cap_nhat_tien_do(self._ma_chon(self.bang_phieu),
                                     self.cb_tien_do.get(), self.e_ghi_chu.get())
            self.e_ghi_chu.delete(0, "end")
        self.thuc_hien(hanh_dong)

    def hien_chi_tiet(self):
        ma = self._ma_chon(self.bang_phieu)
        phieu = self.ql.phieus.get(ma)
        ghi_van_ban(self.txt_chi_tiet, phieu.hien_thi_thong_tin() if phieu
                    else "Chọn một phiếu trong bảng để xem chi tiết.")
        self.cb_tien_do["values"] = (CHUYEN_TRANG_THAI[phieu.trang_thai]
                                     if phieu else [])
        if self.cb_tien_do.get() not in self.cb_tien_do["values"]:
            self.cb_tien_do.set("")

    # ---------------- Tab trả sản phẩm ----------------
    def _tab_tra_san_pham(self):
        tab = self._them_tab("Trả sản phẩm")
        ttk.Label(tab, text="Sản phẩm đã hoàn thành hoặc đã trả:").pack(anchor="w")
        khung, self.bang_tra = tao_bang(tab, [
            ("Mã SC", 70), ("Phiếu BH", 80), ("Sản phẩm", 220),
            ("Trạng thái", 140), ("Chi phí", 130), ("Ngày trả", 100),
            ("Người nhận", 160)], cao=9)
        khung.pack(fill="both", expand=True, pady=6)
        self.bang_tra.bind("<<TreeviewSelect>>", lambda _: self.hien_phieu_tra())

        form = ttk.Frame(tab)
        form.pack(fill="x")
        self.e_nguoi_nhan = o_nhap(form, "Người nhận:", 0, 0)
        self.e_tien = o_nhap(form, "Tiền khách đưa (VNĐ):", 0, 2)
        ttk.Button(form, text="Xác nhận trả sản phẩm",
                   command=self.xu_ly_tra).grid(row=0, column=4, padx=8)

        self.txt_tra = tk.Text(tab, wrap="word", height=15)
        self.txt_tra.pack(fill="both", expand=True, pady=(8, 0))

    def xu_ly_tra(self):
        ma = self._ma_chon(self.bang_tra)
        ket_qua = {}

        def hanh_dong():
            phieu = self.ql.tim_phieu(ma)
            # Phiếu miễn phí được phép để trống ô tiền
            chuoi = self.e_tien.get().strip()
            if not chuoi and phieu.tinh_chi_phi() == 0:
                chuoi = "0"
            tien = doc_so_tien(chuoi, "Tiền khách đưa")
            ket_qua["thua"] = self.ql.tra_san_pham(ma, self.e_nguoi_nhan.get(), tien)

        if self.thuc_hien(hanh_dong):
            self.e_nguoi_nhan.delete(0, "end")
            self.e_tien.delete(0, "end")
            messagebox.showinfo("Đã trả sản phẩm", "Phiếu " + ma + " đã trả.\n" + "Tiền thừa: " + dinh_dang_tien(ket_qua['thua']))

    def hien_phieu_tra(self):
        phieu = self.ql.phieus.get(self._ma_chon(self.bang_tra))
        ghi_van_ban(self.txt_tra, phieu.hien_thi_thong_tin() if phieu
                    else "Chọn một phiếu để xem chi phí trước khi trả.")

    # ---------------- Tab kỹ thuật viên ----------------
    def _tab_ky_thuat_vien(self):
        tab = self._them_tab("Kỹ thuật viên")
        form = ttk.LabelFrame(tab, text="Thông tin kỹ thuật viên", padding=6)
        form.pack(fill="x")
        self.o_ktv = [
            o_nhap(form, "Mã KTV:", 0, 0), o_nhap(form, "Họ tên:", 0, 2),
            o_nhap(form, "Số điện thoại:", 1, 0), o_nhap(form, "Chuyên môn:", 1, 2)]
        nut = ttk.Frame(form)
        nut.grid(row=2, column=0, columnspan=4, sticky="w", pady=4)
        ttk.Button(nut, text="Thêm mới", command=lambda: self.thuc_hien(
            lambda: self.ql.them_ktv(*[o.get() for o in self.o_ktv]))
        ).pack(side="left", padx=4)
        ttk.Button(nut, text="Cập nhật", command=lambda: self.thuc_hien(
            lambda: self.ql.sua_ktv(*[o.get() for o in self.o_ktv]))
        ).pack(side="left", padx=4)
        ttk.Button(nut, text="Xóa người đang chọn",
                   command=self.xu_ly_xoa_ktv).pack(side="left", padx=4)

        khung, self.bang_ktv = tao_bang(tab, [
            ("Mã KTV", 80), ("Họ tên", 200), ("Số điện thoại", 130),
            ("Chuyên môn", 160), ("Trạng thái", 130), ("Phiếu đang làm", 220)], 15)
        khung.pack(fill="both", expand=True, pady=8)
        self.bang_ktv.bind("<<TreeviewSelect>>", lambda _: self.dien_form_ktv())

    def dien_form_ktv(self):
        k = self.ql.ky_thuat_viens.get(self._ma_chon(self.bang_ktv))
        if k:
            for o, gia_tri in zip(self.o_ktv, (k.ma_ktv, k.ho_ten,
                                               k.so_dien_thoai, k.chuyen_mon)):
                o.delete(0, "end")
                o.insert(0, gia_tri)

    def xu_ly_xoa_ktv(self):
        ma = self._ma_chon(self.bang_ktv)
        if ma and not messagebox.askyesno("Xác nhận", "Xóa kỹ thuật viên " + ma + "?"):
            return
        self.thuc_hien(lambda: self.ql.xoa_ktv(ma))

    # ---------------- Tab lỗi sản phẩm ----------------
    def _tab_loi(self):
        tab = self._them_tab("Lỗi sản phẩm")
        form = ttk.LabelFrame(tab, text="Thêm lỗi vào danh mục", padding=6)
        form.pack(fill="x")
        self.o_loi = [
            o_nhap(form, "Mã lỗi:", 0, 0), o_nhap(form, "Tên lỗi:", 0, 2),
            o_nhap(form, "Chi phí linh kiện:", 1, 0), o_nhap(form, "Tiền công:", 1, 2)]
        self.bien_bh = tk.BooleanVar(value=True)
        ttk.Checkbutton(form, text="Lỗi thuộc diện bảo hành",
                        variable=self.bien_bh).grid(row=2, column=1, sticky="w")
        ttk.Button(form, text="Thêm lỗi", command=self.xu_ly_them_loi).grid(
            row=2, column=3, sticky="w", padx=4)

        khung, self.bang_loi = tao_bang(tab, [
            ("Mã lỗi", 80), ("Tên lỗi", 260), ("Linh kiện", 140),
            ("Tiền công", 140), ("Diện bảo hành", 120)], 15)
        khung.pack(fill="both", expand=True, pady=8)

    def xu_ly_them_loi(self):
        def hanh_dong():
            ma, ten, linh_kien, cong = [o.get() for o in self.o_loi]
            self.ql.them_danh_muc_loi(
                ma, ten, doc_so_tien(linh_kien, "Chi phí linh kiện"),
                doc_so_tien(cong, "Tiền công"), self.bien_bh.get())
            for o in self.o_loi:
                o.delete(0, "end")
        self.thuc_hien(hanh_dong)

    # ---------------- Tab lịch sử ----------------
    def _tab_lich_su(self):
        tab = self._them_tab("Lịch sử sửa chữa")
        loc = ttk.Frame(tab)
        loc.pack(fill="x")
        ttk.Label(loc, text="Mã sửa chữa (để trống = tất cả):").pack(side="left")
        self.e_loc_ls = ttk.Entry(loc, width=20)
        self.e_loc_ls.pack(side="left", padx=5)
        self.e_loc_ls.bind("<KeyRelease>", lambda _: self.lam_moi())
        khung, self.bang_ls = tao_bang(tab, [
            ("Thời gian", 140), ("Mã SC", 70), ("Hành động", 140),
            ("Trạng thái", 130), ("Kỹ thuật viên", 150), ("Ghi chú", 360)], 20)
        khung.pack(fill="both", expand=True, pady=8)

    # ---------------- Làm mới dữ liệu ----------------
    def lam_moi(self):
        loc = self.cb_loc.get()
        phieus = self.ql.tim_kiem(self.e_tim.get(),
                                  None if loc == "Tất cả" else loc)
        nap_bang(self.bang_phieu, [(p.ma_sua_chua, (
            p.ma_sua_chua, p.ma_phieu_bao_hanh, p.ten_san_pham,
            p.ky_thuat_vien.ho_ten if p.ky_thuat_vien else "—", p.trang_thai,
            "Còn hạn" if p.con_bao_hanh else "Hết hạn",
            dinh_dang_tien(p.tinh_chi_phi()))) for p in phieus])

        nap_bang(self.bang_tra, [(p.ma_sua_chua, (
            p.ma_sua_chua, p.ma_phieu_bao_hanh, p.ten_san_pham, p.trang_thai,
            dinh_dang_tien(p.tinh_chi_phi()),
            p.ngay_tra.strftime(DINH_DANG_NGAY) if p.ngay_tra else "",
            p.nguoi_nhan))
            for p in self.ql.phieus.values()
            if p.trang_thai in (HOAN_THANH, DA_TRA)])

        nap_bang(self.bang_ktv, [(k.ma_ktv, (
            k.ma_ktv, k.ho_ten, k.so_dien_thoai, k.chuyen_mon, k.trang_thai,
            ", ".join(sorted(k.cong_viec))))
            for k in self.ql.ky_thuat_viens.values()])

        nap_bang(self.bang_loi, [(x.ma_loi, (
            x.ma_loi, x.ten_loi, dinh_dang_tien(x.chi_phi_linh_kien),
            dinh_dang_tien(x.tien_cong), "Có" if x.duoc_bao_hanh else "Không"))
            for x in self.ql.lois.values()])

        nap_bang(self.bang_ls, [(str(i), (
            b.thoi_gian.strftime("%d/%m/%Y %H:%M:%S"), b.ma_sua_chua,
            b.hanh_dong, b.trang_thai, b.nguoi_thuc_hien, b.ghi_chu))
            for i, b in enumerate(self.ql.lich_su.tra_cuu(self.e_loc_ls.get()))])

        # --- Nạp danh sách lỗi vào hộp chọn ---
        self.cb_loi["values"] = [
            x.ma_loi + " - " + x.ten_loi
            for x in self.ql.lois.values()
        ]

        # --- Nạp danh sách kỹ thuật viên vào hộp chọn ---
        self.cb_ktv["values"] = [
            k.ma_ktv + " - " + k.ho_ten
            + " (" + k.chuyen_mon + ", "
            + str(len(k.cong_viec)) + " phiếu)"
            for k in self.ql.ky_thuat_viens.values()
        ]


# ======================== DỮ LIỆU MẪU ========================

def tao_du_lieu_mau():
    ql = QuanLySuaChua()
    ql.them_ktv("KTV01", "Nguyễn Văn A", "0901234567", "Điện tử")
    ql.them_ktv("KTV02", "Trần Thị B", "0912345678", "Điện lạnh")
    ql.them_danh_muc_loi("L01", "Hỏng mạch nguồn", 200000, 50000, True)
    ql.them_danh_muc_loi("L02", "Vỡ màn hình", 1500000, 150000, False)
    ql.them_danh_muc_loi("L03", "Chai pin", 600000, 50000, True)
    ql.them_danh_muc_loi("L04", "Hư hỏng do vào nước", 800000, 200000, False)

    ql.tiep_nhan("BH01", "Laptop Dell", "Máy không lên nguồn", date(2027, 6, 30))
    ql.them_loi("SC001", "L01")
    ql.them_loi("SC001", "L02")
    ql.phan_cong("SC001", "KTV01")
    ql.cap_nhat_tien_do("SC001", DANG_SUA, "Bắt đầu kiểm tra")
    ql.cap_nhat_tien_do("SC001", HOAN_THANH, "Đã thay linh kiện")

    ql.tiep_nhan("BH02", "Điện thoại Samsung", "Pin tụt nhanh", date(2025, 1, 15))
    ql.them_loi("SC002", "L03")
    ql.phan_cong("SC002", "KTV01")
    return ql


if __name__ == "__main__":
    UngDung(tao_du_lieu_mau()).mainloop()