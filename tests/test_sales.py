"""Uji varian, penjualan, CSV, dan batas unggah (VR, PJ, SEC-05)."""

from datetime import date
from pathlib import Path

import pytest

from core import config
from core.db import get_connection, init_db
from core.sales import (
    MAX_CSV_BYTES,
    PESAN_DATA_GANDA,
    ambil_penjualan_tanggal,
    daftar_varian,
    nonaktifkan_varian,
    save_sales,
    tambah_varian,
    ubah_penjualan,
    ubah_varian,
    validasi_csv,
)

ROOT = Path(__file__).resolve().parent.parent
HARI_INI = date(2026, 12, 23)
USER_STAF = {"id": 1, "username": "staf", "role": "staf"}
USER_MANAJER = {"id": 2, "username": "manajer", "role": "manajer"}


@pytest.fixture
def db_siap(tmp_path):
    """Database sementara: 2 pengguna dan 8 varian (Matcha nonaktif)."""
    db_path = tmp_path / "sales.db"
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
            for nama, harga, aktif in (
                ("Alcapone", 10000, 1),
                ("Coklat Keju", 9500, 1),
                ("Oreo", 10000, 1),
                ("Tira Miss U", 9500, 1),
                ("Avocado", 11000, 1),
                ("Blueberry", 9500, 1),
                ("Choco Cheese", 10500, 1),
                ("Matcha", 11000, 0),
            ):
                conn.execute(
                    "INSERT INTO products (nama, harga, aktif) VALUES (?, ?, ?)",
                    (nama, harga, aktif),
                )
    finally:
        conn.close()
    return db_path


def baris_valid(**perubahan):
    baris = {
        "tanggal": "2026-12-20",
        "varian": "Alcapone",
        "terjual": 40,
        "sisa": 2,
        "stok_habis": 0,
        "promo": 0,
        "libur": 0,
    }
    baris.update(perubahan)
    return baris


def hitung_penjualan(db_path):
    conn = get_connection(db_path)
    try:
        return conn.execute("SELECT COUNT(*) FROM sales").fetchone()[0]
    finally:
        conn.close()


# ---------- Varian (PRD bagian 6) ----------

def test_vr01_manajer_menambah_dan_mengubah_varian(db_siap):
    id_baru = tambah_varian("Donat Baru", 12000, db_path=db_siap)
    assert id_baru > 0
    daftar = {v["nama"]: v for v in daftar_varian(db_path=db_siap)}
    assert daftar["Donat Baru"]["harga"] == 12000
    assert daftar["Donat Baru"]["aktif"] == 1

    ubah_varian(1, "Alcapone Spesial", 12500, db_path=db_siap)
    daftar = {v["nama"]: v for v in daftar_varian(db_path=db_siap)}
    assert "Alcapone" not in daftar
    assert daftar["Alcapone Spesial"]["harga"] == 12500
    assert daftar["Alcapone Spesial"]["aktif"] == 1


def test_vr02_nama_unik_tanpa_beda_huruf_dan_harga_positif(db_siap):
    for nama in ("alcapone", "ALCAPONE", "AlCaPoNe"):
        with pytest.raises(ValueError, match="Nama varian sudah digunakan"):
            tambah_varian(nama, 10000, db_path=db_siap)

    for harga in (0, -1000):
        with pytest.raises(
            ValueError, match="Harga harus bilangan bulat lebih dari 0"
        ):
            tambah_varian("Varian Harga Salah", harga, db_path=db_siap)

    with pytest.raises(ValueError, match="Nama varian wajib diisi"):
        tambah_varian("   ", 10000, db_path=db_siap)

    # Ubah nama ke nama varian lain (beda huruf) juga ditolak.
    with pytest.raises(ValueError, match="Nama varian sudah digunakan"):
        ubah_varian(1, "oreo", 12000, db_path=db_siap)
    assert len(daftar_varian(db_path=db_siap)) == 8


def test_vr03_varian_dinonaktifkan_bukan_dihapus(db_siap):
    nonaktifkan_varian(1, db_path=db_siap)
    semua = {v["nama"]: v for v in daftar_varian(db_path=db_siap)}
    assert "Alcapone" in semua
    assert semua["Alcapone"]["aktif"] == 0

    nama_aktif = {
        v["nama"] for v in daftar_varian(db_path=db_siap, hanya_aktif=True)
    }
    assert "Alcapone" not in nama_aktif
    assert "Matcha" not in nama_aktif
    assert len(semua) == 8


