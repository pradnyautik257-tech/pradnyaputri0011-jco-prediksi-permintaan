"""Layar Masuk (PRD bagian 4, 5, dan 12)."""

import streamlit as st

from core import config
from core.auth import login


def tampilkan() -> None:
    """Tampilkan formulir masuk; sesi diisi hanya bila login berhasil."""
    st.title("J.CO SmartBake")
    st.subheader("Masuk")

    username = st.text_input("Username", key="username")
    password = st.text_input("Password", type="password", key="password")

    if st.button("Masuk", key="tombol_masuk"):
        user, pesan = login(username, password, db_path=config.DB_PATH)
        if user:
            st.session_state["user"] = user
            st.rerun()
        st.error(pesan)
