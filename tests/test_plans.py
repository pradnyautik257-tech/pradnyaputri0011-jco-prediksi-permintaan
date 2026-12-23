"""Uji rekomendasi, persetujuan, dan pembatalan rencana (RP-01 s.d. RP-06)."""

from datetime import date, datetime, timedelta

import pytest

from core.db import get_connection, init_db
from core.model import LABEL_MANUAL, predict
from core.plans import (
    PESAN_ALASAN_WAJIB,
    PESAN_PEMBATALAN_KONFIRMASI,
    ambil_rencana_tanggal,
    approve_plan,
    batalkan_persetujuan,
    buat_rencana_draf,
    hitung_rekomendasi,
    setujui_prediksi,
)

MANAJER = {"id": 1, "username": "manajer", "role": "manajer"}
STAF = {"id": 2, "username": "staf", "role": "staf"}
TARGET = "2026-12-24"


@pytest.fixture
def db_rencana(tmp_path):
    """Database sementara: varian Lama (60 hari) dan Tanpa (tanpa riwayat)."""
    db_path = tmp_path / "rencana.db"
    init_db(db_path)
    conn = get_connection(db_path)
    try:
        with conn:
            conn.execute(
                "INSERT INTO users (username, password_hash, role) "
                "VALUES (?, ?, ?)",
                ("manajer", "hash-dummy", "manajer"),
            )
            conn.execute(
                "INSERT INTO users (username, password_hash, role) "
                "VALUES (?, ?, ?)",
                ("staf", "hash-dummy", "staf"),
            )
            for nama in ("Lama", "Tanpa"):
                conn.execute(
                    "INSERT INTO products (nama, harga, aktif) "
                    "VALUES (?, 10000, 1)",
                    (nama,),
                )
            akhir = date(2026, 12, 23)
            for i in range(60):
                tanggal = akhir - timedelta(days=59 - i)
                conn.execute(
                    """
                    INSERT INTO sales (
                        product_id, user_id, tanggal, terjual, sisa,
                        stok_habis, promo, libur
                    ) VALUES (1, 2, ?, ?, 0, 0, 0, 0)
                    """,
                    (tanggal.isoformat(), 40 + (i % 5)),
                )
    finally:
        conn.close()
    return db_path


def rencana_by_id(db_path, plan_id):
    conn = get_connection(db_path)
    try:
        baris = conn.execute(
            "SELECT * FROM production_plans WHERE id = ?", (plan_id,)
        ).fetchone()
        return dict(baris) if baris is not None else None
    finally:
        conn.close()


def semua_rencana(db_path):
    conn = get_connection(db_path)
    try:
        return [
            dict(baris)
            for baris in conn.execute(
                "SELECT * FROM production_plans ORDER BY id"
            ).fetchall()
        ]
    finally:
        conn.close()


def hasil_untuk(db_path, promo=0):
    hasil = predict(TARGET, promo, 0, db_path=db_path)
    per_varian = {baris["varian"]: baris for baris in hasil["hasil"]}
    return hasil, per_varian


def test_rp01_rekomendasi_prediksi_kali_1_05_dibulatkan_ke_atas(db_rencana):
    assert hitung_rekomendasi(62.4) == 66
    assert hitung_rekomendasi(0) == 0
    assert hitung_rekomendasi(20) == 21
    with pytest.raises(ValueError):
        hitung_rekomendasi(-1)

    hasil, per_varian = hasil_untuk(db_rencana)
    lama = per_varian["Lama"]
    rekomendasi = hitung_rekomendasi(lama["prediksi"])

    keluar = setujui_prediksi(
        hasil,
        MANAJER,
        penyesuaian={2: {"jumlah": 25, "alasan": ""}},
        db_path=db_rencana,
    )
    assert keluar["disetujui"] == 2
    assert keluar["kesalahan"] == []

    rencana_lama = [
        r for r in semua_rencana(db_rencana) if r["product_id"] == 1
    ][0]
    assert rencana_lama["rekomendasi"] == rekomendasi
    assert rencana_lama["jumlah_disetujui"] == rekomendasi
    assert rencana_lama["prediction_id"] == lama["prediction_id"]
    assert rencana_lama["status"] == "disetujui"


