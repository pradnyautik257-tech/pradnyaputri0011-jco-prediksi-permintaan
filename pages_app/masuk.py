"""Layar Masuk (PRD bagian 4, 5, dan 12)."""

import html

import streamlit as st

from core import config
from core.auth import login

PANEL_MEREK = """
<div class="login-brand">
  <div class="login-brand-dekor login-brand-dekor-atas"></div>
  <div class="login-brand-dekor login-brand-dekor-bawah"></div>
  <div class="login-brand-atas">
    <span class="login-brand-ikon" aria-hidden="true"></span>
    <div class="login-brand-nama">J.CO <span>SmartBake AI</span></div>
  </div>
  <div class="login-brand-utama">
    <h1 class="login-headline">Produksi tepat,<br>sisa lebih sedikit.</h1>
    <p class="login-deskripsi">
      Prediksi permintaan dan saran produksi donat harian untuk staf dan
      manajer gerai.
    </p>
  </div>
  <div class="login-fitur">
    <div class="login-fitur-item">
      <span class="login-fitur-ikon" aria-hidden="true">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor"
          stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <path d="M4 19V5"/><path d="M4 19h16"/>
          <path d="m7 15 4-4 3 2 4-6"/>
        </svg>
      </span>
      <div>
        <b>Prediksi per varian</b>
        <p>Dihitung dari riwayat penjualan, pola hari, promo, dan hari libur.</p>
      </div>
    </div>
    <div class="login-fitur-item">
      <span class="login-fitur-ikon" aria-hidden="true">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor"
          stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="4"/>
          <circle cx="12" cy="12" r="1" fill="currentColor" stroke="none"/>
        </svg>
      </span>
      <div>
        <b>Saran produksi + cadangan 5%</b>
        <p>Dibandingkan dengan rata-rata 4 minggu terakhir.</p>
      </div>
    </div>
    <div class="login-fitur-item">
      <span class="login-fitur-ikon" aria-hidden="true">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor"
          stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <path d="M12 3 19 6v5c0 4.5-3 8-7 10-4-2-7-5.5-7-10V6l7-3Z"/>
          <path d="m9 12 2 2 4-4"/>
        </svg>
      </span>
      <div>
        <b>Keputusan tetap di manajer</b>
        <p>Jumlah dapat diubah dengan alasan sebelum disetujui.</p>
      </div>
    </div>
  </div>
</div>
"""


def _html_akun_demo() -> str:
    """Kotak akun demo; password dibaca dari .env lokal (SEC-03)."""
    password_manajer = html.escape(
        config.DEMO_MANAGER_PASSWORD or "Belum diatur di .env"
    )
    password_staf = html.escape(
        config.DEMO_STAFF_PASSWORD or "Belum diatur di .env"
    )
    return f"""
<div class="login-demo">
  <div class="login-demo-judul">Akun demo</div>
  <div class="login-demo-row">
    <span class="login-demo-role">Manajer gerai</span>
    <code class="login-demo-chip">manajer / {password_manajer}</code>
  </div>
  <div class="login-demo-row">
    <span class="login-demo-role">Staf gerai</span>
    <code class="login-demo-chip">staf / {password_staf}</code>
  </div>
</div>
<div class="login-catatan">Data tersimpan di komputer ini. Tekan <b>Keluar</b>
setelah selesai agar akun tidak tertinggal.</div>
"""


def tampilkan() -> None:
    """Tampilkan formulir masuk; sesi diisi hanya bila login berhasil."""
    kolom_kiri, kolom_kanan = st.columns([1.22, 1], gap="large")

    with kolom_kiri:
        st.markdown(PANEL_MEREK, unsafe_allow_html=True)

    with kolom_kanan:
        with st.container(border=True, key="kartu_masuk"):
            st.markdown(
                '<span class="login-badge">'
                '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" '
                'stroke-width="2.2" stroke-linecap="round" '
                'stroke-linejoin="round" aria-hidden="true">'
                '<rect x="4" y="10" width="16" height="10" rx="2"/>'
                '<path d="M8 10V7a4 4 0 0 1 8 0v3"/>'
                '<circle cx="12" cy="15" r="1" fill="currentColor"/>'
                "</svg> Akses terbatas</span>",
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
                icon=":material/login:",
                width="stretch",
            ):
                user, pesan = login(username, password, db_path=config.DB_PATH)
                if user:
                    st.session_state["user"] = user
                    st.rerun()
                st.error(pesan)

            st.markdown(_html_akun_demo(), unsafe_allow_html=True)
