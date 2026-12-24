"""Uji fitur pendukung redesign: kategori, stok, rekomendasi, laporan."""

import sqlite3
from datetime import date, timedelta

import pytest
from streamlit.testing.v1 import AppTest

from core import config
from core.db import get_connection, init_db
from core.model import predict
from core.plans import (
    ambil_prediksi_terbaru_tanggal,
    ambil_rencana_tanggal,
    hitung_rekomendasi,
    setujui_prediksi,
)
from core.sales import (
    ambil_riwayat_penjualan,
    daftar_varian,
    tambah_varian,
    ubah_varian,
)
from core.stock import (
    STATUS_AMAN,
    STATUS_RENDAH,
    ambil_riwayat_stok,
    ambil_stok_terakhir,
    ringkasan_stok,
)
from pages_app.dashboard import (
    ambil_rekomendasi_terbaru,
    hitung_total_penjualan,
    permintaan_tertinggi,
)

MANAJER = {"id": 1, "username": "manajer", "role": "manajer"}
STAF = {"id": 2, "username": "staf", "role": "staf"}


def _buat_db_dasar(db_path, produk=("Alcapone", "Oreo"), hari=3):
    init_db(db_path)
    conn = get_connection(db_path)
    try:
        with conn:
            conn.execute(
                "INSERT INTO users (username, password_hash, role) "
                "VALUES ('manajer', 'hash-dummy', 'manajer')"
            )
            conn.execute(
                "INSERT INTO users (username, password_hash, role) "
                "VALUES ('staf', 'hash-dummy', 'staf')"
            )
            for nama in produk:
                conn.execute(
                    "INSERT INTO products (nama, harga, aktif) "
                    "VALUES (?, 10000, 1)",
                    (nama,),
                )
            kemarin = date.today() - timedelta(days=1)
            for product_id in range(1, len(produk) + 1):
                if produk[product_id - 1] == "Tanpa Riwayat":
                    continue
                for i in range(hari):
                    tanggal = kemarin - timedelta(days=hari - 1 - i)
                    conn.execute(
                        """
                        INSERT INTO sales (
                            product_id, user_id, tanggal, terjual, sisa,
                            stok_habis, promo, libur
                        ) VALUES (?, 2, ?, ?, ?, 0, 0, 0)
                        """,
                        (
                            product_id,
                            tanggal.isoformat(),
                            40 + i,
                            (10 + i) if product_id == 1 else 3,
                        ),
                    )
    finally:
        conn.close()


def _patch_db(monkeypatch, db_path):
    monkeypatch.setattr(config, "DB_PATH", db_path)
    import core.db as db_module

    monkeypatch.setattr(db_module, "DB_PATH", db_path)


def test_migrasi_kategori_untuk_database_lama(tmp_path):
    db_path = tmp_path / "lama.db"
    conn = sqlite3.connect(db_path)
    conn.execute(
        "CREATE TABLE products ("
        "id INTEGER PRIMARY KEY, "
        "nama TEXT NOT NULL COLLATE NOCASE UNIQUE, "
        "harga INTEGER NOT NULL CHECK (harga > 0), "
        "aktif INTEGER NOT NULL DEFAULT 1 CHECK (aktif IN (0, 1)))"
    )
    conn.execute(
        "INSERT INTO products (nama, harga, aktif) VALUES ('Alcapone', 10000, 1)"
    )
    conn.commit()
    conn.close()

    init_db(db_path)
    conn = get_connection(db_path)
    try:
        kolom = {
            baris["name"]
            for baris in conn.execute("PRAGMA table_info(products)")
        }
        kategori = conn.execute(
            "SELECT kategori FROM products WHERE nama = 'Alcapone'"
        ).fetchone()["kategori"]
    finally:
        conn.close()
    assert "kategori" in kolom
    assert kategori == "Donat"


def test_tambah_dan_ubah_varian_dengan_kategori(tmp_path):
    db_path = tmp_path / "kategori.db"
    init_db(db_path)
    produk_id = tambah_varian(
        "Paket Hemat", 50000, db_path=db_path, kategori="Paket"
    )
    produk = {v["id"]: v for v in daftar_varian(db_path=db_path)}
    assert produk[produk_id]["kategori"] == "Paket"

    ubah_varian(
        produk_id,
        "Paket Spesial",
        55000,
        db_path=db_path,
        kategori="Bundling",
    )
    produk = {v["id"]: v for v in daftar_varian(db_path=db_path)}
    assert produk[produk_id]["nama"] == "Paket Spesial"
    assert produk[produk_id]["kategori"] == "Bundling"
    assert produk[produk_id]["harga"] == 55000

    with pytest.raises(ValueError, match="Kategori varian wajib diisi"):
        tambah_varian("Tanpa Kategori", 10000, db_path=db_path, kategori="   ")


