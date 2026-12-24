"""Tema visual bersama J.CO SmartBake.

File ini hanya mengatur tampilan (warna, logo, CSS). Tidak mengubah logika
aplikasi, database, model, maupun hak akses.
"""

from pathlib import Path

import streamlit as st

BASE_DIR = Path(__file__).resolve().parent.parent
LOGO_PATH = BASE_DIR / "assets" / "logo_jco.png"

# Palet tema tunggal: hijau gelap, hijau aksen, dan latar hijau muda.
# Nama kunci lama dipertahankan agar grafik dan halaman tetap kompatibel.
WARNA = {
    "oranye": "#0E7C46",
    "oranye_gelap": "#0B693B",
    "oranye_muda": "#E9F4EE",
    "cokelat": "#103D2F",
    "cokelat_tua": "#103D2F",
    "cokelat_grafik": "#3E7A63",
    "cokelat_muda": "#DDEDE4",
    "espresso": "#17211D",
    "krem": "#F2F4F2",
    "latar": "#F2F4F2",
    "emas": "#F5B82E",
    "teks_redup": "#66756D",
    "garis": "#DDE6E0",
    "kartu": "#FFFFFF",
    "sidebar": "#103D2F",
    "sidebar_aktif": "#1B5642",
    "sidebar_kartu": "#184535",
    "bahaya": "#B23A2E",
}

