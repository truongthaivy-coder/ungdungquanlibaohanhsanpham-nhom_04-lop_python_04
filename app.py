from datetime import datetime
import json
import os
from flask import Flask, flash, jsonify, make_response, redirect, render_template, request, session, url_for

import config
from models.khach_hang import KhachHang
from models.ky_thuat_vien import KyThuatVien
from models.phieu_bao_hanh import PhieuBaoHanh
from models.san_pham import SanPham
from models.sua_chua import SuaChua
from services.bao_cao_service import BaoCaoService
from services.bao_hanh_service import BaoHanhService
from services.xac_thuc_service import XacThucService

app = Flask(__name__)
app.secret_key = config.SECRET_KEY


def doc_json(file_path: str) -> list[dict]:
    os.makedirs(os.path.dirname(file_path), exist_ok=True)
    if not os.path.exists(file_path):
        ghi_json(file_path, [])
        return []
    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)


def ghi_json(file_path: str, data: list[dict]) -> None:
    os.makedirs(os.path.dirname(file_path), exist_ok=True)
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def get_current_user():
    return session.get("user")


def require_roles(roles: list[str]) -> bool:
    user = get_current_user()
    if not XacThucService.kiem_tra_quyen(user, roles):
        flash("Bạn chưa đăng nhập hoặc không đủ quyền thực hiện thao tác này!", "error")
        return False
    return True


def base_context(active_page: str) -> dict:
    user = get_current_user()
    ty_gia = BaoCaoService.lay_ty_gia_tham_khao() if user and user.get("role") != "customer" else {"usd_to_vnd": 0, "trang_thai": ""}
    return {
        "current_user": user,
        "active_page": active_page,
        "ty_gia": ty_gia,
    }


# --- Xác thực: Đăng nhập / Đăng ký / Đăng xuất ---
@app.route("/")
def index():
    if not get_current_user():
        return redirect(url_for("dang_nhap"))
    return redirect(url_for("bang_dieu_khien"))


@app.route("/dang-nhap", methods=["GET", "POST"])
def dang_nhap():
    if get_current_user():
        return redirect(url_for("bang_dieu_khien"))

    if request.method == "POST":
        users = doc_json(config.USERS_FILE)
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()
        user = XacThucService.dang_nhap(users, username, password)
        if user:
            session["user"] = user
            flash(f"Chào mừng {user['ho_ten']} đã đăng nhập!", "success")
            return redirect(url_for("bang_dieu_khien"))
        flash("Sai tên đăng nhập hoặc mật khẩu!", "error")

    return render_template("dang_nhap.html", active_tab="login")


@app.route("/dang-ky", methods=["GET", "POST"])
def dang_ky():
    if get_current_user():
        return redirect(url_for("bang_dieu_khien"))

    if request.method == "POST":
        users = doc_json(config.USERS_FILE)
        ds_kh = doc_json(config.CUSTOMERS_FILE)

        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()
        confirm_password = request.form.get("confirm_password", "").strip()
        ho_ten = request.form.get("ho_ten", "").strip()
        sdt = request.form.get("sdt", "").strip()
        email = request.form.get("email", "").strip()

        if password != confirm_password:
            flash("Mật khẩu xác nhận không khớp!", "error")
            return render_template("dang_nhap.html", active_tab="register")

        if any(u["username"] == username for u in users):
            flash(f"Tên đăng nhập '{username}' đã tồn tại!", "error")
            return render_template("dang_nhap.html", active_tab="register")

        ma_kh = f"KH{len(ds_kh) + 1:02d}"
        while any(kh["ma_kh"] == ma_kh for kh in ds_kh):
            ma_kh = f"KH{int(ma_kh[2:]) + 1:02d}"

        kh = KhachHang(ma_kh=ma_kh, ho_ten=ho_ten, sdt=sdt, email=email)
        ds_kh.append(kh.to_dict())

        ok, msg = XacThucService.tao_tai_khoan(
            users,
            username=username,
            password=password,
            role="customer",
            ho_ten=ho_ten,
            ma_kh=ma_kh,
        )
        if not ok:
            flash(msg, "error")
            return render_template("dang_nhap.html", active_tab="register")

        ghi_json(config.CUSTOMERS_FILE, ds_kh)
        ghi_json(config.USERS_FILE, users)
        session["user"] = {"username": username, "role": "customer", "ho_ten": ho_ten, "ma_kh": ma_kh}
        flash(f"Đăng ký thành công! Mã khách hàng của bạn là {ma_kh}.", "success")
        return redirect(url_for("bang_dieu_khien"))

    return render_template("dang_nhap.html", active_tab="register")