def test_rp02_rp04_draf_lalu_disetujui_mencatat_siapa_dan_kapan(db_rencana):
    draf = buat_rencana_draf(
        None, 1, TARGET, 66, db_path=db_rencana
    )
    assert draf["diubah"] is True

    rencana = rencana_by_id(db_rencana, draf["plan_id"])
    assert rencana["status"] == "draf"
    assert rencana["rekomendasi"] == 66
    assert rencana["jumlah_disetujui"] is None
    assert rencana["approved_by"] is None
    assert rencana["approved_at"] is None

    waktu = datetime(2026, 12, 23, 20, 15, 0)
    berhasil, pesan = approve_plan(
        draf["plan_id"],
        66,
        "",
        MANAJER,
        db_path=db_rencana,
        sekarang=waktu,
    )
    assert berhasil
    assert pesan == "Rencana berhasil disetujui."

    rencana = rencana_by_id(db_rencana, draf["plan_id"])
    assert rencana["status"] == "disetujui"
    assert rencana["jumlah_disetujui"] == 66
    assert rencana["alasan"] is None
    assert rencana["approved_by"] == 1
    assert rencana["approved_at"] == "2026-12-23 20:15:00"

    # Staf tidak boleh menyetujui; rencana yang sudah disetujui tidak berubah.
    with pytest.raises(PermissionError):
        approve_plan(
            draf["plan_id"], 70, "ubah", STAF, db_path=db_rencana
        )
    berhasil, pesan = approve_plan(
        draf["plan_id"], 70, "ubah", MANAJER, db_path=db_rencana
    )
    assert not berhasil
    assert pesan == "Rencana sudah disetujui."
    assert rencana_by_id(db_rencana, draf["plan_id"]) == rencana


def test_rp03_ubah_jumlah_tanpa_alasan_ditolak(db_rencana):
    draf = buat_rencana_draf(None, 1, TARGET, 66, db_path=db_rencana)

    for alasan in ("", "   ", None):
        berhasil, pesan = approve_plan(
            draf["plan_id"], 70, alasan, MANAJER, db_path=db_rencana
        )
        assert not berhasil
        assert pesan == PESAN_ALASAN_WAJIB
        assert pesan == "Alasan perubahan jumlah wajib diisi."
        rencana = rencana_by_id(db_rencana, draf["plan_id"])
        assert rencana["status"] == "draf"
        assert rencana["jumlah_disetujui"] is None
        assert rencana["approved_by"] is None

    berhasil, _ = approve_plan(
        draf["plan_id"],
        70,
        "Permintaan naik",
        MANAJER,
        db_path=db_rencana,
        sekarang=datetime(2026, 12, 23, 21, 0, 0),
    )
    assert berhasil
    rencana = rencana_by_id(db_rencana, draf["plan_id"])
    assert rencana["jumlah_disetujui"] == 70
    assert rencana["alasan"] == "Permintaan naik"
    assert rencana["status"] == "disetujui"

    # Uji tingkat setujui_prediksi: satu baris salah membatalkan semua.
    hasil, per_varian = hasil_untuk(db_rencana)
    rekomendasi = hitung_rekomendasi(per_varian["Lama"]["prediksi"])
    keluar = setujui_prediksi(
        hasil,
        MANAJER,
        penyesuaian={
            1: {"jumlah": rekomendasi + 5, "alasan": ""},
            2: {"jumlah": 25, "alasan": ""},
        },
        db_path=db_rencana,
    )
    assert keluar["disetujui"] == 0
    assert keluar["dilewati"] == 0
    assert any(PESAN_ALASAN_WAJIB in pesan for pesan in keluar["kesalahan"])
    assert len(semua_rencana(db_rencana)) == 1  # hanya draf awal tadi


