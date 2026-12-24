"""Persediaan stok dari data penjualan tersimpan.

Belum ada tabel stok khusus; stok tersedia tiap varian diambil dari nilai
`sisa` pada catatan penjualan terakhir varian tersebut.
"""

from core import config
from core.db import get_connection

STATUS_AMAN = "Stok aman"
STATUS_RENDAH = "Stok rendah"


def ambil_stok_terakhir(
    db_path=None, hanya_aktif: bool = True, batas_rendah: int | None = None
) -> list[dict]:
    """Stok tersedia tiap varian dari `sisa` penjualan terakhirnya."""
    batas = config.STOK_RENDAH if batas_rendah is None else batas_rendah
    sql = """
        SELECT p.id AS product_id, p.nama, p.kategori, p.harga, p.aktif,
               s.tanggal AS tanggal_terakhir,
               COALESCE(s.sisa, 0) AS stok_tersedia,
               s.stok_habis AS stok_habis_terakhir
        FROM products p
        LEFT JOIN sales s ON s.id = (
            SELECT s2.id
            FROM sales s2
            WHERE s2.product_id = p.id
            ORDER BY s2.tanggal DESC, s2.id DESC
            LIMIT 1
        )
    """
    if hanya_aktif:
        sql += " WHERE p.aktif = 1"
    sql += " ORDER BY p.nama COLLATE NOCASE"
    conn = get_connection(db_path)
    try:
        hasil = []
        for baris in conn.execute(sql).fetchall():
            data = dict(baris)
            data["stok_tersedia"] = int(data["stok_tersedia"] or 0)
            data["status_stok"] = (
                STATUS_RENDAH
                if data["stok_tersedia"] <= batas
                else STATUS_AMAN
            )
            hasil.append(data)
        return hasil
    finally:
        conn.close()


def peta_stok_terakhir(db_path=None) -> dict[int, int]:
    """Peta product_id -> stok tersedia (untuk halaman rekomendasi)."""
    return {
        baris["product_id"]: baris["stok_tersedia"]
        for baris in ambil_stok_terakhir(db_path=db_path, hanya_aktif=False)
    }


def ringkasan_stok(db_path=None, batas_rendah: int | None = None) -> dict:
    """Total stok tersedia dan jumlah varian aktif berstok rendah."""
    daftar = ambil_stok_terakhir(
        db_path=db_path, hanya_aktif=True, batas_rendah=batas_rendah
    )
    return {
        "total_stok": sum(baris["stok_tersedia"] for baris in daftar),
        "jumlah_varian": len(daftar),
        "jumlah_rendah": sum(
            1 for baris in daftar if baris["status_stok"] == STATUS_RENDAH
        ),
    }


def ambil_riwayat_stok(
    db_path=None, product_id: int | None = None, batas: int = 100
) -> list[dict]:
    """Riwayat sisa stok dari catatan penjualan terbaru."""
    sql = """
        SELECT s.id, s.tanggal, s.product_id, p.nama AS varian, p.kategori,
               s.terjual, s.sisa, s.stok_habis
        FROM sales s
        JOIN products p ON p.id = s.product_id
    """
    params: list = []
    if product_id is not None:
        sql += " WHERE s.product_id = ?"
        params.append(product_id)
    sql += " ORDER BY s.tanggal DESC, s.id DESC LIMIT ?"
    params.append(int(batas))
    conn = get_connection(db_path)
    try:
        return [
            dict(baris) for baris in conn.execute(sql, params).fetchall()
        ]
    finally:
        conn.close()
