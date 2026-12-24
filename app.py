"""Aplikasi J.CO SmartBake: login dan navigasi sesuai peran (PRD bagian 4-5)."""

import html
import os
import streamlit as st
from pathlib import Path

# Pastikan working directory adalah root proyek sebelum memuat konfigurasi
# agar file .env dapat ditemukan oleh python-dotenv.
PROJECT_ROOT = Path(__file__).resolve().parent
os.chdir(PROJECT_ROOT)
from dotenv import load_dotenv
load_dotenv()

from core import config
from core.db import init_db
from core.auth import sync_demo_passwords, periksa_peran
from core.seed import isi_data_dummy
init_db(config.DB_PATH)
sync_demo_passwords()
isi_data_dummy(config.DB_PATH)
from core.ui import ikon_halaman, muat_tema, tampilkan_merek
from pages_app import (
    dashboard,
    input_penjualan,
    laporan,
    masuk,
    persediaan_stok,
    prediksi,
    rencana_produksi,
    varian,
)

# Urutan menu sidebar; hak akses tiap halaman tetap mengikuti PRD.
SEMUA_HALAMAN = (
    (":material/dashboard: Dashboard", dashboard),
    (":material/bakery_dining: Data Produk", varian),
    (":material/receipt_long: Data Penjualan", input_penjualan),
    (":material/insights: Prediksi Permintaan AI", prediksi),
    (":material/fact_check: Rekomendasi Produksi", rencana_produksi),
    (":material/warehouse: Persediaan Stok", persediaan_stok),
    (":material/bar_chart: Laporan", laporan),
)


def keluar() -> None:
    """Hapus sesi login pengguna (AK-04)."""
    st.session_state.clear()


def main() -> None:
    st.set_page_config(
        page_title="J.CO SmartBake AI",
        page_icon=ikon_halaman(),
        layout="wide",
    )
    muat_tema()
    init_db(config.DB_PATH)

    user = st.session_state.get("user")
    # AK-01: sebelum login hanya layar Masuk yang tampil.
    if not user:
        masuk.tampilkan()
        return

    # Menu hanya memuat halaman yang boleh dibuka peran ini.
    halaman_boleh = [
        (label, modul)
        for label, modul in SEMUA_HALAMAN
        if periksa_peran(user, modul.PERAN_DIIZINKAN)[0]
    ]
    daftar_label = [label for label, _ in halaman_boleh]

    with st.sidebar:
        with st.container(key="sidebar_brand"):
            tampilkan_merek(ukuran_logo=88)
            st.markdown(
                '<div class="sidebar-sub">Prediksi &amp; produksi donat</div>',
                unsafe_allow_html=True,
            )
        label_terpilih = st.radio(
            "Navigasi", daftar_label, key="halaman", label_visibility="collapsed"
        )
        nama = html.escape(str(user["username"]))
        inisial = html.escape(str(user["username"])[:1].upper())
        peran = "Manajer gerai" if user["role"] == "manajer" else "Staf gerai"
        st.markdown(
            f"""
            <div class="sidebar-user-label">Masuk sebagai</div>
            <div class="sidebar-user">
              <div class="sidebar-avatar">{inisial}</div>
              <div>
                <div class="sidebar-user-nama">{nama}</div>
                <div class="sidebar-user-peran">{peran}</div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button(
            ":material/logout: Keluar",
            key="tombol_keluar",
            width="stretch",
        ):
            keluar()
            st.rerun()

    for label, modul in halaman_boleh:
        if label == label_terpilih:
            modul.tampilkan(user)
            break


if __name__ == "__main__":
    main()
