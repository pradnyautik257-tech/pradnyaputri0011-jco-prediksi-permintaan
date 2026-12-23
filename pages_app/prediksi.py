"""Layar Prediksi: tanggal target, promo, libur, hasil (PRD bagian 4 dan 8)."""

from datetime import date

import pandas as pd
import streamlit as st

from core import config
from core.auth import periksa_peran
from core.model import predict

JUDUL = "Prediksi"
PERAN_DIIZINKAN = ("manajer",)
PESAN_PROSES_GAGAL = "Proses gagal. Coba lagi."


def tampilkan(user: dict | None) -> None:
    boleh, pesan = periksa_peran(user, PERAN_DIIZINKAN)
    if not boleh:
        st.error(pesan)
        return

    st.subheader(JUDUL)

    # Data seed berakhir kemarin, jadi H+1 adalah hari ini.
    tanggal_default = date.today()
    with st.form("form_prediksi"):
        tanggal = st.date_input(
            "Tanggal target",
            value=tanggal_default,
            key="tanggal_target",
        )
        promo = st.checkbox("Promo", key="promo_target")
        libur = st.checkbox("Libur", key="libur_target")
        if st.form_submit_button("Prediksi", key="tombol_prediksi"):
            try:
                hasil_baru = predict(
                    tanggal,
                    1 if promo else 0,
                    1 if libur else 0,
                    db_path=config.DB_PATH,
                )
            except Exception:
                # Pesan singkat tanpa detail internal (PRD bagian 12).
                st.error(PESAN_PROSES_GAGAL)
            else:
                st.session_state["hasil_prediksi"] = hasil_baru

    hasil = st.session_state.get("hasil_prediksi")
    if not hasil:
        st.info(
            "Belum ada hasil prediksi. Pilih tanggal target, promo, dan "
            "libur lalu klik Prediksi."
        )
        return

    st.markdown("#### Hasil prediksi")
    st.caption(
        f"Tanggal target {hasil['tanggal']} | promo {hasil['promo']} | "
        f"libur {hasil['libur']}"
    )

    if hasil["peringatan"]:
        st.warning(hasil["peringatan"])

    if hasil["mae_model"] is not None:
        kolom_mae, kolom_baseline = st.columns(2)
        kolom_mae.metric("MAE model", f"{hasil['mae_model']:.2f}")
        kolom_baseline.metric("MAE baseline", f"{hasil['mae_baseline']:.2f}")

        if hasil["mae_model"] > hasil["mae_baseline"]:
            st.warning(
                "Model lebih buruk daripada baseline. Hasil ditampilkan "
                "apa adanya."
            )
    else:
        st.info("Riwayat belum cukup untuk melatih model prediksi.")

    if not hasil["hasil"]:
        st.info("Belum ada varian aktif. Tambahkan varian lebih dahulu.")
        return

    tabel = []
    for baris in hasil["hasil"]:
        prediksi = baris["prediksi"]
        tabel.append(
            {
                "Varian": baris["varian"],
                "Prediksi terjual": (
                    round(prediksi, 2) if prediksi is not None else "-"
                ),
                "Keterangan": baris["label"],
            }
        )
    st.dataframe(pd.DataFrame(tabel), hide_index=True)
    st.caption(
        f"Waktu prediksi: {hasil['waktu_detik']:.3f} detik "
        f"(latih {hasil['jumlah_latih']} baris, uji {hasil['jumlah_uji']} baris)."
    )
    st.caption("Persetujuan rencana produksi akan tersedia pada tahap berikutnya.")
