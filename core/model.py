"""Model prediksi permintaan donat (PRD bagian 8 dan 11).

Fitur: varian, hari, bulan, promo, libur, penjualan 7 hari sebelumnya
(lag_1 sampai lag_7), dan rata-rata 4 minggu hari yang sama.
Hanya data dengan tanggal < tanggal target yang dipakai.
"""

import time
from datetime import date, datetime, timedelta

from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error

from core.db import get_connection

RANDOM_STATE = 42
TEST_DAYS = 30
MIN_HISTORY_DAYS = 28
LAG_DAYS = 7
SAME_DAY_WEEKS = 4
SAME_DAY_GAP = 7

# Urutan kolom fitur sesuai PRD bagian 8 (varian dikodekan sebagai id varian).
FITUR = (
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

PESAN_HARI_SEBELUMNYA = "Data hari sebelumnya belum diisi."
LABEL_MODEL = "Model RandomForest"
LABEL_BELUM_CUKUP = "data belum cukup"
LABEL_MANUAL = "Belum ada riwayat; isi manual."


def _ke_tanggal(nilai) -> date:
    if isinstance(nilai, datetime):
        return nilai.date()
    if isinstance(nilai, date):
        return nilai
    teks = str(nilai or "").strip()
    try:
        return datetime.strptime(teks, "%Y-%m-%d").date()
    except ValueError:
        raise ValueError("Tanggal harus berformat YYYY-MM-DD.") from None


def _ke_flag(nilai, label: str) -> int:
    if isinstance(nilai, bool):
        return int(nilai)
    if isinstance(nilai, int) and nilai in (0, 1):
        return nilai
    if isinstance(nilai, str) and nilai.strip() in ("0", "1"):
        return int(nilai.strip())
    raise ValueError(f"{label} harus 0 atau 1.")


def _peta_riwayat(conn, batas_iso: str | None) -> dict:
    """Ambil penjualan varian aktif per produk: {product_id: {tanggal: data}}.

    Bila batas_iso diisi, hanya tanggal < batas_iso yang diambil.
    """
    sql = """
        SELECT s.product_id, s.tanggal, s.terjual, s.promo, s.libur
        FROM sales s
        JOIN products p ON p.id = s.product_id
        WHERE p.aktif = 1
    """
    params: tuple = ()
    if batas_iso is not None:
        sql += " AND s.tanggal < ?"
        params = (batas_iso,)
    sql += " ORDER BY s.product_id, s.tanggal"

    peta: dict[int, dict[date, dict]] = {}
    for baris in conn.execute(sql, params).fetchall():
        tanggal = date.fromisoformat(baris["tanggal"])
        peta.setdefault(baris["product_id"], {})[tanggal] = {
            "terjual": baris["terjual"],
            "promo": baris["promo"],
            "libur": baris["libur"],
        }
    return peta


def _buat_fitur(
    riwayat: dict[date, dict],
    tanggal: date,
    product_id: int,
    promo: int,
    libur: int,
) -> dict | None:
    """Susun fitur satu baris; None bila data lampau belum lengkap."""
    lag = []
    for selisih in range(1, LAG_DAYS + 1):
        tanggal_lag = tanggal - timedelta(days=selisih)
        if tanggal_lag not in riwayat:
            return None
        lag.append(riwayat[tanggal_lag]["terjual"])

    hari_sama = []
    for minggu in range(1, SAME_DAY_WEEKS + 1):
        tanggal_sama = tanggal - timedelta(days=SAME_DAY_GAP * minggu)
        if tanggal_sama not in riwayat:
            return None
        hari_sama.append(riwayat[tanggal_sama]["terjual"])

    fitur = {
        "varian": product_id,
        "hari": tanggal.weekday(),
        "bulan": tanggal.month,
        "promo": int(promo),
        "libur": int(libur),
        "rata4minggu": sum(hari_sama) / len(hari_sama),
    }
    for nomor, nilai in enumerate(lag, start=1):
        fitur[f"lag_{nomor}"] = nilai
    return fitur


def _vektor(fitur: dict) -> list:
    return [fitur[nama] for nama in FITUR]


def _rata_rata_4_minggu(
    riwayat: dict[date, dict], tanggal: date
) -> float | None:
    """Rata-rata terjual hari yang sama dari minggu yang tersedia."""
    nilai = []
    for minggu in range(1, SAME_DAY_WEEKS + 1):
        tanggal_sama = tanggal - timedelta(days=SAME_DAY_GAP * minggu)
        if tanggal_sama in riwayat:
            nilai.append(riwayat[tanggal_sama]["terjual"])
    return sum(nilai) / len(nilai) if nilai else None


def _kumpulkan_baris(peta: dict) -> list[dict]:
    """Kumpulkan baris latih/uji yang fiturnya lengkap."""
    baris_semua = []
    for product_id in sorted(peta):
        riwayat = peta[product_id]
        for tanggal in sorted(riwayat):
            data = riwayat[tanggal]
            fitur = _buat_fitur(
                riwayat, tanggal, product_id, data["promo"], data["libur"]
            )
            if fitur is None:
                continue
            baris_semua.append(
                {
                    "tanggal": tanggal,
                    "product_id": product_id,
                    "fitur": fitur,
                    "target": data["terjual"],
                    "baseline": fitur["rata4minggu"],
                }
            )
    return baris_semua


def _hasil_tanpa_model() -> dict:
    return {
        "model": None,
        "mae_model": None,
        "mae_baseline": None,
        "run_id": None,
        "jumlah_latih": 0,
        "jumlah_uji": 0,
        "tanggal_latih_awal": None,
        "tanggal_latih_akhir": None,
        "tanggal_uji_awal": None,
        "tanggal_uji_akhir": None,
    }


def train_model(db_path=None, tanggal_target=None) -> dict:
    """Latih RandomForestRegressor dan evaluasi dibagi menurut waktu.

    Data yang dipakai hanya yang bertanggal < tanggal_target (bila diisi).
    30 tanggal terakhir menjadi data uji; tanggal sebelumnya menjadi
    data latih. Setiap pelatihan yang berhasil disimpan ke tabel model_runs.
    """
    batas_iso = (
        _ke_tanggal(tanggal_target).isoformat()
        if tanggal_target is not None
        else None
    )

    conn = get_connection(db_path)
    try:
        peta = _peta_riwayat(conn, batas_iso)
    finally:
        conn.close()

    baris_semua = _kumpulkan_baris(peta)
    tanggal_unik = sorted({baris["tanggal"] for baris in baris_semua})
    if len(tanggal_unik) < 2:
        return _hasil_tanpa_model()

    jumlah_uji = min(TEST_DAYS, len(tanggal_unik) - 1)
    tanggal_uji = set(tanggal_unik[-jumlah_uji:])
    latih = [b for b in baris_semua if b["tanggal"] not in tanggal_uji]
    uji = [b for b in baris_semua if b["tanggal"] in tanggal_uji]
    if not latih or not uji:
        return _hasil_tanpa_model()

    model = RandomForestRegressor(random_state=RANDOM_STATE)
    model.fit(
        [_vektor(baris["fitur"]) for baris in latih],
        [baris["target"] for baris in latih],
    )

    prediksi_uji = model.predict([_vektor(baris["fitur"]) for baris in uji])
    target_uji = [baris["target"] for baris in uji]
    mae_model = float(mean_absolute_error(target_uji, prediksi_uji))
    mae_baseline = float(
        mean_absolute_error(target_uji, [baris["baseline"] for baris in uji])
    )

    conn = get_connection(db_path)
    try:
        with conn:
            hasil = conn.execute(
                "INSERT INTO model_runs (mae_model, mae_baseline) "
                "VALUES (?, ?)",
                (mae_model, mae_baseline),
            )
            run_id = hasil.lastrowid
    finally:
        conn.close()

    tanggal_latih = sorted({baris["tanggal"] for baris in latih})
    return {
        "model": model,
        "mae_model": mae_model,
        "mae_baseline": mae_baseline,
        "run_id": run_id,
        "jumlah_latih": len(latih),
        "jumlah_uji": len(uji),
        "tanggal_latih_awal": tanggal_latih[0].isoformat(),
        "tanggal_latih_akhir": tanggal_latih[-1].isoformat(),
        "tanggal_uji_awal": min(tanggal_uji).isoformat(),
        "tanggal_uji_akhir": max(tanggal_uji).isoformat(),
    }


def _peringatan_hari_sebelumnya(conn, tanggal_target: date) -> str | None:
    """Peringatkan bila data H-1 untuk varian aktif belum lengkap (AI-06)."""
    sehari_sebelum = (tanggal_target - timedelta(days=1)).isoformat()
    terisi = conn.execute(
        """
        SELECT COUNT(DISTINCT s.product_id) AS jumlah
        FROM sales s
        JOIN products p ON p.id = s.product_id
        WHERE p.aktif = 1 AND s.tanggal = ?
        """,
        (sehari_sebelum,),
    ).fetchone()["jumlah"]
    aktif = conn.execute(
        "SELECT COUNT(*) AS jumlah FROM products WHERE aktif = 1"
    ).fetchone()["jumlah"]
    if aktif > 0 and terisi < aktif:
        return PESAN_HARI_SEBELUMNYA
    return None


def predict(tanggal, promo=0, libur=0, db_path=None) -> dict:
    """Prediksi terjual per varian aktif untuk tanggal target.

    Model dilatih ulang dari data < tanggal target dan disimpan ke
    model_runs. Varian dengan riwayat < 28 hari memakai rata-rata tersedia
    berlabel "data belum cukup" (run_id NULL); tanpa riwayat tidak diisi.
    """
    mulai = time.perf_counter()
    target = _ke_tanggal(tanggal)
    target_iso = target.isoformat()
    promo_bersih = _ke_flag(promo, "Promo")
    libur_bersih = _ke_flag(libur, "Libur")

    info_latih = train_model(db_path=db_path, tanggal_target=target_iso)
    model = info_latih["model"]

    conn = get_connection(db_path)
    try:
        with conn:
            produk = conn.execute(
                "SELECT id, nama FROM products WHERE aktif = 1 "
                "ORDER BY nama COLLATE NOCASE"
            ).fetchall()
            peta = _peta_riwayat(conn, target_iso)
            peringatan = _peringatan_hari_sebelumnya(conn, target)
            hasil = []

            for baris_produk in produk:
                product_id = baris_produk["id"]
                riwayat = peta.get(product_id, {})

                if not riwayat:
                    hasil.append(
                        {
                            "product_id": product_id,
                            "varian": baris_produk["nama"],
                            "prediksi": None,
                            "rata4minggu": None,
                            "label": LABEL_MANUAL,
                            "sumber": "manual",
                            "run_id": None,
                            "prediction_id": None,
                        }
                    )
                    continue

                fitur = None
                if model is not None and len(riwayat) >= MIN_HISTORY_DAYS:
                    fitur = _buat_fitur(
                        riwayat,
                        target,
                        product_id,
                        promo_bersih,
                        libur_bersih,
                    )

                if fitur is not None:
                    nilai = max(0.0, float(model.predict([_vektor(fitur)])[0]))
                    rata4minggu = fitur["rata4minggu"]
                    label = LABEL_MODEL
                    sumber = "model"
                    run_id = info_latih["run_id"]
                else:
                    nilai_riwayat = [data["terjual"] for data in riwayat.values()]
                    nilai = max(
                        0.0, sum(nilai_riwayat) / len(nilai_riwayat)
                    )
                    rata4minggu = _rata_rata_4_minggu(riwayat, target)
                    label = LABEL_BELUM_CUKUP
                    sumber = "rata-rata"
                    run_id = None

                hasil_insert = conn.execute(
                    """
                    INSERT INTO predictions (
                        run_id, product_id, tanggal, promo, libur, prediksi
                    ) VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        run_id,
                        product_id,
                        target_iso,
                        promo_bersih,
                        libur_bersih,
                        nilai,
                    ),
                )
                hasil.append(
                    {
                        "product_id": product_id,
                        "varian": baris_produk["nama"],
                        "prediksi": nilai,
                        "rata4minggu": rata4minggu,
                        "label": label,
                        "sumber": sumber,
                        "run_id": run_id,
                        "prediction_id": hasil_insert.lastrowid,
                    }
                )
    finally:
        conn.close()

    waktu_detik = time.perf_counter() - mulai
    return {
        "tanggal": target_iso,
        "promo": promo_bersih,
        "libur": libur_bersih,
        "run_id": info_latih["run_id"],
        "mae_model": info_latih["mae_model"],
        "mae_baseline": info_latih["mae_baseline"],
        "jumlah_latih": info_latih["jumlah_latih"],
        "jumlah_uji": info_latih["jumlah_uji"],
        "tanggal_latih_awal": info_latih["tanggal_latih_awal"],
        "tanggal_latih_akhir": info_latih["tanggal_latih_akhir"],
        "tanggal_uji_awal": info_latih["tanggal_uji_awal"],
        "tanggal_uji_akhir": info_latih["tanggal_uji_akhir"],
        "peringatan": peringatan,
        "hasil": hasil,
        "waktu_detik": waktu_detik,
    }
