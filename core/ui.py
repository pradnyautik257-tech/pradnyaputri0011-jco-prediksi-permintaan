"""Tema visual bersama J.CO SmartBake.

File ini hanya mengatur tampilan (warna, logo, CSS). Tidak mengubah logika
aplikasi, database, model, maupun hak akses.
"""

from pathlib import Path

import streamlit as st

BASE_DIR = Path(__file__).resolve().parent.parent
LOGO_PATH = BASE_DIR / "assets" / "logo_jco.png"

KETERANGAN_AKADEMIK = "Studi kasus akademik, bukan produk resmi J.CO"

# Palet tema tunggal: oranye, cokelat, dan putih.
WARNA = {
    "oranye": "#F28C28",
    "oranye_gelap": "#D97416",
    "oranye_muda": "#FDE7CF",
    "cokelat": "#2F1A10",
    "cokelat_tua": "#3E2317",
    "cokelat_grafik": "#6B3E26",
    "cokelat_muda": "#EADBCF",
    "espresso": "#2F1A10",
    "krem": "#FFF8F1",
    "latar": "#FFF8F1",
    "emas": "#F28C28",
    "teks_redup": "#7A6254",
    "garis": "#F1E2D3",
    "kartu": "#FFFFFF",
    "sidebar": "#3E2317",
    "sidebar_aktif": "#5A3626",
    "sidebar_kartu": "#4C2C1D",
    "bahaya": "#C0392B",
}

