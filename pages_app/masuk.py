"""Layar Masuk (PRD bagian 4, 5, dan 12)."""

import streamlit as st

from core import config
from core.auth import login

PANEL_MEREK = """
<div class="login-brand">
  <div class="login-brand-atas">
    <span class="login-brand-ikon">◎</span>
    <div>
      <div class="login-brand-nama">J.CO <span>SmartBake AI</span></div>
      <div class="login-brand-sub">Prediksi &amp; produksi donat</div>
    </div>
  </div>
  <h1 class="login-headline">Produksi tepat,<br>sisa lebih sedikit.</h1>
  <p class="login-deskripsi">
    Prediksi permintaan dan saran produksi donat harian untuk staf dan
    manajer gerai.
  </p>
  <div class="login-fitur">
    <div class="login-fitur-item">
      <span class="login-fitur-ikon">📈</span>
      <div>
        <b>Prediksi per varian</b>
        <p>Dihitung dari riwayat penjualan, pola hari, promo, dan hari libur.</p>
      </div>
    </div>
    <div class="login-fitur-item">
      <span class="login-fitur-ikon">📦</span>
      <div>
        <b>Saran produksi + cadangan 5%</b>
        <p>Dibandingkan dengan rata-rata 4 minggu terakhir.</p>
      </div>
    </div>
    <div class="login-fitur-item">
      <span class="login-fitur-ikon">✓</span>
      <div>
        <b>Keputusan tetap di manajer</b>
        <p>Jumlah dapat diubah dengan alasan sebelum disetujui.</p>
      </div>
    </div>
  </div>
</div>
"""


def tampilkan() -> None:
    """Tampilkan formulir masuk; sesi diisi hanya bila login berhasil."""
    kolom_kiri, kolom_kanan = st.columns([1.18, 1], gap="large")

    with kolom_kiri:
        st.markdown(PANEL_MEREK, unsafe_allow_html=True)

    with kolom_kanan:
        with st.container(border=True, key="kartu_masuk"):
            st.markdown(
                '<span class="login-badge">🔒 Akses terbatas</span>',
                unsafe_allow_html=True,
            )
            st.markdown(
                '<h2 class="login-judul">Masuk ke akun Anda</h2>'
                '<p class="login-sub">Gunakan akun gerai untuk melanjutkan '
                "ke SmartBake.</p>",
                unsafe_allow_html=True,
            )
            username = st.text_input(
                "Nama pengguna",
                key="username",
                placeholder="mis. manajer",
            )
            password = st.text_input(
                "Kata sandi",
                type="password",
                key="password",
                placeholder="Masukkan kata sandi",
            )

            if st.button(
                "Masuk",
                key="tombol_masuk",
                type="primary",
                width="stretch",
            ):
                user, pesan = login(username, password, db_path=config.DB_PATH)
                if user:
                    st.session_state["user"] = user
                    st.rerun()
                st.error(pesan)

            st.markdown(
                '<div class="login-catatan">Akun demo diatur melalui file '
                "<code>.env</code> lokal. Tekan Keluar setelah selesai agar "
                "akun tidak tertinggal.</div>",
                unsafe_allow_html=True,
            )
