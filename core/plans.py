"""Rekomendasi, persetujuan, dan pembatalan rencana produksi (PRD bagian 9)."""

import math
import numbers
import re
from datetime import date, datetime
from decimal import Decimal, ROUND_CEILING

from core.db import get_connection

FAKTOR_REKOMENDASI = 1.05  # pengali rekomendasi: prediksi x 1,05
FORMAT_WAKTU = "%Y-%m-%d %H:%M:%S"

PESAN_ALASAN_WAJIB = "Alasan perubahan jumlah wajib diisi."
PESAN_PEMBATALAN_KONFIRMASI = "Pembatalan harus dikonfirmasi."
PESAN_SUDAH_DISETUJUI = "Rencana sudah disetujui."


def _pastikan_manajer(user: dict | None) -> None:
    if not user or user.get("role") != "manajer":
        raise PermissionError("Akses ditolak.")


def _ke_tanggal_iso(nilai) -> str:
    if isinstance(nilai, datetime):
        return nilai.date().isoformat()
    if isinstance(nilai, date):
        return nilai.isoformat()
    teks = str(nilai or "").strip()
    try:
        return datetime.strptime(teks, "%Y-%m-%d").date().isoformat()
    except ValueError:
        raise ValueError("Tanggal harus berformat YYYY-MM-DD.") from None


def _ke_jumlah(nilai) -> int:
    """Jumlah produksi harus bilangan bulat >= 0."""
    if isinstance(nilai, bool):
        raise ValueError("Jumlah harus bilangan bulat >= 0.")
    if isinstance(nilai, numbers.Integral):
        angka = int(nilai)
    elif isinstance(nilai, numbers.Real):
        if not float(nilai).is_integer():
            raise ValueError("Jumlah harus bilangan bulat >= 0.")
        angka = int(nilai)
    elif isinstance(nilai, str) and re.fullmatch(r"[+-]?\d+", nilai.strip()):
        angka = int(nilai.strip())
    else:
        raise ValueError("Jumlah harus bilangan bulat >= 0.")
    if angka < 0:
        raise ValueError("Jumlah harus bilangan bulat >= 0.")
    return angka


def hitung_rekomendasi(prediksi) -> int:
    """RP-01: rekomendasi = prediksi x 1,05, dibulatkan ke atas."""
    nilai = float(prediksi)
    if not math.isfinite(nilai) or nilai < 0:
        raise ValueError("Prediksi harus angka >= 0.")
    perkalian = Decimal(str(nilai)) * Decimal(str(FAKTOR_REKOMENDASI))
    return int(perkalian.to_integral_value(rounding=ROUND_CEILING))


def buat_rencana_draf(
    prediction_id,
    product_id: int,
    tanggal,
    rekomendasi,
    db_path=None,
) -> dict:
    """RP-02: buat rencana baru berstatus 'draf' (atau perbarui draf lama).

    Rencana yang sudah berstatus 'disetujui' tidak ditimpa (RP-05).
    Kembalikan {"plan_id": ..., "diubah": True/False}.
    """
    tanggal_iso = _ke_tanggal_iso(tanggal)
    rekomendasi_bersih = _ke_jumlah(rekomendasi)
    conn = get_connection(db_path)
    try:
        with conn:
            lama = conn.execute(
                "SELECT id, status FROM production_plans "
                "WHERE product_id = ? AND tanggal = ?",
                (product_id, tanggal_iso),
            ).fetchone()
            if lama is not None:
                if lama["status"] == "disetujui":
                    return {"plan_id": lama["id"], "diubah": False}
                conn.execute(
                    """
                    UPDATE production_plans
                    SET prediction_id = ?, rekomendasi = ?,
                        jumlah_disetujui = NULL, alasan = NULL
                    WHERE id = ?
                    """,
                    (prediction_id, rekomendasi_bersih, lama["id"]),
                )
                return {"plan_id": lama["id"], "diubah": True}

            hasil = conn.execute(
                """
                INSERT INTO production_plans (
                    prediction_id, product_id, tanggal, rekomendasi,
                    jumlah_disetujui, status, alasan, approved_by, approved_at
                ) VALUES (?, ?, ?, ?, NULL, 'draf', NULL, NULL, NULL)
                """,
                (prediction_id, product_id, tanggal_iso, rekomendasi_bersih),
            )
            return {"plan_id": hasil.lastrowid, "diubah": True}
    finally:
        conn.close()