@app.route("/dang-xuat", methods=["POST"])
def dang_xuat():
    session.pop("user", None)
    flash("Đã đăng xuất khỏi hệ thống.", "success")
    return redirect(url_for("dang_nhap"))


# --- Bảng điều khiển (Tổng quan) ---
@app.route("/tong-quan")
def bang_dieu_khien():
    user = get_current_user()
    if not user:
        return redirect(url_for("dang_nhap"))

    ds_kh = doc_json(config.CUSTOMERS_FILE)
    ds_sp = doc_json(config.PRODUCTS_FILE)
    ds_pbh = BaoHanhService.cap_nhat_danh_sach(doc_json(config.WARRANTIES_FILE))
    ghi_json(config.WARRANTIES_FILE, ds_pbh)
    ds_sc = doc_json(config.REPAIRS_FILE)
    users = doc_json(config.USERS_FILE)

    if user.get("role") == "customer":
        ma_kh = user.get("ma_kh", "")
        ds_pbh = [p for p in ds_pbh if p["ma_kh"] == ma_kh]
        pbh_ids = {p["ma_pbh"] for p in ds_pbh}
        ds_sc = [s for s in ds_sc if s["ma_pbh"] in pbh_ids]

    thong_ke = BaoCaoService.thong_ke_tong_hop(ds_kh, ds_sp, ds_pbh, ds_sc)
    ctx = base_context("tong_quan")
    ctx.update({
        "thong_ke": thong_ke,
        "phieu_bao_hanh": ds_pbh,
        "khach_hang": ds_kh,
        "users": users,
    })
    return render_template("bang_dieu_khien.html", **ctx)


# --- Quản lý tài khoản (Admin) ---
@app.route("/tai-khoan/them", methods=["POST"])
def them_tai_khoan():
    if not require_roles(["admin"]):
        return redirect(url_for("bang_dieu_khien"))
    users = doc_json(config.USERS_FILE)
    ok, msg = XacThucService.tao_tai_khoan(
        users,
        username=request.form.get("username", ""),
        password=request.form.get("password", ""),
        role=request.form.get("role", "customer"),
        ho_ten=request.form.get("ho_ten", ""),
        ma_kh=request.form.get("ma_kh", ""),
    )
    if ok:
        ghi_json(config.USERS_FILE, users)
        flash(msg, "success")
    else:
        flash(msg, "error")
    return redirect(url_for("bang_dieu_khien"))


@app.route("/tai-khoan/sua", methods=["POST"])
def sua_tai_khoan():
    if not require_roles(["admin"]):
        return redirect(url_for("bang_dieu_khien"))
    users = doc_json(config.USERS_FILE)
    username = request.form.get("username", "").strip()
    if XacThucService.cap_nhat_tai_khoan(
        users,
        username=username,
        new_password=request.form.get("password", ""),
        new_role=request.form.get("role", ""),
        ma_kh=request.form.get("ma_kh", ""),
    ):
        ghi_json(config.USERS_FILE, users)
        flash(f"Đã cập nhật tài khoản '{username}'.", "success")
    else:
        flash(f"Không tìm thấy tài khoản '{username}'.", "error")
    return redirect(url_for("bang_dieu_khien"))


