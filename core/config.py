"""Konfigurasi aplikasi: lokasi database, cadangan produksi, dan data dummy."""

import os
from pathlib import Path

from dotenv import load_dotenv

# Folder utama proyek (satu tingkat di atas folder core/)
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def _baca_db_path() -> Path:
    """Ambil DB_PATH dari .env; path relatif dihitung dari folder proyek."""
    nilai = os.getenv("DB_PATH", "data/jco_smartbake.db")
    path = Path(nilai)
    if not path.is_absolute():
        path = BASE_DIR / path
    return path


DB_PATH = _baca_db_path()

# Persentase cadangan produksi 5% (PRD bagian 11)
BACKUP_RATE = 0.05

# Ambang stok rendah untuk tampilan persediaan (bukan aturan PRD inti)
STOK_RENDAH = 10

# Parameter data dummy (PRD bagian 11)
DUMMY_OUTLETS = 1
DUMMY_PRODUCT_COUNT = 8
DUMMY_DAYS = 180
DUMMY_BASE_MIN = 30
DUMMY_BASE_MAX = 80
DUMMY_WEEKEND_BOOST = 0.30
DUMMY_HOLIDAY_BOOST = 0.25
DUMMY_PROMO_BOOST = 0.40
DUMMY_NOISE = 0.10
DUMMY_SEED = 42

# Daftar varian dummy: (nama, harga rupiah)
DUMMY_PRODUCTS = (
    ("Alcapone", 10000),
    ("Coklat Keju", 9500),
    ("Oreo", 10000),
    ("Tira Miss U", 9500),
    ("Avocado", 11000),
    ("Blueberry", 9500),
    ("Choco Cheese", 10500),
    ("Matcha", 11000),
)

# Peluang harian sebuah tanggal ditandai promo atau libur
DUMMY_PROMO_PROB = 0.15
DUMMY_HOLIDAY_PROB = 0.06

# Stok tersedia disimulasikan 98%-120% dari permintaan agar ada sisa
# dan ada hari stok habis (sisa 0).
DUMMY_STOCK_FACTOR_MIN = 0.98
DUMMY_STOCK_FACTOR_MAX = 1.20

# Password akun demo berasal dari .env, tidak ditulis di kode (SEC-03)
DEMO_MANAGER_PASSWORD = os.getenv("DEMO_MANAGER_PASSWORD", "")
DEMO_STAFF_PASSWORD = os.getenv("DEMO_STAFF_PASSWORD", "")
