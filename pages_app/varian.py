"""Layar Varian: daftar, tambah, ubah, nonaktifkan (PRD bagian 4 dan 6)."""

import streamlit as st

from core import config
from core.auth import periksa_peran
from core.sales import (
    daftar_varian,
    nonaktifkan_varian,
    tambah_varian,
    ubah_varian,
)

JUDUL = "Varian"
PERAN_DIIZINKAN = ("manajer",)


def _pesan_sukses(pesan: str) -> None:
    """Simpan pesan sukses sekali tampil, lalu muat ulang halaman."""
    st.session_state["flash_varian"] = pesan
    st.rerun()


def tampilkan(user: dict | None) -> None:
    boleh, pesan = periksa_peran(user, PERAN_DIIZINKAN)
    if not boleh:
        st.error(pesan)
        return

    st.subheader(JUDUL)
    if "flash_varian" in st.session_state:
        st.success(st.session_state.pop("flash_varian"))

    daftar = daftar_varian(db_path=config.DB_PATH)
    if not daftar:
        st.info("Belum ada varian. Tambahkan varian pertama lewat formulir.")
    else:
        st.dataframe(
            [
                {
                    "Nama": varian["nama"],
                    "Harga (Rp)": varian["harga"],
                    "Status": "Aktif" if varian["aktif"] else "Nonaktif",
                }
                for varian in daftar
            ],
            hide_index=True,
            width="stretch",
        )

    st.markdown("#### Tambah varian")
    with st.form("form_tambah_varian", clear_on_submit=True):
        nama_baru = st.text_input("Nama varian baru", key="nama_varian_baru")
        harga_baru = st.number_input(
            "Harga varian baru (Rp)",
            min_value=1,
            step=1000,
            value=10000,
            key="harga_varian_baru",
        )
        if st.form_submit_button(
            "Tambah", key="tombol_tambah_varian", type="primary"
        ):
            try:
                tambah_varian(nama_baru, harga_baru, db_path=config.DB_PATH)
            except ValueError as galat:
                st.error(str(galat))
            else:
                _pesan_sukses("Varian berhasil ditambahkan.")

    st.markdown("#### Ubah atau nonaktifkan varian")
    for varian in daftar:
        status = "Aktif" if varian["aktif"] else "Nonaktif"
        with st.expander(f"{varian['nama']} ({status})"):
            with st.form(f"form_ubah_{varian['id']}"):
                nama = st.text_input(
                    "Nama varian",
                    value=varian["nama"],
                    key=f"ubah_nama_{varian['id']}",
                )
                harga = st.number_input(
                    "Harga (Rp)",
                    min_value=1,
                    step=1000,
                    value=int(varian["harga"]),
                    key=f"ubah_harga_{varian['id']}",
                )
                if st.form_submit_button(
                    "Ubah", key=f"tombol_ubah_{varian['id']}"
                ):
                    try:
                        ubah_varian(
                            varian["id"], nama, harga, db_path=config.DB_PATH
                        )
                    except ValueError as galat:
                        st.error(str(galat))
                    else:
                        _pesan_sukses("Varian berhasil diubah.")
            if varian["aktif"]:
                if st.button(
                    "Nonaktifkan", key=f"nonaktifkan_{varian['id']}"
                ):
                    try:
                        nonaktifkan_varian(
                            varian["id"], db_path=config.DB_PATH
                        )
                    except ValueError as galat:
                        st.error(str(galat))
                    else:
                        _pesan_sukses("Varian berhasil dinonaktifkan.")