@app.route("/tai-khoan/xoa/<username>", methods=["POST"])
def xoa_tai_khoan(username):
    if not require_roles(["admin"]):
        return redirect(url_for("bang_dieu_khien"))
    users = doc_json(config.USERS_FILE)
    current = get_current_user() or {}
    ok, msg = XacThucService.xoa_tai_khoan(users, username, current.get("username", ""))
    if ok:
        ghi_json(config.USERS_FILE, users)
        flash(msg, "success")
    else:
        flash(msg, "error")
    return redirect(url_for("bang_dieu_khien"))


# --- Khách hàng ---
@app.route("/khach-hang")
def ds_khach_hang():
    if not require_roles(["admin", "staff"]):
        return redirect(url_for("bang_dieu_khien"))
    q = request.args.get("q", "").strip().lower()
    ds_kh = doc_json(config.CUSTOMERS_FILE)
    if q:
        ds_kh = [
            x for x in ds_kh
            if q in x["ma_kh"].lower() or q in x["ho_ten"].lower() or q in x["sdt"].lower() or q in x["email"].lower()
        ]
    ctx = base_context("khach_hang")
    ctx.update({"khach_hang": ds_kh, "q": request.args.get("q", "")})
    return render_template("khach_hang.html", **ctx)


@app.route("/khach-hang/them", methods=["POST"])
def them_khach_hang():
    if not require_roles(["admin", "staff"]):
        return redirect(url_for("ds_khach_hang"))
    ds_kh = doc_json(config.CUSTOMERS_FILE)
    ma_kh = request.form["ma_kh"].strip()
    if any(x["ma_kh"] == ma_kh for x in ds_kh):
        flash(f"Mã khách hàng {ma_kh} đã tồn tại!", "error")
        return redirect(url_for("ds_khach_hang"))
    kh = KhachHang(
        ma_kh=ma_kh,
        ho_ten=request.form["ho_ten"].strip(),
        sdt=request.form["sdt"].strip(),
        email=request.form["email"].strip(),
    )
    ds_kh.append(kh.to_dict())
    ghi_json(config.CUSTOMERS_FILE, ds_kh)
    flash(f"Đã thêm khách hàng {ma_kh}.", "success")
    return redirect(url_for("ds_khach_hang"))


@app.route("/khach-hang/sua", methods=["POST"])
def sua_khach_hang():
    if not require_roles(["admin", "staff"]):
        return redirect(url_for("ds_khach_hang"))
    ds_kh = doc_json(config.CUSTOMERS_FILE)
    ma_kh = request.form["ma_kh"].strip()
    for kh in ds_kh:
        if kh["ma_kh"] == ma_kh:
            kh["ho_ten"] = request.form["ho_ten"].strip()
            kh["sdt"] = request.form["sdt"].strip()
            kh["email"] = request.form["email"].strip()
            break
    ghi_json(config.CUSTOMERS_FILE, ds_kh)
    flash(f"Đã cập nhật khách hàng {ma_kh}.", "success")
    return redirect(url_for("ds_khach_hang"))


@app.route("/khach-hang/xoa/<ma_kh>", methods=["POST"])
def xoa_khach_hang(ma_kh):
    if not require_roles(["admin"]):
        return redirect(url_for("ds_khach_hang"))
    ds_kh = [x for x in doc_json(config.CUSTOMERS_FILE) if x["ma_kh"] != ma_kh]
    ghi_json(config.CUSTOMERS_FILE, ds_kh)
    flash(f"Đã xóa khách hàng {ma_kh}.", "success")
    return redirect(url_for("ds_khach_hang"))


# --- Sản phẩm ---
@app.route("/san-pham")
def ds_san_pham():
    if not require_roles(["admin", "staff"]):
        return redirect(url_for("bang_dieu_khien"))
    q = request.args.get("q", "").strip().lower()
    ds_sp = doc_json(config.PRODUCTS_FILE)
    if q:
        ds_sp = [
            x for x in ds_sp
            if q in x["ma_sp"].lower() or q in x["ten_sp"].lower() or q in x["hang_sx"].lower()
        ]
    ctx = base_context("san_pham")
    ctx.update({"san_pham": ds_sp, "q": request.args.get("q", "")})
    return render_template("san_pham.html", **ctx)


