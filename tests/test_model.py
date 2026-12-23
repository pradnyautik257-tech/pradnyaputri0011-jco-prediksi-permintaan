"""Uji model prediksi (AI-01 s.d. AI-06, AI-04 kebocoran, NF-01)."""

import shutil
from datetime import date, timedelta
from pathlib import Path

import pytest
from sklearn.ensemble import RandomForestRegressor

from core import config
from core.db import get_connection, init_db
from core.model import (
    FITUR,
    LABEL_BELUM_CUKUP,
    LABEL_MANUAL,
    LABEL_MODEL,
    PESAN_HARI_SEBELUMNYA,
    predict,
    train_model,
)
from scripts import seed as seed_module

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture
def db_seed(tmp_path, monkeypatch):
    """Database sementara berisi 180 hari data dummy sampai 22 Des 2026."""
    monkeypatch.setattr(config, "DEMO_MANAGER_PASSWORD", "uji-manajer")
    monkeypatch.setattr(config, "DEMO_STAFF_PASSWORD", "uji-staf")
    db_path = tmp_path / "seed.db"
    seed_module.seed(db_path=db_path, tanggal_acuan=date(2026, 12, 23))
    return db_path


def hitung_baris(db_path, tabel):
    conn = get_connection(db_path)
    try:
        return conn.execute(f"SELECT COUNT(*) FROM {tabel}").fetchone()[0]
    finally:
        conn.close()


def buat_db_sintetis(db_path, produk, penjualan):
    """produk: list (nama, aktif); penjualan: list (nama, tanggal, terjual)."""
    init_db(db_path)
    conn = get_connection(db_path)
    try:
        with conn:
            conn.execute(
                "INSERT INTO users (username, password_hash, role) "
                "VALUES (?, ?, ?)",
                ("staf", "hash-dummy", "staf"),
            )
            ids = {}
            for nama, aktif in produk:
                hasil = conn.execute(
                    "INSERT INTO products (nama, harga, aktif) VALUES (?, ?, ?)",
                    (nama, 10000, aktif),
                )
                ids[nama] = hasil.lastrowid
            for nama, tanggal, terjual in penjualan:
                conn.execute(
                    """
                    INSERT INTO sales (
                        product_id, user_id, tanggal, terjual, sisa,
                        stok_habis, promo, libur
                    ) VALUES (?, 1, ?, ?, 0, 0, 0, 0)
                    """,
                    (ids[nama], tanggal.isoformat(), terjual),
                )
    finally:
        conn.close()
    return ids


def test_ai01_model_dilatih_dari_data_tersimpan_dengan_randomforest_42(db_seed):
    assert FITUR == (
        "varian",
        "hari",
        "bulan",
        "promo",
        "libur",
        "lag_1",
        "lag_2",
        "lag_3",
        "lag_4",
        "lag_5",
        "lag_6",
        "lag_7",
        "rata4minggu",
    )
    jumlah_penjualan_awal = hitung_baris(db_seed, "sales")
    info = train_model(db_path=db_seed, tanggal_target="2026-12-24")

    assert isinstance(info["model"], RandomForestRegressor)
    assert info["model"].get_params()["random_state"] == 42
    assert info["model"].n_features_in_ == len(FITUR) == 13
    assert len(info["model"].estimators_) > 0

    # 180 hari: 28 hari pembentuk fitur, 122 latih, 30 uji per varian.
    assert info["jumlah_latih"] == 8 * 122
    assert info["jumlah_uji"] == 8 * 30
    assert info["tanggal_latih_awal"] == "2026-07-24"
    assert info["tanggal_latih_akhir"] == "2026-11-22"
    assert info["tanggal_uji_awal"] == "2026-11-23"
    assert info["tanggal_uji_akhir"] == "2026-12-22"
    assert info["tanggal_latih_akhir"] < info["tanggal_uji_awal"]
    assert info["mae_model"] >= 0
    assert info["mae_baseline"] >= 0

    # Pelatihan tidak mengubah data penjualan.
    assert hitung_baris(db_seed, "sales") == jumlah_penjualan_awal


