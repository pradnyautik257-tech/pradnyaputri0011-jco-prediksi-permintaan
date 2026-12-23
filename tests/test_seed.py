"""Uji seed data dummy dan akun demo (PRD bagian 11, SEC-01, SEC-03)."""

from datetime import date

import bcrypt
import pytest

from core import config
from core.db import get_connection
from scripts import seed as seed_module

TANGGAL_ACUAN = date(2026, 12, 23)
TANGGAL_AWAL = "2026-06-26"
TANGGAL_AKHIR = "2026-12-22"


@pytest.fixture
def password_demo(monkeypatch):
    """Password demo untuk pengujian, tidak memakai isi .env asli."""
    monkeypatch.setattr(config, "DEMO_MANAGER_PASSWORD", "rahasia-manajer")
    monkeypatch.setattr(config, "DEMO_STAFF_PASSWORD", "rahasia-staf")


def test_prd11_seed_menghasilkan_8_varian_180_hari(password_demo, tmp_path):
    db_path = tmp_path / "seed.db"
    ringkasan = seed_module.seed(db_path=db_path, tanggal_acuan=TANGGAL_ACUAN)

    assert ringkasan["gerai"] == 1
    assert ringkasan["akun"] == 2
    assert ringkasan["varian"] == 8
    assert ringkasan["hari"] == 180
    assert ringkasan["tanggal_awal"] == TANGGAL_AWAL
    assert ringkasan["tanggal_akhir"] == TANGGAL_AKHIR
    assert ringkasan["baris_penjualan"] == 8 * 180
    assert ringkasan["baris_penjualan_baru"] == 8 * 180
    assert ringkasan["hari_promo"] > 0
    assert ringkasan["hari_libur"] > 0

    conn = get_connection(db_path)
    try:
        # Delapan varian aktif dengan harga > 0 (VR-01, VR-02).
        produk = conn.execute(
            "SELECT nama, harga, aktif FROM products ORDER BY nama"
        ).fetchall()
        assert len(produk) == 8
        assert all(baris["harga"] > 0 for baris in produk)
        assert all(baris["aktif"] == 1 for baris in produk)

        # Setiap varian punya tepat satu catatan per hari (PJ-03).
        per_varian = conn.execute(
            "SELECT product_id, COUNT(*) AS jumlah FROM sales GROUP BY product_id"
        ).fetchall()
        assert len(per_varian) == 8
        assert all(baris["jumlah"] == 180 for baris in per_varian)
        assert conn.execute(
            "SELECT COUNT(*) FROM ("
            "  SELECT product_id, tanggal FROM sales"
            "  GROUP BY product_id, tanggal HAVING COUNT(*) > 1"
            ")"
        ).fetchone()[0] == 0

        # Tidak ada tanggal masa depan; data berakhir kemarin.
        assert conn.execute("SELECT MAX(tanggal) FROM sales").fetchone()[0] == (
            TANGGAL_AKHIR
        )

        # Sisa dan stok habis konsisten (PJ-02, PJ-04).
        assert conn.execute(
            "SELECT COUNT(*) FROM sales WHERE terjual < 0 OR sisa < 0"
        ).fetchone()[0] == 0
        assert conn.execute(
            "SELECT COUNT(*) FROM sales WHERE stok_habis = 1 AND sisa <> 0"
        ).fetchone()[0] == 0
        assert conn.execute(
            "SELECT COUNT(*) FROM sales WHERE stok_habis = 0 AND sisa = 0"
        ).fetchone()[0] == 0
        assert conn.execute(
            "SELECT COUNT(*) FROM sales "
            "WHERE stok_habis NOT IN (0, 1) OR promo NOT IN (0, 1) "
            "OR libur NOT IN (0, 1)"
        ).fetchone()[0] == 0

        # Ada sisa dan ada stok habis, jadi simulasi tidak seragam.
        assert conn.execute(
            "SELECT COUNT(*) FROM sales WHERE sisa > 0"
        ).fetchone()[0] > 0
        assert conn.execute(
            "SELECT COUNT(*) FROM sales WHERE stok_habis = 1"
        ).fetchone()[0] > 0

        # Akun demo: peran benar dan password di-hash bcrypt (SEC-01).
        akun = {
            baris["username"]: baris
            for baris in conn.execute(
                "SELECT username, password_hash, role FROM users"
            ).fetchall()
        }
        assert set(akun) == {"manajer", "staf"}
        assert akun["manajer"]["role"] == "manajer"
        assert akun["staf"]["role"] == "staf"
        assert bcrypt.checkpw(
            b"rahasia-manajer", akun["manajer"]["password_hash"].encode("utf-8")
        )
        assert bcrypt.checkpw(
            b"rahasia-staf", akun["staf"]["password_hash"].encode("utf-8")
        )
        assert akun["manajer"]["password_hash"] != "rahasia-manajer"
        assert akun["staf"]["password_hash"] != "rahasia-staf"
    finally:
        conn.close()


