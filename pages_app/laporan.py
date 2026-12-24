"""Layar Laporan (khusus manajer): penjualan, prediksi, produksi, stok."""

from datetime import date, timedelta

import altair as alt
import pandas as pd
import streamlit as st

from core import config
from core.auth import periksa_peran
from core.plans import ambil_rencana_rentang
from core.stock import ambil_stok_terakhir, ringkasan_stok
from core.ui import WARNA
from pages_app.dashboard import (
    PESAN_BELUM_ADA_PREDIKSI,
    _tanggal_iso,
    ambil_mae_terakhir,
    ambil_penjualan_dashboard,
    ambil_perbandingan_prediksi,
    ambil_rentang_tanggal,
    buat_csv_data,
    hitung_total_penjualan,
    ringkas_harian,
    ringkasan_penjualan,
)

JUDUL = "Laporan"
PERAN_DIIZINKAN = ("manajer",)


def _unduh(label: str, teks_csv: str, nama_file: str, key: str) -> None:
    st.download_button(
        label,
        data=teks_csv.encode("utf-8"),
        file_name=nama_file,
        mime="text/csv",
        key=key,
    )


def _laporan_penjualan(rows, mulai, selesai) -> None:
    ringkasan = ringkasan_penjualan(rows)
    kartu = st.columns(3)
    kartu[0].metric(
        "Total penjualan",
        f"Rp {hitung_total_penjualan(rows):,.0f}".replace(",", "."),
    )
    kartu[1].metric(
        "Total produk terjual", f"{ringkasan['total_terjual']:,}".replace(",", ".")
    )
    kartu[2].metric(
        "Persentase terbuang", f"{ringkasan['persentase_terbuang']:.2f}%"
    )

    st.markdown("##### Grafik performa penjualan")
    df_harian = pd.DataFrame(ringkas_harian(rows))
    df_harian["tanggal"] = pd.to_datetime(df_harian["tanggal"])
    grafik = (
        alt.Chart(df_harian)
        .mark_area(
            color=WARNA["cokelat_grafik"],
            opacity=0.18,
            line=alt.OverlayMarkDef(
                color=WARNA["cokelat_grafik"], strokeWidth=2.5
            ),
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
                    format="%m/%d",
                    tickCount={"interval": "day", "step": 2},
                ),
            ),
            y=alt.Y(
                "terjual:Q",
                title="Total terjual",
                axis=alt.Axis(
                    labelColor=WARNA["espresso"],
                    titleColor=WARNA["cokelat"],
                    gridColor=WARNA["garis"],
                ),
            ),
            tooltip=[
                alt.Tooltip("tanggal:T", title="Tanggal", format="%Y-%m-%d"),
                alt.Tooltip("terjual:Q", title="Terjual", format=","),
                alt.Tooltip("sisa:Q", title="Sisa", format=","),
            ],
        )
        .properties(height=280, background=WARNA["kartu"])
    )
    st.altair_chart(grafik, width="stretch", key="grafik_performa_penjualan")

    st.markdown("##### Tabel penjualan harian")
    tabel = pd.DataFrame(
        [
            {
                "Tanggal": baris["tanggal"],
                "Terjual": baris["terjual"],
                "Sisa": baris["sisa"],
                "Baris stok habis": baris["stok_habis"],
            }
            for baris in ringkas_harian(rows)
        ]
    )
    st.dataframe(tabel, hide_index=True, width="stretch")

    st.markdown("##### Data transaksi penjualan")
    st.dataframe(
        pd.DataFrame(
            [
                {
                    "Tanggal": baris["tanggal"],
                    "Varian": baris["varian"],
                    "Terjual": baris["terjual"],
                    "Sisa": baris["sisa"],
                    "Stok habis": "Ya" if baris["stok_habis"] else "Tidak",
                    "Promo": "Ya" if baris["promo"] else "Tidak",
                    "Libur": "Ya" if baris["libur"] else "Tidak",
                }
                for baris in rows
            ]
        ),
        hide_index=True,
        width="stretch",
    )
    _unduh(
        "Unduh laporan penjualan (CSV)",
        buat_csv_data(rows),
        f"laporan_penjualan_{_tanggal_iso(mulai)}_{_tanggal_iso(selesai)}.csv",
        "unduh_laporan_penjualan",
    )


def _laporan_prediksi(mulai, selesai) -> None:
    perbandingan = ambil_perbandingan_prediksi(
        mulai, selesai, db_path=config.DB_PATH
    )
    mae = ambil_mae_terakhir(db_path=config.DB_PATH)
    if mae is not None:
        kolom_mae, kolom_baseline = st.columns(2)
        kolom_mae.metric("MAE model", f"{mae['mae_model']:.4f}")
        kolom_baseline.metric("MAE baseline", f"{mae['mae_baseline']:.4f}")
    if not perbandingan:
        st.info(PESAN_BELUM_ADA_PREDIKSI)
        return
    st.markdown("##### Prediksi vs realisasi")
    tabel = pd.DataFrame(
        [
            {
                "Tanggal": baris["tanggal"],
                "Total prediksi": round(baris["total_prediksi"], 2),
                "Realisasi": baris["total_realisasi"],
                "Selisih (realisasi - prediksi)": round(
                    baris["total_realisasi"] - baris["total_prediksi"], 2
                ),
                "Jumlah varian": baris["jumlah_varian"],
            }
            for baris in perbandingan
        ]
    )
    st.dataframe(tabel, hide_index=True, width="stretch")
    _unduh(
        "Unduh laporan prediksi (CSV)",
        tabel.to_csv(index=False),
        f"laporan_prediksi_{_tanggal_iso(mulai)}_{_tanggal_iso(selesai)}.csv",
        "unduh_laporan_prediksi",
    )


