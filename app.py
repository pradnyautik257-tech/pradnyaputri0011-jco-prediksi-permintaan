"""Aplikasi J.CO SmartBake: login dan navigasi sesuai peran (PRD bagian 4-5)."""

import streamlit as st

from core import config
from core.auth import periksa_peran
from core.db import init_db
from core.ui import (
    ikon_halaman,
    muat_tema,
    tampilkan_keterangan,
    tampilkan_merek,
)
from pages_app import (
    dashboard,
    input_penjualan,
    masuk,
    prediksi,
    rencana_produksi,
    varian,
)

# Urutan menu dan peran mengikuti PRD bagian 4.
SEMUA_HALAMAN = (
    ("Input penjualan", input_penjualan),
    ("Rencana produksi", rencana_produksi),
    ("Varian", varian),
    ("Prediksi", prediksi),
    ("Dashboard", dashboard),
)


def keluar() -> None:
    """Hapus sesi login pengguna (AK-04)."""
    st.session_state.clear()


def main() -> None:
    st.set_page_config(
        page_title="J.CO SmartBake",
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
            tampilkan_merek(ukuran_logo=104)
            tampilkan_keterangan()
        st.caption(f"Masuk sebagai {user['username']} ({user['role']})")
        label_terpilih = st.radio(
            "Navigasi", daftar_label, key="halaman"
        )
        if st.button("Keluar", key="tombol_keluar", width="stretch"):
            keluar()
            st.rerun()

    for label, modul in halaman_boleh:
        if label == label_terpilih:
            modul.tampilkan(user)
            break


if __name__ == "__main__":
    main()
