"""Uji skema database: tabel terbentuk dan data ganda ditolak."""

import sqlite3

import pytest

from core.db import get_connection, init_db

TABEL_PRD_16 = {
    "users",
    "login_attempts",
    "products",
    "sales",
    "model_runs",
    "predictions",
    "production_plans",
}


@pytest.fixture
def conn(tmp_path):
    """Koneksi ke database sementara yang sudah berisi skema."""
    db_path = tmp_path / "uji.db"
    init_db(db_path)
    koneksi = get_connection(db_path)
    yield koneksi
    koneksi.close()


def tambah_user(conn, username="manajer", role="manajer"):
    return conn.execute(
        "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
        (username, "hash-dummy", role),
    ).lastrowid


def tambah_produk(conn, nama="Alcapone", harga=10000, aktif=1):
    return conn.execute(
        "INSERT INTO products (nama, harga, aktif) VALUES (?, ?, ?)",
        (nama, harga, aktif),
    ).lastrowid


def tambah_penjualan(conn, product_id, user_id, tanggal="2026-12-01"):
    return conn.execute(
        """
        INSERT INTO sales (
            product_id, user_id, tanggal, terjual, sisa, stok_habis, promo, libur
        ) VALUES (?, ?, ?, 50, 5, 0, 0, 0)
        """,
        (product_id, user_id, tanggal),
    ).lastrowid


# --- Tabel dan foreign key (PRD bagian 16) ---

def test_prd16_semua_tabel_terbentuk(conn):
    baris = conn.execute(
        "SELECT name FROM sqlite_master WHERE type = 'table' "
        "AND name NOT LIKE 'sqlite_%'"
    ).fetchall()
    nama_tabel = {r["name"] for r in baris}
    assert nama_tabel == TABEL_PRD_16


def test_init_db_dua_kali_tidak_gagal(tmp_path):
    db_path = tmp_path / "uji.db"
    init_db(db_path)
    init_db(db_path)
    conn = get_connection(db_path)
    try:
        jumlah = conn.execute(
            "SELECT COUNT(*) FROM sqlite_master "
            "WHERE type = 'table' AND name NOT LIKE 'sqlite_%'"
        ).fetchone()[0]
    finally:
        conn.close()
    assert jumlah == 7


def test_prd16_foreign_key_aktif_dan_menolak_relasi_salah(conn):
    assert conn.execute("PRAGMA foreign_keys").fetchone()[0] == 1
    user_id = tambah_user(conn)
    with pytest.raises(sqlite3.IntegrityError):
        tambah_penjualan(conn, product_id=999, user_id=user_id)


# --- Aturan unik: data ganda harus ditolak ---

def test_prd16_username_unik_ditolak(conn):
    tambah_user(conn, username="manajer")
    with pytest.raises(sqlite3.IntegrityError):
        tambah_user(conn, username="manajer", role="staf")
    jumlah = conn.execute(
        "SELECT COUNT(*) FROM users WHERE username = ?", ("manajer",)
    ).fetchone()[0]
    assert jumlah == 1


def test_prd16_login_attempts_unik_per_jendela(conn):
    conn.execute(
        "INSERT INTO login_attempts (username, gagal, mulai_jendela) "
        "VALUES (?, ?, ?)",
        ("manajer", 1, "2026-12-23 08:00:00"),
    )
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute(
            "INSERT INTO login_attempts (username, gagal, mulai_jendela) "
            "VALUES (?, ?, ?)",
            ("manajer", 2, "2026-12-23 08:00:00"),
        )


def test_vr02_nama_varian_unik_tanpa_beda_huruf_besar_kecil(conn):
    tambah_produk(conn, nama="Alcapone")
    with pytest.raises(sqlite3.IntegrityError):
        tambah_produk(conn, nama="alcapone")
    with pytest.raises(sqlite3.IntegrityError):
        tambah_produk(conn, nama="ALCAPONE")
    jumlah = conn.execute("SELECT COUNT(*) FROM products").fetchone()[0]
    assert jumlah == 1


def test_pj03_satu_catatan_per_varian_per_tanggal(conn):
    user_id = tambah_user(conn)
    product_id = tambah_produk(conn)
    tambah_penjualan(conn, product_id, user_id, "2026-12-01")
    with pytest.raises(sqlite3.IntegrityError):
        tambah_penjualan(conn, product_id, user_id, "2026-12-01")


def test_prd16_rencana_unik_per_varian_tanggal(conn):
    product_id = tambah_produk(conn)
    conn.execute(
        "INSERT INTO production_plans (product_id, tanggal, rekomendasi) "
        "VALUES (?, ?, ?)",
        (product_id, "2026-12-24", 66),
    )
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute(
            "INSERT INTO production_plans (product_id, tanggal, rekomendasi) "
            "VALUES (?, ?, ?)",
            (product_id, "2026-12-24", 70),
        )


# --- Constraint tambahan dari aturan PRD ---

def test_vr02_harga_harus_lebih_dari_nol(conn):
    with pytest.raises(sqlite3.IntegrityError):
        tambah_produk(conn, harga=0)
    with pytest.raises(sqlite3.IntegrityError):
        tambah_produk(conn, harga=-5000)


def test_pj04_stok_habis_maka_sisa_harus_nol(conn):
    user_id = tambah_user(conn)
    product_id = tambah_produk(conn)
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute(
            """
            INSERT INTO sales (
                product_id, user_id, tanggal, terjual, sisa,
                stok_habis, promo, libur
            ) VALUES (?, ?, ?, 50, 3, 1, 0, 0)
            """,
            (product_id, user_id, "2026-12-01"),
        )
    # Stok habis dengan sisa 0 harus diterima.
    conn.execute(
        """
        INSERT INTO sales (
            product_id, user_id, tanggal, terjual, sisa,
            stok_habis, promo, libur
        ) VALUES (?, ?, ?, 50, 0, 1, 0, 0)
        """,
        (product_id, user_id, "2026-12-01"),
    )


def test_pj02_terjual_dan_sisa_tidak_boleh_negatif(conn):
    user_id = tambah_user(conn)
    product_id = tambah_produk(conn)
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute(
            """
            INSERT INTO sales (
                product_id, user_id, tanggal, terjual, sisa,
                stok_habis, promo, libur
            ) VALUES (?, ?, ?, -1, 0, 1, 0, 0)
            """,
            (product_id, user_id, "2026-12-01"),
        )
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute(
            """
            INSERT INTO sales (
                product_id, user_id, tanggal, terjual, sisa,
                stok_habis, promo, libur
            ) VALUES (?, ?, ?, 10, -2, 0, 0, 0)
            """,
            (product_id, user_id, "2026-12-01"),
        )