def _laporan_produksi(mulai, selesai) -> None:
    rencana = ambil_rencana_rentang(
        mulai, selesai, db_path=config.DB_PATH
    )
    if not rencana:
        st.info("Belum ada rencana produksi pada rentang tanggal ini.")
        return
    st.markdown("##### Rencana produksi")
    tabel = pd.DataFrame(
        [
            {
                "Tanggal": baris["tanggal"],
                "Varian": baris["varian"],
                "Rekomendasi": baris["rekomendasi"],
                "Jumlah disetujui": (
                    baris["jumlah_disetujui"]
                    if baris["jumlah_disetujui"] is not None
                    else "-"
                ),
                "Status": (
                    "Disetujui" if baris["status"] == "disetujui" else "Draf"
                ),
                "Alasan": baris["alasan"] or "-",
                "Disetujui oleh": baris["approved_username"] or "-",
                "Waktu persetujuan": baris["approved_at"] or "-",
            }
            for baris in rencana
        ]
    )
    st.dataframe(tabel, hide_index=True, width="stretch")
    _unduh(
        "Unduh laporan produksi (CSV)",
        tabel.to_csv(index=False),
        f"laporan_produksi_{_tanggal_iso(mulai)}_{_tanggal_iso(selesai)}.csv",
        "unduh_laporan_produksi",
    )


def _laporan_stok() -> None:
    stok = ambil_stok_terakhir(db_path=config.DB_PATH)
    if not stok:
        st.info("Belum ada varian aktif untuk laporan stok.")
        return
    ringkasan = ringkasan_stok(db_path=config.DB_PATH)
    kartu = st.columns(2)
    kartu[0].metric(
        "Total stok tersedia",
        f"{ringkasan['total_stok']:,}".replace(",", "."),
    )
    kartu[1].metric(
        "Varian stok rendah", f"{ringkasan['jumlah_rendah']} varian"
    )
    tabel = pd.DataFrame(
        [
            {
                "Nama Varian": baris["nama"],
                "Kategori": baris["kategori"],
                "Stok Tersedia": baris["stok_tersedia"],
                "Status Persediaan": (
                    "Stok rendah"
                    if baris["status_stok"] == "Stok rendah"
                    else "Stok aman"
                ),
                "Tanggal Data Terakhir": baris["tanggal_terakhir"] or "-",
                "Harga (Rp)": baris["harga"],
            }
            for baris in stok
        ]
    )
    st.dataframe(tabel, hide_index=True, width="stretch")
    _unduh(
        "Unduh laporan stok (CSV)",
        tabel.to_csv(index=False),
        f"laporan_stok_{date.today().isoformat()}.csv",
        "unduh_laporan_stok",
    )


def tampilkan(user: dict | None) -> None:
    boleh, pesan = periksa_peran(user, PERAN_DIIZINKAN)
    if not boleh:
        st.error(pesan)
        return

    st.subheader(JUDUL)
    st.markdown(
        '<p class="halaman-sub">Lihat dan unduh laporan penjualan, prediksi, '
        "produksi, dan stok.</p>",
        unsafe_allow_html=True,
    )
    rentang = ambil_rentang_tanggal(db_path=config.DB_PATH)
    if rentang is None:
        st.info(
            "Belum ada data penjualan. Catat penjualan terlebih dahulu "
            "melalui layar Data Penjualan."
        )
        return

    default_selesai = date.fromisoformat(rentang[1])
    default_mulai = max(
        default_selesai - timedelta(days=29),
        date.fromisoformat(rentang[0]),
    )
    kolom_mulai, kolom_selesai = st.columns(2)
    with kolom_mulai:
        mulai = st.date_input(
            "Dari tanggal", value=default_mulai, key="laporan_mulai"
        )
    with kolom_selesai:
        selesai = st.date_input(
            "Sampai tanggal", value=default_selesai, key="laporan_selesai"
        )
    if mulai > selesai:
        st.error("Tanggal mulai tidak boleh setelah tanggal akhir.")
        return

    rows = ambil_penjualan_dashboard(
        mulai, selesai, db_path=config.DB_PATH
    )
    if not rows:
        st.info(
            "Tidak ada data penjualan untuk filter tanggal ini. Ubah rentang "
            "tanggal."
        )
        return

    tab_penjualan, tab_prediksi, tab_produksi, tab_stok = st.tabs(
        ["Laporan Penjualan", "Laporan Prediksi", "Laporan Produksi", "Laporan Stok"]
    )
    with tab_penjualan:
        _laporan_penjualan(rows, mulai, selesai)
    with tab_prediksi:
        _laporan_prediksi(mulai, selesai)
    with tab_produksi:
        _laporan_produksi(mulai, selesai)
    with tab_stok:
        _laporan_stok()