def test_ai05_mae_model_dan_baseline_disimpan_setiap_pelatihan(db_seed):
    pertama = train_model(db_path=db_seed, tanggal_target="2026-12-24")
    kedua = train_model(db_path=db_seed, tanggal_target="2026-12-24")

    conn = get_connection(db_seed)
    try:
        baris = conn.execute(
            "SELECT id, mae_model, mae_baseline FROM model_runs ORDER BY id"
        ).fetchall()
    finally:
        conn.close()

    assert len(baris) == 2
    assert baris[0]["id"] == pertama["run_id"]
    assert baris[1]["id"] == kedua["run_id"]
    assert baris[0]["mae_model"] == pytest.approx(pertama["mae_model"])
    assert baris[0]["mae_baseline"] == pytest.approx(pertama["mae_baseline"])
    assert baris[1]["mae_model"] == pytest.approx(kedua["mae_model"])
    assert baris[1]["mae_baseline"] == pytest.approx(kedua["mae_baseline"])
    # Hasil deterministik pada data yang sama.
    assert pertama["mae_model"] == pytest.approx(kedua["mae_model"])
    assert pertama["mae_baseline"] == pytest.approx(kedua["mae_baseline"])


def test_ai02_nf01_prediksi_8_varian_non_negatif_dan_di_bawah_5_detik(db_seed):
    hasil = predict("2026-12-23", 0, 0, db_path=db_seed)

    assert hasil["run_id"] is not None
    assert hasil["mae_model"] is not None
    assert hasil["mae_baseline"] is not None
    assert hasil["jumlah_latih"] == 8 * 122
    assert hasil["jumlah_uji"] == 8 * 30
    assert len(hasil["hasil"]) == 8

    for baris in hasil["hasil"]:
        assert baris["label"] == LABEL_MODEL
        assert baris["sumber"] == "model"
        assert baris["prediksi"] is not None
        assert baris["prediksi"] >= 0
        assert baris["run_id"] == hasil["run_id"]
        assert baris["prediction_id"] is not None

    # NF-01: prediksi 8 varian harus <= 5 detik (termasuk latih).
    assert hasil["waktu_detik"] < 5.0

    conn = get_connection(db_seed)
    try:
        runs = conn.execute("SELECT id FROM model_runs").fetchall()
        prediksi = conn.execute(
            "SELECT run_id, prediksi FROM predictions"
        ).fetchall()
    finally:
        conn.close()
    assert [baris["id"] for baris in runs] == [hasil["run_id"]]
    assert len(prediksi) == 8
    assert all(baris["run_id"] == hasil["run_id"] for baris in prediksi)
    assert all(baris["prediksi"] >= 0 for baris in prediksi)