@app.route("/san-pham/them", methods=["POST"])
def them_san_pham():
    if not require_roles(["admin"]):
        return redirect(url_for("ds_san_pham"))
    ds_sp = doc_json(config.PRODUCTS_FILE)
    ma_sp = request.form["ma_sp"].strip()
    if any(x["ma_sp"] == ma_sp for x in ds_sp):
        flash(f"Mã sản phẩm {ma_sp} đã tồn tại!", "error")
        return redirect(url_for("ds_san_pham"))
    sp = SanPham(
        ma_sp=ma_sp,
        ten_sp=request.form["ten_sp"].strip(),
        hang_sx=request.form["hang_sx"].strip(),
        bao_hanh_thang=int(request.form["bao_hanh_thang"]),
    )
    ds_sp.append(sp.to_dict())
    ghi_json(config.PRODUCTS_FILE, ds_sp)
    flash(f"Đã thêm sản phẩm {ma_sp}.", "success")
    return redirect(url_for("ds_san_pham"))


@app.route("/san-pham/sua", methods=["POST"])
def sua_san_pham():
    if not require_roles(["admin"]):
        return redirect(url_for("ds_san_pham"))
    ds_sp = doc_json(config.PRODUCTS_FILE)
    ma_sp = request.form["ma_sp"].strip()
    for sp in ds_sp:
        if sp["ma_sp"] == ma_sp:
            sp["ten_sp"] = request.form["ten_sp"].strip()
            sp["hang_sx"] = request.form["hang_sx"].strip()
            sp["bao_hanh_thang"] = int(request.form["bao_hanh_thang"])
            break
    ghi_json(config.PRODUCTS_FILE, ds_sp)
    flash(f"Đã cập nhật sản phẩm {ma_sp}.", "success")
    return redirect(url_for("ds_san_pham"))


@app.route("/san-pham/xoa/<ma_sp>", methods=["POST"])
def xoa_san_pham(ma_sp):
    if not require_roles(["admin"]):
        return redirect(url_for("ds_san_pham"))
    ds_sp = [x for x in doc_json(config.PRODUCTS_FILE) if x["ma_sp"] != ma_sp]
    ghi_json(config.PRODUCTS_FILE, ds_sp)
    flash(f"Đã xóa sản phẩm {ma_sp}.", "success")
    return redirect(url_for("ds_san_pham"))


# --- Phiếu bảo hành ---
@app.route("/bao-hanh")
def ds_bao_hanh():
    user = get_current_user()
    if not user:
        return redirect(url_for("dang_nhap"))
    ds_pbh = BaoHanhService.cap_nhat_danh_sach(doc_json(config.WARRANTIES_FILE))
    ghi_json(config.WARRANTIES_FILE, ds_pbh)
    if user.get("role") == "customer":
        ds_pbh = [p for p in ds_pbh if p["ma_kh"] == user.get("ma_kh")]

    ctx = base_context("bao_hanh")
    ctx.update({
        "phieu_bao_hanh": ds_pbh,
        "khach_hang": doc_json(config.CUSTOMERS_FILE),
        "san_pham": doc_json(config.PRODUCTS_FILE),
    })
    return render_template("phieu_bao_hanh.html", **ctx)