def approve_plan(
    plan_id: int,
    jumlah,
    alasan: str | None,
    user: dict,
    db_path=None,
    sekarang: datetime | None = None,
) -> tuple[bool, str]:
    """RP-03/RP-04: setujui rencana dan catat siapa serta kapan.

    Bila jumlah berbeda dari rekomendasi, alasan wajib diisi.
    """
    _pastikan_manajer(user)
    try:
        jumlah_bersih = _ke_jumlah(jumlah)
    except ValueError as galat:
        return False, str(galat)

    alasan_bersih = (alasan or "").strip()
    waktu = (sekarang or datetime.now()).strftime(FORMAT_WAKTU)

    conn = get_connection(db_path)
    try:
        with conn:
            rencana = conn.execute(
                "SELECT id, rekomendasi, status FROM production_plans "
                "WHERE id = ?",
                (plan_id,),
            ).fetchone()
            if rencana is None:
                return False, "Rencana tidak ditemukan."
            if rencana["status"] == "disetujui":
                return False, PESAN_SUDAH_DISETUJUI
            if jumlah_bersih != rencana["rekomendasi"] and not alasan_bersih:
                return False, PESAN_ALASAN_WAJIB

            conn.execute(
                """
                UPDATE production_plans
                SET jumlah_disetujui = ?, status = 'disetujui',
                    alasan = ?, approved_by = ?, approved_at = ?
                WHERE id = ?
                """,
                (
                    jumlah_bersih,
                    alasan_bersih or None,
                    user["id"],
                    waktu,
                    plan_id,
                ),
            )
            return True, "Rencana berhasil disetujui."
    finally:
        conn.close()


def setujui_prediksi(
    hasil_prediksi: dict,
    user: dict,
    penyesuaian: dict | None = None,
    db_path=None,
    sekarang: datetime | None = None,
) -> dict:
    """Buat lalu setujui rencana untuk semua varian pada hasil prediksi.

    penyesuaian: {product_id: {"jumlah": int, "alasan": str}}. Varian tanpa
    riwayat wajib diberi jumlah manual. Rencana yang sudah disetujui tidak
    ditimpa (RP-05). Semua baris divalidasi dulu; bila ada kesalahan tidak
    ada rencana yang disimpan.
    """
    _pastikan_manajer(user)
    tanggal_iso = _ke_tanggal_iso(hasil_prediksi.get("tanggal"))
    peta_penyesuaian = {}
    for kunci, nilai in (penyesuaian or {}).items():
        try:
            peta_penyesuaian[int(kunci)] = nilai or {}
        except (TypeError, ValueError):
            continue

    rencana = []
    kesalahan = []
    for baris in hasil_prediksi.get("hasil", []):
        product_id = baris["product_id"]
        nama = baris["varian"]
        atur = peta_penyesuaian.get(product_id, {})
        prediksi = baris.get("prediksi")

        if prediksi is None:
            if atur.get("jumlah") is None:
                kesalahan.append(
                    f"{nama}: Jumlah manual wajib diisi untuk varian tanpa riwayat."
                )
                continue
            try:
                jumlah = _ke_jumlah(atur["jumlah"])
            except ValueError as galat:
                kesalahan.append(f"{nama}: {galat}")
                continue
            rekomendasi = jumlah
            prediction_id = None
            alasan = (atur.get("alasan") or "").strip() or (
                "Diisi manual (tanpa riwayat)."
            )
        else:
            rekomendasi = hitung_rekomendasi(prediksi)
            prediction_id = baris.get("prediction_id")
            try:
                if atur.get("jumlah") is None:
                    jumlah = rekomendasi
                else:
                    jumlah = _ke_jumlah(atur["jumlah"])
            except ValueError as galat:
                kesalahan.append(f"{nama}: {galat}")
                continue
            alasan = (atur.get("alasan") or "").strip()
            if jumlah != rekomendasi and not alasan:
                kesalahan.append(f"{nama}: {PESAN_ALASAN_WAJIB}")
                continue
            alasan = alasan or None

        rencana.append(
            {
                "prediction_id": prediction_id,
                "product_id": product_id,
                "rekomendasi": rekomendasi,
                "jumlah": jumlah,
                "alasan": alasan,
                "varian": nama,
            }
        )

    if kesalahan:
        return {
            "disetujui": 0,
            "dilewati": 0,
            "kesalahan": kesalahan,
            "plan_ids": [],
        }

    waktu = (sekarang or datetime.now()).strftime(FORMAT_WAKTU)
    disetujui = 0
    dilewati = 0
    plan_ids = []
    conn = get_connection(db_path)
    try:
        with conn:
            for item in rencana:
                lama = conn.execute(
                    "SELECT id, status FROM production_plans "
                    "WHERE product_id = ? AND tanggal = ?",
                    (item["product_id"], tanggal_iso),
                ).fetchone()
                if lama is not None and lama["status"] == "disetujui":
                    # RP-05: rencana disetujui tidak tertimpa prediksi ulang.
                    dilewati += 1
                    continue

                if lama is None:
                    hasil = conn.execute(
                        """
                        INSERT INTO production_plans (
                            prediction_id, product_id, tanggal, rekomendasi,
                            jumlah_disetujui, status, alasan, approved_by,
                            approved_at
                        ) VALUES (?, ?, ?, ?, NULL, 'draf', NULL, NULL, NULL)
                        """,
                        (
                            item["prediction_id"],
                            item["product_id"],
                            tanggal_iso,
                            item["rekomendasi"],
                        ),
                    )
                    plan_id = hasil.lastrowid
                else:
                    plan_id = lama["id"]
                    conn.execute(
                        """
                        UPDATE production_plans
                        SET prediction_id = ?, rekomendasi = ?
                        WHERE id = ? AND status = 'draf'
                        """,
                        (item["prediction_id"], item["rekomendasi"], plan_id),
                    )

                conn.execute(
                    """
                    UPDATE production_plans
                    SET jumlah_disetujui = ?, status = 'disetujui',
                        alasan = ?, approved_by = ?, approved_at = ?
                    WHERE id = ? AND status = 'draf'
                    """,
                    (
                        item["jumlah"],
                        item["alasan"],
                        user["id"],
                        waktu,
                        plan_id,
                    ),
                )
                plan_ids.append(plan_id)
                disetujui += 1

        return {
            "disetujui": disetujui,
            "dilewati": dilewati,
            "kesalahan": [],
            "plan_ids": plan_ids,
        }
    finally:
        conn.close()


