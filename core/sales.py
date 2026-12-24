"""Kelola varian dan penjualan: validasi input, CSV, simpan, dan ubah.

Aturan yang dijaga ada di PRD bagian 6 (VR-01 s.d. VR-04), bagian 7
(PJ-01 s.d. PJ-06), bagian 12 (pesan), dan SEC-05.
"""

import csv
import io
import numbers
import re
import sqlite3
from datetime import date, datetime

from core.db import get_connection

MAX_CSV_BYTES = 2 * 1024 * 1024
KOLOM_CSV = (
    "tanggal",
    "varian",
    "terjual",
    "sisa",
    "stok_habis",
    "promo",
    "libur",
)
PERAN_INPUT = ("staf", "manajer")
PESAN_DATA_GANDA = "Data varian ini pada tanggal tersebut sudah ada."


# ---------- Varian (PRD bagian 6) ----------

def daftar_varian(db_path=None, hanya_aktif: bool = False) -> list[dict]:
    """Kembalikan daftar varian, terurut menurut nama."""
    sql = "SELECT id, nama, kategori, harga, aktif FROM products"
    if hanya_aktif:
        sql += " WHERE aktif = 1"
    sql += " ORDER BY nama COLLATE NOCASE"
    conn = get_connection(db_path)
    try:
        return [dict(baris) for baris in conn.execute(sql).fetchall()]
    finally:
        conn.close()


def _periksa_varian(nama: str, harga) -> str:
    nama = (nama or "").strip()
    if not nama:
        raise ValueError("Nama varian wajib diisi.")
    if (
        isinstance(harga, bool)
        or not isinstance(harga, numbers.Integral)
        or int(harga) <= 0
    ):
        raise ValueError("Harga harus bilangan bulat lebih dari 0.")
    return nama


def _periksa_kategori(kategori) -> str:
    teks = str(kategori or "Donat").strip()
    if not teks:
        raise ValueError("Kategori varian wajib diisi.")
    return teks


def tambah_varian(
    nama: str, harga, db_path=None, kategori: str = "Donat"
) -> int:
    """Tambah varian baru (VR-01); nama unik tanpa beda huruf (VR-02)."""
    nama = _periksa_varian(nama, harga)
    kategori = _periksa_kategori(kategori)
    conn = get_connection(db_path)
    try:
        with conn:
            try:
                hasil = conn.execute(
                    "INSERT INTO products (nama, kategori, harga, aktif) "
                    "VALUES (?, ?, ?, 1)",
                    (nama, kategori, int(harga)),
                )
            except sqlite3.IntegrityError:
                raise ValueError("Nama varian sudah digunakan.") from None
            return hasil.lastrowid
    finally:
        conn.close()


def ubah_varian(
    product_id: int,
    nama: str,
    harga,
    db_path=None,
    kategori: str | None = None,
) -> None:
    """Ubah nama, kategori, dan harga varian; status aktif tidak berubah."""
    nama = _periksa_varian(nama, harga)
    conn = get_connection(db_path)
    try:
        with conn:
            try:
                if kategori is None:
                    hasil = conn.execute(
                        "UPDATE products SET nama = ?, harga = ? WHERE id = ?",
                        (nama, int(harga), product_id),
                    )
                else:
                    hasil = conn.execute(
                        "UPDATE products SET nama = ?, kategori = ?, harga = ? "
                        "WHERE id = ?",
                        (
                            nama,
                            _periksa_kategori(kategori),
                            int(harga),
                            product_id,
                        ),
                    )
            except sqlite3.IntegrityError:
                raise ValueError("Nama varian sudah digunakan.") from None
            if hasil.rowcount == 0:
                raise ValueError("Varian tidak ditemukan.")
    finally:
        conn.close()


def nonaktifkan_varian(product_id: int, db_path=None) -> None:
    """Nonaktifkan varian tanpa menghapusnya (VR-03)."""
    conn = get_connection(db_path)
    try:
        with conn:
            hasil = conn.execute(
                "UPDATE products SET aktif = 0 WHERE id = ?", (product_id,)
            )
            if hasil.rowcount == 0:
                raise ValueError("Varian tidak ditemukan.")
    finally:
        conn.close()


# ---------- Validasi penjualan (PRD bagian 7) ----------

