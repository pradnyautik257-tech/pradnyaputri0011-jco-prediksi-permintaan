"""Uji antarmuka layar Prediksi (Tahap 5)."""

from datetime import date, timedelta

import pytest
from streamlit.testing.v1 import AppTest

from core import config
from core.db import get_connection, init_db
from core.model import PESAN_HARI_SEBELUMNYA

USER_MANAJER = {"id": 1, "username": "manajer", "role": "manajer"}


@pytest.fixture
def db_prediksi(tmp_path, monkeypatch):
    """Database sementara: 2 varian aktif, 60 hari data sampai kemarin."""
    db_path = tmp_path / "prediksi.db"
    init_db(db_path)
    conn = get_connection(db_path)
    try:
        with conn:
            conn.execute(
                "INSERT INTO users (username, password_hash, role) "
                "VALUES (?, ?, ?)",
                ("manajer", "hash-dummy", "manajer"),
            )
            ids = {}
            for nama in ("Alcapone", "Oreo"):
                hasil = conn.execute(
                    "INSERT INTO products (nama, harga, aktif) "
                    "VALUES (?, ?, 1)",
                    (nama, 10000),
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
                        ) VALUES (?, 1, ?, ?, 0, 0, 0, 0)
                        """,
                        (product_id, tanggal.isoformat(), terjual),
                    )
    finally:
        conn.close()
    monkeypatch.setattr(config, "DB_PATH", db_path)
    import core.db as db_module

    monkeypatch.setattr(db_module, "DB_PATH", db_path)
    return db_path


def buka_layar_prediksi():
    kode = (
        "from pages_app import prediksi\n"
        f"prediksi.tampilkan({USER_MANAJER!r})\n"
    )
    return AppTest.from_string(kode, default_timeout=10).run()


def test_ai01_ai02_ai06_layar_prediksi_menampilkan_hasil_dan_peringatan(
    db_prediksi,
):
    at = buka_layar_prediksi()
    assert len(at.exception) == 0
    assert at.subheader[0].value == "Prediksi Permintaan AI"
    assert any("Belum ada hasil prediksi" in info.value for info in at.info)

    at.button(key="tombol_prediksi").click().run()
    assert len(at.exception) == 0
    assert len(at.metric) == 5
    assert at.metric[0].label == "MAE model"
    assert at.metric[1].label == "MAE baseline"
    assert any(m.label == "Total prediksi" for m in at.metric)
    assert any(m.label == "Total rekomendasi produksi" for m in at.metric)
    assert len(at.get("vega_lite_chart")) == 1
    assert not any(
        peringatan.value == PESAN_HARI_SEBELUMNYA for peringatan in at.warning
    )

    tabel = at.dataframe[-1].value
    assert len(tabel) == 2
    assert set(tabel["Varian"]) == {"Alcapone", "Oreo"}
    assert all(nilai >= 0 for nilai in tabel["Prediksi terjual"])
    assert any(
        "Waktu prediksi:" in caption.value for caption in at.caption
    )

    # Tanggal target besok: data hari ini (H-1) belum diisi.
    at.date_input(key="tanggal_target").set_value(
        date.today() + timedelta(days=1)
    )
    at.button(key="tombol_prediksi").click().run()
    assert len(at.exception) == 0
    assert any(
        peringatan.value == PESAN_HARI_SEBELUMNYA for peringatan in at.warning
    )


def test_prd8_model_lebih_buruk_ditampilkan_apa_adanya(monkeypatch):
    from pages_app import prediksi as halaman_prediksi

    hasil_palsu = {
        "tanggal": "2026-12-23",
        "promo": 0,
        "libur": 0,
        "run_id": 1,
        "mae_model": 9.0,
        "mae_baseline": 4.0,
        "jumlah_latih": 10,
        "jumlah_uji": 3,
        "peringatan": None,
        "waktu_detik": 0.1,
        "hasil": [
            {
                "product_id": 1,
                "varian": "Alcapone",
                "prediksi": 50.0,
                "label": "Model RandomForest",
                "sumber": "model",
                "run_id": 1,
                "prediction_id": 1,
            }
        ],
    }
    monkeypatch.setattr(
        halaman_prediksi, "predict", lambda *args, **kwargs: hasil_palsu
    )

    at = buka_layar_prediksi()
    at.button(key="tombol_prediksi").click().run()
    assert len(at.exception) == 0
    assert at.metric[0].value == "9.00"
    assert at.metric[1].value == "4.00"
    assert any(
        "Model lebih buruk daripada baseline" in peringatan.value
        for peringatan in at.warning
    )
