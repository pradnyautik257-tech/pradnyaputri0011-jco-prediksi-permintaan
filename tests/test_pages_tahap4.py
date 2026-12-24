"""Uji antarmuka Tahap 4: layar Varian dan Input penjualan."""

from datetime import date

import pytest
from streamlit.testing.v1 import AppTest

from core import config
from core.db import get_connection, init_db
from core.sales import daftar_varian

USER_MANAJER = {"id": 2, "username": "manajer", "role": "manajer"}
USER_STAF = {"id": 1, "username": "staf", "role": "staf"}


@pytest.fixture
def db_ui(tmp_path, monkeypatch):
    """Database sementara: 3 varian aktif dan 2 akun."""
    db_path = tmp_path / "ui.db"
    init_db(db_path)
    conn = get_connection(db_path)
    try:
        with conn:
            conn.execute(
                "INSERT INTO users (username, password_hash, role) "
                "VALUES (?, ?, ?)",
                ("staf", "hash-dummy", "staf"),
            )
            conn.execute(
                "INSERT INTO users (username, password_hash, role) "
                "VALUES (?, ?, ?)",
                ("manajer", "hash-dummy", "manajer"),
            )
            for nama, harga in (
                ("Alcapone", 10000),
                ("Coklat Keju", 9500),
                ("Oreo", 10000),
            ):
                conn.execute(
                    "INSERT INTO products (nama, harga, aktif) VALUES (?, ?, 1)",
                    (nama, harga),
                )
    finally:
        conn.close()
    monkeypatch.setattr(config, "DB_PATH", db_path)
    import core.db as db_module

    monkeypatch.setattr(db_module, "DB_PATH", db_path)
    return db_path


def buka_halaman(nama_modul, user):
    kode = (
        f"from pages_app import {nama_modul}\n"
        f"{nama_modul}.tampilkan({user!r})\n"
    )
    return AppTest.from_string(kode, default_timeout=10).run()


def hitung_penjualan(db_path):
    conn = get_connection(db_path)
    try:
        return conn.execute("SELECT COUNT(*) FROM sales").fetchone()[0]
    finally:
        conn.close()


# ---------- Layar Varian ----------

def test_vr01_vr02_vr03_layar_varian_tambah_ubah_nonaktifkan(db_ui):
    at = buka_halaman("varian", USER_MANAJER)
    assert len(at.exception) == 0
    assert at.subheader[0].value == "Data Produk"

    # Tambah varian baru lewat formulir.
    at.text_input(key="nama_varian_baru").set_value("Donat Baru")
    at.number_input(key="harga_varian_baru").set_value(12000)
    at.button(key="tombol_tambah_varian").click().run()
    assert at.success[0].value == "Varian berhasil ditambahkan."
    assert "Donat Baru" in {v["nama"] for v in daftar_varian(db_path=db_ui)}

    # Tambah nama yang sama (beda huruf) ditolak dengan pesan.
    at.text_input(key="nama_varian_baru").set_value("donat baru")
    at.number_input(key="harga_varian_baru").set_value(13000)
    at.button(key="tombol_tambah_varian").click().run()
    assert "Nama varian sudah digunakan." in at.error[0].value

    # Ubah nama dan harga varian id 1.
    at.text_input(key="ubah_nama_1").set_value("Alcapone Spesial")
    at.number_input(key="ubah_harga_1").set_value(12500)
    at.button(key="tombol_ubah_1").click().run()
    assert at.success[0].value == "Varian berhasil diubah."

    # Nonaktifkan varian id 1: tetap ada di database, aktif=0.
    at.button(key="nonaktifkan_1").click().run()
    assert at.success[0].value == "Varian berhasil dinonaktifkan."
    semua = {v["nama"]: v for v in daftar_varian(db_path=db_ui)}
    assert semua["Alcapone Spesial"]["aktif"] == 0
    assert semua["Alcapone Spesial"]["harga"] == 12500


# ---------- Layar Input penjualan ----------

def test_pj03_layar_input_simpan_lalu_ubah_tanpa_baris_baru(db_ui):
    at = buka_halaman("input_penjualan", USER_STAF)
    assert len(at.exception) == 0
    assert at.subheader[0].value == "Data Penjualan"

    # Simpan awal: 3 varian aktif mendapat baris baru.
    at.button(key="tombol_simpan_penjualan").click().run()
    assert at.success[0].value == "3 data penjualan tersimpan."
    assert hitung_penjualan(db_ui) == 3
    editor = at.data_editor[0].value
    assert list(editor["Status"]) == ["Ubah", "Ubah", "Ubah"]

    # Simpan lagi: data lama diubah, jumlah baris tidak bertambah.
    at.button(key="tombol_simpan_penjualan").click().run()
    assert at.success[0].value == "3 data penjualan tersimpan."
    assert hitung_penjualan(db_ui) == 3


def test_pj05_pj06_layar_csv_menampilkan_jumlah_lalu_menyimpan_valid(db_ui):
    hari_ini = date.today().isoformat()
    isi = (
        "tanggal,varian,terjual,sisa,stok_habis,promo,libur\n"
        f"{hari_ini},Alcapone,45,5,0,1,0\n"
        f"{hari_ini},Coklat Keju,38,0,1,0,0\n"
        f"{hari_ini},Oreo,-1,0,0,0,0\n"
    ).encode("utf-8")

    at = buka_halaman("input_penjualan", USER_STAF)
    at.file_uploader(key="unggah_csv").upload("uji.csv", isi).run()

    assert len(at.exception) == 0
    assert any(
        info.value == "Baris valid: 2. Baris tidak valid: 1."
        for info in at.info
    )
    # Sebelum tombol simpan diklik, belum ada data tersimpan (PJ-06).
    assert hitung_penjualan(db_ui) == 0

    at.button(key="tombol_simpan_csv").click().run()
    assert at.success[0].value == "2 baris valid tersimpan."
    assert hitung_penjualan(db_ui) == 2
    assert any(
        info.value == "Baris valid: 2. Baris tidak valid: 1."
        for info in at.info
    )
    # Baris salah (Oreo negatif) tidak tersimpan.
    conn = get_connection(db_ui)
    try:
        nama_tersimpan = {
            baris["nama"]
            for baris in conn.execute(
                "SELECT DISTINCT p.nama FROM sales s "
                "JOIN products p ON p.id = s.product_id"
            ).fetchall()
        }
    finally:
        conn.close()
    assert nama_tersimpan == {"Alcapone", "Coklat Keju"}