def test_vr04_varian_nonaktif_tidak_dipakai_input_baru(db_siap):
    nama_aktif = {
        v["nama"] for v in daftar_varian(db_path=db_siap, hanya_aktif=True)
    }
    assert "Matcha" not in nama_aktif

    hasil = save_sales(
        [baris_valid(varian="Matcha")],
        USER_STAF,
        db_path=db_siap,
        hari_ini=HARI_INI,
    )
    assert hasil["tersimpan"] == 0
    assert hasil["kesalahan"][0]["alasan"] == (
        "Varian nonaktif tidak dapat dipakai."
    )
    assert hitung_penjualan(db_siap) == 0

    isi = (
        "tanggal,varian,terjual,sisa,stok_habis,promo,libur\n"
        "2026-12-20,Matcha,10,0,1,0,0\n"
    ).encode("utf-8")
    csv_hasil = validasi_csv(
        "uji.csv", isi, db_path=db_siap, hari_ini=HARI_INI
    )
    assert len(csv_hasil["valid"]) == 0
    assert "nonaktif" in csv_hasil["tidak_valid"][0]["alasan"]


# ---------- Penjualan manual (PRD bagian 7) ----------

def test_pj01_pj02_simpan_data_valid_dan_tanggal_hari_ini_diterima(db_siap):
    hasil = save_sales(
        [baris_valid(sisa=3, promo=1, libur=1)],
        USER_STAF,
        db_path=db_siap,
        hari_ini=HARI_INI,
    )
    assert hasil == {"tersimpan": 1, "kesalahan": []}

    conn = get_connection(db_siap)
    try:
        data = dict(
            conn.execute(
                "SELECT product_id, user_id, tanggal, terjual, sisa, "
                "stok_habis, promo, libur FROM sales"
            ).fetchone()
        )
    finally:
        conn.close()
    assert data == {
        "product_id": 1,
        "user_id": 1,
        "tanggal": "2026-12-20",
        "terjual": 40,
        "sisa": 3,
        "stok_habis": 0,
        "promo": 1,
        "libur": 1,
    }

    # Tanggal hari ini bukan masa depan (batas adalah hari ini).
    hasil_hari_ini = save_sales(
        [baris_valid(tanggal="2026-12-23")],
        USER_STAF,
        db_path=db_siap,
        hari_ini=HARI_INI,
    )
    assert hasil_hari_ini["tersimpan"] == 1


@pytest.mark.parametrize(
    "perubahan, potongan_pesan",
    [
        ({"terjual": -1}, "Terjual harus bilangan bulat >= 0."),
        ({"sisa": -2}, "Sisa harus bilangan bulat >= 0."),
        ({"terjual": 2.5}, "Terjual harus bilangan bulat >= 0."),
        ({"sisa": 1.5}, "Sisa harus bilangan bulat >= 0."),
        ({"terjual": "2.5"}, "Terjual harus bilangan bulat >= 0."),
        ({"sisa": "1.5"}, "Sisa harus bilangan bulat >= 0."),
        ({"terjual": "sepuluh"}, "Terjual harus bilangan bulat >= 0."),
        ({"sisa": None}, "Sisa harus bilangan bulat >= 0."),
        ({"tanggal": "2026-12-24"}, "Tanggal tidak boleh di masa depan."),
        ({"tanggal": "23-12-2026"}, "Tanggal harus berformat YYYY-MM-DD."),
        ({"tanggal": "2026-02-30"}, "Tanggal tidak valid."),
        ({"stok_habis": 2}, "Stok habis harus 0 atau 1."),
        ({"promo": -1}, "Promo harus 0 atau 1."),
        ({"libur": "ya"}, "Libur harus 0 atau 1."),
        ({"varian": "Tidak Ada"}, "Varian tidak ditemukan."),
    ],
)
def test_pj02_input_tidak_valid_ditolak(
    db_siap, perubahan, potongan_pesan
):
    hasil = save_sales(
        [baris_valid(**perubahan)],
        USER_STAF,
        db_path=db_siap,
        hari_ini=HARI_INI,
    )
    assert hasil["tersimpan"] == 0
    assert len(hasil["kesalahan"]) == 1
    assert potongan_pesan in hasil["kesalahan"][0]["alasan"]
    assert hitung_penjualan(db_siap) == 0


def test_pj04_stok_habis_sisa_harus_nol(db_siap):
    salah = save_sales(
        [baris_valid(stok_habis=1, sisa=2)],
        USER_STAF,
        db_path=db_siap,
        hari_ini=HARI_INI,
    )
    assert salah["tersimpan"] == 0
    assert salah["kesalahan"][0]["alasan"] == (
        "Jika stok habis, sisa harus 0."
    )

    benar = save_sales(
        [baris_valid(stok_habis=1, sisa=0)],
        USER_STAF,
        db_path=db_siap,
        hari_ini=HARI_INI,
    )
    assert benar == {"tersimpan": 1, "kesalahan": []}


