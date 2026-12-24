"""Uji alur login, navigasi, peran, dan keluar (AK-01 s.d. AK-04, PRD 12)."""

from pathlib import Path

import bcrypt
import pytest
from streamlit.testing.v1 import AppTest

from core import auth, config
from core.db import get_connection, init_db

ROOT = Path(__file__).resolve().parent.parent
APP_PATH = ROOT / "app.py"

# (nama modul, judul layar, peran yang diizinkan, label menu sidebar).
DAFTAR_HALAMAN = (
    (
        "dashboard",
        "Dashboard",
        ("manajer",),
        ":material/dashboard: Dashboard",
    ),
    (
        "varian",
        "Data Produk",
        ("manajer",),
        ":material/bakery_dining: Data Produk",
    ),
    (
        "input_penjualan",
        "Data Penjualan",
        ("staf", "manajer"),
        ":material/receipt_long: Data Penjualan",
    ),
    (
        "prediksi",
        "Prediksi Permintaan AI",
        ("manajer",),
        ":material/insights: Prediksi Permintaan AI",
    ),
    (
        "rencana_produksi",
        "Rekomendasi Produksi",
        ("staf", "manajer"),
        ":material/fact_check: Rekomendasi Produksi",
    ),
    (
        "persediaan_stok",
        "Persediaan Stok",
        ("manajer",),
        ":material/warehouse: Persediaan Stok",
    ),
    ("laporan", "Laporan", ("manajer",), ":material/bar_chart: Laporan"),
)


@pytest.fixture
def db_app(tmp_path, monkeypatch):
    """Database sementara berisi akun manajer dan staf untuk AppTest."""
    db_path = tmp_path / "app.db"
    init_db(db_path)
    monkeypatch.setattr(config, "DB_PATH", db_path)

    import core.db as db_module

    monkeypatch.setattr(db_module, "DB_PATH", db_path)

    for username, password, role in (
        ("manajer", "rahasia-manajer", "manajer"),
        ("staf", "rahasia-staf", "staf"),
    ):
        password_hash = bcrypt.hashpw(
            password.encode("utf-8"), bcrypt.gensalt()
        ).decode("utf-8")
        conn = get_connection(db_path)
        try:
            with conn:
                conn.execute(
                    "INSERT INTO users (username, password_hash, role) "
                    "VALUES (?, ?, ?)",
                    (username, password_hash, role),
                )
        finally:
            conn.close()
    return db_path


def buka_app():
    return AppTest.from_file(str(APP_PATH), default_timeout=10).run()


def masuk(at, username, password):
    at.text_input(key="username").set_value(username)
    at.text_input(key="password").set_value(password)
    at.button(key="tombol_masuk").click().run()
    return at


def test_ak01_sebelum_login_hanya_layar_masuk(db_app):
    at = buka_app()
    assert len(at.exception) == 0
    assert at.text_input(key="username").label == "Nama pengguna"
    assert at.text_input(key="password").label == "Kata sandi"
    assert at.button(key="tombol_masuk").label == "Masuk"
    # Navigasi dan data belum boleh tampil (AK-01).
    assert len(at.sidebar.radio) == 0
    assert len(at.sidebar.button) == 0


def test_login_menampilkan_akun_demo_dari_env(db_app, monkeypatch):
    monkeypatch.setattr(config, "DEMO_MANAGER_PASSWORD", "uji-manajer")
    monkeypatch.setattr(config, "DEMO_STAFF_PASSWORD", "uji-staf")
    at = buka_app()
    markup = "\n".join(m.value for m in at.markdown)
    assert "Akun demo" in markup
    assert "manajer / uji-manajer" in markup
    assert "staf / uji-staf" in markup
    assert "Prediksi per varian" in markup
    assert "Saran produksi + cadangan 5%" in markup
    assert "Keputusan tetap di manajer" in markup


def test_prd12_login_salah_pesan_persis(db_app):
    at = buka_app()
    masuk(at, "manajer", "password-salah")
    assert at.error[0].value == "Username atau password tidak cocok."
    assert len(at.sidebar.radio) == 0


def test_ak02_app_menampilkan_pesan_dibatasi_setelah_lima_gagal(db_app):
    at = buka_app()
    for _ in range(5):
        masuk(at, "manajer", "password-salah")
        assert at.error[0].value == "Username atau password tidak cocok."

    masuk(at, "manajer", "rahasia-manajer")
    assert at.error[0].value == (
        "Terlalu banyak percobaan. Coba lagi dalam 15 menit."
    )
    assert len(at.sidebar.radio) == 0


