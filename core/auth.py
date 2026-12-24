"""Autentikasi, batas percobaan login, dan pemeriksaan peran (PRD bagian 5)."""

from datetime import datetime, timedelta

import bcrypt

from core.config import DEMO_MANAGER_PASSWORD, DEMO_STAFF_PASSWORD
from core.db import get_connection

MAX_FAILURES = 5
WINDOW_MINUTES = 15
FORMAT_WAKTU = "%Y-%m-%d %H:%M:%S"

# Pesan persis PRD bagian 12.
PESAN_LOGIN_SALAH = "Username atau password tidak cocok."
PESAN_LOGIN_DIBATASI = "Terlalu banyak percobaan. Coba lagi dalam 15 menit."
PESAN_BELUM_MASUK = "Silakan masuk terlebih dahulu."


def _sync_demo_passwords(conn) -> None:
    """Sinkronkan hash password akun demo agar sesuai dengan password di .env / Streamlit Secrets.

    Fungsi ini:
    - Membaca password current dari config (yang sudah terbaca dari .env atau st.secrets).
    - Jika hash di database berbeda, memperbarui hash tersebut.
    - Mereset tabel login_attempts untuk pengguna demo agar hitungan gagal dibaca ulang.
    """
    import bcrypt

    demo_users = [
        ("manajer", DEMO_MANAGER_PASSWORD),
        ("staf", DEMO_STAFF_PASSWORD),
    ]

    for role, plain_password in demo_users:
        pengguna = conn.execute(
            "SELECT id, password_hash FROM users WHERE role = ?", (role,)
        ).fetchone()
        if pengguna is None:
            # Buat akun demo jika belum ada (tidak boleh menghapus data penjualan).
            conn.execute(
                "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
                (role, bcrypt.hashpw(plain_password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8"), role),
            )
            print(f"Akun demo {role} dibuat baru dengan hash.")
        else:
            hash_baru = bcrypt.hashpw(plain_password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
            if pengguna["password_hash"] != hash_baru:
                conn.execute(
                    "UPDATE users SET password_hash = ? WHERE role = ?",
                    (hash_baru, role),
                )
                print(f"Hash password {role} diperbarui.")
            else:
                print(f"Hash password {role} sudah sesuai.")

        # Reset hitungan gagal login untuk akun demo
        conn.execute("DELETE FROM login_attempts WHERE username = ?", (role,))


def sync_demo_passwords() -> None:
    """Membuka koneksi dan memanggil _sync_demo_passwords."""
    conn = get_connection()
    try:
        _sync_demo_passwords(conn)
    finally:
        conn.close()


def _cek_password(password: str, password_hash: str) -> bool:
    """Cocokkan password dengan hash bcrypt (SEC-01)."""
    try:
        return bcrypt.checkpw(
            password.encode("utf-8"), password_hash.encode("utf-8")
        )
    except (ValueError, TypeError):
        return False


def _catat_gagal(conn, username: str, sekarang: datetime, batas: str) -> None:
    """Tambah hitungan gagal pada jendela aktif, atau mulai jendela baru."""
    baris = conn.execute(
        "SELECT mulai_jendela FROM login_attempts "
        "WHERE username = ? AND mulai_jendela > ? "
        "ORDER BY mulai_jendela LIMIT 1",
        (username, batas),
    ).fetchone()
    if baris is None:
        conn.execute(
            "INSERT INTO login_attempts (username, gagal, mulai_jendela) "
            "VALUES (?, 1, ?)",
            (username, sekarang.strftime(FORMAT_WAKTU)),
        )
    else:
        conn.execute(
            "UPDATE login_attempts SET gagal = gagal + 1 "
            "WHERE username = ? AND mulai_jendela = ?",
            (username, baris["mulai_jendela"]),
        )


def login(
    username: str | None,
    password: str | None,
    db_path=None,
    sekarang: datetime | None = None,
):
    """Coba masuk. Kembalikan (user, pesan); user None bila ditolak.

    Batas 5 kegagalan per 15 menit disimpan di tabel login_attempts (AK-02),
    sehingga tetap berlaku meskipun sesi browser baru.
    """
    username = (username or "").strip()
    if not username:
        return None, PESAN_LOGIN_SALAH

    waktu = sekarang or datetime.now()
    batas_waktu = (waktu - timedelta(minutes=WINDOW_MINUTES)).strftime(
        FORMAT_WAKTU
    )

    conn = get_connection(db_path)
    try:
        with conn:
            # Buang jendela yang sudah lewat 15 menit.
            conn.execute(
                "DELETE FROM login_attempts "
                "WHERE username = ? AND mulai_jendela <= ?",
                (username, batas_waktu),
            )
            jumlah = conn.execute(
                "SELECT COALESCE(SUM(gagal), 0) AS total "
                "FROM login_attempts WHERE username = ?",
                (username,),
            ).fetchone()
            if jumlah["total"] >= MAX_FAILURES:
                return None, PESAN_LOGIN_DIBATASI

            pengguna = conn.execute(
                "SELECT id, username, password_hash, role FROM users "
                "WHERE username = ?",
                (username,),
            ).fetchone()
            cocok = (
                pengguna is not None
                and bool(password)
                and _cek_password(password, pengguna["password_hash"])
            )
            if cocok:
                # Login berhasil menghapus riwayat kegagalan username ini.
                conn.execute(
                    "DELETE FROM login_attempts WHERE username = ?", (username,)
                )
                return {
                    "id": pengguna["id"],
                    "username": pengguna["username"],
                    "role": pengguna["role"],
                }, ""

            _catat_gagal(conn, username, waktu, batas_waktu)
            return None, PESAN_LOGIN_SALAH
    finally:
        conn.close()


def periksa_peran(user: dict | None, peran_diizinkan) -> tuple[bool, str]:
    """Cek apakah pengguna yang login boleh membuka halaman (AK-03)."""
    if not user:
        return False, PESAN_BELUM_MASUK
    if user.get("role") in peran_diizinkan:
        return True, ""
    teks_peran = " atau ".join(peran_diizinkan)
    return False, f"Akses ditolak. Halaman ini hanya untuk {teks_peran}."