CSS = """
:root {
    --oranye: #F28C28;
    --oranye-gelap: #D97416;
    --oranye-muda: #FDE7CF;
    --cokelat: #2F1A10;
    --cokelat-tua: #3E2317;
    --cokelat-grafik: #6B3E26;
    --cokelat-muda: #EADBCF;
    --espresso: #2F1A10;
    --latar: #FFF8F1;
    --kartu: #FFFFFF;
    --garis: #F1E2D3;
    --teks-redup: #7A6254;
    --sidebar: #3E2317;
    --sidebar-aktif: #5A3626;
    --sidebar-kartu: #4C2C1D;
    --sukses: #D97416;
    --bahaya: #C0392B;
    --radius: 12px;
    --bayangan: 0 2px 12px rgba(62, 35, 23, 0.06);
    --font: "Segoe UI", "Inter", system-ui, -apple-system, sans-serif;
}

html, body, .stApp, .stApp input, .stApp textarea {
    font-family: var(--font);
}

.stApp button p,
.stApp [data-testid="stMarkdownContainer"],
.stApp [data-baseweb="select"] {
    font-family: var(--font);
}

.stApp {
    background: var(--latar);
    color: var(--espresso);
}

[data-testid="stHeader"] {
    background: rgba(255, 255, 255, 0.94);
}

[data-testid="stMainBlockContainer"] {
    max-width: 1320px;
    padding: 1.6rem 2rem 3rem;
}

/* ---------- Judul dan teks ---------- */
[data-testid="stMain"] h1,
[data-testid="stMain"] h2,
[data-testid="stMain"] h3,
[data-testid="stMain"] h4 {
    color: var(--cokelat) !important;
    letter-spacing: -0.015em;
    font-weight: 750;
}

[data-testid="stMain"] h1 { font-size: 2.1rem; line-height: 1.12; }
[data-testid="stMain"] h2 { font-size: 1.6rem; }
[data-testid="stMain"] h3 {
    font-size: clamp(1.85rem, 3.2vw, 2.2rem);
    line-height: 1.12;
    font-weight: 800;
    letter-spacing: -0.035em;
    margin: 0 0 0.25rem;
}
[data-testid="stMain"] h4 {
    font-size: 1.18rem;
    line-height: 1.3;
    margin: 0.35rem 0 0.4rem;
}

[data-testid="stMain"] h2 {
    padding-bottom: 0.3rem;
    border-bottom: 2px solid rgba(242, 140, 40, 0.28);
}

[data-testid="stMarkdownContainer"] p {
    color: var(--espresso);
}

[data-testid="stCaptionContainer"] p {
    color: var(--teks-redup) !important;
    font-size: 0.86rem;
}

[data-testid="stMain"] a {
    color: var(--oranye-gelap);
}

/* ---------- Sidebar ---------- */
[data-testid="stSidebar"] {
    background: var(--sidebar) !important;
    border-right: 1px solid rgba(255, 255, 255, 0.06);
}

[data-testid="stSidebar"] [data-testid="stSidebarContent"] {
    padding-top: 0.5rem;
}

[data-testid="stSidebar"] [data-testid="stSidebarCollapseButton"] {
    visibility: visible !important;
    opacity: 0.9;
}

[data-testid="stSidebar"] [data-testid="stSidebarCollapseButton"] button {
    color: #FFFFFF !important;
    background: rgba(255, 255, 255, 0.08) !important;
    border-radius: 8px !important;
}

[data-testid="stSidebar"] [data-testid="stSidebarCollapseButton"] button span {
    color: #FFFFFF !important;
}

[data-testid="stSidebar"] .st-key-sidebar_brand {
    text-align: left;
    padding: 0.35rem 0.35rem 0.8rem;
    margin-bottom: 0.5rem;
    border-bottom: 1px solid rgba(255, 255, 255, 0.10);
}

[data-testid="stSidebar"] .st-key-sidebar_brand [data-testid="stImage"] {
    display: flex;
    justify-content: flex-start;
    margin-bottom: 0.25rem;
}

[data-testid="stSidebar"] .st-key-sidebar_brand [data-testid="stImage"] img {
    display: block;
    height: auto;
    max-width: 100%;
}

[data-testid="stSidebar"] .nama-merek {
    color: #FFFFFF;
    font-size: 1.12rem;
    font-weight: 750;
    letter-spacing: -0.01em;
    line-height: 1.2;
}

[data-testid="stSidebar"] .keterangan-akademik {
    color: #E8DDD3 !important;
    font-size: 0.69rem;
    line-height: 1.38;
    margin: 0.25rem 0 0;
    opacity: 0.9;
}

.sidebar-sub {
    color: #C9B8AC;
    font-size: 0.72rem;
    margin-top: 0.15rem;
}

.sidebar-user-label {
    color: #C9B8AC;
    font-size: 0.68rem;
    font-weight: 700;
    letter-spacing: 0.13em;
    text-transform: uppercase;
    margin: 1.1rem 0 0.55rem;
    padding-top: 1rem;
    border-top: 1px solid rgba(255, 255, 255, 0.12);
}

.sidebar-user {
    display: flex;
    align-items: center;
    gap: 0.65rem;
    background: rgba(255, 255, 255, 0.07);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 10px;
    padding: 0.55rem 0.65rem;
    margin: 0 0 0.6rem;
}

.sidebar-avatar {
    width: 2rem;
    height: 2rem;
    border-radius: 50%;
    background: var(--oranye);
    color: #FFFFFF;
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 800;
    font-size: 0.82rem;
    flex: 0 0 auto;
}

.sidebar-user-nama {
    color: #FFFFFF;
    font-size: 0.86rem;
    font-weight: 700;
    line-height: 1.2;
}

.sidebar-user-peran {
    color: #C9B8AC;
    font-size: 0.73rem;
    line-height: 1.3;
}

[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {
    color: #E8DDD3 !important;
    opacity: 0.9;
}

[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p {
    color: #D8C9BD !important;
    font-size: 0.68rem;
    font-weight: 650;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    opacity: 0.85;
}

[data-testid="stSidebar"] [data-testid="stRadioGroup"] {
    gap: 0.2rem;
}

[data-testid="stSidebar"] [data-testid="stRadioOption"] > div > div:first-child {
    display: none !important;
}

[data-testid="stSidebar"] [data-testid="stRadioOption"] {
    border-radius: 10px;
    padding: 0.55rem 0.8rem;
    margin: 0.05rem 0;
    border-left: 3px solid transparent;
    cursor: pointer;
}

[data-testid="stSidebar"] [data-testid="stRadioOption"] p {
    color: #F5EFE9 !important;
    font-weight: 500;
    font-size: 0.92rem;
}

/* Ikon garis menu; ikon menu aktif mengikuti aksen oranye tema. */
[data-testid="stSidebar"] [data-testid="stRadioOption"] [role="img"] {
    color: #D8C9BD;
    font-size: 1.22rem;
    margin-right: 0.55rem;
    vertical-align: -0.22rem;
}

[data-testid="stSidebar"] [data-testid="stRadioOption"]:has(input:checked) [role="img"] {
    color: var(--oranye) !important;
}

[data-testid="stSidebar"] [data-testid="stRadioOption"]:hover {
    background: rgba(255, 255, 255, 0.07);
}

/* Menu aktif: latar oranye transparan, garis kiri oranye, teks tebal. */
[data-testid="stSidebar"] [data-testid="stRadioOption"]:has(input:checked) {
    background: rgba(242, 140, 40, 0.18);
    border-left-color: var(--oranye);
}

[data-testid="stSidebar"] [data-testid="stRadioOption"]:has(input:checked) p {
    color: #FFFFFF !important;
    font-weight: 750;
}

[data-testid="stSidebar"] [data-testid="stButton"] button {
    width: 100%;
    background: transparent !important;
    color: #F5EFE9 !important;
    border: 1px solid rgba(255, 255, 255, 0.25) !important;
    border-radius: 10px !important;
    font-weight: 600;
}

[data-testid="stSidebar"] [data-testid="stButton"] button p {
    color: #F5EFE9 !important;
}

[data-testid="stSidebar"] [data-testid="stButton"] button:hover {
    background: rgba(242, 140, 40, 0.18) !important;
    border-color: var(--oranye) !important;
    color: #FFFFFF !important;
}

[data-testid="stSidebar"] [data-testid="stButton"] button:hover p {
    color: #FFFFFF !important;
}

[data-testid="stSidebar"] [data-testid="stButton"] button [role="img"] {
    font-size: 1.15rem;
    margin-right: 0.45rem;
    vertical-align: -0.2rem;
}

/* ---------- Halaman Masuk: panel merek + kartu formulir ---------- */
.login-brand {
    background: var(--sidebar);
    color: #FFFFFF;
    border-radius: 22px;
    padding: 2.2rem 2.2rem 1.9rem;
    min-height: 610px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    box-shadow: 0 16px 40px rgba(42, 27, 20, 0.16);
}

.login-brand-atas {
    display: flex;
    align-items: center;
    gap: 0.7rem;
    margin-bottom: 2.4rem;
}

.login-brand-ikon {
    width: 2.5rem;
    height: 2.5rem;
    border-radius: 50%;
    border: 2px solid var(--oranye);
    color: var(--oranye);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1.35rem;
    font-weight: 800;
}

.login-brand-nama {
    color: #FFFFFF;
    font-size: 1.18rem;
    font-weight: 800;
    letter-spacing: -0.01em;
}

.login-brand-nama span {
    color: var(--oranye);
}

.login-brand-sub {
    color: #C9B8AC;
    font-size: 0.72rem;
}

[data-testid="stMain"] .login-headline {
    color: #FFFFFF !important;
    font-size: 2.6rem !important;
    line-height: 1.12 !important;
    font-weight: 850 !important;
    letter-spacing: -0.025em;
    padding: 0 !important;
    border: none !important;
    margin: 0 0 1rem;
}

.login-deskripsi {
    color: #E8DDD3 !important;
    font-size: 0.98rem;
    line-height: 1.55;
    max-width: 34rem;
    margin-bottom: 1.8rem;
}

.login-fitur {
    display: flex;
    flex-direction: column;
    gap: 0.9rem;
}

.login-fitur-item {
    display: flex;
    align-items: flex-start;
    gap: 0.65rem;
}

.login-fitur-ikon {
    width: 2rem;
    height: 2rem;
    border-radius: 8px;
    background: rgba(242, 140, 40, 0.18);
    color: var(--oranye);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 0.9rem;
    flex: 0 0 auto;
}

.login-fitur-item b {
    color: #FFFFFF;
    font-size: 0.86rem;
}

.login-fitur-item p {
    color: #C9B8AC !important;
    font-size: 0.76rem;
    line-height: 1.4;
    margin: 0.1rem 0 0;
}

.st-key-kartu_masuk {
    max-width: 100%;
    margin: 0;
    padding: 2.1rem 2.3rem 1.9rem;
    background: var(--kartu);
    border: 1px solid var(--garis);
    border-radius: 22px;
    box-shadow: 0 16px 40px rgba(42, 27, 20, 0.08);
}

.login-badge {
    display: inline-block;
    background: var(--oranye-muda);
    color: var(--cokelat);
    border: 1px solid #F3D4BC;
    border-radius: 999px;
    padding: 0.25rem 0.7rem;
    font-size: 0.72rem;
    font-weight: 700;
    margin-bottom: 0.8rem;
}

.st-key-kartu_masuk .login-judul {
    color: var(--espresso) !important;
    font-size: 1.95rem !important;
    font-weight: 850 !important;
    letter-spacing: -0.025em;
    line-height: 1.15;
    margin: 0 0 0.5rem;
    border: none !important;
    padding: 0 !important;
}

.st-key-kartu_masuk .login-sub {
    color: var(--teks-redup) !important;
    font-size: 0.9rem;
    line-height: 1.5;
    margin: 0 0 1.2rem;
}

.st-key-kartu_masuk .login-catatan {
    color: var(--teks-redup) !important;
    font-size: 0.75rem;
    line-height: 1.45;
    margin-top: 1rem;
    padding-top: 0.8rem;
    border-top: 1px solid var(--garis);
}

.st-key-kartu_masuk .login-catatan code {
    color: var(--cokelat);
    background: var(--oranye-muda);
    padding: 0.05rem 0.25rem;
    border-radius: 4px;
}

.halaman-sub {
    color: var(--teks-redup) !important;
    font-size: 1rem;
    line-height: 1.55;
    margin: -0.5rem 0 1.35rem;
    max-width: 72rem;
}

/* Label ringkas untuk kelompok filter halaman. */
.filter-label {
    color: var(--cokelat);
    font-size: 0.86rem;
    font-weight: 750;
    margin: 0 0 0.1rem;
}

.st-key-filter_dashboard {
    margin-bottom: 0.35rem;
}

.st-key-filter_dashboard [data-testid="stVerticalBlock"] {
    gap: 0.35rem !important;
}

/* Subjudul di dalam kartu grafik dan kartu statistik. */
.kartu-sub {
    color: var(--teks-redup) !important;
    font-size: 0.9rem;
    line-height: 1.45;
    margin: 0 0 0.35rem;
}

/* Kartu grafik di Dashboard: judul, deskripsi, dan grafik satu wadah. */
.st-key-kartu_tren_penjualan,
.st-key-kartu_donat_terbuang {
    background: var(--kartu);
    border: 1px solid var(--garis) !important;
    border-radius: 16px !important;
    padding: 1.1rem 1.15rem 0.75rem;
    box-shadow: 0 5px 18px rgba(42, 27, 20, 0.045);
    height: 100%;
}

.st-key-kartu_tren_penjualan [data-testid="stVerticalBlock"],
.st-key-kartu_donat_terbuang [data-testid="stVerticalBlock"] {
    gap: 0.3rem !important;
}

.st-key-kartu_tren_penjualan h4,
.st-key-kartu_donat_terbuang h4 {
    margin: 0 !important;
}

.st-key-kartu_tren_penjualan [data-testid="stVegaLiteChart"],
.st-key-kartu_donat_terbuang [data-testid="stVegaLiteChart"] {
    background: transparent;
    border: none;
    border-radius: 0;
    padding: 0;
    box-shadow: none;
}

/* ---------- Header dashboard ---------- */
.dashboard-hero {
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 0.9rem;
    background: linear-gradient(120deg, #FFF7F0 0%, #FFFFFF 60%);
    border: 1px solid var(--garis);
    border-left: 4px solid var(--oranye);
    border-radius: var(--radius);
    padding: 1rem 1.15rem;
    margin: 0.2rem 0 1rem;
    box-shadow: var(--bayangan);
}

.dashboard-hero .sapaan {
    color: var(--cokelat);
    font-size: 1.15rem;
    font-weight: 750;
    margin: 0 0 0.15rem;
}

.dashboard-hero .tanggal {
    color: var(--teks-redup);
    font-size: 0.86rem;
    margin: 0;
}

.dashboard-profil {
    display: flex;
    align-items: center;
    gap: 0.7rem;
    background: var(--kartu);
    border: 1px solid var(--garis);
    border-radius: 999px;
    padding: 0.35rem 0.85rem 0.35rem 0.4rem;
}

.dashboard-profil .avatar {
    width: 2.1rem;
    height: 2.1rem;
    border-radius: 50%;
    background: var(--oranye);
    color: #FFFFFF;
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 800;
    font-size: 0.9rem;
}

.dashboard-profil .akun-nama {
    color: var(--espresso);
    font-weight: 700;
    font-size: 0.86rem;
    line-height: 1.2;
}

.dashboard-profil .akun-peran {
    color: var(--teks-redup);
    font-size: 0.75rem;
    line-height: 1.2;
}

/* ---------- Tombol utama dan sekunder ---------- */
[data-testid="stBaseButton-primary"] {
    background: var(--oranye) !important;
    color: #FFFFFF !important;
    border: 1px solid var(--oranye) !important;
    border-radius: 9px !important;
    font-weight: 700 !important;
    box-shadow: 0 3px 10px rgba(242, 140, 40, 0.25);
}

[data-testid="stBaseButton-primary"] p {
    color: #FFFFFF !important;
}

[data-testid="stBaseButton-primary"]:hover {
    background: var(--oranye-gelap) !important;
    border-color: var(--oranye-gelap) !important;
    color: #FFFFFF !important;
}

[data-testid="stBaseButton-primary"]:hover p {
    color: #FFFFFF !important;
}

[data-testid="stBaseButton-secondary"],
[data-testid="stDownloadButton"] button {
    background: var(--kartu) !important;
    color: var(--cokelat) !important;
    border: 1px solid var(--garis) !important;
    border-radius: 9px !important;
    font-weight: 600 !important;
}

[data-testid="stBaseButton-secondary"] p,
[data-testid="stDownloadButton"] button p {
    color: var(--cokelat) !important;
}

[data-testid="stBaseButton-secondary"]:hover,
[data-testid="stDownloadButton"] button:hover {
    border-color: var(--oranye) !important;
    background: var(--oranye-muda) !important;
    color: var(--espresso) !important;
}

[data-testid="stBaseButton-secondary"]:hover p,
[data-testid="stDownloadButton"] button:hover p {
    color: var(--espresso) !important;
}

[data-testid="stBaseButton-secondary"]:disabled,
[data-testid="stBaseButton-primary"]:disabled {
    opacity: 0.55 !important;
}

[data-testid="stSidebar"] [data-testid="stButton"] button p {
    color: #F5EFE9 !important;
}

[data-testid="stSidebar"] [data-testid="stButton"] button:hover p {
    color: #FFFFFF !important;
}

/* ---------- Input, form, dan kartu ---------- */
[data-testid="stForm"] {
    background: var(--kartu);
    border: 1px solid var(--garis);
    border-radius: var(--radius);
    padding: 1.15rem 1.2rem 0.95rem;
    box-shadow: var(--bayangan);
}

[data-testid="stTextInput"] input,
[data-testid="stNumberInput"] input,
[data-testid="stDateInput"] input,
[data-testid="stTextArea"] textarea {
    background: var(--kartu) !important;
    color: var(--espresso) !important;
    border-radius: 8px !important;
}

[data-testid="stDateInputField"],
[data-testid="stSelectbox"] > div:last-child > div {
    background: var(--kartu) !important;
    border-color: var(--garis) !important;
    border-radius: 8px !important;
}

[data-testid="stDateInputField"]:focus-within,
[data-testid="stSelectbox"] > div:last-child > div:focus-within {
    border-color: var(--oranye) !important;
    box-shadow: 0 0 0 2px rgba(242, 140, 40, 0.18) !important;
}

[data-baseweb="input"],
[data-baseweb="base-input"],
[data-baseweb="textarea"],
[data-baseweb="select"] > div {
    background: var(--kartu) !important;
    border-radius: 8px !important;
    border-color: var(--garis) !important;
}

[data-baseweb="input"]:focus-within,
[data-baseweb="base-input"]:focus-within,
[data-baseweb="textarea"]:focus-within,
[data-baseweb="select"] > div:focus-within {
    border-color: var(--oranye) !important;
    box-shadow: 0 0 0 2px rgba(242, 140, 40, 0.18) !important;
}

[data-testid="stWidgetLabel"] p {
    color: var(--espresso) !important;
    font-weight: 600;
}

[data-testid="stExpander"] {
    background: var(--kartu);
    border: 1px solid var(--garis);
    border-radius: 10px;
    margin-bottom: 0.5rem;
    overflow: hidden;
    box-shadow: 0 1px 4px rgba(42, 27, 20, 0.03);
}

[data-testid="stExpander"] summary {
    font-weight: 600;
    color: var(--espresso);
}

[data-testid="stExpander"] summary:hover {
    color: var(--oranye-gelap);
}

[data-testid="stFileUploaderDropzone"] {
    background: var(--kartu);
    border: 1.5px dashed var(--oranye);
    border-radius: 10px;
}

/* ---------- Metrik dashboard ---------- */
[data-testid="stMetric"] {
    position: relative;
    display: flex;
    flex-direction: column;
    justify-content: flex-start;
    gap: 0.12rem;
    background: var(--kartu);
    border: 1px solid var(--garis);
    border-radius: 16px;
    padding: 1rem 1.1rem;
    min-height: 112px;
    box-shadow: 0 5px 18px rgba(42, 27, 20, 0.045);
}

/* Kartu dengan baris keterangan (Dashboard) sedikit lebih tinggi. */
[data-testid="stMetric"]:has([data-testid="stMetricDelta"]) {
    min-height: 156px;
    padding: 1.05rem 1.1rem;
}

/* Ikon hiasan kartu; teks label dan nilai tetap menjadi informasi utama. */
[data-testid="stMetric"]::after {
    position: absolute;
    top: 0.95rem;
    right: 0.95rem;
    width: 2.35rem;
    height: 2.35rem;
    display: flex;
    align-items: center;
    justify-content: center;
    border-radius: 10px;
    background: var(--oranye-muda);
    color: var(--cokelat-grafik);
    font-family: "Material Symbols Rounded";
    font-size: 1.35rem;
    font-weight: 400;
    font-style: normal;
    line-height: 1;
    letter-spacing: normal;
    text-transform: none;
    white-space: nowrap;
    direction: ltr;
    font-feature-settings: "liga";
    -webkit-font-feature-settings: "liga";
    -webkit-font-smoothing: antialiased;
    content: "monitoring";
    pointer-events: none;
}

.st-key-kartu_metrik_total_penjualan [data-testid="stMetric"]::after {
    content: "shopping_bag";
}
.st-key-kartu_metrik_total_produk_terjual [data-testid="stMetric"]::after {
    content: "bakery_dining";
    background: var(--cokelat-muda);
    color: var(--cokelat-grafik);
}
.st-key-kartu_metrik_total_stok_tersedia [data-testid="stMetric"]::after {
    content: "inventory_2";
    background: var(--cokelat-muda);
    color: var(--cokelat-grafik);
}
.st-key-kartu_metrik_rekomendasi_produksi [data-testid="stMetric"]::after {
    content: "auto_awesome";
}
.st-key-kartu_metrik_total_sisa [data-testid="stMetric"]::after {
    content: "delete_sweep";
}
.st-key-kartu_metrik_persentase_terbuang [data-testid="stMetric"]::after {
    content: "eco";
}
.st-key-kartu_metrik_kejadian_stok_habis [data-testid="stMetric"]::after {
    content: "warning";
    background: #FBEAE7;
    color: var(--bahaya);
}

[data-testid="stMetricLabel"] {
    padding-right: 2.9rem;
}

[data-testid="stMetricLabel"] p {
    color: var(--teks-redup) !important;
    font-size: 0.84rem;
    font-weight: 650;
    line-height: 1.35;
    white-space: normal !important;
    overflow: visible !important;
    text-overflow: clip !important;
}

[data-testid="stMetricValue"] p {
    color: var(--espresso) !important;
    font-size: clamp(1.38rem, 1.85vw, 1.62rem);
    font-weight: 800;
    letter-spacing: -0.025em;
    white-space: nowrap !important;
    overflow-wrap: normal;
}

[data-testid="stMetricDelta"] {
    background: transparent !important;
    padding: 0 !important;
    border-radius: 0 !important;
}

[data-testid="stMetricDelta"] p,
[data-testid="stMetricDelta"] div {
    color: var(--teks-redup) !important;
    font-size: 0.8rem !important;
    font-weight: 500 !important;
    line-height: 1.4 !important;
    white-space: normal !important;
    overflow-wrap: anywhere;
}

/* ---------- Tabel, grafik, dan pesan ---------- */
[data-testid="stDataFrame"] {
    background: var(--kartu);
    border: 1px solid var(--garis);
    border-radius: 10px;
    overflow: hidden;
    box-shadow: 0 1px 5px rgba(42, 27, 20, 0.04);
}

[data-testid="stVegaLiteChart"] {
    background: var(--kartu);
    border: 1px solid var(--garis);
    border-radius: var(--radius);
    padding: 0.65rem 0.5rem 0.2rem;
    box-shadow: var(--bayangan);
}

[data-testid="stAlert"] {
    border-radius: 10px;
    border: 1px solid var(--garis);
    overflow: hidden;
}

/* Kotak pesan: latar lembut seragam, garis kiri penanda jenis pesan. */
[data-testid="stAlertContainer"]:has([data-testid="stAlertContentInfo"]) {
    background: var(--oranye-muda) !important;
    border-left: 4px solid var(--oranye) !important;
    color: var(--espresso) !important;
}

[data-testid="stAlertContainer"]:has([data-testid="stAlertContentSuccess"]) {
    background: #FFF1E0 !important;
    border-left: 4px solid var(--cokelat-grafik) !important;
    color: var(--espresso) !important;
}

[data-testid="stAlertContainer"]:has([data-testid="stAlertContentWarning"]) {
    background: #FFF1E0 !important;
    border-left: 4px solid var(--oranye-gelap) !important;
    color: var(--espresso) !important;
}

[data-testid="stAlertContainer"]:has([data-testid="stAlertContentError"]) {
    background: #FBEDEA !important;
    border-left: 4px solid var(--bahaya) !important;
    color: #5C261B !important;
}

[data-testid="stAlertContentInfo"],
[data-testid="stAlertContentSuccess"],
[data-testid="stAlertContentWarning"],
[data-testid="stAlertContentError"] {
    background: transparent !important;
    border-left: none !important;
}

[data-testid="stAlertContainer"]:has([data-testid="stAlertContentInfo"]) p,
[data-testid="stAlertContainer"]:has([data-testid="stAlertContentInfo"]) svg {
    color: var(--espresso) !important;
    fill: var(--espresso) !important;
}

[data-testid="stAlertContainer"]:has([data-testid="stAlertContentWarning"]) p {
    color: var(--espresso) !important;
}

[data-testid="stAlertContainer"]:has([data-testid="stAlertContentWarning"]) svg {
    color: var(--bahaya) !important;
    fill: var(--bahaya) !important;
}

[data-testid="stAlertContainer"]:has([data-testid="stAlertContentError"]) p,
[data-testid="stAlertContainer"]:has([data-testid="stAlertContentError"]) svg {
    color: #5C261B !important;
    fill: var(--bahaya) !important;
}

/* ---------- Tablet: kolom turun menjadi dua per baris ---------- */
@media (max-width: 1100px) {
    /* Panel Masuk tetap dua kolom di laptop, tetapi lebih ringkas. */
    .login-brand {
        min-height: auto;
        padding: 1.6rem 1.5rem 1.5rem;
    }

    .login-brand-atas { margin-bottom: 1.35rem; }

    [data-testid="stMain"] .login-headline {
        font-size: clamp(1.7rem, 3.4vw, 2.15rem) !important;
    }

    .login-deskripsi {
        font-size: 0.9rem;
        margin-bottom: 1.15rem;
    }

    .login-fitur { gap: 0.65rem; }
    .login-fitur-ikon { width: 1.75rem; height: 1.75rem; }
    .login-fitur-item p { font-size: 0.72rem; }

    .st-key-kartu_masuk {
        margin-top: 0;
        padding: 1.7rem 1.5rem 1.5rem;
    }

    [data-testid="stHorizontalBlock"] {
        flex-wrap: wrap !important;
        gap: 0.65rem !important;
    }

    [data-testid="stColumn"] {
        flex: 1 1 calc(50% - 0.65rem) !important;
        min-width: calc(50% - 0.65rem) !important;
        width: auto !important;
    }
}

/* ---------- Layar sempit / ponsel (NF-04) ---------- */
@media (max-width: 760px) {
    [data-testid="stMainBlockContainer"] {
        padding: 3.8rem 0.85rem 2rem;
    }

    .st-key-kartu_masuk {
        max-width: 100%;
        margin: 2.5vh auto 0;
        padding: 1.5rem 1.15rem 1.35rem;
    }

    [data-testid="stMain"] h1 { font-size: 1.75rem; }
    [data-testid="stMain"] h2 { font-size: 1.35rem; }
    [data-testid="stMain"] h3 { font-size: 1.7rem; margin-bottom: 0.2rem; }
    [data-testid="stMain"] h4 { font-size: 1.08rem; }

    .halaman-sub {
        font-size: 0.93rem;
        margin: -0.4rem 0 1.05rem;
    }

    .kartu-sub { font-size: 0.86rem; }

    [data-testid="stHorizontalBlock"] {
        flex-wrap: wrap !important;
        gap: 0.65rem !important;
    }

    [data-testid="stColumn"] {
        min-width: 100% !important;
        flex: 1 1 100% !important;
        width: 100% !important;
    }

    [data-testid="stForm"] {
        padding: 1rem 0.9rem 0.85rem;
    }

    [data-testid="stMetric"] {
        min-height: 104px;
        padding: 0.9rem 0.95rem;
    }

    [data-testid="stMetric"]:has([data-testid="stMetricDelta"]) {
        min-height: 124px;
    }

    [data-testid="stMetric"]::after {
        top: 0.8rem;
        right: 0.85rem;
        width: 2.1rem;
        height: 2.1rem;
        font-size: 1.2rem;
    }

    [data-testid="stMetricLabel"] {
        padding-right: 2.6rem;
    }

    [data-testid="stMetricValue"] p {
        font-size: 1.45rem;
    }

    [data-testid="stMetricDelta"] p,
    [data-testid="stMetricDelta"] div {
        font-size: 0.78rem !important;
    }

    .st-key-kartu_tren_penjualan,
    .st-key-kartu_donat_terbuang {
        padding: 0.95rem 0.9rem 0.65rem;
        border-radius: 14px !important;
    }

    .dashboard-hero {
        align-items: flex-start;
    }

    .login-brand {
        min-height: auto;
        padding: 1.6rem 1.35rem;
    }

    .login-headline {
        font-size: 1.9rem !important;
    }

    .st-key-kartu_masuk {
        padding: 1.5rem 1.2rem 1.3rem;
    }
}

/* Ponsel/tablet kecil: panel merek dan kartu masuk ditumpuk penuh. */
@media (max-width: 760px) {
    [data-testid="stHorizontalBlock"]:has(.login-brand) [data-testid="stColumn"] {
        flex: 1 1 100% !important;
        min-width: 100% !important;
        width: 100% !important;
    }

    .login-brand {
        min-height: auto;
        padding: 1.4rem 1.35rem;
    }

    .login-brand-atas {
        margin-bottom: 1rem;
    }

    [data-testid="stMain"] .login-headline {
        font-size: 1.75rem !important;
        margin-bottom: 0.55rem;
    }

    .login-deskripsi {
        margin-bottom: 0;
    }

    .login-fitur {
        display: none;
    }
}

/* ---------- Palet oranye #F28C28, cokelat, putih krem ---------- */
.nama-merek span {
    color: var(--oranye) !important;
}

[data-testid="stSidebar"] [data-testid="stRadioOption"]:has(input:checked) {
    background: var(--sidebar-aktif);
    border-left-color: var(--oranye);
}

[data-testid="stSidebar"] [data-testid="stRadioOption"]:has(input:checked) p {
    color: #FFF8F1 !important;
}

[data-testid="stSidebar"] .sidebar-user {
    background: var(--sidebar-kartu);
    border: 1px solid rgba(255, 255, 255, 0.12);
}

[data-testid="stSidebar"] [data-testid="stButton"] button {
    background: var(--sidebar-kartu) !important;
    border: 1px solid rgba(255, 255, 255, 0.12) !important;
}

[data-testid="stSidebar"] [data-testid="stButton"] button:hover {
    background: var(--sidebar-aktif) !important;
    border-color: var(--oranye) !important;
}

.sidebar-avatar,
.dashboard-profil .avatar {
    background: var(--oranye);
    color: var(--cokelat-tua) !important;
}

[data-testid="stBaseButton-primary"] {
    background: var(--oranye) !important;
    border-color: var(--oranye) !important;
    color: var(--cokelat-tua) !important;
    box-shadow: 0 3px 10px rgba(242, 140, 40, 0.25);
}

[data-testid="stBaseButton-primary"] p {
    color: var(--cokelat-tua) !important;
}

[data-testid="stBaseButton-primary"]:hover {
    background: var(--oranye-gelap) !important;
    border-color: var(--oranye-gelap) !important;
    color: var(--cokelat-tua) !important;
}

[data-testid="stBaseButton-primary"]:hover p {
    color: var(--cokelat-tua) !important;
}

[data-testid="stAlertContentSuccess"] {
    background: #FFF1E0 !important;
    border-left: 4px solid var(--oranye);
}

[data-testid="stAlertContentSuccess"] p {
    color: var(--cokelat) !important;
}

[data-testid="stAlertContentSuccess"] svg {
    fill: var(--cokelat-grafik) !important;
    color: var(--cokelat-grafik) !important;
}

.login-badge {
    background: var(--oranye-muda);
    border-color: var(--garis);
    color: var(--cokelat-tua);
}

.login-fitur-ikon {
    background: var(--oranye-muda);
    color: var(--cokelat-grafik);
}
"""