def batalkan_persetujuan(
    plan_id: int,
    konfirmasi: bool,
    user: dict,
    db_path=None,
) -> tuple[bool, str]:
    """RP-05: batalkan persetujuan rencana hanya setelah dikonfirmasi."""
    _pastikan_manajer(user)
    if not konfirmasi:
        return False, PESAN_PEMBATALAN_KONFIRMASI

    conn = get_connection(db_path)
    try:
        with conn:
            rencana = conn.execute(
                "SELECT id, status FROM production_plans WHERE id = ?",
                (plan_id,),
            ).fetchone()
            if rencana is None:
                return False, "Rencana tidak ditemukan."
            if rencana["status"] != "disetujui":
                return False, "Rencana belum disetujui."
            conn.execute(
                """
                UPDATE production_plans
                SET status = 'draf', approved_by = NULL, approved_at = NULL
                WHERE id = ?
                """,
                (plan_id,),
            )
            return True, "Persetujuan rencana dibatalkan."
    finally:
        conn.close()


def ambil_rencana_tanggal(
    tanggal, db_path=None, hanya_disetujui: bool = False
) -> list[dict]:
    """Ambil rencana produksi pada satu tanggal untuk ditampilkan."""
    tanggal_iso = _ke_tanggal_iso(tanggal)
    sql = """
        SELECT pp.id, pp.prediction_id, pp.product_id, p.nama AS varian,
               p.kategori, pp.tanggal, pp.rekomendasi,
               pp.jumlah_disetujui, pp.status, pp.alasan, pp.approved_by,
               u.username AS approved_username, pp.approved_at,
               pr.prediksi AS prediksi
        FROM production_plans pp
        JOIN products p ON p.id = pp.product_id
        LEFT JOIN users u ON u.id = pp.approved_by
        LEFT JOIN predictions pr ON pr.id = pp.prediction_id
        WHERE pp.tanggal = ?
    """
    if hanya_disetujui:
        sql += " AND pp.status = 'disetujui'"
    sql += " ORDER BY p.nama COLLATE NOCASE"
    conn = get_connection(db_path)
    try:
        return [dict(baris) for baris in conn.execute(sql, (tanggal_iso,)).fetchall()]
    finally:
        conn.close()


def ambil_prediksi_terbaru_tanggal(tanggal, db_path=None) -> list[dict]:
    """Prediksi terbaru per varian aktif pada satu tanggal target."""
    tanggal_iso = _ke_tanggal_iso(tanggal)
    conn = get_connection(db_path)
    try:
        return [
            dict(baris)
            for baris in conn.execute(
                """
                SELECT pr.id AS prediction_id, pr.product_id,
                       p.nama AS varian, p.kategori, pr.tanggal,
                       pr.promo, pr.libur, pr.prediksi, pr.run_id
                FROM predictions pr
                JOIN products p ON p.id = pr.product_id
                WHERE p.aktif = 1 AND pr.tanggal = ?
                  AND pr.id = (
                      SELECT MAX(pr2.id) FROM predictions pr2
                      WHERE pr2.product_id = pr.product_id
                        AND pr2.tanggal = pr.tanggal
                  )
                ORDER BY p.nama COLLATE NOCASE
                """,
                (tanggal_iso,),
            ).fetchall()
        ]
    finally:
        conn.close()


def ambil_rencana_rentang(
    tanggal_mulai, tanggal_selesai, db_path=None
) -> list[dict]:
    """Semua rencana produksi dalam rentang tanggal (untuk laporan)."""
    conn = get_connection(db_path)
    try:
        return [
            dict(baris)
            for baris in conn.execute(
                """
                SELECT pp.id, pp.tanggal, p.nama AS varian, p.kategori,
                       pp.rekomendasi, pp.jumlah_disetujui, pp.status,
                       pp.alasan, u.username AS approved_username,
                       pp.approved_at, pr.prediksi AS prediksi
                FROM production_plans pp
                JOIN products p ON p.id = pp.product_id
                LEFT JOIN users u ON u.id = pp.approved_by
                LEFT JOIN predictions pr ON pr.id = pp.prediction_id
                WHERE pp.tanggal BETWEEN ? AND ?
                ORDER BY pp.tanggal DESC, p.nama COLLATE NOCASE
                """,
                (_ke_tanggal_iso(tanggal_mulai), _ke_tanggal_iso(tanggal_selesai)),
            ).fetchall()
        ]
    finally:
        conn.close()