def test_stok_terakhir_dari_sisa_penjualan_dan_ringkasan(tmp_path):
    db_path = tmp_path / "stok.db"
    _buat_db_dasar(db_path, produk=("Alcapone", "Oreo", "Tanpa Riwayat"), hari=3)
    conn = get_connection(db_path)
    try:
        with conn:
            # Produk ke-3 belum punya penjualan; produk ke-4 nonaktif.
            conn.execute(
                "INSERT INTO products (nama, harga, aktif) "
                "VALUES ('Nonaktif', 10000, 0)"
            )
    finally:
        conn.close()

    stok = {baris["nama"]: baris for baris in ambil_stok_terakhir(db_path=db_path)}
    assert set(stok) == {"Alcapone", "Oreo", "Tanpa Riwayat"}
    # Alcapone sisa terakhir 12 (aman), Oreo 3 (rendah), Tanpa 0 (rendah).
    assert stok["Alcapone"]["stok_tersedia"] == 12
    assert stok["Alcapone"]["status_stok"] == STATUS_AMAN
    assert stok["Oreo"]["stok_tersedia"] == 3
    assert stok["Oreo"]["status_stok"] == STATUS_RENDAH
    assert stok["Tanpa Riwayat"]["stok_tersedia"] == 0
    assert stok["Tanpa Riwayat"]["status_stok"] == STATUS_RENDAH

    ringkasan = ringkasan_stok(db_path=db_path)
    assert ringkasan == {
        "total_stok": 15,
        "jumlah_varian": 3,
        "jumlah_rendah": 2,
    }

    riwayat = ambil_riwayat_stok(db_path=db_path, product_id=1, batas=2)
    assert len(riwayat) == 2
    assert riwayat[0]["tanggal"] > riwayat[1]["tanggal"]
    assert riwayat[0]["sisa"] == 12


def test_helper_baru_dashboard_dan_rekomendasi(tmp_path):
    db_path = tmp_path / "dashboard_baru.db"
    _buat_db_dasar(db_path, produk=("Alcapone", "Oreo"), hari=3)
    conn = get_connection(db_path)
    try:
        with conn:
            conn.execute(
                "INSERT INTO model_runs (mae_model, mae_baseline) VALUES (1, 2)"
            )
            today = date.today().isoformat()
            for product_id, prediksi in ((1, 62.4), (2, 20.0)):
                conn.execute(
                    "INSERT INTO predictions (run_id, product_id, tanggal, "
                    "promo, libur, prediksi) VALUES (1, ?, ?, 0, 0, ?)",
                    (product_id, today, prediksi),
                )
    finally:
        conn.close()

    rows = [
        {"varian": "Alcapone", "terjual": 10, "harga": 10000},
        {"varian": "Oreo", "terjual": 4, "harga": 9500},
        {"varian": "Alcapone", "terjual": 5, "harga": 10000},
    ]
    assert hitung_total_penjualan(rows) == 188000
    peringkat = permintaan_tertinggi(rows)
    assert peringkat[0] == {
        "peringkat": 1,
        "varian": "Alcapone",
        "total_terjual": 15,
    }
    assert peringkat[1]["varian"] == "Oreo"

    rekomendasi = ambil_rekomendasi_terbaru(db_path=db_path)
    assert rekomendasi["tanggal"] == date.today().isoformat()
    assert rekomendasi["total_rekomendasi"] == 66 + 21
    assert rekomendasi["jumlah_varian"] == 2

    kosong = tmp_path / "kosong.db"
    init_db(kosong)
    assert ambil_rekomendasi_terbaru(db_path=kosong) == {
        "tanggal": None,
        "total_rekomendasi": 0,
        "jumlah_varian": 0,
    }


