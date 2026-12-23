"""Layar Dashboard manajer (PRD bagian 10) beserta fungsi perhitungannya."""

import csv
import io
from datetime import date, datetime, timedelta

import altair as alt
import pandas as pd
import streamlit as st

from core import config
from core.auth import periksa_peran
from core.db import get_connection
from core.sales import daftar_varian
from core.ui import WARNA

JUDUL = "Dashboard"
PERAN_DIIZINKAN = ("manajer",)

PESAN_BELUM_ADA_PENJUALAN = (
    "Belum ada data penjualan. Catat penjualan terlebih dahulu melalui "
    "layar Input penjualan."
)
PESAN_FILTER_KOSONG = (
    "Tidak ada data penjualan untuk filter tanggal/varian ini. "
    "Ubah rentang tanggal atau pilih varian lain."
)
PESAN_BELUM_ADA_PREDIKSI = (
    "Belum ada prediksi tersimpan untuk tanggal yang sudah lewat pada "
    "filter ini. Buat prediksi melalui layar Prediksi untuk tanggal yang "
    "sudah memiliki penjualan agar grafik perbandingan terisi."
)
PESAN_BELUM_ADA_MAE = (
    "Belum ada data pelatihan model. Jalankan prediksi melalui layar "
    "Prediksi untuk mengisi MAE."
)


# ---------- Fungsi data (dapat diuji tanpa antarmuka) ----------

def _tanggal_iso(nilai) -> str:
    if isinstance(nilai, datetime):
        return nilai.date().isoformat()
    if isinstance(nilai, date):
        return nilai.isoformat()
    return str(nilai)


def hitung_persentase_terbuang(total_terjual, total_sisa) -> float:
    """Persentase terbuang = sisa / (terjual + sisa) x 100.

    Bila total terjual + sisa = 0, hasilnya 0%.
    """
    total = total_terjual + total_sisa
    if total <= 0:
        return 0.0
    return (total_sisa / total) * 100.0


def ambil_rentang_tanggal(db_path=None) -> tuple[str, str] | None:
    """Rentang tanggal penjualan yang tersimpan, atau None bila kosong."""
    conn = get_connection(db_path)
    try:
        baris = conn.execute(
            "SELECT MIN(tanggal) AS awal, MAX(tanggal) AS akhir FROM sales"
        ).fetchone()
    finally:
        conn.close()
    if baris["awal"] is None:
        return None
    return baris["awal"], baris["akhir"]


def ambil_penjualan_dashboard(
    tanggal_mulai,
    tanggal_selesai,
    product_id: int | None = None,
    db_path=None,
) -> list[dict]:
    """Penjualan dalam rentang tanggal dan (opsional) satu varian."""
    sql = """
        SELECT s.id, s.tanggal, s.product_id, p.nama AS varian,
               s.terjual, s.sisa, s.stok_habis, s.promo, s.libur
        FROM sales s
        JOIN products p ON p.id = s.product_id
        WHERE s.tanggal BETWEEN ? AND ?
    """
    params: list = [_tanggal_iso(tanggal_mulai), _tanggal_iso(tanggal_selesai)]
    if product_id is not None:
        sql += " AND s.product_id = ?"
        params.append(product_id)
    sql += " ORDER BY s.tanggal, p.nama COLLATE NOCASE"
    conn = get_connection(db_path)
    try:
        return [dict(baris) for baris in conn.execute(sql, params).fetchall()]
    finally:
        conn.close()


def ringkasan_penjualan(rows) -> dict:
    """DB-02: total terjual, total sisa, persentase terbuang, stok habis."""
    total_terjual = sum(int(baris["terjual"]) for baris in rows)
    total_sisa = sum(int(baris["sisa"]) for baris in rows)
    return {
        "total_terjual": total_terjual,
        "total_sisa": total_sisa,
        "persentase_terbuang": hitung_persentase_terbuang(
            total_terjual, total_sisa
        ),
        "kejadian_stok_habis": sum(
            1 for baris in rows if int(baris["stok_habis"]) == 1
        ),
    }


def ringkas_harian(rows) -> list[dict]:
    """Jumlahkan penjualan per tanggal untuk grafik harian."""
    per_tanggal: dict[str, dict] = {}
    for baris in rows:
        tanggal = baris["tanggal"]
        if tanggal not in per_tanggal:
            per_tanggal[tanggal] = {
                "tanggal": tanggal,
                "terjual": 0,
                "sisa": 0,
                "stok_habis": 0,
            }
        per_tanggal[tanggal]["terjual"] += int(baris["terjual"])
        per_tanggal[tanggal]["sisa"] += int(baris["sisa"])
        per_tanggal[tanggal]["stok_habis"] += int(baris["stok_habis"])
    return [per_tanggal[tgl] for tgl in sorted(per_tanggal)]