def test_pj03_satu_catatan_per_varian_tanggal_dan_ubah_bukan_baris_baru(
    db_siap,
):
    pertama = save_sales(
        [baris_valid()], USER_STAF, db_path=db_siap, hari_ini=HARI_INI
    )
    assert pertama["tersimpan"] == 1

    kedua = save_sales(
        [baris_valid(terjual=99, sisa=10)],
        USER_STAF,
        db_path=db_siap,
        hari_ini=HARI_INI,
    )
    assert kedua["tersimpan"] == 0
    assert kedua["kesalahan"][0]["alasan"] == PESAN_DATA_GANDA
    assert kedua["kesalahan"][0]["alasan"] == (
        "Data varian ini pada tanggal tersebut sudah ada."
    )
    assert hitung_penjualan(db_siap) == 1

    data_lama = ambil_penjualan_tanggal("2026-12-20", db_path=db_siap)[0]
    assert data_lama["terjual"] == 40
    sale_id = data_lama["id"]

    berhasil, pesan = ubah_penjualan(
        sale_id,
        {
            "terjual": 55,
            "sisa": 0,
            "stok_habis": 1,
            "promo": 1,
            "libur": 0,
        },
        USER_MANAJER,
        db_path=db_siap,
        hari_ini=HARI_INI,
    )
    assert berhasil
    assert pesan == "Perubahan data tersimpan."
    assert hitung_penjualan(db_siap) == 1

    data_baru = ambil_penjualan_tanggal("2026-12-20", db_path=db_siap)[0]
    assert data_baru["id"] == sale_id
    assert (
        data_baru["terjual"],
        data_baru["sisa"],
        data_baru["stok_habis"],
        data_baru["promo"],
        data_baru["libur"],
    ) == (55, 0, 1, 1, 0)

    # Ubah dengan nilai salah ditolak dan data lama tidak berubah.
    berhasil, pesan = ubah_penjualan(
        sale_id,
        {
            "terjual": 10,
            "sisa": 4,
            "stok_habis": 1,
            "promo": 0,
            "libur": 0,
        },
        USER_MANAJER,
        db_path=db_siap,
        hari_ini=HARI_INI,
    )
    assert not berhasil
    assert "Jika stok habis, sisa harus 0." in pesan
    assert hitung_penjualan(db_siap) == 1
    assert (
        ambil_penjualan_tanggal("2026-12-20", db_path=db_siap)[0]["terjual"]
        == 55
    )


def test_pj03_data_ganda_dalam_satu_batch_ditolak(db_siap):
    hasil = save_sales(
        [baris_valid(), baris_valid(terjual=10)],
        USER_STAF,
        db_path=db_siap,
        hari_ini=HARI_INI,
    )
    assert hasil["tersimpan"] == 1
    assert len(hasil["kesalahan"]) == 1
    assert hasil["kesalahan"][0]["baris"] == 2
    assert hasil["kesalahan"][0]["alasan"] == PESAN_DATA_GANDA
    assert hitung_penjualan(db_siap) == 1


# ---------- CSV (PJ-05, PJ-06, SEC-05) ----------