def logo_tersedia() -> bool:
    """True bila file logo asli tersedia di assets/logo_jco.png."""
    return LOGO_PATH.is_file()


def ikon_halaman():
    """Ikon tab browser: logo asli bila ada, bila tidak ikon donat."""
    return str(LOGO_PATH) if logo_tersedia() else "🍩"


def tampilkan_merek(ukuran_logo: int = 140, tampilkan_nama: bool = True) -> bool:
    """Tampilkan logo asli tanpa diubah; bila tidak ada, pakai teks nama.

    Mengembalikan True bila logo gambar yang dipakai.
    """
    ada_logo = logo_tersedia()
    if ada_logo:
        # width berupa angka mempertahankan rasio gambar asli.
        st.image(str(LOGO_PATH), width=ukuran_logo, alt="Logo J.CO")
    if tampilkan_nama or not ada_logo:
        st.markdown(
            '<div class="nama-merek" role="heading" aria-level="1">'
            "J.CO <span>SmartBake AI</span></div>",
            unsafe_allow_html=True,
        )
    return ada_logo


def tampilkan_keterangan() -> None:
    """Tampilkan keterangan kecil bahwa ini studi kasus akademik."""
    st.markdown(
        f'<p class="keterangan-akademik">{KETERANGAN_AKADEMIK}</p>',
        unsafe_allow_html=True,
    )


def muat_tema() -> None:
    """Sisipkan CSS tema bersama ke halaman Streamlit."""
    st.markdown(f"<style>{CSS}</style>", unsafe_allow_html=True)