CSS = """
:root {
    --oranye: #0E7C46;
    --oranye-gelap: #0B693B;
    --oranye-muda: #E9F4EE;
    --cokelat: #103D2F;
    --cokelat-tua: #103D2F;
    --cokelat-grafik: #3E7A63;
    --cokelat-muda: #DDEDE4;
    --espresso: #17211D;
    --latar: #F2F4F2;
    --kartu: #FFFFFF;
    --garis: #DDE6E0;
    --teks-redup: #66756D;
    --sidebar: #103D2F;
    --sidebar-aktif: #1B5642;
    --sidebar-kartu: #184535;
    --sukses: #0E7C46;
    --bahaya: #B23A2E;
    --radius: 12px;
    --bayangan: 0 2px 12px rgba(16, 61, 47, 0.06);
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
    border-bottom: 2px solid rgba(14, 124, 70, 0.28);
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

.sidebar-sub {
    color: #C8D5CE;
    font-size: 0.72rem;
    margin-top: 0.15rem;
}

.sidebar-user-label {
    color: #C8D5CE;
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
    color: #C8D5CE;
    font-size: 0.73rem;
    line-height: 1.3;
}

[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {
    color: #DCE7E1 !important;
    opacity: 0.9;
}

[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p {
    color: #B8C8C0 !important;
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
    color: #F3F7F4 !important;
    font-weight: 500;
    font-size: 0.92rem;
}

/* Ikon garis menu; ikon menu aktif mengikuti aksen oranye tema. */
[data-testid="stSidebar"] [data-testid="stRadioOption"] [role="img"] {
    color: #B8C8C0;
    font-size: 1.22rem;
    margin-right: 0.55rem;
    vertical-align: -0.22rem;
}

[data-testid="stSidebar"] [data-testid="stRadioOption"]:has(input:checked) [role="img"] {
    color: #F5B82E !important;
}

[data-testid="stSidebar"] [data-testid="stRadioOption"]:hover {
    background: rgba(255, 255, 255, 0.07);
}

/* Menu aktif: latar hijau, garis kiri dan ikon kuning, teks tebal. */
[data-testid="stSidebar"] [data-testid="stRadioOption"]:has(input:checked) {
    background: var(--sidebar-aktif);
    border-left-color: #F5B82E;
}

[data-testid="stSidebar"] [data-testid="stRadioOption"]:has(input:checked) p {
    color: #FFFFFF !important;
    font-weight: 750;
}

[data-testid="stSidebar"] [data-testid="stButton"] button {
    width: 100%;
    background: transparent !important;
    color: #F3F7F4 !important;
    border: 1px solid rgba(255, 255, 255, 0.25) !important;
    border-radius: 10px !important;
    font-weight: 600;
}

[data-testid="stSidebar"] [data-testid="stButton"] button p {
    color: #F3F7F4 !important;
}

[data-testid="stSidebar"] [data-testid="stButton"] button:hover {
    background: rgba(14, 124, 70, 0.28) !important;
    border-color: #F5B82E !important;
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
/* Landing/Masuk menjadi satu layar penuh tanpa perlu gulir ke bawah. */
[data-testid="stMainBlockContainer"]:has(.login-brand) {
    box-sizing: border-box;
    min-height: 100dvh;
    padding-top: 1.25rem;
    padding-bottom: 1.25rem;
    display: flex;
    flex-direction: column;
    justify-content: center;
}

[data-testid="stMainBlockContainer"]:has(.login-brand) > [data-testid="stVerticalBlock"] {
    flex: 1 1 auto;
    justify-content: center;
}

[data-testid="stMarkdownContainer"]:has(.login-brand) {
    margin-bottom: 0 !important;
}

.login-brand {
    background: var(--sidebar);
    color: #FFFFFF;
    border-radius: 22px;
    padding: 2.2rem 2.2rem 1.9rem;
    min-height: 625px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    box-shadow: 0 16px 40px rgba(16, 61, 47, 0.16);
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
    color: #C8D5CE;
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
    color: #DCE7E1 !important;
    font-size: 0.98rem;
    line-height: 1.55;
    max-width: 34rem;
    margin-bottom: 1.25rem;
}

.st-key-kartu_masuk {
    max-width: 100%;
    margin: 0;
    padding: 2.1rem 2.3rem 1.9rem;
    background: var(--kartu);
    border: 1px solid var(--garis);
    border-radius: 22px;
    box-shadow: 0 16px 40px rgba(16, 61, 47, 0.08);
}

.login-badge {
    display: inline-block;
    background: var(--oranye-muda);
    color: var(--cokelat);
    border: 1px solid #D6E9DD;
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

/* Akun demo di halaman Masuk; nilai password berasal dari .env. */
.login-demo {
    margin-top: 1.1rem;
    padding: 0.85rem 0.9rem;
    background: var(--latar);
    border: 1px solid var(--garis);
    border-radius: 12px;
}

.login-demo-judul {
    color: var(--cokelat);
    font-size: 0.74rem;
    font-weight: 800;
    letter-spacing: 0.09em;
    text-transform: uppercase;
    margin-bottom: 0.55rem;
}

.login-demo-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
    gap: 0.55rem;
}

.login-demo-item {
    background: var(--kartu);
    border: 1px solid var(--garis);
    border-radius: 9px;
    padding: 0.55rem 0.6rem;
}

.login-demo-peran {
    color: var(--cokelat);
    font-size: 0.78rem;
    font-weight: 750;
    margin-bottom: 0.3rem;
}

.login-demo-peran span {
    color: var(--teks-redup);
    font-size: 0.68rem;
    font-weight: 500;
}

.login-demo-baris {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 0.4rem;
    padding: 0.14rem 0;
}

.login-demo-baris span {
    color: var(--teks-redup);
    font-size: 0.69rem;
    flex: 0 0 auto;
}

.login-demo-baris code {
    color: var(--cokelat);
    background: var(--oranye-muda);
    border-radius: 5px;
    padding: 0.08rem 0.34rem;
    font-size: 0.72rem;
    overflow-wrap: anywhere;
    text-align: right;
}

.st-key-kartu_masuk .login-demo .login-catatan {
    margin-top: 0.7rem;
    padding-top: 0.6rem;
    font-size: 0.7rem;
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
    box-shadow: 0 5px 18px rgba(16, 61, 47, 0.045);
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
    background: linear-gradient(120deg, #EEF6F1 0%, #FFFFFF 60%);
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
    box-shadow: 0 3px 10px rgba(14, 124, 70, 0.25);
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
    color: #F3F7F4 !important;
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
    box-shadow: 0 0 0 2px rgba(14, 124, 70, 0.18) !important;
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
    box-shadow: 0 0 0 2px rgba(14, 124, 70, 0.18) !important;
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
    box-shadow: 0 1px 4px rgba(16, 61, 47, 0.03);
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
    box-shadow: 0 5px 18px rgba(16, 61, 47, 0.045);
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
    background: #FBEDEA;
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
    box-shadow: 0 1px 5px rgba(16, 61, 47, 0.04);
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
    background: #E9F4EE !important;
    border-left: 4px solid var(--oranye) !important;
    color: var(--espresso) !important;
}

[data-testid="stAlertContainer"]:has([data-testid="stAlertContentWarning"]) {
    background: #FFF6E5 !important;
    border-left: 4px solid #D99A1E !important;
    color: var(--espresso) !important;
}

[data-testid="stAlertContainer"]:has([data-testid="stAlertContentError"]) {
    background: #FBEDEA !important;
    border-left: 4px solid var(--bahaya) !important;
    color: #6B241C !important;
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
    color: #B7791F !important;
    fill: #B7791F !important;
}

[data-testid="stAlertContainer"]:has([data-testid="stAlertContentError"]) p,
[data-testid="stAlertContainer"]:has([data-testid="stAlertContentError"]) svg {
    color: #6B241C !important;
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
    [data-testid="stMainBlockContainer"]:has(.login-brand) {
        min-height: 100dvh;
        padding: 3.4rem 0.85rem 0.75rem;
        justify-content: center;
    }

    [data-testid="stHorizontalBlock"]:has(.login-brand) {
        gap: 0.5rem !important;
    }

    [data-testid="stHorizontalBlock"]:has(.login-brand) [data-testid="stColumn"] {
        flex: 1 1 100% !important;
        min-width: 100% !important;
        width: 100% !important;
    }

    .login-brand {
        min-height: auto;
        padding: 0.85rem 1rem;
        border-radius: 16px;
    }

    .login-brand-atas {
        margin-bottom: 0;
    }

    .login-brand-ikon {
        width: 2rem;
        height: 2rem;
        font-size: 1.05rem;
    }

    .login-brand-nama {
        font-size: 1rem;
    }

    .login-brand-sub {
        font-size: 0.66rem;
    }

    .login-brand .login-headline,
    .login-brand .login-deskripsi {
        display: none;
    }

    .st-key-kartu_masuk {
        max-width: 100%;
        margin: 0 auto;
        padding: 1rem 0.95rem 0.85rem;
        border-radius: 18px;
        gap: 0.55rem !important;
    }

    .st-key-kartu_masuk .login-badge {
        margin-bottom: 0.35rem;
        padding: 0.18rem 0.6rem;
        font-size: 0.68rem;
    }

    .st-key-kartu_masuk .login-judul {
        font-size: 1.55rem !important;
        margin-bottom: 0.25rem;
    }

    .st-key-kartu_masuk .login-sub {
        font-size: 0.82rem;
        line-height: 1.4;
        margin-bottom: 0.35rem;
    }

    .login-demo {
        margin-top: 0.65rem;
        padding: 0.6rem 0.65rem;
    }

    .login-demo-judul {
        font-size: 0.68rem;
        margin-bottom: 0.35rem;
    }

    .login-demo-grid {
        grid-template-columns: 1fr;
        gap: 0.35rem;
    }

    .login-demo-item {
        padding: 0.4rem 0.5rem;
    }

    .login-demo-peran {
        font-size: 0.72rem;
        margin-bottom: 0.15rem;
    }

    .login-demo-peran span {
        font-size: 0.62rem;
    }

    .login-demo-baris {
        padding: 0.06rem 0;
    }

    .login-demo-baris span {
        font-size: 0.64rem;
    }

    .login-demo-baris code {
        font-size: 0.66rem;
        padding: 0.04rem 0.28rem;
    }

    .st-key-kartu_masuk .login-demo .login-catatan {
        margin-top: 0.4rem;
        padding-top: 0.35rem;
        font-size: 0.64rem;
        line-height: 1.35;
    }
}

/* ---------- Palet hijau: hijau gelap, hijau aksen, kuning, putih krem ---------- */
.nama-merek span {
    color: #F5B82E !important;
}

[data-testid="stSidebar"] [data-testid="stRadioOption"]:has(input:checked) {
    background: var(--sidebar-aktif);
    border-left-color: #F5B82E;
}

[data-testid="stSidebar"] [data-testid="stRadioOption"]:has(input:checked) p {
    color: #FFFFFF !important;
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
    border-color: #F5B82E !important;
}

.sidebar-avatar,
.dashboard-profil .avatar {
    background: #F5B82E;
    color: #103D2F !important;
}

[data-testid="stBaseButton-primary"] {
    background: var(--oranye) !important;
    border-color: var(--oranye) !important;
    color: #FFFFFF !important;
    box-shadow: 0 3px 10px rgba(14, 124, 70, 0.25);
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

[data-testid="stAlertContentSuccess"] {
    background: #E9F4EE !important;
    border-left: 4px solid var(--oranye);
}

[data-testid="stAlertContentSuccess"] p {
    color: var(--cokelat) !important;
}

[data-testid="stAlertContentSuccess"] svg {
    fill: var(--oranye) !important;
    color: var(--oranye) !important;
}

/* ---------- Landing page: hijau gelap, aksen kuning, kartu putih ---------- */
.stApp:has(.login-brand) {
    background: #F2F4F2;
    accent-color: #0E7C46;
    caret-color: #0E7C46;
}

.stApp:has(.login-brand) [data-testid="stHeader"] {
    background: transparent !important;
}

[data-testid="stMainBlockContainer"]:has(.login-brand) {
    box-sizing: border-box;
    max-width: 1440px;
    height: 100dvh;
    min-height: 100dvh;
    padding: 1rem 2.5rem;
    display: flex;
    flex-direction: column;
    justify-content: center;
}

[data-testid="stMainBlockContainer"]:has(.login-brand) > [data-testid="stVerticalBlock"] {
    flex: 1 1 auto;
    justify-content: center;
}

.stApp:has(.login-brand) [data-testid="stHorizontalBlock"]:has(.login-brand) {
    gap: 2rem !important;
    align-items: stretch !important;
}

.stApp:has(.login-brand) .login-brand {
    position: relative;
    overflow: hidden;
    box-sizing: border-box;
    height: calc(100dvh - 2rem);
    min-height: 560px;
    background: #103D2F;
    color: #FFFFFF;
    border-radius: 24px;
    padding: clamp(1.8rem, 3.4vh, 2.6rem) clamp(1.8rem, 2.8vw, 2.8rem) clamp(2.4rem, 13vh, 8.5rem);
    display: flex;
    flex-direction: column;
    justify-content: flex-start;
    box-shadow: 0 18px 48px rgba(10, 42, 30, 0.18);
}

.stApp:has(.login-brand) .login-brand-dekor {
    position: absolute;
    border-radius: 50%;
    pointer-events: none;
    z-index: 0;
}

.stApp:has(.login-brand) .login-brand-dekor-atas {
    width: clamp(260px, 34vw, 470px);
    aspect-ratio: 1;
    top: clamp(-230px, -18vh, -130px);
    right: clamp(-140px, -8vw, -80px);
    border: clamp(38px, 4.4vw, 64px) solid rgba(202, 190, 86, 0.11);
    box-shadow: 0 0 0 clamp(16px, 2vw, 28px) rgba(255, 255, 255, 0.028);
}

.stApp:has(.login-brand) .login-brand-dekor-bawah {
    width: clamp(180px, 22vw, 280px);
    aspect-ratio: 1;
    bottom: clamp(-190px, -13vh, -120px);
    left: clamp(-130px, -7vw, -70px);
    border: clamp(26px, 3vw, 42px) solid rgba(255, 255, 255, 0.035);
    box-shadow: 0 0 0 18px rgba(255, 255, 255, 0.015);
}

.stApp:has(.login-brand) .login-brand > *:not(.login-brand-dekor) {
    position: relative;
    z-index: 1;
}

.stApp:has(.login-brand) .login-brand-atas {
    display: flex;
    align-items: center;
    gap: 0.7rem;
    margin-bottom: clamp(2.2rem, 12vh, 7rem);
}

.stApp:has(.login-brand) .login-brand-ikon {
    position: relative;
    width: 2rem;
    height: 2rem;
    border-radius: 50%;
    border: 4px solid #F5B82E;
    color: #F5B82E;
    flex: 0 0 auto;
}

.stApp:has(.login-brand) .login-brand-ikon::after {
    content: "";
    position: absolute;
    top: 50%;
    left: 50%;
    width: 0.45rem;
    height: 0.45rem;
    border-radius: 50%;
    background: #F5B82E;
    transform: translate(-50%, -50%);
}

.stApp:has(.login-brand) .login-brand-nama {
    color: #FFFFFF;
    font-size: clamp(1.1rem, 1.5vw, 1.3rem);
    font-weight: 800;
    letter-spacing: -0.01em;
    line-height: 1.2;
}

.stApp:has(.login-brand) .login-brand-nama span {
    color: #F5B82E;
}

.stApp:has(.login-brand) [data-testid="stMain"] .login-headline {
    color: #FFFFFF !important;
    font-size: clamp(2.25rem, 3.35vw, 3.25rem) !important;
    line-height: 1.08 !important;
    font-weight: 850 !important;
    letter-spacing: -0.03em;
    padding: 0 !important;
    border: none !important;
    margin: 0 0 clamp(1rem, 2.4vh, 1.6rem);
}

.stApp:has(.login-brand) .login-deskripsi {
    color: #C8D5CE !important;
    font-size: clamp(0.95rem, 1.1vw, 1.05rem);
    line-height: 1.62;
    max-width: 32rem;
    margin: 0;
}

.stApp:has(.login-brand) .login-fitur {
    margin-top: auto;
    padding-top: 1.5rem;
    display: flex;
    flex-direction: column;
    gap: clamp(0.7rem, 1.6vh, 1.05rem);
}

.stApp:has(.login-brand) .login-fitur-item {
    display: flex;
    align-items: flex-start;
    gap: 0.85rem;
}

.stApp:has(.login-brand) .login-fitur-ikon {
    width: 2.45rem;
    height: 2.45rem;
    border-radius: 10px;
    background: rgba(242, 184, 46, 0.10);
    border: 1px solid rgba(242, 184, 46, 0.12);
    color: #F2B82E;
    display: flex;
    align-items: center;
    justify-content: center;
    flex: 0 0 auto;
}

.stApp:has(.login-brand) .login-fitur-ikon svg {
    width: 1.15rem;
    height: 1.15rem;
}

.stApp:has(.login-brand) .login-fitur-item b {
    display: block;
    color: #FFFFFF;
    font-size: 0.9rem;
    line-height: 1.3;
    font-weight: 700;
}

.stApp:has(.login-brand) .login-fitur-item p {
    color: #B8C8C0 !important;
    font-size: 0.78rem;
    line-height: 1.5;
    margin: 0.15rem 0 0;
}

.stApp:has(.login-brand) .st-key-kartu_masuk {
    box-sizing: border-box;
    flex: 0 0 auto !important;
    height: calc(100dvh - 2rem) !important;
    min-height: 560px;
    max-width: 100%;
    margin: 0;
    padding: clamp(2rem, 4.8vh, 3rem) clamp(1.9rem, 2.9vw, 2.9rem) clamp(1.8rem, 4vh, 2.5rem);
    background: #FFFFFF;
    border: 1px solid #E2E7E3 !important;
    border-radius: 24px;
    box-shadow: 0 18px 48px rgba(15, 48, 36, 0.08);
    gap: clamp(0.8rem, 2.2vh, 1.35rem) !important;
    justify-content: flex-start;
}

.stApp:has(.login-brand) .st-key-kartu_masuk [data-testid="stMarkdownContainer"] {
    margin-bottom: 0 !important;
}

.stApp:has(.login-brand) .login-badge {
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
    width: fit-content;
    background: #E9F4EE;
    color: #0E7C46;
    border: 1px solid #D6E9DD;
    border-radius: 999px;
    padding: 0.34rem 0.8rem;
    font-size: 0.76rem;
    font-weight: 750;
    line-height: 1.2;
    margin: 0;
}

.stApp:has(.login-brand) .login-badge svg {
    width: 0.85rem;
    height: 0.85rem;
    flex: 0 0 auto;
}

.stApp:has(.login-brand) .st-key-kartu_masuk .login-judul {
    color: #17211D !important;
    font-size: clamp(1.8rem, 2.8vw, 2.6rem) !important;
    font-weight: 800 !important;
    letter-spacing: -0.03em;
    line-height: 1.14;
    margin: 0.15rem 0 0.45rem;
    border: none !important;
    padding: 0 !important;
}

.stApp:has(.login-brand) .st-key-kartu_masuk .login-sub {
    color: #6E7772 !important;
    font-size: 0.97rem;
    line-height: 1.5;
    margin: 0;
}

.stApp:has(.login-brand) .st-key-kartu_masuk [data-testid="stWidgetLabel"] p {
    color: #18231F !important;
    font-size: 0.88rem;
    font-weight: 650;
}

.stApp:has(.login-brand) .st-key-kartu_masuk [data-testid="stTextInputRootElement"] {
    background: #FFFFFF !important;
    border: 1px solid #DDE4E0 !important;
    border-radius: 10px !important;
    min-height: clamp(46px, 5.8vh, 58px);
    box-shadow: none !important;
    overflow: hidden;
}

.stApp:has(.login-brand) .st-key-kartu_masuk [data-testid="stTextInputRootElement"]:focus-within {
    border-color: #0E7C46 !important;
    box-shadow: 0 0 0 3px rgba(14, 124, 70, 0.12) !important;
}

.stApp:has(.login-brand) .st-key-kartu_masuk [data-testid="stTextInputField"] {
    background: #FFFFFF !important;
    color: #18231F !important;
    border: none !important;
    border-radius: 0 !important;
    font-size: 0.95rem;
    height: 100% !important;
    min-height: clamp(44px, 5.6vh, 56px);
    padding: 0.55rem 0.85rem !important;
    box-shadow: none !important;
}

.stApp:has(.login-brand) .st-key-kartu_masuk [data-testid="stTextInputField"]::placeholder {
    color: #9AA6A0 !important;
}

.stApp:has(.login-brand) .st-key-kartu_masuk [data-testid="stTextInputRootElement"] button {
    background: transparent !important;
    border: none !important;
    color: #64706A !important;
    padding: 0 0.85rem !important;
    height: auto !important;
}

.stApp:has(.login-brand) .st-key-kartu_masuk [data-testid="stTextInputRootElement"] [data-testid="stIconMaterial"] {
    color: #64706A !important;
}

.stApp:has(.login-brand) .st-key-kartu_masuk [data-testid="stBaseButton-primary"] {
    background: #0E7C46 !important;
    border: 1px solid #0E7C46 !important;
    border-radius: 10px !important;
    color: #FFFFFF !important;
    min-height: clamp(46px, 5.8vh, 58px);
    font-weight: 750;
    box-shadow: 0 8px 18px rgba(14, 124, 70, 0.18);
    margin-top: 0.15rem;
}

.stApp:has(.login-brand) .st-key-kartu_masuk [data-testid="stBaseButton-primary"] p,
.stApp:has(.login-brand) .st-key-kartu_masuk [data-testid="stBaseButton-primary"] span,
.stApp:has(.login-brand) .st-key-kartu_masuk [data-testid="stBaseButton-primary"] [role="img"] {
    color: #FFFFFF !important;
    font-weight: 750;
    font-size: 0.98rem;
}

.stApp:has(.login-brand) .st-key-kartu_masuk [data-testid="stBaseButton-primary"]:hover {
    background: #0B693B !important;
    border-color: #0B693B !important;
}

.stApp:has(.login-brand) .login-demo {
    margin-top: clamp(0.35rem, 1.4vh, 0.8rem);
    padding: clamp(0.8rem, 2.2vh, 1.25rem) clamp(0.9rem, 1.5vw, 1.2rem);
    background: #F6F8F6;
    border: 1px solid #E1E8E4;
    border-radius: 12px;
}

.stApp:has(.login-brand) .login-demo-judul {
    color: #6F7A75;
    font-size: 0.7rem;
    font-weight: 800;
    letter-spacing: 0.09em;
    text-transform: uppercase;
    margin: 0 0 0.45rem;
}

.stApp:has(.login-brand) .login-demo-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 0.65rem;
    padding: 0.36rem 0;
    flex-wrap: wrap;
}

.stApp:has(.login-brand) .login-demo-role {
    color: #18231F;
    font-size: 0.87rem;
    font-weight: 650;
}

.stApp:has(.login-brand) .login-demo-chip {
    font-family: ui-monospace, "SFMono-Regular", Menlo, Consolas, monospace;
    color: #1A2722;
    background: #FFFFFF;
    border: 1px solid #DCE4DF;
    border-radius: 9px;
    padding: 0.35rem 0.65rem;
    font-size: 0.79rem;
    line-height: 1.3;
    max-width: 100%;
    overflow-wrap: anywhere;
}

.stApp:has(.login-brand) .st-key-kartu_masuk .login-catatan {
    color: #6F7A75 !important;
    font-size: 0.82rem;
    line-height: 1.55;
    margin: 0;
    padding: 0;
    border-top: none;
    text-wrap: pretty;
}

.stApp:has(.login-brand) .login-catatan b {
    color: #3E4B45;
    font-weight: 650;
}

/* Tablet: dua panel tetap berdampingan tanpa saling menumpuk. */
@media (min-width: 901px) and (max-width: 1100px) {
    .stApp:has(.login-brand) [data-testid="stHorizontalBlock"]:has(.login-brand) {
        gap: 1.1rem !important;
        flex-wrap: nowrap !important;
        align-items: stretch !important;
    }

    .stApp:has(.login-brand) [data-testid="stHorizontalBlock"]:has(.login-brand) > [data-testid="stColumn"] {
        flex: 1 1 0 !important;
        min-width: 0 !important;
        width: auto !important;
    }

    .stApp:has(.login-brand) [data-testid="stHorizontalBlock"]:has(.login-brand) > [data-testid="stColumn"]:first-child {
        flex: 1.22 1 0 !important;
    }
}

/* Ponsel: panel merek ringkas dan kartu Masuk tetap muat satu layar. */
@media (max-width: 900px) {
    [data-testid="stMainBlockContainer"]:has(.login-brand) {
        height: auto;
        min-height: 100dvh;
        max-width: 100%;
        padding: 3.25rem 0.85rem 0.75rem;
    }

    .stApp:has(.login-brand) [data-testid="stHorizontalBlock"]:has(.login-brand) {
        gap: 0.5rem !important;
    }

    .stApp:has(.login-brand) [data-testid="stHorizontalBlock"]:has(.login-brand) > [data-testid="stColumn"] {
        flex: 1 1 100% !important;
        min-width: 100% !important;
        width: 100% !important;
    }

    .stApp:has(.login-brand) .login-brand {
        height: auto;
        min-height: 0;
        padding: 0.7rem 0.95rem;
        border-radius: 16px;
        display: block;
    }

    .stApp:has(.login-brand) .login-brand-atas {
        margin-bottom: 0;
        gap: 0.6rem;
    }

    .stApp:has(.login-brand) .login-brand-ikon {
        width: 1.75rem;
        height: 1.75rem;
        border-width: 3px;
    }

    .stApp:has(.login-brand) .login-brand-ikon::after {
        width: 0.38rem;
        height: 0.38rem;
    }

    .stApp:has(.login-brand) .login-brand-nama {
        font-size: 1rem;
    }

    .stApp:has(.login-brand) .login-brand-dekor-atas {
        width: 170px;
        top: -105px;
        right: -60px;
        border-width: 26px;
        box-shadow: 0 0 0 12px rgba(255, 255, 255, 0.028);
    }

    .stApp:has(.login-brand) .login-brand-dekor-bawah {
        display: none;
    }

    .stApp:has(.login-brand) .login-brand-utama,
    .stApp:has(.login-brand) .login-fitur {
        display: none;
    }

    .stApp:has(.login-brand) .st-key-kartu_masuk {
        height: auto !important;
        min-height: 0;
        max-width: 100%;
        margin: 0 auto;
        padding: 0.95rem 0.95rem 0.8rem;
        border-radius: 18px;
        gap: 0.55rem !important;
    }

    .stApp:has(.login-brand) .login-badge {
        padding: 0.2rem 0.62rem;
        font-size: 0.68rem;
    }

    .stApp:has(.login-brand) .st-key-kartu_masuk .login-judul {
        font-size: 1.55rem !important;
        margin: 0.1rem 0 0.3rem;
    }

    .stApp:has(.login-brand) .st-key-kartu_masuk .login-sub {
        font-size: 0.82rem;
        line-height: 1.4;
    }

    .stApp:has(.login-brand) .st-key-kartu_masuk [data-testid="stWidgetLabel"] p {
        font-size: 0.8rem;
    }

    .stApp:has(.login-brand) .st-key-kartu_masuk [data-testid="stTextInputRootElement"] {
        min-height: 42px;
    }

    .stApp:has(.login-brand) .st-key-kartu_masuk [data-testid="stTextInputField"] {
        font-size: 0.88rem;
        min-height: 40px;
        padding: 0.4rem 0.75rem !important;
    }

    .stApp:has(.login-brand) .st-key-kartu_masuk [data-testid="stBaseButton-primary"] {
        min-height: 44px;
    }

    .stApp:has(.login-brand) .login-demo {
        margin-top: 0.3rem;
        padding: 0.6rem 0.7rem;
    }

    .stApp:has(.login-brand) .login-demo-judul {
        font-size: 0.65rem;
        margin-bottom: 0.3rem;
    }

    .stApp:has(.login-brand) .login-demo-row {
        padding: 0.24rem 0;
        gap: 0.4rem;
    }

    .stApp:has(.login-brand) .login-demo-role {
        font-size: 0.78rem;
    }

    .stApp:has(.login-brand) .login-demo-chip {
        font-size: 0.69rem;
        padding: 0.24rem 0.5rem;
    }

    .stApp:has(.login-brand) .st-key-kartu_masuk .login-catatan {
        font-size: 0.68rem;
        line-height: 1.42;
    }
}

/* Laptop/tablet pendek: rapatkan jarak agar kotak akun demo tidak terpotong. */
@media (min-width: 901px) and (max-height: 740px) {
    [data-testid="stMainBlockContainer"]:has(.login-brand) {
        padding: 0.75rem 2rem;
    }

    .stApp:has(.login-brand) .login-brand,
    .stApp:has(.login-brand) .st-key-kartu_masuk {
        height: calc(100dvh - 1.5rem) !important;
        min-height: 0;
    }

    .stApp:has(.login-brand) .login-brand {
        padding: 1.5rem 2rem 2rem;
        border-radius: 22px;
    }

    .stApp:has(.login-brand) .login-brand-atas {
        margin-bottom: clamp(1.5rem, 6.5vh, 3.5rem);
    }

    .stApp:has(.login-brand) [data-testid="stMain"] .login-headline {
        font-size: clamp(1.9rem, 3vw, 2.7rem) !important;
        margin-bottom: 0.9rem;
    }

    .stApp:has(.login-brand) .login-deskripsi {
        font-size: 0.9rem;
        line-height: 1.5;
    }

    .stApp:has(.login-brand) .login-fitur {
        padding-top: 1rem;
        gap: 0.55rem;
    }

    .stApp:has(.login-brand) .login-fitur-ikon {
        width: 2.1rem;
        height: 2.1rem;
        border-radius: 9px;
    }

    .stApp:has(.login-brand) .login-fitur-item b {
        font-size: 0.84rem;
    }

    .stApp:has(.login-brand) .login-fitur-item p {
        font-size: 0.72rem;
        line-height: 1.4;
    }

    .stApp:has(.login-brand) .st-key-kartu_masuk {
        padding: 1.35rem 1.8rem 1.25rem;
        border-radius: 22px;
        gap: 0.62rem !important;
    }

    .stApp:has(.login-brand) .login-badge {
        padding: 0.26rem 0.7rem;
        font-size: 0.7rem;
    }

    .stApp:has(.login-brand) .st-key-kartu_masuk .login-judul {
        font-size: clamp(1.55rem, 2.4vw, 2rem) !important;
        margin-bottom: 0.3rem;
    }

    .stApp:has(.login-brand) .st-key-kartu_masuk .login-sub {
        font-size: 0.86rem;
        line-height: 1.4;
    }

    .stApp:has(.login-brand) .st-key-kartu_masuk [data-testid="stWidgetLabel"] p {
        font-size: 0.8rem;
    }

    .stApp:has(.login-brand) .st-key-kartu_masuk [data-testid="stTextInputRootElement"] {
        min-height: 42px;
    }

    .stApp:has(.login-brand) .st-key-kartu_masuk [data-testid="stTextInputField"] {
        min-height: 40px;
        font-size: 0.88rem;
        padding: 0.35rem 0.75rem !important;
    }

    .stApp:has(.login-brand) .st-key-kartu_masuk [data-testid="stBaseButton-primary"] {
        min-height: 42px;
        margin-top: 0;
    }

    .stApp:has(.login-brand) .st-key-kartu_masuk [data-testid="stBaseButton-primary"] p,
    .stApp:has(.login-brand) .st-key-kartu_masuk [data-testid="stBaseButton-primary"] span,
    .stApp:has(.login-brand) .st-key-kartu_masuk [data-testid="stBaseButton-primary"] [role="img"] {
        font-size: 0.9rem;
    }

    .stApp:has(.login-brand) .login-demo {
        margin-top: 0;
        padding: 0.6rem 0.8rem;
    }

    .stApp:has(.login-brand) .login-demo-judul {
        font-size: 0.64rem;
        margin-bottom: 0.25rem;
    }

    .stApp:has(.login-brand) .login-demo-row {
        padding: 0.22rem 0;
    }

    .stApp:has(.login-brand) .login-demo-role {
        font-size: 0.8rem;
    }

    .stApp:has(.login-brand) .login-demo-chip {
        font-size: 0.73rem;
        padding: 0.26rem 0.55rem;
    }

    .stApp:has(.login-brand) .st-key-kartu_masuk .login-catatan {
        font-size: 0.73rem;
        line-height: 1.42;
    }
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


def muat_tema() -> None:
    """Sisipkan CSS tema bersama ke halaman Streamlit."""
    st.markdown(f"<style>{CSS}</style>", unsafe_allow_html=True)
