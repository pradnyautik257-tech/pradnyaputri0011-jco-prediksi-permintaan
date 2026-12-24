"""Uji antarmuka Dashboard (Tahap 7, DB-01 s.d. DB-05)."""

from streamlit.testing.v1 import AppTest

from core import config
from core.db import get_connection, init_db

USER_MANAJER = {"id": 1, "username": "manajer", "role": "manajer"}


def _siapkan_db(tmp_path, monkeypatch, dengan_penjualan=True, dengan_prediksi=False):
    db_path = tmp_path / "dashboard_ui.db"
    init_db(db_path)
    if dengan_penjualan:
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
                for product_id, tanggal, terjual, sisa, habis, promo, libur in (
                    (1, "2026-12-20", 100, 10, 0, 1, 0),
                    (2, "2026-12-20", 50, 2, 0, 1, 0),
                    (1, "2026-12-21", 80, 0, 1, 0, 0),
                    (2, "2026-12-21", 40, 8, 0, 0, 1),
                ):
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
                if dengan_prediksi:
                    conn.execute(
                        "INSERT INTO model_runs (mae_model, mae_baseline) "
                        "VALUES (3.25, 5.75)"
                    )
                    for product_id, tanggal, prediksi in (
                        (1, "2026-12-20", 90),
                        (1, "2026-12-20", 110),
                        (2, "2026-12-20", 45),
                        (1, "2026-12-21", 75),
                        (2, "2026-12-21", 50),
                    ):
                        conn.execute(
                            """
                            INSERT INTO predictions (
                                run_id, product_id, tanggal, promo, libur, prediksi
                            ) VALUES (1, ?, ?, 0, 0, ?)
                            """,
                            (product_id, tanggal, prediksi),
                        )
        finally:
            conn.close()

    monkeypatch.setattr(config, "DB_PATH", db_path)
    import core.db as db_module

    monkeypatch.setattr(db_module, "DB_PATH", db_path)
    return db_path


def buka_dashboard():
    kode = (
        "from pages_app import dashboard\n"
        f"dashboard.tampilkan({USER_MANAJER!r})\n"
    )
    return AppTest.from_string(kode, default_timeout=10).run()


def test_dashboard_tampilan_kosong_jelas_dan_ada_tindak_lanjut(
    tmp_path, monkeypatch
):
    _siapkan_db(tmp_path, monkeypatch, dengan_penjualan=False)
    at = buka_dashboard()
    assert len(at.exception) == 0
    assert at.subheader[0].value == "Dashboard"
    assert any(
        "Belum ada data penjualan. Catat penjualan terlebih dahulu"
        in info.value
        for info in at.info
    )
    assert len(at.metric) == 0
    assert len(at.dataframe) == 0
    assert len(at.get("vega_lite_chart")) == 0


def test_db01_db02_db03_db05_dashboard_tanpa_prediksi_tetap_menampilkan_data(
    tmp_path, monkeypatch
):
    _siapkan_db(
        tmp_path, monkeypatch, dengan_penjualan=True, dengan_prediksi=False
    )
    at = buka_dashboard()
    assert len(at.exception) == 0

    # Kartu utama dan DB-02: ringkasan aktual, bukan target KPI.
    metrik = {m.label: m.value for m in at.metric}
    assert metrik["Total penjualan"] == "Rp 2.700.000"
    assert metrik["Total produk terjual"] == "270"
    assert metrik["Total stok tersedia"] == "8"
    assert metrik["Rekomendasi produksi"] == "-"
    assert metrik["Total sisa"] == "20"
    assert metrik["Persentase terbuang"] == "6.90%"
    assert metrik["Kejadian stok habis"] == "1 kejadian"
    assert any(
        "bukan target KPI" in caption.value for caption in at.caption
    )

    # DB-03: tren penjualan harian, donat terbuang per varian, dan stok;
    # prediksi kosong.
    assert len(at.get("vega_lite_chart")) == 3
    assert any(
        "Belum ada prediksi tersimpan untuk tanggal yang sudah lewat"
        in info.value
        for info in at.info
    )
    assert any(
        "Belum ada data pelatihan model" in info.value for info in at.info
    )

    # NF-05: status stok habis ditulis sebagai teks di tabel.
    tabel = at.dataframe[-1].value
    assert "Stok habis" in tabel.columns
    assert set(tabel["Stok habis"]) <= {"Ya", "Tidak"}
    assert set(tabel["Promo"]) <= {"Ya", "Tidak"}
    assert set(tabel["Libur"]) <= {"Ya", "Tidak"}

    # DB-05: tombol unduh CSV tersedia.
    tombol_unduh = at.get("download_button")
    assert len(tombol_unduh) == 1
    assert tombol_unduh[0].key == "unduh_csv_dashboard"

    # DB-01: filter varian mengubah ringkasan.
    at.selectbox(key="dashboard_varian").set_value("Oreo").run()
    metrik_oreo = {m.label: m.value for m in at.metric}
    assert metrik_oreo["Total penjualan"] == "Rp 900.000"
    assert metrik_oreo["Total produk terjual"] == "90"
    assert metrik_oreo["Total sisa"] == "10"
    assert metrik_oreo["Kejadian stok habis"] == "0 kejadian"


def test_db03_db04_dashboard_dengan_prediksi_tersimpan(tmp_path, monkeypatch):
    _siapkan_db(
        tmp_path, monkeypatch, dengan_penjualan=True, dengan_prediksi=True
    )
    at = buka_dashboard()
    assert len(at.exception) == 0

    # Empat grafik: tren penjualan harian, donat terbuang per varian,
    # prediksi vs realisasi, dan stok.
    assert len(at.get("vega_lite_chart")) == 4
    assert not any(
        "Belum ada prediksi tersimpan" in info.value for info in at.info
    )
    assert not any(
        "Belum ada data pelatihan model" in info.value for info in at.info
    )

    # Kartu utama, rekomendasi prediksi terbaru, dan DB-04 MAE.
    metrik = {m.label: m.value for m in at.metric}
    assert metrik["Total penjualan"] == "Rp 2.700.000"
    assert metrik["Total produk terjual"] == "270"
    assert metrik["Total stok tersedia"] == "8"
    assert metrik["Rekomendasi produksi"] == "132"
    assert metrik["MAE model"] == "3.2500"
    assert metrik["MAE baseline"] == "5.7500"

    # Tabel perbandingan prediksi vs realisasi memakai prediksi terbaru.
    tabel_banding = at.dataframe[0].value
    assert list(tabel_banding["Tanggal"]) == ["2026-12-20", "2026-12-21"]
    assert list(tabel_banding["Prediksi tersimpan"]) == [155.0, 125.0]
    assert list(tabel_banding["Realisasi (terjual)"]) == [150, 120]