def test_rp05_rencana_disetujui_tidak_tertimpa_dan_pembatalan_dikonfirmasi(
    db_rencana,
):
    hasil1, per_varian1 = hasil_untuk(db_rencana, promo=0)
    keluar1 = setujui_prediksi(
        hasil1,
        MANAJER,
        penyesuaian={2: {"jumlah": 25, "alasan": ""}},
        db_path=db_rencana,
        sekarang=datetime(2026, 12, 23, 21, 0, 0),
    )
    assert keluar1["disetujui"] == 2

    rencana_lama_awal = [
        r for r in semua_rencana(db_rencana) if r["product_id"] == 1
    ][0]
    plan_id = rencana_lama_awal["id"]
    assert rencana_lama_awal["status"] == "disetujui"
    assert rencana_lama_awal["prediction_id"] == (
        per_varian1["Lama"]["prediction_id"]
    )

    # Prediksi ulang dengan promo berbeda lalu coba setujui lagi.
    hasil2, per_varian2 = hasil_untuk(db_rencana, promo=1)
    keluar2 = setujui_prediksi(
        hasil2,
        MANAJER,
        penyesuaian={
            1: {"jumlah": 999, "alasan": "coba timpa"},
            2: {"jumlah": 30, "alasan": ""},
        },
        db_path=db_rencana,
        sekarang=datetime(2026, 12, 23, 22, 0, 0),
    )
    assert keluar2["disetujui"] == 0
    assert keluar2["dilewati"] == 2
    assert keluar2["kesalahan"] == []
    assert len(semua_rencana(db_rencana)) == 2
    assert rencana_by_id(db_rencana, plan_id) == rencana_lama_awal

    # buat_rencana_draf juga tidak menimpa rencana yang sudah disetujui.
    draf = buat_rencana_draf(
        None, 1, TARGET, 1000, db_path=db_rencana
    )
    assert draf["plan_id"] == plan_id
    assert draf["diubah"] is False
    assert rencana_by_id(db_rencana, plan_id) == rencana_lama_awal

    # Pembatalan tanpa konfirmasi ditolak.
    berhasil, pesan = batalkan_persetujuan(
        plan_id, False, MANAJER, db_path=db_rencana
    )
    assert not berhasil
    assert pesan == PESAN_PEMBATALAN_KONFIRMASI
    assert pesan == "Pembatalan harus dikonfirmasi."
    assert rencana_by_id(db_rencana, plan_id)["status"] == "disetujui"

    # Staf tidak boleh membatalkan.
    with pytest.raises(PermissionError):
        batalkan_persetujuan(plan_id, True, STAF, db_path=db_rencana)
    assert rencana_by_id(db_rencana, plan_id)["status"] == "disetujui"

    # Dengan konfirmasi: status kembali draf, jejak persetujuan dihapus.
    berhasil, pesan = batalkan_persetujuan(
        plan_id, True, MANAJER, db_path=db_rencana
    )
    assert berhasil
    assert pesan == "Persetujuan rencana dibatalkan."
    dibatalkan = rencana_by_id(db_rencana, plan_id)
    assert dibatalkan["status"] == "draf"
    assert dibatalkan["approved_by"] is None
    assert dibatalkan["approved_at"] is None

    # Setelah dibatalkan, prediksi ulang boleh mengganti draf dan menyetujuinya.
    rekomendasi_baru = hitung_rekomendasi(per_varian2["Lama"]["prediksi"])
    keluar3 = setujui_prediksi(
        hasil2,
        MANAJER,
        penyesuaian={
            1: {"jumlah": rekomendasi_baru, "alasan": ""},
            2: {"jumlah": 30, "alasan": ""},
        },
        db_path=db_rencana,
    )
    assert keluar3["disetujui"] == 1
    assert keluar3["dilewati"] == 1
    rencana_baru = rencana_by_id(db_rencana, plan_id)
    assert rencana_baru["status"] == "disetujui"
    assert rencana_baru["prediction_id"] == (
        per_varian2["Lama"]["prediction_id"]
    )
    assert rencana_baru["rekomendasi"] == rekomendasi_baru
    assert rencana_baru["jumlah_disetujui"] == rekomendasi_baru