def test_halaman_persediaan_stok_menampilkan_status_teks(tmp_path, monkeypatch):
    db_path = tmp_path / "ui_stok.db"
    _buat_db_dasar(db_path, produk=("Alcapone", "Oreo"), hari=3)
    _patch_db(monkeypatch, db_path)

    kode = (
        "from pages_app import persediaan_stok\n"
        f"persediaan_stok.tampilkan({MANAJER!r})\n"
    )
    at = AppTest.from_string(kode, default_timeout=10).run()
    assert len(at.exception) == 0
    assert at.subheader[0].value == "Persediaan Stok"
    metrik = {m.label: m.value for m in at.metric}
    assert metrik["Total stok tersedia"] == "15"
    assert metrik["Varian stok rendah"] == "1 varian"
    assert any("berstok rendah" in w.value for w in at.warning)

    tabel = at.dataframe[0].value
    assert set(tabel["Status Persediaan"]) == {
        "⚠ Stok rendah",
        "✓ Stok aman",
    }
    assert len(at.dataframe) >= 2  # daftar stok + riwayat stok


def test_halaman_laporan_menampilkan_unduhan(tmp_path, monkeypatch):
    db_path = tmp_path / "ui_laporan.db"
    _buat_db_dasar(db_path, produk=("Alcapone", "Oreo"), hari=3)
    _patch_db(monkeypatch, db_path)

    kode = (
        "from pages_app import laporan\n"
        f"laporan.tampilkan({MANAJER!r})\n"
    )
    at = AppTest.from_string(kode, default_timeout=10).run()
    assert len(at.exception) == 0
    assert at.subheader[0].value == "Laporan"
    assert len(at.tabs) == 4
    assert len(at.get("vega_lite_chart")) >= 1
    kunci_unduh = {tombol.key for tombol in at.get("download_button")}
    assert "unduh_laporan_penjualan" in kunci_unduh
    assert "unduh_laporan_stok" in kunci_unduh


def test_rekomendasi_produksi_menyetujui_prediksi_terbaru(tmp_path, monkeypatch):
    db_path = tmp_path / "ui_rekomendasi.db"
    _buat_db_dasar(db_path, produk=("Alcapone", "Oreo"), hari=60)
    _patch_db(monkeypatch, db_path)
    hasil = predict(date.today().isoformat(), 0, 0, db_path=db_path)
    assert len(hasil["hasil"]) == 2

    kode = (
        "from pages_app import rencana_produksi\n"
        f"rencana_produksi.tampilkan({MANAJER!r})\n"
    )
    at = AppTest.from_string(kode, default_timeout=10).run()
    assert len(at.exception) == 0
    assert at.subheader[0].value == "Rekomendasi Produksi"
    tabel_rekomendasi = at.dataframe[0].value
    assert set(tabel_rekomendasi["Nama Varian"]) == {"Alcapone", "Oreo"}
    assert set(tabel_rekomendasi["Indikator Stok"]) <= {
        "⚠ Perlu produksi",
        "✓ Stok mencukupi",
    }

    at.button(key="tombol_setujui_rekomendasi").click().run()
    assert len(at.exception) == 0
    assert any(
        "2 rencana produksi disetujui." in sukses.value
        for sukses in at.success
    )
    rencana = ambil_rencana_tanggal(
        date.today().isoformat(), db_path=db_path
    )
    assert len(rencana) == 2
    assert all(r["status"] == "disetujui" for r in rencana)
    assert all(
        r["rekomendasi"] == hitung_rekomendasi(
            next(
                p["prediksi"]
                for p in ambil_prediksi_terbaru_tanggal(
                    date.today().isoformat(), db_path=db_path
                )
                if p["product_id"] == r["product_id"]
            )
        )
        for r in rencana
    )

    # Staf tidak melihat rekomendasi prediksi, hanya rencana disetujui.
    kode_staf = (
        "from pages_app import rencana_produksi\n"
        f"rencana_produksi.tampilkan({STAF!r})\n"
    )
    at_staf = AppTest.from_string(kode_staf, default_timeout=10).run()
    assert len(at_staf.exception) == 0
    assert len(at_staf.dataframe) == 1
    assert set(at_staf.dataframe[0].value["Varian"]) == {"Alcapone", "Oreo"}
    assert not any(
        "Rekomendasi dari prediksi terbaru" in markdown.value
        for markdown in at_staf.markdown
    )


def test_riwayat_penjualan_untuk_halaman_data_penjualan(tmp_path):
    db_path = tmp_path / "riwayat.db"
    _buat_db_dasar(db_path, produk=("Alcapone", "Oreo"), hari=3)
    riwayat = ambil_riwayat_penjualan(db_path=db_path, batas=4)
    assert len(riwayat) == 4
    assert riwayat[0]["tanggal"] >= riwayat[-1]["tanggal"]
    assert {"tanggal", "varian", "kategori", "terjual", "sisa"} <= set(
        riwayat[0]
    )
