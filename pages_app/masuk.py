"""Layar Masuk (PRD bagian 4, 5, dan 12)."""

import streamlit as st

from core import config
from core.auth import login
from core.ui import tampilkan_keterangan, tampilkan_merek


def tampilkan() -> None:
    """Tampilkan formulir masuk; sesi diisi hanya bila login berhasil."""
    with st.container(border=True, key="kartu_masuk"):
        tampilkan_merek(ukuran_logo=150)
        tampilkan_keterangan()
        st.markdown(
            '<p class="subjudul-masuk">Silakan masuk untuk melanjutkan'
            "</p>",
            unsafe_allow_html=True,
        )

        username = st.text_input(
            "Username", key="username", placeholder="Masukkan username"
        )
        password = st.text_input(
            "Password",
            type="password",
            key="password",
            placeholder="Masukkan password",
        )

        if st.button(
            "Masuk", key="tombol_masuk", type="primary", width="stretch"
        ):
            user, pesan = login(username, password, db_path=config.DB_PATH)
            if user:
                st.session_state["user"] = user
                st.rerun()
            st.error(pesan)