def test_ak03_staf_hanya_melihat_menu_yang_diizinkan(db_app):
    at = buka_app()
    masuk(at, "staf", "rahasia-staf")
    assert len(at.exception) == 0
    assert at.session_state["user"]["role"] == "staf"
    assert at.sidebar.radio(key="halaman").options == [
        ":material/receipt_long: Data Penjualan",
        ":material/fact_check: Rekomendasi Produksi",
    ]


def test_ui_tanpa_alur_penggunaan_dan_keterangan_akademik(db_app):
    at_login = buka_app()
    teks_login = "\n".join(m.value for m in at_login.markdown)
    assert "Alur penggunaan" not in teks_login
    assert "Pilih akun demo manajer atau staf" not in teks_login

    for username, password in (
        ("manajer", "rahasia-manajer"),
        ("staf", "rahasia-staf"),
    ):
        at = buka_app()
        masuk(at, username, password)
        teks = "\n".join(m.value for m in at.markdown)
        assert "Alur penggunaan" not in teks
        assert not any(e.label == "Alur penggunaan" for e in at.expander)
        assert "Studi kasus akademik" not in teks
        assert "bukan produk resmi J.CO" not in teks


def test_ak03_manajer_mendapat_semua_menu_dan_bisa_membukanya(db_app):
    at = buka_app()
    masuk(at, "manajer", "rahasia-manajer")
    assert len(at.exception) == 0
    assert at.session_state["user"]["role"] == "manajer"

    pilihan = [label for _, _, _, label in DAFTAR_HALAMAN]
    assert at.sidebar.radio(key="halaman").options == pilihan

    for _, judul, _, label in DAFTAR_HALAMAN:
        at.sidebar.radio(key="halaman").set_value(label).run()
        assert len(at.error) == 0
        assert len(at.exception) == 0
        assert at.subheader[0].value == judul


def test_ak04_keluar_menghapus_sesi_dan_kembali_ke_layar_masuk(db_app):
    at = buka_app()
    masuk(at, "manajer", "rahasia-manajer")
    assert "user" in at.session_state

    at.sidebar.button(key="tombol_keluar").click().run()
    assert "user" not in at.session_state
    assert len(at.sidebar.radio) == 0
    assert len(at.error) == 0
    assert at.button(key="tombol_masuk").label == "Masuk"


@pytest.mark.parametrize(
    "nama_modul,judul,peran_diizinkan,label_menu",
    DAFTAR_HALAMAN,
    ids=[h[0] for h in DAFTAR_HALAMAN],
)
@pytest.mark.parametrize("role", [None, "staf", "manajer"])
def test_ak03_setiap_halaman_memeriksa_peran(
    nama_modul, judul, peran_diizinkan, label_menu, role, tmp_path, monkeypatch
):
    # Halaman yang diizinkan membaca database; pakai database sementara.
    db_path = tmp_path / "halaman.db"
    init_db(db_path)
    conn = get_connection(db_path)
    try:
        with conn:
            conn.execute(
                "INSERT INTO products (nama, harga, aktif) VALUES (?, ?, 1)",
                ("Alcapone", 10000),
            )
    finally:
        conn.close()
    monkeypatch.setattr(config, "DB_PATH", db_path)
    import core.db as db_module

    monkeypatch.setattr(db_module, "DB_PATH", db_path)

    user = None if role is None else {"id": 1, "username": "uji", "role": role}
    kode = (
        f"from pages_app import {nama_modul}\n"
        f"{nama_modul}.tampilkan({user!r})\n"
    )
    at = AppTest.from_string(kode, default_timeout=10).run()
    assert len(at.exception) == 0

    if role in peran_diizinkan:
        assert len(at.error) == 0
        assert at.subheader[0].value == judul
    else:
        assert len(at.error) == 1
        assert len(at.subheader) == 0
        if role is None:
            assert at.error[0].value == auth.PESAN_BELUM_MASUK
        else:
            teks_peran = " atau ".join(peran_diizinkan)
            assert at.error[0].value == (
                f"Akses ditolak. Halaman ini hanya untuk {teks_peran}."
            )
