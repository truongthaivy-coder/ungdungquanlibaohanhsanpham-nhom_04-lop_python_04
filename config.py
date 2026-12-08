import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
SECRET_KEY = "quan-ly-bao-hanh-secret-key"
DEBUG = True

USERS_FILE = os.path.join(DATA_DIR, "nguoi_dung.json")
CUSTOMERS_FILE = os.path.join(DATA_DIR, "khach_hang.json")
PRODUCTS_FILE = os.path.join(DATA_DIR, "san_pham.json")
WARRANTIES_FILE = os.path.join(DATA_DIR, "phieu_bao_hanh.json")
TECHNICIANS_FILE = os.path.join(DATA_DIR, "ky_thuat_vien.json")
REPAIRS_FILE = os.path.join(DATA_DIR, "sua_chua.json")