def test_prd11_seed_ulang_tidak_menggandakan_data(password_demo, tmp_path):
    db_path = tmp_path / "seed.db"
    pertama = seed_module.seed(db_path=db_path, tanggal_acuan=TANGGAL_ACUAN)
    kedua = seed_module.seed(db_path=db_path, tanggal_acuan=TANGGAL_ACUAN)

    assert pertama["baris_penjualan_baru"] == 8 * 180
    assert kedua["baris_penjualan_baru"] == 0
    assert kedua["akun"] == 2
    assert kedua["varian"] == 8
    assert kedua["baris_penjualan"] == pertama["baris_penjualan"] == 8 * 180
    assert kedua["total_terjual"] == pertama["total_terjual"]
    assert kedua["total_sisa"] == pertama["total_sisa"]
    assert kedua["baris_stok_habis"] == pertama["baris_stok_habis"]

    conn = get_connection(db_path)
    try:
        assert conn.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 2
        assert conn.execute("SELECT COUNT(*) FROM products").fetchone()[0] == 8
        assert conn.execute("SELECT COUNT(*) FROM sales").fetchone()[0] == 8 * 180
    finally:
        conn.close()


def test_prd11_seed_acak_tetap_menghasilkan_data_sama(password_demo, tmp_path):
    db_a = tmp_path / "a.db"
    db_b = tmp_path / "b.db"
    seed_module.seed(db_path=db_a, tanggal_acuan=TANGGAL_ACUAN)
    seed_module.seed(db_path=db_b, tanggal_acuan=TANGGAL_ACUAN)

    sql = """
        SELECT p.nama, s.tanggal, s.terjual, s.sisa,
               s.stok_habis, s.promo, s.libur
        FROM sales s
        JOIN products p ON p.id = s.product_id
        ORDER BY p.nama, s.tanggal
    """

    def ambil_data(db_path):
        conn = get_connection(db_path)
        try:
            return [tuple(baris) for baris in conn.execute(sql).fetchall()]
        finally:
            conn.close()

    data_a = ambil_data(db_a)
    data_b = ambil_data(db_b)
    assert len(data_a) == 8 * 180
    assert data_a == data_b


@pytest.mark.parametrize(
    "atribut_kosong", ["DEMO_MANAGER_PASSWORD", "DEMO_STAFF_PASSWORD"]
)
def test_sec03_seed_tanpa_password_env_ditolak(
    monkeypatch, tmp_path, atribut_kosong
):
    monkeypatch.setattr(config, "DEMO_MANAGER_PASSWORD", "isi-manajer")
    monkeypatch.setattr(config, "DEMO_STAFF_PASSWORD", "isi-staf")
    monkeypatch.setattr(config, atribut_kosong, "")

    db_path = tmp_path / "seed.db"
    with pytest.raises(ValueError, match="DEMO_MANAGER_PASSWORD"):
        seed_module.seed(db_path=db_path, tanggal_acuan=TANGGAL_ACUAN)
    assert not db_path.exists()