def ambil_perbandingan_prediksi(
    tanggal_mulai,
    tanggal_selesai,
    product_id: int | None = None,
    db_path=None,
) -> list[dict]:
    """DB-03: prediksi tersimpan vs realisasi hanya untuk data yang ada.

    Prediksi terbaru per (product_id, tanggal) dipakai; hanya pasangan yang
    punya prediksi dan penjualan tersimpan yang dihitung.
    """
    sql = """
        SELECT s.tanggal,
               SUM(pr.prediksi) AS total_prediksi,
               SUM(s.terjual) AS total_realisasi,
               COUNT(*) AS jumlah_varian
        FROM sales s
        JOIN (
            SELECT product_id, tanggal, MAX(id) AS prediction_id
            FROM predictions
            GROUP BY product_id, tanggal
        ) pilih
          ON pilih.product_id = s.product_id
         AND pilih.tanggal = s.tanggal
        JOIN predictions pr ON pr.id = pilih.prediction_id
        WHERE s.tanggal BETWEEN ? AND ?
    """
    params: list = [_tanggal_iso(tanggal_mulai), _tanggal_iso(tanggal_selesai)]
    if product_id is not None:
        sql += " AND s.product_id = ?"
        params.append(product_id)
    sql += " GROUP BY s.tanggal ORDER BY s.tanggal"
    conn = get_connection(db_path)
    try:
        return [
            {
                "tanggal": baris["tanggal"],
                "total_prediksi": float(baris["total_prediksi"]),
                "total_realisasi": int(baris["total_realisasi"]),
                "jumlah_varian": int(baris["jumlah_varian"]),
            }
            for baris in conn.execute(sql, params).fetchall()
        ]
    finally:
        conn.close()


def ambil_mae_terakhir(db_path=None) -> dict | None:
    """DB-04: MAE model dan baseline dari pelatihan terakhir."""
    conn = get_connection(db_path)
    try:
        baris = conn.execute(
            "SELECT id, dilatih_pada, mae_model, mae_baseline "
            "FROM model_runs ORDER BY id DESC LIMIT 1"
        ).fetchone()
    finally:
        conn.close()
    return dict(baris) if baris is not None else None


def buat_csv_data(rows) -> str:
    """DB-05: ubah baris penjualan terfilter menjadi teks CSV."""
    keluaran = io.StringIO()
    penulis = csv.writer(keluaran, lineterminator="\n")
    penulis.writerow(
        ["tanggal", "varian", "terjual", "sisa", "stok_habis", "promo", "libur"]
    )
    for baris in rows:
        penulis.writerow(
            [
                baris["tanggal"],
                baris["varian"],
                baris["terjual"],
                baris["sisa"],
                baris["stok_habis"],
                baris["promo"],
                baris["libur"],
            ]
        )
    return keluaran.getvalue()


def _tabel_penjualan(rows) -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "Tanggal": baris["tanggal"],
                "Varian": baris["varian"],
                "Terjual": int(baris["terjual"]),
                "Sisa": int(baris["sisa"]),
                # NF-05: status ditulis sebagai teks, bukan hanya warna.
                "Stok habis": "Ya" if int(baris["stok_habis"]) == 1 else "Tidak",
                "Promo": "Ya" if int(baris["promo"]) == 1 else "Tidak",
                "Libur": "Ya" if int(baris["libur"]) == 1 else "Tidak",
            }
            for baris in rows
        ]
    )


# ---------- Antarmuka ----------