@app.route("/bao-hanh/them", methods=["POST"])
def them_phieu_bao_hanh():
    user = get_current_user()
    if not require_roles(["admin", "staff", "customer"]):
        return redirect(url_for("ds_bao_hanh"))

    ds_pbh = doc_json(config.WARRANTIES_FILE)
    ds_sp = doc_json(config.PRODUCTS_FILE)

    ma_pbh = request.form.get("ma_pbh", "").strip()
    if not ma_pbh:
        ma_pbh = f"PBH{len(ds_pbh) + 1:02d}"
        while any(x["ma_pbh"] == ma_pbh for x in ds_pbh):
            ma_pbh = f"PBH{int(ma_pbh[3:]) + 1:02d}"

    if any(x["ma_pbh"] == ma_pbh for x in ds_pbh):
        flash(f"Mã phiếu bảo hành {ma_pbh} đã tồn tại!", "error")
        return redirect(url_for("ds_bao_hanh"))

    ma_kh = user.get("ma_kh", "") if user.get("role") == "customer" else request.form.get("ma_kh", "").strip()
    if not ma_kh:
        flash("Vui lòng chọn khách hàng!", "error")
        return redirect(url_for("ds_bao_hanh"))

    ma_sp = request.form["ma_sp"].strip()
    ngay_mua = request.form["ngay_mua"].strip()
    sp = next((x for x in ds_sp if x["ma_sp"] == ma_sp), None)
    so_thang = sp["bao_hanh_thang"] if sp else 12

    ngay_het_han = BaoHanhService.tinh_ngay_het_han(ngay_mua, so_thang)
    trang_thai = BaoHanhService.kiem_tra_han(ngay_het_han)

    pbh = PhieuBaoHanh(
        ma_pbh=ma_pbh,
        ma_kh=ma_kh,
        ma_sp=ma_sp,
        ngay_mua=ngay_mua,
        ngay_het_han=ngay_het_han,
        trang_thai=trang_thai,
    )
    ds_pbh.append(pbh.to_dict())
    ghi_json(config.WARRANTIES_FILE, ds_pbh)
    flash(f"Đã tạo phiếu bảo hành {ma_pbh} ({trang_thai}).", "success")
    return redirect(url_for("ds_bao_hanh"))


@app.route("/bao-hanh/xoa/<ma_pbh>", methods=["POST"])
def xoa_phieu_bao_hanh(ma_pbh):
    if not require_roles(["admin"]):
        return redirect(url_for("ds_bao_hanh"))
    ds_pbh = [x for x in doc_json(config.WARRANTIES_FILE) if x["ma_pbh"] != ma_pbh]
    ghi_json(config.WARRANTIES_FILE, ds_pbh)
    flash(f"Đã xóa phiếu bảo hành {ma_pbh}.", "success")
    return redirect(url_for("ds_bao_hanh"))


# --- Kỹ thuật viên ---
@app.route("/ky-thuat-vien")
def ds_ky_thuat_vien():
    if not require_roles(["admin", "staff"]):
        return redirect(url_for("bang_dieu_khien"))
    ctx = base_context("ky_thuat_vien")
    ctx["ky_thuat_vien"] = doc_json(config.TECHNICIANS_FILE)
    return render_template("ky_thuat_vien.html", **ctx)


@app.route("/ky-thuat-vien/them", methods=["POST"])
def them_ky_thuat_vien():
    if not require_roles(["admin"]):
        return redirect(url_for("ds_ky_thuat_vien"))
    ds_ktv = doc_json(config.TECHNICIANS_FILE)
    ma_ktv = request.form["ma_ktv"].strip()
    if any(x["ma_ktv"] == ma_ktv for x in ds_ktv):
        flash(f"Mã KTV {ma_ktv} đã tồn tại!", "error")
        return redirect(url_for("ds_ky_thuat_vien"))
    ktv = KyThuatVien(
        ma_ktv=ma_ktv,
        ho_ten=request.form["ho_ten"].strip(),
        chuyen_mon=request.form["chuyen_mon"].strip(),
    )
    ds_ktv.append(ktv.to_dict())
    ghi_json(config.TECHNICIANS_FILE, ds_ktv)
    flash(f"Đã thêm kỹ thuật viên {ma_ktv}.", "success")
    return redirect(url_for("ds_ky_thuat_vien"))


