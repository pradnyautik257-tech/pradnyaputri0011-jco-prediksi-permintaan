"""Koneksi dan skema database SQLite (PRD bagian 16)."""

import sqlite3
from pathlib import Path

from core.config import DB_PATH

# Skema tujuh tabel sesuai PRD bagian 16.
# Aturan unik:
# - users.username unik
# - login_attempts: satu baris per (username, mulai_jendela)
# - products.nama unik tanpa membedakan huruf besar/kecil (VR-02)
# - sales: unik (product_id, tanggal) (PJ-03)
# - production_plans: unik (product_id, tanggal)
SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY,
    username TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('staf', 'manajer'))
);

CREATE TABLE IF NOT EXISTS login_attempts (
    username TEXT NOT NULL,
    gagal INTEGER NOT NULL DEFAULT 0 CHECK (gagal >= 0),
    mulai_jendela TEXT NOT NULL,
    PRIMARY KEY (username, mulai_jendela)
);

CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY,
    nama TEXT NOT NULL COLLATE NOCASE UNIQUE,
    kategori TEXT NOT NULL DEFAULT 'Donat',
    harga INTEGER NOT NULL CHECK (harga > 0),
    aktif INTEGER NOT NULL DEFAULT 1 CHECK (aktif IN (0, 1))
);

CREATE TABLE IF NOT EXISTS sales (
    id INTEGER PRIMARY KEY,
    product_id INTEGER NOT NULL REFERENCES products(id),
    user_id INTEGER NOT NULL REFERENCES users(id),
    tanggal TEXT NOT NULL CHECK (
        tanggal GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]'
    ),
    terjual INTEGER NOT NULL CHECK (terjual >= 0),
    sisa INTEGER NOT NULL CHECK (sisa >= 0),
    stok_habis INTEGER NOT NULL CHECK (stok_habis IN (0, 1)),
    promo INTEGER NOT NULL CHECK (promo IN (0, 1)),
    libur INTEGER NOT NULL CHECK (libur IN (0, 1)),
    UNIQUE (product_id, tanggal),
    CHECK (stok_habis = 0 OR sisa = 0)
);

CREATE TABLE IF NOT EXISTS model_runs (
    id INTEGER PRIMARY KEY,
    dilatih_pada TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    mae_model REAL NOT NULL CHECK (mae_model >= 0),
    mae_baseline REAL NOT NULL CHECK (mae_baseline >= 0)
);

CREATE TABLE IF NOT EXISTS predictions (
    id INTEGER PRIMARY KEY,
    run_id INTEGER REFERENCES model_runs(id),
    product_id INTEGER NOT NULL REFERENCES products(id),
    tanggal TEXT NOT NULL CHECK (
        tanggal GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]'
    ),
    promo INTEGER NOT NULL CHECK (promo IN (0, 1)),
    libur INTEGER NOT NULL CHECK (libur IN (0, 1)),
    prediksi REAL NOT NULL CHECK (prediksi >= 0)
);

CREATE TABLE IF NOT EXISTS production_plans (
    id INTEGER PRIMARY KEY,
    prediction_id INTEGER REFERENCES predictions(id),
    product_id INTEGER NOT NULL REFERENCES products(id),
    tanggal TEXT NOT NULL CHECK (
        tanggal GLOB '[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]'
    ),
    rekomendasi INTEGER NOT NULL CHECK (rekomendasi >= 0),
    jumlah_disetujui INTEGER CHECK (
        jumlah_disetujui IS NULL OR jumlah_disetujui >= 0
    ),
    status TEXT NOT NULL DEFAULT 'draf' CHECK (status IN ('draf', 'disetujui')),
    alasan TEXT,
    approved_by INTEGER REFERENCES users(id),
    approved_at TEXT,
    UNIQUE (product_id, tanggal),
    CHECK (
        (status = 'draf' AND approved_by IS NULL AND approved_at IS NULL)
        OR (
            status = 'disetujui'
            AND jumlah_disetujui IS NOT NULL
            AND approved_by IS NOT NULL
            AND approved_at IS NOT NULL
        )
    )
);
"""


def get_connection(db_path: str | Path | None = None) -> sqlite3.Connection:
    """Buka koneksi SQLite dengan foreign key aktif."""
    path = Path(db_path) if db_path is not None else DB_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(db_path: str | Path | None = None) -> None:
    """Buat semua tabel bila belum ada dan migrasi kolom kategori produk."""
    conn = get_connection(db_path)
    try:
        conn.executescript(SCHEMA)
        kolom_produk = {
            baris["name"] for baris in conn.execute("PRAGMA table_info(products)")
        }
        # Database lama belum punya kolom kategori: tambahkan dengan aman.
        if "kategori" not in kolom_produk:
            conn.execute(
                "ALTER TABLE products ADD COLUMN kategori "
                "TEXT NOT NULL DEFAULT 'Donat'"
            )
        conn.commit()
    finally:
        conn.close()
