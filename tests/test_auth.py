"""Uji autentikasi dan batas login (AK-01, AK-02, SEC-01 s.d. SEC-03)."""

from datetime import datetime, timedelta
from pathlib import Path

import bcrypt
import pytest

from core import auth
from core.auth import login
from core.db import get_connection, init_db

WAKTU = datetime(2026, 12, 23, 10, 0, 0)
ROOT = Path(__file__).resolve().parent.parent


def buat_akun(
    db_path, username="manajer", password="rahasia-manajer", role="manajer"
):
    """Sisipkan satu akun dengan password ber-hash bcrypt."""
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
    return password_hash


def hitung_gagal(db_path, username):
    conn = get_connection(db_path)
    try:
        baris = conn.execute(
            "SELECT COUNT(*), COALESCE(SUM(gagal), 0) FROM login_attempts "
            "WHERE username = ?",
            (username,),
        ).fetchone()
        return tuple(baris)
    finally:
        conn.close()


@pytest.fixture
def db_path(tmp_path):
    path = tmp_path / "auth.db"
    init_db(path)
    return path


def test_ak01_login_berhasil_mengembalikan_pengguna_tanpa_hash(db_path):
    buat_akun(db_path, "manajer", "rahasia-manajer", "manajer")
    user, pesan = login(
        "manajer", "rahasia-manajer", db_path=db_path, sekarang=WAKTU
    )
    assert pesan == ""
    assert user == {"id": 1, "username": "manajer", "role": "manajer"}
    assert "password_hash" not in user


def test_ak02_lima_gagal_dalam_15_menit_lalu_percobaan_berikutnya_ditolak(
    db_path,
):
    buat_akun(db_path, "manajer", "rahasia-manajer")

    for ke in range(5):
        user, pesan = login(
            "manajer",
            "password-salah",
            db_path=db_path,
            sekarang=WAKTU + timedelta(seconds=ke),
        )
        assert user is None
        assert pesan == auth.PESAN_LOGIN_SALAH

    # Percobaan berikutnya ditolak walau password benar.
    user, pesan = login(
        "manajer",
        "rahasia-manajer",
        db_path=db_path,
        sekarang=WAKTU + timedelta(minutes=1),
    )
    assert user is None
    assert pesan == auth.PESAN_LOGIN_DIBATASI
    assert pesan == "Terlalu banyak percobaan. Coba lagi dalam 15 menit."


def test_ak02_batas_login_tersimpan_di_tabel_bukan_sesi(db_path):
    buat_akun(db_path, "manajer", "rahasia-manajer")
    for ke in range(5):
        login(
            "manajer",
            "salah",
            db_path=db_path,
            sekarang=WAKTU + timedelta(seconds=ke),
        )

    # login() tidak memakai session state; bukti sumber batas ada di tabel.
    conn = get_connection(db_path)
    try:
        baris = conn.execute(
            "SELECT username, gagal, mulai_jendela FROM login_attempts "
            "WHERE username = ?",
            ("manajer",),
        ).fetchall()
    finally:
        conn.close()
    assert len(baris) == 1
    assert baris[0]["username"] == "manajer"
    assert baris[0]["gagal"] == 5
    assert baris[0]["mulai_jendela"] == "2026-12-23 10:00:00"


def test_ak02_blokir_berakhir_setelah_15_menit(db_path):
    buat_akun(db_path, "manajer", "rahasia-manajer")
    for ke in range(5):
        login(
            "manajer",
            "salah",
            db_path=db_path,
            sekarang=WAKTU + timedelta(seconds=ke),
        )

    # Masih diblokir pada menit ke-14 lewat 59 detik.
    user, pesan = login(
        "manajer",
        "rahasia-manajer",
        db_path=db_path,
        sekarang=WAKTU + timedelta(minutes=14, seconds=59),
    )
    assert user is None
    assert pesan == auth.PESAN_LOGIN_DIBATASI

    # Tepat 15 menit sejak kegagalan pertama, jendela lama dibuang.
    user, pesan = login(
        "manajer",
        "rahasia-manajer",
        db_path=db_path,
        sekarang=WAKTU + timedelta(minutes=15),
    )
    assert user is not None
    assert pesan == ""
    jumlah = hitung_gagal(db_path, "manajer")[0]
    assert jumlah == 0