def _ke_bulat(nilai) -> int:
    """Ubah nilai menjadi bilangan bulat; tolak pecahan dan teks bukan angka."""
    if isinstance(nilai, bool):
        raise ValueError
    if isinstance(nilai, numbers.Integral):
        return int(nilai)
    if isinstance(nilai, numbers.Real):
        if not float(nilai).is_integer():
            raise ValueError
        return int(nilai)
    if isinstance(nilai, str):
        teks = nilai.strip()
        if not re.fullmatch(r"[+-]?\d+", teks):
            raise ValueError
        return int(teks)
    raise ValueError


def _ke_flag(nilai) -> int:
    """Flag hanya boleh 0 atau 1 (atau boolean dari input manual)."""
    if isinstance(nilai, bool):
        return int(nilai)
    if isinstance(nilai, numbers.Integral) and int(nilai) in (0, 1):
        return int(nilai)
    if isinstance(nilai, str) and nilai.strip() in ("0", "1"):
        return int(nilai.strip())
    raise ValueError


def _ke_tanggal(nilai) -> date:
    if isinstance(nilai, datetime):
        return nilai.date()
    if isinstance(nilai, date):
        return nilai
    teks = str(nilai or "").strip()
    if not teks:
        raise ValueError("Tanggal wajib diisi.")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", teks):
        raise ValueError("Tanggal harus berformat YYYY-MM-DD.")
    try:
        return datetime.strptime(teks, "%Y-%m-%d").date()
    except ValueError:
        raise ValueError("Tanggal tidak valid.") from None


def _peta_produk(conn) -> dict:
    """Peta nama varian (huruf kecil) -> id, nama asli, status aktif."""
    return {
        baris["nama"].casefold(): {
            "id": baris["id"],
            "nama": baris["nama"],
            "aktif": baris["aktif"],
        }
        for baris in conn.execute(
            "SELECT id, nama, aktif FROM products"
        ).fetchall()
    }


def _kunci_penjualan_ada(conn) -> set:
    """Kumpulan (product_id, tanggal) yang sudah tersimpan."""
    return {
        (baris["product_id"], baris["tanggal"])
        for baris in conn.execute(
            "SELECT product_id, tanggal FROM sales"
        ).fetchall()
    }


def _validasi_nilai(baris: dict) -> tuple[dict, list[str]]:
    """Validasi terjual, sisa, dan tiga flag. Kembalikan nilai bersih + alasan."""
    alasan: list[str] = []
    nilai = {}

    try:
        terjual = _ke_bulat(baris.get("terjual"))
        if terjual < 0:
            raise ValueError
        nilai["terjual"] = terjual
    except ValueError:
        alasan.append("Terjual harus bilangan bulat >= 0.")

    try:
        sisa = _ke_bulat(baris.get("sisa"))
        if sisa < 0:
            raise ValueError
        nilai["sisa"] = sisa
    except ValueError:
        alasan.append("Sisa harus bilangan bulat >= 0.")

    for kolom, label in (
        ("stok_habis", "Stok habis"),
        ("promo", "Promo"),
        ("libur", "Libur"),
    ):
        try:
            nilai[kolom] = _ke_flag(baris.get(kolom))
        except ValueError:
            alasan.append(f"{label} harus 0 atau 1.")

    if (
        nilai.get("stok_habis") == 1
        and "sisa" in nilai
        and nilai["sisa"] != 0
    ):
        alasan.append("Jika stok habis, sisa harus 0.")

    return nilai, alasan