def test_rp06_hanya_rencana_disetujui_yang_dikembalikan_untuk_staf(db_rencana):
    # Rencana disetujui untuk Lama.
    draf_lama = buat_rencana_draf(None, 1, TARGET, 66, db_path=db_rencana)
    berhasil, _ = approve_plan(
        draf_lama["plan_id"], 66, "", MANAJER, db_path=db_rencana
    )
    assert berhasil
    # Rencana masih draf untuk Tanpa.
    buat_rencana_draf(None, 2, TARGET, 30, db_path=db_rencana)

    semua = ambil_rencana_tanggal(TARGET, db_path=db_rencana)
    assert {r["varian"] for r in semua} == {"Lama", "Tanpa"}

    disetujui = ambil_rencana_tanggal(
        TARGET, db_path=db_rencana, hanya_disetujui=True
    )
    assert [r["varian"] for r in disetujui] == ["Lama"]
    assert disetujui[0]["status"] == "disetujui"
    assert disetujui[0]["approved_username"] == "manajer"
    assert all(r["status"] == "disetujui" for r in disetujui)


def test_isian_manual_untuk_varian_tanpa_riwayat(db_rencana):
    hasil, per_varian = hasil_untuk(db_rencana)
    tanpa = per_varian["Tanpa"]
    assert tanpa["prediksi"] is None
    assert tanpa["rata4minggu"] is None
    assert tanpa["label"] == LABEL_MANUAL
    assert tanpa["prediction_id"] is None

    # Tanpa jumlah manual: seluruh persetujuan ditolak, belum ada yang tersimpan.
    gagal = setujui_prediksi(hasil, MANAJER, db_path=db_rencana)
    assert gagal["disetujui"] == 0
    assert any(
        "Jumlah manual wajib diisi untuk varian tanpa riwayat." in pesan
        for pesan in gagal["kesalahan"]
    )
    assert semua_rencana(db_rencana) == []

    # Jumlah manual pecahan/negatif ditolak.
    for nilai in (2.5, -3, "abc"):
        salah = setujui_prediksi(
            hasil,
            MANAJER,
            penyesuaian={2: {"jumlah": nilai, "alasan": ""}},
            db_path=db_rencana,
        )
        assert salah["disetujui"] == 0
        assert any(
            "Jumlah harus bilangan bulat >= 0." in pesan
            for pesan in salah["kesalahan"]
        )
        assert semua_rencana(db_rencana) == []

    # Isian manual valid: prediction_id NULL, rekomendasi = jumlah manual.
    keluar = setujui_prediksi(
        hasil,
        MANAJER,
        penyesuaian={2: {"jumlah": 25, "alasan": ""}},
        db_path=db_rencana,
        sekarang=datetime(2026, 12, 23, 22, 30, 0),
    )
    assert keluar["disetujui"] == 2
    assert keluar["kesalahan"] == []

    rencana_tanpa = [
        r for r in semua_rencana(db_rencana) if r["product_id"] == 2
    ][0]
    assert rencana_tanpa["prediction_id"] is None
    assert rencana_tanpa["rekomendasi"] == 25
    assert rencana_tanpa["jumlah_disetujui"] == 25
    assert rencana_tanpa["status"] == "disetujui"
    assert rencana_tanpa["alasan"] == "Diisi manual (tanpa riwayat)."
    assert rencana_tanpa["approved_by"] == 1
    assert rencana_tanpa["approved_at"] == "2026-12-23 22:30:00"

    rencana_lama = [
        r for r in semua_rencana(db_rencana) if r["product_id"] == 1
    ][0]
    assert rencana_lama["prediction_id"] == (
        per_varian["Lama"]["prediction_id"]
    )
    assert rencana_lama["rekomendasi"] == hitung_rekomendasi(
        per_varian["Lama"]["prediksi"]
    )
    assert rencana_lama["jumlah_disetujui"] == rencana_lama["rekomendasi"]


def test_rata_rata_4_minggu_hasil_prediksi_berdampingan_dengan_prediksi(
    db_rencana,
):
    hasil, per_varian = hasil_untuk(db_rencana)
    assert per_varian["Lama"]["prediksi"] is not None
    assert per_varian["Lama"]["rata4minggu"] is not None
    assert per_varian["Lama"]["rata4minggu"] >= 0
    assert per_varian["Tanpa"]["rata4minggu"] is None
    assert hasil["tanggal"] == TARGET