@app.route("/ky-thuat-vien/sua", methods=["POST"])
def sua_ky_thuat_vien():
    if not require_roles(["admin"]):
        return redirect(url_for("ds_ky_thuat_vien"))
    ds_ktv = doc_json(config.TECHNICIANS_FILE)
    ma_ktv = request.form["ma_ktv"].strip()
    for ktv in ds_ktv:
        if ktv["ma_ktv"] == ma_ktv:
            ktv["ho_ten"] = request.form["ho_ten"].strip()
            ktv["chuyen_mon"] = request.form["chuyen_mon"].strip()
            break
    ghi_json(config.TECHNICIANS_FILE, ds_ktv)
    flash(f"Đã cập nhật kỹ thuật viên {ma_ktv}.", "success")
    return redirect(url_for("ds_ky_thuat_vien"))


@app.route("/ky-thuat-vien/xoa/<ma_ktv>", methods=["POST"])
def xoa_ky_thuat_vien(ma_ktv):
    if not require_roles(["admin"]):
        return redirect(url_for("ds_ky_thuat_vien"))
    ds_ktv = [x for x in doc_json(config.TECHNICIANS_FILE) if x["ma_ktv"] != ma_ktv]
    ghi_json(config.TECHNICIANS_FILE, ds_ktv)
    flash(f"Đã xóa kỹ thuật viên {ma_ktv}.", "success")
    return redirect(url_for("ds_ky_thuat_vien"))


# --- Sửa chữa ---
@app.route("/sua-chua")
def ds_sua_chua():
    user = get_current_user()
    if not user:
        return redirect(url_for("dang_nhap"))
    ds_pbh = BaoHanhService.cap_nhat_danh_sach(doc_json(config.WARRANTIES_FILE))
    ds_sc = doc_json(config.REPAIRS_FILE)
    if user.get("role") == "customer":
        ds_pbh = [p for p in ds_pbh if p["ma_kh"] == user.get("ma_kh")]
        pbh_ids = {p["ma_pbh"] for p in ds_pbh}
        ds_sc = [s for s in ds_sc if s["ma_pbh"] in pbh_ids]

    ctx = base_context("sua_chua")
    ctx.update({
        "sua_chua": ds_sc,
        "phieu_bao_hanh": ds_pbh,
        "ky_thuat_vien": doc_json(config.TECHNICIANS_FILE),
    })
    return render_template("sua_chua.html", **ctx)


@app.route("/sua-chua/them", methods=["POST"])
def them_sua_chua():
    user = get_current_user()
    if not require_roles(["admin", "staff", "customer"]):
        return redirect(url_for("ds_sua_chua"))

    ds_pbh = doc_json(config.WARRANTIES_FILE)
    ds_sc = doc_json(config.REPAIRS_FILE)
    ds_ktv = doc_json(config.TECHNICIANS_FILE)

    ma_pbh = request.form["ma_pbh"].strip()
    pbh = next((x for x in ds_pbh if x["ma_pbh"] == ma_pbh), None)
    if not pbh:
        flash(f"Không tìm thấy phiếu bảo hành {ma_pbh}!", "error")
        return redirect(url_for("ds_sua_chua"))

    if user.get("role") == "customer" and pbh.get("ma_kh") != user.get("ma_kh"):
        flash("Bạn chỉ được gửi yêu cầu sửa chữa cho phiếu bảo hành của chính mình!", "error")
        return redirect(url_for("ds_sua_chua"))

    ma_sc = request.form.get("ma_sc", "").strip()
    if not ma_sc:
        ma_sc = f"SC{len(ds_sc) + 1:02d}"
        while any(x["ma_sc"] == ma_sc for x in ds_sc):
            ma_sc = f"SC{int(ma_sc[2:]) + 1:02d}"
    if any(x["ma_sc"] == ma_sc for x in ds_sc):
        flash(f"Mã sửa chữa {ma_sc} đã tồn tại!", "error")
        return redirect(url_for("ds_sua_chua"))

    chi_phi_nhap = 0.0 if user.get("role") == "customer" else float(request.form.get("chi_phi") or 0)
    con_han = pbh.get("trang_thai") == "Còn bảo hành"
    chi_phi_thuc_te = BaoHanhService.tinh_chi_phi_sua_chua(chi_phi_nhap, bool(con_han))
    tien_do = "Tiếp nhận" if user.get("role") == "customer" else request.form.get("tien_do", "Tiếp nhận").strip()
    ma_ktv = request.form.get("ma_ktv", "").strip() or (ds_ktv[0]["ma_ktv"] if ds_ktv else "KTV01")

    sc = SuaChua(
        ma_sc=ma_sc,
        ma_pbh=ma_pbh,
        ma_ktv=ma_ktv,
        mo_ta_loi=request.form["mo_ta_loi"].strip(),
        tien_do=tien_do,
        chi_phi=chi_phi_thuc_te,
        ngay_cap_nhat=datetime.now().strftime("%Y-%m-%d"),
    )
    ds_sc.append(sc.to_dict())
    ghi_json(config.REPAIRS_FILE, ds_sc)
    flash(f"Đã ghi nhận phiếu sửa chữa {ma_sc}.", "success")
    return redirect(url_for("ds_sua_chua"))


