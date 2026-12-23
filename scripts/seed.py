"""Isi database dengan data dummy dan akun demo (PRD bagian 11).

Jalankan dari folder proyek: python scripts/seed.py
Skrip aman dijalankan ulang: akun dan varian tidak digandakan, penjualan
yang sudah ada pada (product_id, tanggal) yang sama tidak ditimpa.
"""

import random
import sys
from datetime import date, timedelta
from pathlib import Path

import bcrypt

# Agar `python scripts/seed.py` dapat menemukan paket core dari folder proyek.
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from core import config
from core.db import get_connection, init_db

USERNAME_MANAJER = "manajer"
USERNAME_STAF = "staf"


def hash_password(password: str) -> str:
    """Hash password dengan bcrypt (SEC-01)."""
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def _pastikan_password_demo() -> None:
    """Password akun demo wajib berasal dari .env (SEC-03)."""
    if not config.DEMO_MANAGER_PASSWORD or not config.DEMO_STAFF_PASSWORD:
        raise ValueError(
            "DEMO_MANAGER_PASSWORD dan DEMO_STAFF_PASSWORD wajib diisi di .env"
        )


def _simpan_akun(conn, username: str, password: str, role: str) -> int:
    """Buat akun demo; bila sudah ada, perbarui hash dan perannya."""
    password_hash = hash_password(password)
    conn.execute(
        """
        INSERT INTO users (username, password_hash, role)
        VALUES (?, ?, ?)
        ON CONFLICT(username) DO UPDATE SET
            password_hash = excluded.password_hash,
            role = excluded.role
        """,
        (username, password_hash, role),
    )
    baris = conn.execute(
        "SELECT id FROM users WHERE username = ?", (username,)
    ).fetchone()
    return baris["id"]


def _simpan_produk(conn) -> dict[str, int]:
    """Tambahkan varian dummy yang belum ada, lalu kembalikan nama -> id."""
    ids: dict[str, int] = {}
    for nama, harga in config.DUMMY_PRODUCTS:
        baris = conn.execute(
            "SELECT id FROM products WHERE nama = ?", (nama,)
        ).fetchone()
        if baris is None:
            conn.execute(
                "INSERT INTO products (nama, harga, aktif) VALUES (?, ?, 1)",
                (nama, harga),
            )
            baris = conn.execute(
                "SELECT id FROM products WHERE nama = ?", (nama,)
            ).fetchone()
        ids[nama] = baris["id"]
    return ids


def _faktor_hari(tanggal: date, promo: int, libur: int) -> float:
    """Faktor pengali dari akhir pekan, libur, dan promo (PRD bagian 11)."""
    faktor = 1.0
    if tanggal.weekday() >= 5:  # Sabtu atau Minggu
        faktor *= 1 + config.DUMMY_WEEKEND_BOOST
    if libur:
        faktor *= 1 + config.DUMMY_HOLIDAY_BOOST
    if promo:
        faktor *= 1 + config.DUMMY_PROMO_BOOST
    return faktor


def _hitung_permintaan(
    rng: random.Random, basis: int, tanggal: date, promo: int, libur: int
) -> int:
    """Permintaan harian satu varian: basis x faktor hari x acak +-10%."""
    acak = rng.uniform(1 - config.DUMMY_NOISE, 1 + config.DUMMY_NOISE)
    return max(0, round(basis * _faktor_hari(tanggal, promo, libur) * acak))


def _buat_penjualan(
    conn,
    produk_ids: dict[str, int],
    user_id: int,
    rng: random.Random,
    tanggal_awal: date,
    tanggal_akhir: date,
) -> int:
    """Buat penjualan harian semua varian; kembalikan jumlah baris baru."""
    basis = {
        nama: rng.randint(config.DUMMY_BASE_MIN, config.DUMMY_BASE_MAX)
        for nama in produk_ids
    }
    jumlah_baru = 0
    tanggal = tanggal_awal
    while tanggal <= tanggal_akhir:
        promo = 1 if rng.random() < config.DUMMY_PROMO_PROB else 0
        libur = 1 if rng.random() < config.DUMMY_HOLIDAY_PROB else 0
        for nama, product_id in produk_ids.items():
            permintaan = _hitung_permintaan(
                rng, basis[nama], tanggal, promo, libur
            )
            faktor_stok = rng.uniform(
                config.DUMMY_STOCK_FACTOR_MIN, config.DUMMY_STOCK_FACTOR_MAX
            )
            stok = round(permintaan * faktor_stok)
            terjual = min(permintaan, stok)
            sisa = stok - terjual
            # Stok habis tepat ketika tidak ada sisa (PJ-04).
            stok_habis = 1 if sisa == 0 else 0
            hasil = conn.execute(
                """
                INSERT INTO sales (
                    product_id, user_id, tanggal, terjual, sisa,
                    stok_habis, promo, libur
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(product_id, tanggal) DO NOTHING
                """,
                (
                    product_id,
                    user_id,
                    tanggal.isoformat(),
                    terjual,
                    sisa,
                    stok_habis,
                    promo,
                    libur,
                ),
            )
            jumlah_baru += hasil.rowcount
        tanggal += timedelta(days=1)
    return jumlah_baru


