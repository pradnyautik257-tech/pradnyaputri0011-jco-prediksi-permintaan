"""Uji perhitungan Dashboard (DB-01 s.d. DB-05, PRD bagian 10)."""

import pytest

from core.db import get_connection, init_db
from pages_app.dashboard import (
    ambil_mae_terakhir,
    ambil_penjualan_dashboard,
    ambil_perbandingan_prediksi,
    ambil_rentang_tanggal,
    buat_csv_data,
    hitung_persentase_terbuang,
    ringkas_harian,
    ringkas_per_varian,
    ringkasan_penjualan,
)


def _buat_db(tmp_path):
    db_path = tmp_path / "dashboard.db"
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
            conn.execute(
                "INSERT INTO products (nama, harga, aktif) VALUES (?, ?, 1)",
                ("Alcapone", 10000),
            )
            conn.execute(
                "INSERT INTO products (nama, harga, aktif) VALUES (?, ?, 1)",
                ("Oreo", 10000),
            )
            # Di luar rentang utama.
            conn.execute(
                """
                INSERT INTO sales (
                    product_id, user_id, tanggal, terjual, sisa,
                    stok_habis, promo, libur
                ) VALUES (1, 2, '2026-12-10', 30, 5, 0, 0, 0)
                """
            )
            data_penjualan = [
                (1, "2026-12-20", 100, 10, 0, 1, 0),
                (2, "2026-12-20", 50, 2, 0, 1, 0),
                (1, "2026-12-21", 80, 0, 1, 0, 0),
                (2, "2026-12-21", 40, 8, 0, 0, 1),
                (1, "2026-12-22", 60, 20, 0, 0, 0),
            ]
            for product_id, tanggal, terjual, sisa, habis, promo, libur in data_penjualan:
                conn.execute(
                    """
                    INSERT INTO sales (
                        product_id, user_id, tanggal, terjual, sisa,
                        stok_habis, promo, libur
                    ) VALUES (?, 2, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        product_id,
                        tanggal,
                        terjual,
                        sisa,
                        habis,
                        promo,
                        libur,
                    ),
                )

            conn.execute(
                "INSERT INTO model_runs (mae_model, mae_baseline) "
                "VALUES (9.5, 7.0)"
            )
            conn.execute(
                "INSERT INTO model_runs (mae_model, mae_baseline) "
                "VALUES (3.25, 5.75)"
            )
            # Prediksi 20 Des: Alcapone punya dua prediksi, yang terbaru dipakai.
            for product_id, tanggal, prediksi, run_id in (
                (1, "2026-12-20", 90, 1),
                (1, "2026-12-20", 110, 2),
                (2, "2026-12-20", 45, 2),
                (1, "2026-12-21", 75, 2),
                (2, "2026-12-21", 50, 2),
                (1, "2026-12-22", 70, 2),
                # Tidak ada penjualan pada tanggal ini: harus diabaikan.
                (1, "2026-12-19", 500, 2),
            ):
                conn.execute(
                    """
                    INSERT INTO predictions (
                        run_id, product_id, tanggal, promo, libur, prediksi
                    ) VALUES (?, ?, ?, 0, 0, ?)
                    """,
                    (run_id, product_id, tanggal, prediksi),
                )
    finally:
        conn.close()
    return db_path


def test_db02_hitung_persentase_terbuang(tmp_path):
    assert hitung_persentase_terbuang(75, 25) == pytest.approx(25.0)
    assert hitung_persentase_terbuang(100, 0) == pytest.approx(0.0)
    assert hitung_persentase_terbuang(0, 10) == pytest.approx(100.0)
    assert hitung_persentase_terbuang(0, 0) == 0.0

    db_path = _buat_db(tmp_path)
    rows = ambil_penjualan_dashboard(
        "2026-12-20", "2026-12-21", db_path=db_path
    )
    ringkasan = ringkasan_penjualan(rows)
    assert ringkasan["total_terjual"] == 270
    assert ringkasan["total_sisa"] == 20
    assert ringkasan["persentase_terbuang"] == pytest.approx(
        20 / 290 * 100
    )
    assert ringkasan["kejadian_stok_habis"] == 1


def test_db01_filter_rentang_tanggal_dan_varian(tmp_path):
    db_path = _buat_db(tmp_path)
    assert ambil_rentang_tanggal(db_path=db_path) == (
        "2026-12-10",
        "2026-12-22",
    )

    satu_tanggal = ambil_penjualan_dashboard(
        "2026-12-21", "2026-12-21", db_path=db_path
    )
    assert len(satu_tanggal) == 2
    assert {baris["varian"] for baris in satu_tanggal} == {
        "Alcapone",
        "Oreo",
    }

    hanya_alcapone = ambil_penjualan_dashboard(
        "2026-12-21", "2026-12-21", product_id=1, db_path=db_path
    )
    assert len(hanya_alcapone) == 1
    assert hanya_alcapone[0]["varian"] == "Alcapone"

    hanya_oreo = ambil_penjualan_dashboard(
        "2026-12-20", "2026-12-22", product_id=2, db_path=db_path
    )
    assert [baris["tanggal"] for baris in hanya_oreo] == [
        "2026-12-20",
        "2026-12-21",
    ]

    assert (
        ambil_penjualan_dashboard(
            "2026-12-01", "2026-12-05", db_path=db_path
        )
        == []
    )


def test_db03_ringkas_harian(tmp_path):
    db_path = _buat_db(tmp_path)
    rows = ambil_penjualan_dashboard(
        "2026-12-20", "2026-12-21", db_path=db_path
    )
    harian = ringkas_harian(rows)
    assert harian == [
        {"tanggal": "2026-12-20", "terjual": 150, "sisa": 12, "stok_habis": 0},
        {"tanggal": "2026-12-21", "terjual": 120, "sisa": 8, "stok_habis": 1},
    ]


def test_db03_ringkas_per_varian_urut_persentase_terbuang(tmp_path):
    db_path = _buat_db(tmp_path)
    rows = ambil_penjualan_dashboard(
        "2026-12-20", "2026-12-21", db_path=db_path
    )
    per_varian = ringkas_per_varian(rows)
    assert [baris["varian"] for baris in per_varian] == ["Oreo", "Alcapone"]
    assert per_varian[0]["terjual"] == 90
    assert per_varian[0]["sisa"] == 10
    assert per_varian[0]["persentase_terbuang"] == pytest.approx(10.0)
    assert per_varian[1]["terjual"] == 180
    assert per_varian[1]["sisa"] == 10
    assert per_varian[1]["persentase_terbuang"] == pytest.approx(
        10 / 190 * 100
    )
    assert ringkas_per_varian([]) == []


def test_db03_prediksi_vs_realisasi_hanya_data_tersimpan(tmp_path):
    db_path = _buat_db(tmp_path)
    banding = ambil_perbandingan_prediksi(
        "2026-12-20", "2026-12-22", db_path=db_path
    )
    assert [baris["tanggal"] for baris in banding] == [
        "2026-12-20",
        "2026-12-21",
        "2026-12-22",
    ]

    # 20 Des: prediksi terbaru Alcapone 110 (bukan 90) + Oreo 45 = 155.
    assert banding[0]["total_prediksi"] == pytest.approx(155.0)
    assert banding[0]["total_realisasi"] == 150
    assert banding[0]["jumlah_varian"] == 2
    assert banding[1]["total_prediksi"] == pytest.approx(125.0)
    assert banding[1]["total_realisasi"] == 120
    assert banding[1]["jumlah_varian"] == 2
    # 22 Des: hanya Alcapone yang punya prediksi dan penjualan.
    assert banding[2]["total_prediksi"] == pytest.approx(70.0)
    assert banding[2]["total_realisasi"] == 60
    assert banding[2]["jumlah_varian"] == 1

    # Filter satu varian.
    alcapone = ambil_perbandingan_prediksi(
        "2026-12-20", "2026-12-22", product_id=1, db_path=db_path
    )
    assert [baris["total_prediksi"] for baris in alcapone] == [
        pytest.approx(110.0),
        pytest.approx(75.0),
        pytest.approx(70.0),
    ]

    # Prediksi tanpa penjualan (19 Des) tidak ikut.
    assert (
        ambil_perbandingan_prediksi(
            "2026-12-19", "2026-12-19", db_path=db_path
        )
        == []
    )
    # Penjualan 10 Des tanpa prediksi tidak ikut.
    assert (
        ambil_perbandingan_prediksi(
            "2026-12-10", "2026-12-10", db_path=db_path
        )
        == []
    )


def test_db04_mae_terakhir_dan_tanpa_data(tmp_path):
    db_path = _buat_db(tmp_path)
    mae = ambil_mae_terakhir(db_path=db_path)
    assert mae["id"] == 2
    assert mae["mae_model"] == pytest.approx(3.25)
    assert mae["mae_baseline"] == pytest.approx(5.75)
    assert mae["dilatih_pada"] is not None

    kosong = tmp_path / "kosong.db"
    init_db(kosong)
    assert ambil_rentang_tanggal(db_path=kosong) is None
    assert ambil_penjualan_dashboard("2026-12-01", "2026-12-31", db_path=kosong) == []
    assert ambil_perbandingan_prediksi("2026-12-01", "2026-12-31", db_path=kosong) == []
    assert ambil_mae_terakhir(db_path=kosong) is None
    assert ringkasan_penjualan([]) == {
        "total_terjual": 0,
        "total_sisa": 0,
        "persentase_terbuang": 0.0,
        "kejadian_stok_habis": 0,
    }
    assert ringkas_harian([]) == []


def test_db05_csv_data_terfilter(tmp_path):
    db_path = _buat_db(tmp_path)
    rows = ambil_penjualan_dashboard(
        "2026-12-21", "2026-12-21", product_id=1, db_path=db_path
    )
    teks = buat_csv_data(rows)
    baris = teks.strip().splitlines()
    assert baris[0] == (
        "tanggal,varian,terjual,sisa,stok_habis,promo,libur"
    )
    assert baris[1] == "2026-12-21,Alcapone,80,0,1,0,0"
    assert len(baris) == 2