def _validasi_baris(
    baris: dict,
    peta_produk: dict,
    hari_ini: date,
    kunci_ada: set,
    kunci_batch: set,
) -> tuple[dict | None, list[str]]:
    """Validasi satu baris penjualan lengkap; tambahkan kunci bila valid."""
    alasan: list[str] = []

    try:
        tanggal = _ke_tanggal(baris.get("tanggal"))
        if tanggal > hari_ini:
            alasan.append("Tanggal tidak boleh di masa depan.")
    except ValueError as galat:
        tanggal = None
        alasan.append(str(galat))

    nama_mentah = str(baris.get("varian") or "").strip()
    produk = peta_produk.get(nama_mentah.casefold())
    if not nama_mentah:
        alasan.append("Varian wajib diisi.")
    elif produk is None:
        alasan.append("Varian tidak ditemukan.")
    elif not produk["aktif"]:
        alasan.append("Varian nonaktif tidak dapat dipakai.")

    nilai, alasan_nilai = _validasi_nilai(baris)
    alasan.extend(alasan_nilai)

    if produk is not None and tanggal is not None:
        kunci = (produk["id"], tanggal.isoformat())
        if kunci in kunci_ada or kunci in kunci_batch:
            alasan.append(PESAN_DATA_GANDA)

    if alasan:
        return None, alasan

    kunci = (produk["id"], tanggal.isoformat())
    kunci_batch.add(kunci)
    return {
        "product_id": produk["id"],
        "varian": produk["nama"],
        "tanggal": tanggal.isoformat(),
        **nilai,
    }, []


def _pastikan_peran_input(user: dict | None) -> None:
    if not user or user.get("role") not in PERAN_INPUT:
        raise PermissionError("Akses ditolak.")


# ---------- Simpan dan ubah penjualan ----------