def test_ak02_username_lain_tidak_terdampak(db_path):
    buat_akun(db_path, "manajer", "rahasia-manajer", "manajer")
    buat_akun(db_path, "staf", "rahasia-staf", "staf")
    for _ in range(5):
        login("manajer", "salah", db_path=db_path, sekarang=WAKTU)

    user, pesan = login(
        "staf", "rahasia-staf", db_path=db_path, sekarang=WAKTU
    )
    assert user is not None
    assert user["role"] == "staf"
    assert pesan == ""


def test_ak02_username_tidak_terdaftar_juga_dibatasi(db_path):
    for _ in range(5):
        user, pesan = login("tidak-ada", "salah", db_path=db_path, sekarang=WAKTU)
        assert user is None
        assert pesan == auth.PESAN_LOGIN_SALAH
    user, pesan = login("tidak-ada", "salah", db_path=db_path, sekarang=WAKTU)
    assert user is None
    assert pesan == auth.PESAN_LOGIN_DIBATASI


def test_ak02_login_berhasil_sebelum_batas_menghapus_riwayat_gagal(db_path):
    buat_akun(db_path, "manajer", "rahasia-manajer")
    for _ in range(3):
        login("manajer", "salah", db_path=db_path, sekarang=WAKTU)
    assert hitung_gagal(db_path, "manajer")[1] == 3

    user, pesan = login("manajer", "rahasia-manajer", db_path=db_path, sekarang=WAKTU)
    assert user is not None
    assert pesan == ""
    assert hitung_gagal(db_path, "manajer") == (0, 0)


def test_sec01_password_di_hash_bcrypt_bukan_teks_biasa(db_path):
    password_hash = buat_akun(db_path, "manajer", "rahasia-manajer")
    assert password_hash != "rahasia-manajer"
    assert password_hash.startswith("$2")
    assert bcrypt.checkpw(
        b"rahasia-manajer", password_hash.encode("utf-8")
    )
    user, _ = login(
        "manajer", "rahasia-manajer", db_path=db_path, sekarang=WAKTU
    )
    assert user is not None
    assert "password_hash" not in user


@pytest.mark.parametrize(
    "teks",
    [
        "manajer' OR '1'='1",
        "manajer' --",
        "' OR 1=1 --",
        "\" OR \"1\"=\"1",
    ],
)
def test_sec02_query_berparameter_menolak_sql_injection(db_path, teks):
    buat_akun(db_path, "manajer", "rahasia-manajer")
    user, pesan = login(teks, "apa saja", db_path=db_path, sekarang=WAKTU)
    assert user is None
    assert pesan == auth.PESAN_LOGIN_SALAH
    # Teks berbahaya tersimpan apa adanya, bukan dijalankan sebagai SQL.
    assert hitung_gagal(db_path, teks) == (1, 1)


def test_sec03_password_demo_dari_env_tidak_ditulis_di_kode():
    baris_env = [
        baris.strip()
        for baris in (ROOT / ".env.example").read_text(encoding="utf-8").splitlines()
    ]
    assert "DEMO_MANAGER_PASSWORD=" in baris_env
    assert "DEMO_STAFF_PASSWORD=" in baris_env

    baris_ignore = [
        baris.strip()
        for baris in (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
    ]
    assert ".env" in baris_ignore

    sumber_config = (ROOT / "core" / "config.py").read_text(encoding="utf-8")
    assert 'os.getenv("DEMO_MANAGER_PASSWORD", "")' in sumber_config
    assert 'os.getenv("DEMO_STAFF_PASSWORD", "")' in sumber_config
