"""Layar Persediaan Stok (khusus manajer).

Stok tersedia dihitung dari nilai `sisa` pada penjualan terakhir tiap varian.
"""

import pandas as pd
import streamlit as st

from core import config
from core.auth import periksa_peran
from core.stock import ambil_riwayat_stok, ambil_stok_terakhir, ringkasan_stok

JUDUL = "Persediaan Stok"
PERAN_DIIZINKAN = ("manajer",)


def tampilkan(user: dict | None) -> None:
    boleh, pesan = periksa_peran(user, PERAN_DIIZINKAN)
    if not boleh:
        st.error(pesan)
        return

    st.subheader(JUDUL)
    st.markdown(
        '<p class="halaman-sub">Pantau stok tersedia tiap varian dan riwayat '
        "perubahan sisa stok.</p>",
        unsafe_allow_html=True,
    )
    stok = ambil_stok_terakhir(db_path=config.DB_PATH, hanya_aktif=True)
    if not stok:
        st.info(
            "Belum ada data varian aktif. Tambahkan produk melalui layar "
            "Data Produk."
        )
        return

    ringkasan = ringkasan_stok(db_path=config.DB_PATH)
    kartu = st.columns(3)
    kartu[0].metric(
        "Total stok tersedia",
        f"{ringkasan['total_stok']:,}".replace(",", "."),
    )
    kartu[1].metric("Varian aktif", f"{ringkasan['jumlah_varian']} varian")
    kartu[2].metric(
        "Varian stok rendah",
        f"{ringkasan['jumlah_rendah']} varian",
    )

    if ringkasan["jumlah_rendah"]:
        nama_rendah = [
            baris["nama"]
            for baris in stok
            if baris["status_stok"] == "Stok rendah"
        ]
        st.warning(
            f"Perhatian: {ringkasan['jumlah_rendah']} varian berstok rendah "
            f"(≤ {config.STOK_RENDAH}): {', '.join(nama_rendah)}."
        )

    st.markdown("#### Daftar stok setiap varian")
    st.dataframe(
        pd.DataFrame(
            [
                {
                    "Nama Varian": baris["nama"],
                    "Kategori": baris["kategori"],
                    "Stok Tersedia": baris["stok_tersedia"],
                    "Status Persediaan": (
                        "⚠ Stok rendah"
                        if baris["status_stok"] == "Stok rendah"
                        else "✓ Stok aman"
                    ),
                    "Tanggal Data Terakhir": baris["tanggal_terakhir"] or "-",
                    "Harga (Rp)": baris["harga"],
                }
                for baris in stok
            ]
        ),
        hide_index=True,
        width="stretch",
    )
    st.caption(
        "Stok tersedia diambil dari nilai sisa pada catatan penjualan "
        f"terakhir tiap varian. Stok rendah bila ≤ {config.STOK_RENDAH}."
    )

    st.markdown("#### Riwayat perubahan stok")
    pilihan = ["Semua varian"] + [baris["nama"] for baris in stok]
    nama_varian = st.selectbox(
        "Filter varian", pilihan, key="riwayat_stok_varian"
    )
    peta_id = {baris["nama"]: baris["product_id"] for baris in stok}
    product_id = None if nama_varian == "Semua varian" else peta_id[nama_varian]
    riwayat = ambil_riwayat_stok(
        db_path=config.DB_PATH, product_id=product_id, batas=100
    )
    if not riwayat:
        st.info("Belum ada riwayat perubahan stok untuk filter ini.")
    else:
        st.dataframe(
            pd.DataFrame(
                [
                    {
                        "Tanggal": baris["tanggal"],
                        "Nama Varian": baris["varian"],
                        "Terjual": int(baris["terjual"]),
                        "Sisa Stok": int(baris["sisa"]),
                        "Stok habis": (
                            "Ya" if int(baris["stok_habis"]) == 1 else "Tidak"
                        ),
                    }
                    for baris in riwayat
                ]
            ),
            hide_index=True,
            width="stretch",
        )
        st.caption(
            "Menampilkan maksimal 100 catatan penjualan terbaru sebagai "
            "riwayat perubahan sisa stok."
        )
