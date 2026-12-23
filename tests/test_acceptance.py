"""Uji kriteria penerimaan PRD bagian 19 yang belum memiliki uji khusus."""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_ak03_staf_membuka_prediksi_ditolak():
    """PRD bagian 19: Staf membuka prediksi -> ditolak."""
    from streamlit.testing.v1 import AppTest

    kode = (
        "from pages_app import prediksi\n"
        "prediksi.tampilkan({'id': 2, 'username': 'staf', 'role': 'staf'})\n"
    )
    at = AppTest.from_string(kode, default_timeout=10).run()
    assert len(at.exception) == 0
    assert len(at.error) == 1
    assert at.error[0].value.startswith("Akses ditolak.")
    assert len(at.subheader) == 0


def test_nf03_data_tetap_ada_setelah_aplikasi_dimulai_ulang(tmp_path):
    """PRD bagian 19: mulai ulang aplikasi -> data tetap ada (NF-03).

    Data ditulis pada satu proses Python yang berakhir, lalu dibaca oleh
    proses Python baru dari file SQLite yang sama.
    """
    db_path = tmp_path / "persisten.db"

    kode_tulis = f"""
import sys
sys.path.insert(0, {str(ROOT)!r})
from core.db import get_connection, init_db

init_db({str(db_path)!r})
conn = get_connection({str(db_path)!r})
with conn:
    conn.execute(
        "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
        ("manajer", "hash-dummy", "manajer"),
    )
    conn.execute(
        "INSERT INTO products (nama, harga, aktif) VALUES (?, ?, 1)",
        ("Alcapone", 10000),
    )
    conn.execute(
        "INSERT INTO sales (product_id, user_id, tanggal, terjual, sisa, "
        "stok_habis, promo, libur) VALUES (1, 1, '2026-12-20', 40, 2, 0, 0, 0)"
    )
conn.close()
"""
    tulis = subprocess.run(
        [sys.executable, "-c", kode_tulis],
        capture_output=True,
        text=True,
    )
    assert tulis.returncode == 0, tulis.stderr
    assert db_path.exists()

    kode_baca = f"""
import sys
sys.path.insert(0, {str(ROOT)!r})
from core.db import get_connection, init_db

init_db({str(db_path)!r})
conn = get_connection({str(db_path)!r})
jumlah_sales = conn.execute("SELECT COUNT(*) FROM sales").fetchone()[0]
jumlah_users = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
jumlah_products = conn.execute("SELECT COUNT(*) FROM products").fetchone()[0]
nama = conn.execute("SELECT nama FROM products").fetchone()[0]
conn.close()
assert jumlah_sales == 1, jumlah_sales
assert jumlah_users == 1, jumlah_users
assert jumlah_products == 1, jumlah_products
assert nama == "Alcapone", nama
"""
    baca = subprocess.run(
        [sys.executable, "-c", kode_baca],
        capture_output=True,
        text=True,
    )
    assert baca.returncode == 0, baca.stderr
