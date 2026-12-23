"""Uji antarmuka Tahap 6: Setujui di Prediksi dan layar Rencana produksi."""

from datetime import date, datetime, timedelta

import pytest
from streamlit.testing.v1 import AppTest

from core import config
from core.db import get_connection, init_db
from core.plans import (
    ambil_rencana_tanggal,
    approve_plan,
    buat_rencana_draf,
    hitung_rekomendasi,
)

USER_MANAJER = {"id": 1, "username": "manajer", "role": "manajer"}
USER_STAF = {"id": 2, "username": "staf", "role": "staf"}


@pytest.fixture
def db_tahap6(tmp_path, monkeypatch):
    """Database sementara: 2 varian aktif dan 60 hari data sampai kemarin."""
    db_path = tmp_path / "tahap6.db"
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
            ids = {}
            for nama in ("Alcapone", "Oreo"):
                hasil = conn.execute(
                    "INSERT INTO products (nama, harga, aktif) "
                    "VALUES (?, 10000, 1)",
                    (nama,),
                )
                ids[nama] = hasil.lastrowid
            kemarin = date.today() - timedelta(days=1)
            for nama, product_id in ids.items():
                for i in range(60):
                    tanggal = kemarin - timedelta(days=59 - i)
                    terjual = 40 + (i % 7) + (5 if nama == "Alcapone" else 0)
                    conn.execute(
                        """
                        INSERT INTO sales (
                            product_id, user_id, tanggal, terjual, sisa,
                            stok_habis, promo, libur
                        ) VALUES (?, 2, ?, ?, 0, 0, 0, 0)
                        """,
                        (product_id, tanggal.isoformat(), terjual),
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


def prediksi_hasil(db_path):
    conn = get_connection(db_path)
    try:
        baris = conn.execute(
            "SELECT product_id, prediksi FROM predictions "
            "WHERE tanggal = ? ORDER BY id",
            (date.today().isoformat(),),
        ).fetchall()
        return {b["product_id"]: b["prediksi"] for b in baris}
    finally:
        conn.close()


def test_setujui_di_layar_prediksi_membuat_rencana_disetujui(db_tahap6):
    at = buka_halaman("prediksi", USER_MANAJER)
    at.button(key="tombol_prediksi").click().run()
    assert len(at.exception) == 0

    # Prediksi dan rata-rata 4 minggu tampil berdampingan di tabel.
    tabel = at.dataframe[-1].value
    assert "Prediksi terjual" in tabel.columns
    assert "Rata-rata 4 minggu" in tabel.columns
    assert "Rekomendasi" in tabel.columns

    at.button(key="tombol_setujui_prediksi").click().run()
    assert len(at.exception) == 0
    assert any(
        "2 rencana produksi disetujui." in sukses.value
        for sukses in at.success
    )

    rencana = ambil_rencana_tanggal(
        date.today().isoformat(), db_path=db_tahap6
    )
    assert len(rencana) == 2
    prediksi = prediksi_hasil(db_tahap6)
    for baris in rencana:
        assert baris["status"] == "disetujui"
        assert baris["jumlah_disetujui"] == baris["rekomendasi"]
        assert baris["rekomendasi"] == hitung_rekomendasi(
            prediksi[baris["product_id"]]
        )
        assert baris["approved_by"] == 1
        assert baris["approved_username"] == "manajer"
        assert baris["approved_at"] is not None


def test_rp03_layar_prediksi_menolak_ubah_jumlah_tanpa_alasan(db_tahap6):
    at = buka_halaman("prediksi", USER_MANAJER)
    at.button(key="tombol_prediksi").click().run()

    # Varian pertama (Alcapone): ubah jumlah tanpa alasan.
    jumlah_awal = at.number_input[0].value
    at.number_input[0].set_value(jumlah_awal + 5)
    at.button(key="tombol_setujui_prediksi").click().run()
    assert len(at.exception) == 0
    assert any(
        "Alasan perubahan jumlah wajib diisi." in galat.value
        for galat in at.error
    )
    assert ambil_rencana_tanggal(
        date.today().isoformat(), db_path=db_tahap6
    ) == []

    # Isi alasan lalu setujui: jumlah berubah dan alasan tersimpan.
    at.text_input[0].set_value("Tambahan permintaan")
    at.button(key="tombol_setujui_prediksi").click().run()
    assert any(
        "2 rencana produksi disetujui." in sukses.value
        for sukses in at.success
    )
    rencana = {
        r["varian"]: r
        for r in ambil_rencana_tanggal(
            date.today().isoformat(), db_path=db_tahap6
        )
    }
    assert rencana["Alcapone"]["jumlah_disetujui"] == jumlah_awal + 5
    assert rencana["Alcapone"]["alasan"] == "Tambahan permintaan"
    assert rencana["Oreo"]["jumlah_disetujui"] == rencana["Oreo"]["rekomendasi"]
    assert rencana["Oreo"]["alasan"] is None


def test_rp05_rp06_layar_rencana_produksi_staf_dan_manajer(db_tahap6):
    hari_ini = date.today()
    draf_alcapone = buat_rencana_draf(
        None, 1, hari_ini, 66, db_path=db_tahap6
    )
    berhasil, _ = approve_plan(
        draf_alcapone["plan_id"],
        66,
        "",
        USER_MANAJER,
        db_path=db_tahap6,
        sekarang=datetime(2026, 12, 23, 21, 0, 0),
    )
    assert berhasil
    buat_rencana_draf(None, 2, hari_ini, 50, db_path=db_tahap6)

    # Staf hanya melihat rencana disetujui (Alcapone), bukan draf (Oreo).
    at_staf = buka_halaman("rencana_produksi", USER_STAF)
    assert len(at_staf.exception) == 0
    tabel_staf = at_staf.dataframe[-1].value
    assert list(tabel_staf["Varian"]) == ["Alcapone"]
    assert list(tabel_staf["Status"]) == ["Disetujui"]
    assert len(at_staf.checkbox) == 0
    assert len(at_staf.button) == 0

    # Manajer melihat keduanya dan dapat membatalkan dengan konfirmasi.
    at_manajer = buka_halaman("rencana_produksi", USER_MANAJER)
    tabel_manajer = at_manajer.dataframe[-1].value
    assert set(tabel_manajer["Varian"]) == {"Alcapone", "Oreo"}
    assert set(tabel_manajer["Status"]) == {"Disetujui", "Draf"}

    tombol_batal = at_manajer.button(key=f"tombol_batal_{draf_alcapone['plan_id']}")
    assert tombol_batal.disabled is True
    at_manajer.checkbox(
        key=f"konfirmasi_batal_{draf_alcapone['plan_id']}"
    ).set_value(True).run()
    at_manajer.button(
        key=f"tombol_batal_{draf_alcapone['plan_id']}"
    ).click().run()
    assert any(
        "Persetujuan rencana dibatalkan." in sukses.value
        for sukses in at_manajer.success
    )
    rencana = {
        r["varian"]: r
        for r in ambil_rencana_tanggal(
            hari_ini.isoformat(), db_path=db_tahap6
        )
    }
    assert rencana["Alcapone"]["status"] == "draf"
    assert rencana["Alcapone"]["approved_by"] is None

    # Setelah dibatalkan, staf tidak lagi melihat rencana Alcapone.
    at_staf = buka_halaman("rencana_produksi", USER_STAF)
    assert len(at_staf.dataframe) == 0
    assert any(
        "Belum ada rencana produksi yang disetujui" in info.value
        for info in at_staf.info
    )


def test_isian_manual_varian_tanpa_riwayat_di_layar_prediksi(
    tmp_path, monkeypatch
):
    db_path = tmp_path / "manual.db"
    init_db(db_path)
    conn = get_connection(db_path)
    try:
        with conn:
            conn.execute(
                "INSERT INTO users (username, password_hash, role) "
                "VALUES (?, ?, ?)",
                ("manajer", "hash-dummy", "manajer"),
            )
            for nama in ("Lama", "Tanpa"):
                conn.execute(
                    "INSERT INTO products (nama, harga, aktif) "
                    "VALUES (?, 10000, 1)",
                    (nama,),
                )
            kemarin = date.today() - timedelta(days=1)
            for i in range(60):
                tanggal = kemarin - timedelta(days=59 - i)
                conn.execute(
                    """
                    INSERT INTO sales (
                        product_id, user_id, tanggal, terjual, sisa,
                        stok_habis, promo, libur
                    ) VALUES (1, 1, ?, ?, 0, 0, 0, 0)
                    """,
                    (tanggal.isoformat(), 40 + (i % 5)),
                )
    finally:
        conn.close()
    monkeypatch.setattr(config, "DB_PATH", db_path)
    import core.db as db_module

    monkeypatch.setattr(db_module, "DB_PATH", db_path)

    at = buka_halaman("prediksi", USER_MANAJER)
    at.button(key="tombol_prediksi").click().run()
    assert len(at.exception) == 0
    assert len(at.number_input) == 2
    # Urutan varian: Lama (model), Tanpa (manual, kosong).
    assert at.number_input[1].value is None

    # Belum diisi manual: Setujui ditolak dan belum ada rencana tersimpan.
    at.button(key="tombol_setujui_prediksi").click().run()
    assert any(
        "Jumlah manual wajib diisi untuk varian tanpa riwayat." in galat.value
        for galat in at.error
    )
    assert ambil_rencana_tanggal(
        date.today().isoformat(), db_path=db_path
    ) == []

    # Isi manual 25 lalu setujui.
    at.number_input[1].set_value(25)
    at.button(key="tombol_setujui_prediksi").click().run()
    assert any(
        "2 rencana produksi disetujui." in sukses.value
        for sukses in at.success
    )
    rencana = {
        r["varian"]: r
        for r in ambil_rencana_tanggal(
            date.today().isoformat(), db_path=db_path
        )
    }
    assert rencana["Tanpa"]["prediction_id"] is None
    assert rencana["Tanpa"]["rekomendasi"] == 25
    assert rencana["Tanpa"]["jumlah_disetujui"] == 25
    assert rencana["Lama"]["prediction_id"] is not None