@app.route("/sua-chua/cap-nhat", methods=["POST"])
def cap_nhat_sua_chua():
    if not require_roles(["admin", "staff"]):
        return redirect(url_for("ds_sua_chua"))
    ds_sc = doc_json(config.REPAIRS_FILE)
    ma_sc = request.form["ma_sc"].strip()
    for sc in ds_sc:
        if sc["ma_sc"] == ma_sc:
            sc["tien_do"] = request.form["tien_do"].strip()
            sc["chi_phi"] = float(request.form.get("chi_phi") or sc["chi_phi"])
            sc["ngay_cap_nhat"] = datetime.now().strftime("%Y-%m-%d")
            break
    ghi_json(config.REPAIRS_FILE, ds_sc)
    flash(f"Đã cập nhật tiến độ sửa chữa {ma_sc}.", "success")
    return redirect(url_for("ds_sua_chua"))


# --- API & Xuất báo cáo ---
@app.route("/api/tong-quan")
def api_tong_quan():
    ds_kh = doc_json(config.CUSTOMERS_FILE)
    ds_sp = doc_json(config.PRODUCTS_FILE)
    ds_pbh = doc_json(config.WARRANTIES_FILE)
    ds_sc = doc_json(config.REPAIRS_FILE)
    return jsonify({
        "trang_thai": "ok",
        "thoi_gian": datetime.now().isoformat(),
        "thong_ke": BaoCaoService.thong_ke_tong_hop(ds_kh, ds_sp, ds_pbh, ds_sc),
    })


@app.route("/api/ty-gia")
def api_ty_gia():
    return jsonify(BaoCaoService.lay_ty_gia_tham_khao())


@app.route("/bao-cao/xuat-json")
def xuat_bao_cao_json():
    if not require_roles(["admin", "staff"]):
        return redirect(url_for("bang_dieu_khien"))
    bao_cao = BaoCaoService.tao_bao_cao_json(
        doc_json(config.CUSTOMERS_FILE),
        doc_json(config.PRODUCTS_FILE),
        doc_json(config.WARRANTIES_FILE),
        doc_json(config.TECHNICIANS_FILE),
        doc_json(config.REPAIRS_FILE),
    )
    res = make_response(json.dumps(bao_cao, ensure_ascii=False, indent=2))
    res.headers["Content-Type"] = "application/json; charset=utf-8"
    res.headers["Content-Disposition"] = "attachment; filename=bao_cao_bao_hanh.json"
    return res


@app.route("/bao-cao/xuat-csv")
def xuat_bao_cao_csv():
    if not require_roles(["admin", "staff"]):
        return redirect(url_for("bang_dieu_khien"))
    csv_text = BaoCaoService.tao_bao_cao_csv(doc_json(config.WARRANTIES_FILE))
    res = make_response("\ufeff" + csv_text)
    res.headers["Content-Type"] = "text/csv; charset=utf-8"
    res.headers["Content-Disposition"] = "attachment; filename=bao_cao_bao_hanh.csv"
    return res


if __name__ == "__main__":
    app.run(debug=config.DEBUG)
