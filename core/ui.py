"""Tema visual bersama J.CO SmartBake.

File ini hanya mengatur tampilan (warna, logo, CSS). Tidak mengubah logika
aplikasi, database, model, maupun hak akses.
"""

from pathlib import Path

import streamlit as st

BASE_DIR = Path(__file__).resolve().parent.parent
LOGO_PATH = BASE_DIR / "assets" / "logo_jco.png"

KETERANGAN_AKADEMIK = "Studi kasus akademik, bukan produk resmi J.CO"

# Palet warna tema (perkiraan, bukan kode resmi J.CO).
WARNA = {
    "cokelat": "#5A3324",
    "espresso": "#2A1B14",
    "krem": "#F3E6D3",
    "latar": "#FAF7F2",
    "emas": "#B8863B",
    "teks_redup": "#6B5145",
    "garis": "#E4D3BD",
    "kartu": "#FFFDF9",
}

CSS = """
:root {
    --cokelat: #5A3324;
    --espresso: #2A1B14;
    --krem: #F3E6D3;
    --latar: #FAF7F2;
    --emas: #B8863B;
    --teks-redup: #6B5145;
    --garis: #E4D3BD;
    --kartu: #FFFDF9;
    --radius: 16px;
    --bayangan: 0 10px 28px rgba(42, 27, 20, 0.08);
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
    background: rgba(250, 247, 242, 0.92);
}

[data-testid="stMainBlockContainer"] {
    max-width: 1180px;
    padding-top: 2rem;
    padding-bottom: 3rem;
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

[data-testid="stMain"] h1 { font-size: 2rem; }
[data-testid="stMain"] h2 { font-size: 1.55rem; }
[data-testid="stMain"] h3 { font-size: 1.28rem; }

[data-testid="stMain"] h2 {
    padding-bottom: 0.35rem;
    border-bottom: 2px solid rgba(184, 134, 59, 0.38);
}

[data-testid="stMarkdownContainer"] p {
    color: var(--espresso);
}

[data-testid="stCaptionContainer"] p {
    color: var(--teks-redup) !important;
    font-size: 0.86rem;
}

[data-testid="stMain"] a {
    color: var(--cokelat);
}

/* ---------- Sidebar ---------- */
[data-testid="stSidebar"] {
    background: var(--espresso) !important;
    border-right: 1px solid rgba(184, 134, 59, 0.35);
}

[data-testid="stSidebar"] [data-testid="stSidebarContent"] {
    padding-top: 0.75rem;
}

[data-testid="stSidebar"] .st-key-sidebar_brand {
    text-align: center;
    padding: 0.75rem 0.4rem 0.85rem;
    margin-bottom: 0.65rem;
    border-bottom: 1px solid rgba(243, 230, 211, 0.16);
}

[data-testid="stSidebar"] .st-key-sidebar_brand [data-testid="stImage"] {
    display: flex;
    justify-content: center;
    margin-bottom: 0.35rem;
}

[data-testid="stSidebar"] .st-key-sidebar_brand [data-testid="stImage"] img {
    display: block;
    height: auto;
    max-width: 100%;
}

[data-testid="stSidebar"] .nama-merek {
    color: #FAF7F2;
    font-size: 1.2rem;
    font-weight: 750;
    letter-spacing: -0.01em;
    line-height: 1.25;
    margin-top: 0.15rem;
}

[data-testid="stSidebar"] .keterangan-akademik {
    color: #F3E6D3 !important;
    font-size: 0.72rem;
    line-height: 1.4;
    margin: 0.3rem 0 0;
    opacity: 0.88;
}

[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {
    color: #F3E6D3 !important;
    opacity: 0.9;
}

[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p {
    color: #F3E6D3 !important;
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    opacity: 0.8;
}

[data-testid="stSidebar"] [data-testid="stRadioGroup"] {
    gap: 0.25rem;
}

[data-testid="stSidebar"] [data-testid="stRadioOption"] {
    border-radius: 12px;
    padding: 0.55rem 0.7rem;
    margin: 0.08rem 0;
    border-left: 4px solid transparent;
    cursor: pointer;
}

[data-testid="stSidebar"] [data-testid="stRadioOption"] p {
    color: #FAF7F2 !important;
    font-weight: 500;
}

[data-testid="stSidebar"] [data-testid="stRadioOption"]:hover {
    background: rgba(243, 230, 211, 0.10);
}

/* Menu aktif: latar krem, garis kiri emas, teks tebal, dan penanda teks. */
[data-testid="stSidebar"] [data-testid="stRadioOption"]:has(input:checked) {
    background: var(--krem);
    border-left-color: var(--emas);
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.18);
}

[data-testid="stSidebar"] [data-testid="stRadioOption"]:has(input:checked) p {
    color: var(--espresso) !important;
    font-weight: 750;
}

[data-testid="stSidebar"] [data-testid="stRadioOption"]:has(input:checked) p::before {
    content: "\\25B8\\00A0";
    color: var(--cokelat);
}

[data-testid="stSidebar"] [data-testid="stButton"] button {
    width: 100%;
    background: transparent !important;
    color: #FAF7F2 !important;
    border: 1px solid rgba(243, 230, 211, 0.35) !important;
    border-radius: 12px !important;
    font-weight: 600;
}

[data-testid="stSidebar"] [data-testid="stButton"] button:hover {
    background: rgba(243, 230, 211, 0.12) !important;
    border-color: var(--emas) !important;
    color: #FFFFFF !important;
}

/* ---------- Halaman Masuk ---------- */
.st-key-kartu_masuk {
    max-width: 440px;
    margin: 6vh auto 0;
    padding: 2rem 2rem 1.75rem;
    background: var(--kartu);
    border: 1px solid var(--garis);
    border-radius: 24px;
    box-shadow: 0 20px 50px rgba(42, 27, 20, 0.12);
}

.st-key-kartu_masuk [data-testid="stImage"] {
    display: flex;
    justify-content: center;
    margin-bottom: 0.5rem;
}

.st-key-kartu_masuk [data-testid="stImage"] img {
    display: block;
    height: auto;
    max-width: 100%;
}

.st-key-kartu_masuk .nama-merek {
    text-align: center;
    color: var(--cokelat);
    font-size: 1.7rem;
    font-weight: 800;
    letter-spacing: -0.02em;
    line-height: 1.2;
    margin: 0.2rem 0 0.1rem;
}

.st-key-kartu_masuk .keterangan-akademik {
    text-align: center;
    color: var(--teks-redup) !important;
    font-size: 0.8rem;
    margin: 0.15rem 0 0;
}

.st-key-kartu_masuk .subjudul-masuk {
    text-align: center;
    color: var(--teks-redup) !important;
    font-size: 0.95rem;
    margin: 0.55rem 0 1.35rem;
}

.st-key-kartu_masuk [data-testid="stButton"] {
    margin-top: 0.4rem;
}

/* ---------- Tombol utama dan sekunder ---------- */
[data-testid="stBaseButton-primary"] {
    background: var(--cokelat) !important;
    color: #FAF7F2 !important;
    border: 1px solid var(--cokelat) !important;
    border-radius: 12px !important;
    font-weight: 700 !important;
    box-shadow: 0 6px 16px rgba(90, 51, 36, 0.22);
}

[data-testid="stBaseButton-primary"] p {
    color: #FAF7F2 !important;
}

[data-testid="stBaseButton-primary"]:hover {
    background: #6B3E2C !important;
    border-color: var(--emas) !important;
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
    border-radius: 12px !important;
    font-weight: 600 !important;
}

[data-testid="stBaseButton-secondary"] p,
[data-testid="stDownloadButton"] button p {
    color: var(--cokelat) !important;
}

[data-testid="stBaseButton-secondary"]:hover,
[data-testid="stDownloadButton"] button:hover {
    border-color: var(--emas) !important;
    background: var(--krem) !important;
    color: var(--espresso) !important;
}

[data-testid="stBaseButton-secondary"]:hover p,
[data-testid="stDownloadButton"] button:hover p {
    color: var(--espresso) !important;
}

[data-testid="stSidebar"] [data-testid="stButton"] button p {
    color: #FAF7F2 !important;
}

[data-testid="stSidebar"] [data-testid="stButton"] button:hover p {
    color: #FFFFFF !important;
}

[data-testid="stBaseButton-secondary"]:disabled,
[data-testid="stBaseButton-primary"]:disabled {
    opacity: 0.55 !important;
}

/* ---------- Input, form, dan kartu ---------- */
[data-testid="stForm"] {
    background: var(--kartu);
    border: 1px solid var(--garis);
    border-radius: var(--radius);
    padding: 1.2rem 1.25rem 1rem;
    box-shadow: var(--bayangan);
}

[data-testid="stTextInput"] input,
[data-testid="stNumberInput"] input,
[data-testid="stDateInput"] input,
[data-testid="stTextArea"] textarea {
    background: var(--kartu) !important;
    color: var(--espresso) !important;
    border-radius: 10px !important;
}

[data-baseweb="input"],
[data-baseweb="base-input"],
[data-baseweb="textarea"],
[data-baseweb="select"] > div {
    background: var(--kartu) !important;
    border-radius: 10px !important;
    border-color: var(--garis) !important;
}

[data-baseweb="input"]:focus-within,
[data-baseweb="base-input"]:focus-within,
[data-baseweb="textarea"]:focus-within,
[data-baseweb="select"] > div:focus-within {
    border-color: var(--cokelat) !important;
    box-shadow: 0 0 0 2px rgba(184, 134, 59, 0.25) !important;
}

[data-testid="stWidgetLabel"] p {
    color: var(--espresso) !important;
    font-weight: 600;
}

[data-testid="stExpander"] {
    background: var(--kartu);
    border: 1px solid var(--garis);
    border-radius: 12px;
    margin-bottom: 0.55rem;
    overflow: hidden;
}

[data-testid="stExpander"] summary {
    font-weight: 600;
    color: var(--espresso);
}

[data-testid="stExpander"] summary:hover {
    color: var(--cokelat);
}

[data-testid="stFileUploaderDropzone"] {
    background: var(--kartu);
    border: 1.5px dashed var(--emas);
    border-radius: 12px;
}

/* ---------- Metrik dashboard ---------- */
[data-testid="stMetric"] {
    background: var(--krem);
    border: 1px solid #E6D1B5;
    border-top: 3px solid var(--emas);
    border-radius: var(--radius);
    padding: 0.95rem 1.1rem 1rem;
    min-height: 112px;
    box-shadow: var(--bayangan);
}

[data-testid="stMetricLabel"] p {
    color: var(--cokelat) !important;
    font-size: 0.88rem;
    font-weight: 650;
}

[data-testid="stMetricValue"] p {
    color: var(--espresso) !important;
    font-size: 1.7rem;
    font-weight: 800;
}

/* ---------- Tabel, grafik, dan pesan ---------- */
[data-testid="stDataFrame"] {
    background: var(--kartu);
    border: 1px solid var(--garis);
    border-radius: 12px;
    overflow: hidden;
    box-shadow: 0 4px 14px rgba(42, 27, 20, 0.05);
}

[data-testid="stVegaLiteChart"] {
    background: var(--kartu);
    border: 1px solid var(--garis);
    border-radius: var(--radius);
    padding: 0.7rem 0.55rem 0.25rem;
    box-shadow: var(--bayangan);
}

[data-testid="stAlert"] {
    border-radius: 12px;
    border: 1px solid var(--garis);
    overflow: hidden;
}

[data-testid="stAlertContainer"] {
    border-radius: 12px;
}

[data-testid="stAlertContentInfo"] {
    background: var(--krem) !important;
    border-left: 4px solid var(--emas);
    color: var(--espresso) !important;
}

[data-testid="stAlertContentInfo"] p {
    color: var(--espresso) !important;
}

[data-testid="stAlertContentInfo"] svg {
    fill: var(--cokelat) !important;
    color: var(--cokelat) !important;
}

[data-testid="stAlertContentSuccess"] {
    background: #EDF3E8 !important;
    border-left: 4px solid #4F7A5B;
}

[data-testid="stAlertContentSuccess"] p {
    color: #2A3D2E !important;
}

[data-testid="stAlertContentWarning"] {
    background: #FBF0DA !important;
    border-left: 4px solid var(--emas);
}

[data-testid="stAlertContentWarning"] p {
    color: #4F3618 !important;
}

[data-testid="stAlertContentError"] {
    background: #F9E8E3 !important;
    border-left: 4px solid #A54833;
}

[data-testid="stAlertContentError"] p {
    color: #5C261B !important;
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
        border-radius: 20px;
    }

    [data-testid="stMain"] h1 { font-size: 1.6rem; }
    [data-testid="stMain"] h2 { font-size: 1.32rem; }
    [data-testid="stMain"] h3 { font-size: 1.15rem; }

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
        min-height: 96px;
        padding: 0.8rem 0.95rem;
    }

    [data-testid="stMetricValue"] p {
        font-size: 1.45rem;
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
            "J.CO SmartBake</div>",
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
