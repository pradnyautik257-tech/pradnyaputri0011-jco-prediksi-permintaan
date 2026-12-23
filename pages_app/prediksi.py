"""Layar Prediksi (PRD bagian 4)."""

import streamlit as st

from core.auth import periksa_peran

JUDUL = "Prediksi"
PERAN_DIIZINKAN = ("manajer",)


def tampilkan(user: dict | None) -> None:
    boleh, pesan = periksa_peran(user, PERAN_DIIZINKAN)
    if not boleh:
        st.error(pesan)
        return
    st.subheader(JUDUL)
    st.info("Layar prediksi akan diisi pada tahap berikutnya.")