def test_ai03_riwayat_kurang_28_hari_rata_rata_dan_tanpa_riwayat_manual(
    tmp_path,
):
    db_path = tmp_path / "kurang.db"
    akhir = date(2026, 12, 23)
    penjualan = []
    for i in range(60):
        penjualan.append(
            ("Lama", akhir - timedelta(days=59 - i), 40 + (i % 5))
        )
    for i, nilai in enumerate((10, 20, 30, 40, 50)):
        penjualan.append(
            ("Baru", date(2026, 12, 19) + timedelta(days=i), nilai)
        )
    ids = buat_db_sintetis(
        db_path,
        [("Lama", 1), ("Baru", 1), ("Tanpa", 1)],
        penjualan,
    )

    hasil = predict("2026-12-24", 0, 0, db_path=db_path)
    per_varian = {baris["varian"]: baris for baris in hasil["hasil"]}

    assert per_varian["Lama"]["sumber"] == "model"
    assert per_varian["Lama"]["label"] == LABEL_MODEL
    assert per_varian["Lama"]["prediksi"] >= 0

    baru = per_varian["Baru"]
    assert baru["sumber"] == "rata-rata"
    assert baru["label"] == LABEL_BELUM_CUKUP
    assert baru["prediksi"] == pytest.approx(30.0)
    assert baru["run_id"] is None
    assert baru["prediction_id"] is not None

    tanpa = per_varian["Tanpa"]
    assert tanpa["prediksi"] is None
    assert tanpa["label"] == LABEL_MANUAL
    assert tanpa["prediction_id"] is None
    assert tanpa["run_id"] is None

    conn = get_connection(db_path)
    try:
        baris_prediksi = conn.execute(
            "SELECT product_id, run_id FROM predictions"
        ).fetchall()
    finally:
        conn.close()
    assert len(baris_prediksi) == 2
    peta_run = {baris["product_id"]: baris["run_id"] for baris in baris_prediksi}
    assert peta_run[ids["Lama"]] == hasil["run_id"]
    assert peta_run[ids["Baru"]] is None
    assert ids["Tanpa"] not in peta_run


def test_ai04_data_pada_atau_setelah_tanggal_target_tidak_mempengaruhi_prediksi(
    db_seed, tmp_path
):
    target = "2026-12-10"
    hasil_sebelum = predict(target, 1, 0, db_path=db_seed)

    # Salin database setelah prediksi pertama, lalu ubah data mulai target.
    db_sesudah = tmp_path / "sesudah.db"
    shutil.copyfile(db_seed, db_sesudah)

    # Ubah data mulai tanggal target dan tambah data setelah target.
    conn = get_connection(db_sesudah)
    try:
        with conn:
            conn.execute(
                """
                UPDATE sales
                SET terjual = 999, sisa = 0, stok_habis = 1,
                    promo = 1 - promo, libur = 1 - libur
                WHERE tanggal >= ?
                """,
                (target,),
            )
            for produk in conn.execute(
                "SELECT id FROM products WHERE aktif = 1"
            ).fetchall():
                conn.execute(
                    """
                    INSERT INTO sales (
                        product_id, user_id, tanggal, terjual, sisa,
                        stok_habis, promo, libur
                    ) VALUES (?, 1, ?, 8888, 0, 1, 1, 1)
                    """,
                    (produk["id"], "2026-12-24"),
                )
    finally:
        conn.close()

    hasil_sesudah = predict(target, 1, 0, db_path=db_sesudah)

    def ringkas(hasil):
        return [
            (baris["varian"], baris["prediksi"], baris["label"])
            for baris in hasil["hasil"]
        ]

    assert ringkas(hasil_sesudah) == ringkas(hasil_sebelum)
    assert hasil_sesudah["mae_model"] == pytest.approx(
        hasil_sebelum["mae_model"]
    )
    assert hasil_sesudah["mae_baseline"] == pytest.approx(
        hasil_sebelum["mae_baseline"]
    )
    assert hasil_sesudah["jumlah_latih"] == hasil_sebelum["jumlah_latih"]
    assert hasil_sesudah["jumlah_uji"] == hasil_sebelum["jumlah_uji"]
    assert hasil_sesudah["run_id"] != hasil_sebelum["run_id"]


def test_ai06_peringatan_bila_data_hari_sebelumnya_belum_diisi(db_seed):
    # Data seed berakhir 22 Desember 2026.
    hasil_lengkap = predict("2026-12-23", 0, 0, db_path=db_seed)
    assert hasil_lengkap["peringatan"] is None

    hasil_kosong = predict("2026-12-24", 0, 0, db_path=db_seed)
    assert hasil_kosong["peringatan"] == PESAN_HARI_SEBELUMNYA
    assert hasil_kosong["peringatan"] == "Data hari sebelumnya belum diisi."
    assert all(
        baris["prediksi"] is not None and baris["prediksi"] >= 0
        for baris in hasil_kosong["hasil"]
    )