def test_pj05_pj06_csv_memisahkan_baris_valid_dan_tidak_valid(db_siap):
    isi = (
        "tanggal,varian,terjual,sisa,stok_habis,promo,libur\n"
        "2026-12-20,Alcapone,45,5,0,1,0\n"
        "2026-12-20,Coklat Keju,38,0,1,0,0\n"
        "2026-12-20,Oreo,-3,2,0,0,0\n"
        "2026-12-20,Alcapone,10,0,1,0,0\n"
        "2026-12-24,Alcapone,10,0,1,0,0\n"
        "2026-12-20,Matcha,10,0,1,0,0\n"
        "2026-12-20,Tira Miss U,20,1.5,0,0,0\n"
        "2026-12-20,Avocado,20,3,1,0,0\n"
    ).encode("utf-8")
    hasil = validasi_csv("uji.csv", isi, db_path=db_siap, hari_ini=HARI_INI)

    assert hasil["galat_file"] is None
    assert len(hasil["valid"]) == 2
    assert [baris["baris"] for baris in hasil["valid"]] == [2, 3]
    assert len(hasil["tidak_valid"]) == 6
    alasan = {baris["baris"]: baris["alasan"] for baris in hasil["tidak_valid"]}
    assert set(alasan) == {4, 5, 6, 7, 8, 9}
    assert "Terjual harus bilangan bulat >= 0." in alasan[4]
    assert alasan[5] == PESAN_DATA_GANDA
    assert "Tanggal tidak boleh di masa depan." in alasan[6]
    assert "Varian nonaktif tidak dapat dipakai." in alasan[7]
    assert "Sisa harus bilangan bulat >= 0." in alasan[8]
    assert alasan[9] == "Jika stok habis, sisa harus 0."

    # PJ-06: validasi saja belum menyimpan apa pun.
    assert hitung_penjualan(db_siap) == 0

    simpan = save_sales(
        hasil["valid"], USER_STAF, db_path=db_siap, hari_ini=HARI_INI
    )
    assert simpan == {"tersimpan": 2, "kesalahan": []}
    assert hitung_penjualan(db_siap) == 2

    # Unggah file yang sama lagi: baris yang sudah tersimpan jadi ganda.
    ulang = validasi_csv("uji.csv", isi, db_path=db_siap, hari_ini=HARI_INI)
    assert len(ulang["valid"]) == 0
    assert len(ulang["tidak_valid"]) == 8
    assert ulang["tidak_valid"][0]["baris"] == 2
    assert ulang["tidak_valid"][0]["alasan"] == PESAN_DATA_GANDA


def test_pj05_csv_kolom_tidak_lengkap_menyebut_kolom(db_siap):
    isi = (
        "tanggal,varian,terjual,sisa,stok_habis,promo\n"
        "2026-12-20,Alcapone,45,5,0,1\n"
    ).encode("utf-8")
    hasil = validasi_csv("uji.csv", isi, db_path=db_siap, hari_ini=HARI_INI)
    assert hasil["galat_file"] == "Kolom CSV tidak lengkap: libur."
    assert hasil["valid"] == []
    assert hasil["tidak_valid"] == []


def test_sec05_hanya_csv_dan_maksimal_2mb(db_siap):
    isi = (
        "tanggal,varian,terjual,sisa,stok_habis,promo,libur\n"
        "2026-12-20,Alcapone,45,5,0,1,0\n"
    ).encode("utf-8")

    salah_extensi = validasi_csv(
        "data.txt", isi, db_path=db_siap, hari_ini=HARI_INI
    )
    assert salah_extensi["galat_file"] == "File harus berformat CSV."
    assert salah_extensi["valid"] == []
    assert salah_extensi["tidak_valid"] == []

    assert MAX_CSV_BYTES == 2 * 1024 * 1024
    terlalu_besar = validasi_csv(
        "besar.csv",
        b"x" * (MAX_CSV_BYTES + 1),
        db_path=db_siap,
        hari_ini=HARI_INI,
    )
    assert terlalu_besar["galat_file"] == "Ukuran file melebihi 2 MB."
    assert terlalu_besar["valid"] == []


def test_contoh_csv_berisi_baris_benar_dan_salah(tmp_path):
    db_path = tmp_path / "contoh.db"
    init_db(db_path)
    conn = get_connection(db_path)
    try:
        with conn:
            for nama, harga in config.DUMMY_PRODUCTS:
                conn.execute(
                    "INSERT INTO products (nama, harga, aktif) VALUES (?, ?, 1)",
                    (nama, harga),
                )
    finally:
        conn.close()

    isi = (ROOT / "data" / "contoh_penjualan.csv").read_bytes()
    hasil = validasi_csv(
        "contoh_penjualan.csv", isi, db_path=db_path, hari_ini=HARI_INI
    )
    assert hasil["galat_file"] is None
    assert len(hasil["valid"]) == 3
    assert [baris["baris"] for baris in hasil["valid"]] == [2, 3, 7]
    assert len(hasil["tidak_valid"]) == 8

    alasan = {baris["baris"]: baris["alasan"] for baris in hasil["tidak_valid"]}
    assert set(alasan) == {4, 5, 6, 8, 9, 10, 11, 12}
    assert "Terjual harus bilangan bulat >= 0." in alasan[4]
    assert "Sisa harus bilangan bulat >= 0." in alasan[5]
    assert alasan[6] == "Jika stok habis, sisa harus 0."
    assert "Tanggal tidak boleh di masa depan." in alasan[8]
    assert "Promo harus 0 atau 1." in alasan[9]
    assert alasan[10] == PESAN_DATA_GANDA
    assert alasan[11] == "Varian tidak ditemukan."
    assert "Sisa harus bilangan bulat >= 0." in alasan[12]