def save_sales(
    rows,
    user: dict,
    db_path=None,
    hari_ini: date | None = None,
) -> dict:
    """Validasi lalu simpan baris penjualan baru (PRD bagian 7 dan 17).

    Kembalikan {"tersimpan": jumlah, "kesalahan": [{"baris", "varian", "alasan"}]}.
    Baris yang salah tidak disimpan; perubahan data lama memakai ubah_penjualan().
    """
    _pastikan_peran_input(user)
    daftar_baris = list(rows)
    hari = hari_ini or date.today()
    conn = get_connection(db_path)
    try:
        with conn:
            peta_produk = _peta_produk(conn)
            kunci_ada = _kunci_penjualan_ada(conn)
            kunci_batch: set = set()
            valid: list[dict] = []
            kesalahan: list[dict] = []

            for nomor, baris in enumerate(daftar_baris, start=1):
                bersih, alasan = _validasi_baris(
                    baris, peta_produk, hari, kunci_ada, kunci_batch
                )
                if alasan:
                    kesalahan.append(
                        {
                            "baris": nomor,
                            "varian": str(baris.get("varian") or "").strip(),
                            "alasan": "; ".join(alasan),
                        }
                    )
                else:
                    valid.append(bersih)

            for data in valid:
                conn.execute(
                    """
                    INSERT INTO sales (
                        product_id, user_id, tanggal, terjual, sisa,
                        stok_habis, promo, libur
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        data["product_id"],
                        user["id"],
                        data["tanggal"],
                        data["terjual"],
                        data["sisa"],
                        data["stok_habis"],
                        data["promo"],
                        data["libur"],
                    ),
                )

            return {"tersimpan": len(valid), "kesalahan": kesalahan}
    finally:
        conn.close()


def ubah_penjualan(
    sale_id: int,
    data: dict,
    user: dict,
    db_path=None,
    hari_ini: date | None = None,
) -> tuple[bool, str]:
    """Ubah data penjualan lama berdasarkan id, tanpa menambah baris (PJ-03).

    Tanggal dan varian tidak diubah di sini; yang diubah adalah terjual, sisa,
    stok_habis, promo, dan libur.
    """
    _pastikan_peran_input(user)
    nilai, alasan = _validasi_nilai(data)
    if alasan:
        return False, "; ".join(alasan)

    conn = get_connection(db_path)
    try:
        with conn:
            hasil = conn.execute(
                """
                UPDATE sales
                SET user_id = ?, terjual = ?, sisa = ?,
                    stok_habis = ?, promo = ?, libur = ?
                WHERE id = ?
                """,
                (
                    user["id"],
                    nilai["terjual"],
                    nilai["sisa"],
                    nilai["stok_habis"],
                    nilai["promo"],
                    nilai["libur"],
                    sale_id,
                ),
            )
            if hasil.rowcount == 0:
                return False, "Data penjualan tidak ditemukan."
            return True, "Perubahan data tersimpan."
    finally:
        conn.close()


def ambil_riwayat_penjualan(db_path=None, batas: int = 100) -> list[dict]:
    """Ambil riwayat transaksi penjualan terbaru untuk ditampilkan."""
    conn = get_connection(db_path)
    try:
        return [
            dict(baris)
            for baris in conn.execute(
                """
                SELECT s.id, s.tanggal, p.nama AS varian, p.kategori,
                       s.terjual, s.sisa, s.stok_habis, s.promo, s.libur,
                       u.username
                FROM sales s
                JOIN products p ON p.id = s.product_id
                JOIN users u ON u.id = s.user_id
                ORDER BY s.tanggal DESC, p.nama COLLATE NOCASE
                LIMIT ?
                """,
                (int(batas),),
            ).fetchall()
        ]
    finally:
        conn.close()


def ambil_penjualan_tanggal(
    tanggal, db_path=None, hanya_aktif: bool = False
) -> list[dict]:
    """Ambil penjualan pada satu tanggal untuk ditampilkan/diubah."""
    tgl = tanggal.isoformat() if isinstance(tanggal, date) else str(tanggal)
    sql = """
        SELECT s.id, s.product_id, p.nama AS varian, p.aktif, s.tanggal,
               s.terjual, s.sisa, s.stok_habis, s.promo, s.libur
        FROM sales s
        JOIN products p ON p.id = s.product_id
        WHERE s.tanggal = ?
    """
    if hanya_aktif:
        sql += " AND p.aktif = 1"
    sql += " ORDER BY p.nama COLLATE NOCASE"
    conn = get_connection(db_path)
    try:
        return [dict(baris) for baris in conn.execute(sql, (tgl,)).fetchall()]
    finally:
        conn.close()


# ---------- CSV (PJ-05, PJ-06, SEC-05) ----------

def validasi_csv(
    nama_file: str | None,
    konten: bytes,
    db_path=None,
    hari_ini: date | None = None,
) -> dict:
    """Validasi file CSV per baris tanpa menyimpan apa pun.

    Kembalikan {"valid": [...], "tidak_valid": [...], "galat_file": None/pesan}.
    """
    hasil = {"valid": [], "tidak_valid": [], "galat_file": None}

    nama = str(nama_file or "").strip().lower()
    if not nama.endswith(".csv"):
        hasil["galat_file"] = "File harus berformat CSV."
        return hasil

    isi = konten or b""
    if len(isi) > MAX_CSV_BYTES:
        hasil["galat_file"] = "Ukuran file melebihi 2 MB."
        return hasil

    try:
        teks = isi.decode("utf-8-sig")
    except UnicodeDecodeError:
        hasil["galat_file"] = "File CSV harus memakai encoding UTF-8."
        return hasil

    reader = csv.DictReader(io.StringIO(teks))
    if reader.fieldnames is None:
        hasil["galat_file"] = "CSV kosong atau tidak memiliki baris judul."
        return hasil
    reader.fieldnames = [
        str(nama_kolom).strip() if nama_kolom is not None else ""
        for nama_kolom in reader.fieldnames
    ]
    kurang = [kolom for kolom in KOLOM_CSV if kolom not in reader.fieldnames]
    if kurang:
        hasil["galat_file"] = (
            "Kolom CSV tidak lengkap: " + ", ".join(kurang) + "."
        )
        return hasil

    conn = get_connection(db_path)
    try:
        peta_produk = _peta_produk(conn)
        kunci_ada = _kunci_penjualan_ada(conn)
    finally:
        conn.close()

    hari = hari_ini or date.today()
    kunci_batch: set = set()

    for baris in reader:
        nomor = reader.line_num
        if None in baris or any(baris.get(kolom) is None for kolom in KOLOM_CSV):
            hasil["tidak_valid"].append(
                {
                    "baris": nomor,
                    "varian": str(baris.get("varian") or "").strip(),
                    "alasan": "Jumlah kolom tidak sesuai dengan judul.",
                }
            )
            continue

        bersih, alasan = _validasi_baris(
            baris, peta_produk, hari, kunci_ada, kunci_batch
        )
        if alasan:
            hasil["tidak_valid"].append(
                {
                    "baris": nomor,
                    "varian": str(baris.get("varian") or "").strip(),
                    "alasan": "; ".join(alasan),
                }
            )
        else:
            bersih["baris"] = nomor
            hasil["valid"].append(bersih)

    return hasil