def tampilkan(user: dict | None) -> None:
    boleh, pesan = periksa_peran(user, PERAN_DIIZINKAN)
    if not boleh:
        st.error(pesan)
        return

    st.subheader(JUDUL)
    hari_ini = date.today()
    rentang = ambil_rentang_tanggal(db_path=config.DB_PATH)
    if rentang is None:
        default_selesai = hari_ini
        default_mulai = hari_ini - timedelta(days=29)
    else:
        default_selesai = date.fromisoformat(rentang[1])
        default_mulai = max(
            default_selesai - timedelta(days=29),
            date.fromisoformat(rentang[0]),
        )

    kolom_mulai, kolom_selesai = st.columns(2)
    with kolom_mulai:
        tanggal_mulai = st.date_input(
            "Dari tanggal", value=default_mulai, key="dashboard_mulai"
        )
    with kolom_selesai:
        tanggal_selesai = st.date_input(
            "Sampai tanggal", value=default_selesai, key="dashboard_selesai"
        )

    daftar = daftar_varian(db_path=config.DB_PATH)
    pilihan_varian = ["Semua varian"] + [varian["nama"] for varian in daftar]
    nama_varian = st.selectbox(
        "Varian", pilihan_varian, key="dashboard_varian"
    )
    peta_id = {varian["nama"]: varian["id"] for varian in daftar}
    product_id = None if nama_varian == "Semua varian" else peta_id[nama_varian]

    if tanggal_mulai > tanggal_selesai:
        st.error("Tanggal mulai tidak boleh setelah tanggal akhir.")
        return

    rows = ambil_penjualan_dashboard(
        tanggal_mulai,
        tanggal_selesai,
        product_id=product_id,
        db_path=config.DB_PATH,
    )
    if not rows:
        st.info(
            PESAN_BELUM_ADA_PENJUALAN if rentang is None else PESAN_FILTER_KOSONG
        )
        return

    ringkasan = ringkasan_penjualan(rows)

    # DB-02: ringkasan aktual; KPI bagian 18 tidak ditampilkan sebagai capaian.
    st.markdown("#### Ringkasan")
    baris_pertama = st.columns(2)
    baris_pertama[0].metric(
        "Total terjual", f"{ringkasan['total_terjual']:,}".replace(",", ".")
    )
    baris_pertama[1].metric(
        "Total sisa", f"{ringkasan['total_sisa']:,}".replace(",", ".")
    )
    baris_kedua = st.columns(2)
    baris_kedua[0].metric(
        "Persentase terbuang", f"{ringkasan['persentase_terbuang']:.2f}%"
    )
    baris_kedua[1].metric(
        "Kejadian stok habis",
        f"{ringkasan['kejadian_stok_habis']} kejadian",
    )
    st.caption(
        "Angka di atas dihitung dari data penjualan tersimpan, bukan target KPI."
    )

    # DB-03 grafik 1: penjualan harian.
    st.markdown("#### Grafik penjualan harian")
    df_harian = pd.DataFrame(ringkas_harian(rows))
    df_harian["tanggal"] = pd.to_datetime(df_harian["tanggal"])
    grafik_harian = (
        alt.Chart(df_harian)
        .mark_bar(
            color=WARNA["cokelat"],
            cornerRadiusTopLeft=6,
            cornerRadiusTopRight=6,
        )
        .encode(
            x=alt.X(
                "tanggal:T",
                title="Tanggal",
                axis=alt.Axis(
                    labelAngle=-45,
                    labelOverlap=False,
                    labelColor=WARNA["espresso"],
                    titleColor=WARNA["cokelat"],
                ),
            ),
            y=alt.Y(
                "terjual:Q",
                title="Total terjual",
                axis=alt.Axis(
                    labelColor=WARNA["espresso"],
                    titleColor=WARNA["cokelat"],
                    gridColor="#EADBC8",
                ),
            ),
            tooltip=[
                alt.Tooltip("tanggal:T", title="Tanggal", format="%Y-%m-%d"),
                alt.Tooltip("terjual:Q", title="Terjual", format=","),
                alt.Tooltip("sisa:Q", title="Sisa", format=","),
                alt.Tooltip("stok_habis:Q", title="Baris stok habis"),
            ],
        )
        .properties(height=300, background=WARNA["kartu"])
    )
    st.altair_chart(
        grafik_harian, width="stretch", key="grafik_penjualan_harian"
    )

    # DB-03 grafik 2: prediksi vs realisasi dari data tersimpan.
    st.markdown("#### Prediksi vs realisasi")
    perbandingan = ambil_perbandingan_prediksi(
        tanggal_mulai,
        tanggal_selesai,
        product_id=product_id,
        db_path=config.DB_PATH,
    )
    if not perbandingan:
        st.info(PESAN_BELUM_ADA_PREDIKSI)
    else:
        df_banding = pd.DataFrame(perbandingan)
        df_banding["tanggal"] = pd.to_datetime(df_banding["tanggal"])
        panjang = df_banding.melt(
            id_vars=["tanggal", "jumlah_varian"],
            value_vars=["total_prediksi", "total_realisasi"],
            var_name="Seri",
            value_name="nilai",
        )
        panjang["Seri"] = panjang["Seri"].map(
            {
                "total_prediksi": "Prediksi tersimpan",
                "total_realisasi": "Realisasi (terjual)",
            }
        )
        # NF-05: garis dibedakan oleh pola putus-putus dan bentuk titik,
        # bukan hanya warna; legenda juga memuat teks nama seri.
        grafik_banding = (
            alt.Chart(panjang)
            .mark_line(
                point=alt.OverlayMarkDef(
                    size=80, filled=True, strokeWidth=1.5
                ),
                strokeWidth=2.5,
            )
            .encode(
                x=alt.X(
                    "tanggal:T",
                    title="Tanggal",
                    axis=alt.Axis(
                        labelAngle=-45,
                        labelOverlap=False,
                        labelColor=WARNA["espresso"],
                        titleColor=WARNA["cokelat"],
                    ),
                ),
                y=alt.Y(
                    "nilai:Q",
                    title="Jumlah terjual",
                    axis=alt.Axis(
                        labelColor=WARNA["espresso"],
                        titleColor=WARNA["cokelat"],
                        gridColor="#EADBC8",
                    ),
                ),
                color=alt.Color(
                    "Seri:N",
                    title="Keterangan",
                    scale=alt.Scale(
                        domain=[
                            "Prediksi tersimpan",
                            "Realisasi (terjual)",
                        ],
                        range=[WARNA["cokelat"], WARNA["emas"]],
                    ),
                    legend=alt.Legend(
                        labelColor=WARNA["espresso"],
                        titleColor=WARNA["cokelat"],
                    ),
                ),
                strokeDash=alt.StrokeDash("Seri:N", title="Keterangan"),
                shape=alt.Shape("Seri:N", title="Keterangan"),
                tooltip=[
                    alt.Tooltip(
                        "tanggal:T", title="Tanggal", format="%Y-%m-%d"
                    ),
                    alt.Tooltip("Seri:N", title="Keterangan"),
                    alt.Tooltip("nilai:Q", title="Jumlah", format=".2f"),
                ],
            )
            .properties(height=300, background=WARNA["kartu"])
        )
        st.altair_chart(
            grafik_banding,
            width="stretch",
            key="grafik_prediksi_vs_realisasi",
        )
        st.caption(
            "Hanya varian dan tanggal yang memiliki prediksi serta penjualan "
            "tersimpan. Bila ada beberapa prediksi, dipakai prediksi terbaru."
        )
        st.dataframe(
            pd.DataFrame(
                [
                    {
                        "Tanggal": baris["tanggal"],
                        "Prediksi tersimpan": round(
                            baris["total_prediksi"], 2
                        ),
                        "Realisasi (terjual)": baris["total_realisasi"],
                        "Jumlah varian": baris["jumlah_varian"],
                    }
                    for baris in perbandingan
                ]
            ),
            hide_index=True,
            width="stretch",
        )

    # DB-04: MAE model dan baseline dari pelatihan terakhir.
    st.markdown("#### MAE model dan baseline")
    mae = ambil_mae_terakhir(db_path=config.DB_PATH)
    if mae is None:
        st.info(PESAN_BELUM_ADA_MAE)
    else:
        kolom_mae, kolom_baseline = st.columns(2)
        kolom_mae.metric("MAE model", f"{mae['mae_model']:.4f}")
        kolom_baseline.metric("MAE baseline", f"{mae['mae_baseline']:.4f}")
        st.caption(
            f"Dari pelatihan terakhir yang tersimpan pada {mae['dilatih_pada']}."
        )
        if mae["mae_model"] > mae["mae_baseline"]:
            st.warning(
                "Model lebih buruk daripada baseline. Angka ditampilkan apa adanya."
            )

    # DB-05: tabel data terfilter dan unduhan CSV.
    st.markdown("#### Tabel data penjualan")
    st.dataframe(_tabel_penjualan(rows), hide_index=True, width="stretch")
    st.download_button(
        "Unduh data tabel (CSV)",
        data=buat_csv_data(rows).encode("utf-8"),
        file_name=(
            f"penjualan_{tanggal_mulai.isoformat()}_"
            f"{tanggal_selesai.isoformat()}.csv"
        ),
        mime="text/csv",
        key="unduh_csv_dashboard",
    )
