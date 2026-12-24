"""Isi data simulasi sekali saja, hanya bila tabel penjualan masih kosong."""

import math
import random
from datetime import date, timedelta

from core.db import get_connection

# Nama varian: (rata-rata permintaan hari biasa). Harga hanya simulasi.
VARIAN = {
    "Alcapone": 75, "Cocolatte": 60, "Oreo": 68, "Meisis": 80,
    "Choco Hazelnut": 50, "Why Nut": 35, "Tiramisu": 55,
    "J.Cool Green Tea": 30,
}
HARGA_SIMULASI = 10000
JUMLAH_HARI = 180


def isi_data_dummy(db_path=None) -> None:
    conn = get_connection(db_path)
    try:
        with conn:  # commit otomatis
            conn.execute("BEGIN IMMEDIATE")  # cegah pengisian ganda
            if conn.execute("SELECT 1 FROM sales LIMIT 1").fetchone():
                return
            user = conn.execute(
                "SELECT id FROM users WHERE role = 'manajer' LIMIT 1"
            ).fetchone()
            if user is None:
                return

            acak = random.Random(42)
            akhir = date.today() - timedelta(days=1)
            promo_hari = {
                i: int(acak.random() < 0.12) for i in range(JUMLAH_HARI)
            }
            for nama, dasar in VARIAN.items():
                conn.execute(
                    "INSERT OR IGNORE INTO products (nama, harga) VALUES (?, ?)",
                    (nama, HARGA_SIMULASI),
                )
                produk = conn.execute(
                    "SELECT id FROM products WHERE nama = ?", (nama,)
                ).fetchone()
                for i in range(JUMLAH_HARI):
                    hari = akhir - timedelta(days=i)
                    promo = promo_hari[i]
                    libur = int((hari.month, hari.day) in {(8, 17), (12, 25)})
                    rata = dasar
                    rata *= 1.3 if hari.weekday() >= 5 else 1
                    rata *= 1.4 if promo else 1
                    rata *= 1.25 if libur else 1
                    dibuat = math.ceil(rata * 1.05)
                    terjual = min(dibuat, round(rata * acak.uniform(0.9, 1.1)))
                    sisa = dibuat - terjual
                    conn.execute(
                        "INSERT INTO sales (product_id, user_id, tanggal, "
                        "terjual, sisa, stok_habis, promo, libur) "
                        "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                        (produk["id"], user["id"], hari.isoformat(), terjual,
                         sisa, int(sisa == 0), promo, libur),
                    )
    finally:
        conn.close()