def _ringkasan(conn, jumlah_baru: int) -> dict:
    """Hitung ringkasan isi database setelah seed."""
    satu = lambda sql: conn.execute(sql).fetchone()[0]  # noqa: E731
    ringkasan = {
        "gerai": config.DUMMY_OUTLETS,
        "akun": satu("SELECT COUNT(*) FROM users"),
        "varian": satu("SELECT COUNT(*) FROM products WHERE aktif = 1"),
        "tanggal_awal": satu("SELECT MIN(tanggal) FROM sales"),
        "tanggal_akhir": satu("SELECT MAX(tanggal) FROM sales"),
        "hari": satu("SELECT COUNT(DISTINCT tanggal) FROM sales"),
        "baris_penjualan": satu("SELECT COUNT(*) FROM sales"),
        "baris_penjualan_baru": jumlah_baru,
        "total_terjual": satu("SELECT COALESCE(SUM(terjual), 0) FROM sales"),
        "total_sisa": satu("SELECT COALESCE(SUM(sisa), 0) FROM sales"),
        "baris_stok_habis": satu(
            "SELECT COUNT(*) FROM sales WHERE stok_habis = 1"
        ),
        "hari_promo": satu("SELECT COUNT(DISTINCT tanggal) FROM sales WHERE promo = 1"),
        "hari_libur": satu("SELECT COUNT(DISTINCT tanggal) FROM sales WHERE libur = 1"),
    }
    return ringkasan


def seed(db_path=None, tanggal_acuan: date | None = None) -> dict:
    """Isi data dummy; tanggal_acuan default hari ini, data berakhir kemarin."""
    _pastikan_password_demo()
    acuan = tanggal_acuan or date.today()
    tanggal_akhir = acuan - timedelta(days=1)
    tanggal_awal = tanggal_akhir - timedelta(days=config.DUMMY_DAYS - 1)

    init_db(db_path)
    conn = get_connection(db_path)
    try:
        with conn:
            _simpan_akun(
                conn, USERNAME_MANAJER, config.DEMO_MANAGER_PASSWORD, "manajer"
            )
            staf_id = _simpan_akun(
                conn, USERNAME_STAF, config.DEMO_STAFF_PASSWORD, "staf"
            )
            produk_ids = _simpan_produk(conn)
            rng = random.Random(config.DUMMY_SEED)
            jumlah_baru = _buat_penjualan(
                conn, produk_ids, staf_id, rng, tanggal_awal, tanggal_akhir
            )
        return _ringkasan(conn, jumlah_baru)
    finally:
        conn.close()


def main() -> None:
    try:
        ringkasan = seed()
    except ValueError as error:
        print(f"Gagal: {error}")
        raise SystemExit(1)

    print("Seed selesai. Ringkasan data:")
    print(f"- Gerai (simulasi): {ringkasan['gerai']}")
    print(f"- Akun: {ringkasan['akun']} (manajer, staf)")
    print(f"- Varian aktif: {ringkasan['varian']}")
    print(
        f"- Rentang tanggal: {ringkasan['tanggal_awal']} s.d. "
        f"{ringkasan['tanggal_akhir']} ({ringkasan['hari']} hari)"
    )
    print(
        f"- Baris penjualan: {ringkasan['baris_penjualan']} "
        f"(baru: {ringkasan['baris_penjualan_baru']})"
    )
    print(f"- Total terjual: {ringkasan['total_terjual']}")
    print(f"- Total sisa: {ringkasan['total_sisa']}")
    print(f"- Baris stok habis: {ringkasan['baris_stok_habis']}")
    print(f"- Hari promo: {ringkasan['hari_promo']}")
    print(f"- Hari libur: {ringkasan['hari_libur']}")


if __name__ == "__main__":
    main()
