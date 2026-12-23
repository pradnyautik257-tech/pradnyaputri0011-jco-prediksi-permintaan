"""Layar Rencana produksi: rencana disetujui per tanggal (PRD bagian 4, 9)."""

from datetime import date

import pandas as pd
import streamlit as st

from core import config
from core.auth import periksa_peran
from core.plans import ambil_rencana_tanggal, batalkan_persetujuan

JUDUL = "Rencana produksi"
PERAN_DIIZINKAN = ("staf", "manajer")


def _pesan_sukses(pesan: str) -> None:
    st.session_state["flash_rencana"] = pesan
    st.rerun()


def tampilkan(user: dict | None) -> None:
    boleh, pesan = periksa_peran(user, PERAN_DIIZINKAN)
    if not boleh:
        st.error(pesan)
        return

    st.subheader(JUDUL)
    if "flash_rencana" in st.session_state:
        st.success(st.session_state.pop("flash_rencana"))

    tanggal = st.date_input(
        "Tanggal", value=date.today(), key="tanggal_rencana"
    )
    tanggal_iso = tanggal.isoformat()

    # RP-06: staf hanya boleh melihat rencana yang sudah disetujui.
    hanya_disetujui = user.get("role") == "staf"
    daftar = ambil_rencana_tanggal(
        tanggal_iso,
        db_path=config.DB_PATH,
        hanya_disetujui=hanya_disetujui,
    )

    if not daftar:
        if hanya_disetujui:
            st.info(
                "Belum ada rencana produksi yang disetujui untuk tanggal ini."
            )
        else:
            st.info(
                "Belum ada rencana produksi untuk tanggal ini. Buat prediksi "
                "lalu klik Setujui di layar Prediksi."
            )
        return

    tabel = []
    for rencana in daftar:
        tabel.append(
            {
                "Varian": rencana["varian"],
                "Rekomendasi": rencana["rekomendasi"],
                "Jumlah disetujui": (
                    rencana["jumlah_disetujui"]
                    if rencana["jumlah_disetujui"] is not None
                    else "-"
                ),
                "Status": (
                    "Disetujui" if rencana["status"] == "disetujui" else "Draf"
                ),
                "Alasan": rencana["alasan"] or "-",
                "Disetujui oleh": rencana["approved_username"] or "-",
                "Waktu persetujuan": rencana["approved_at"] or "-",
            }
        )
    st.dataframe(pd.DataFrame(tabel), hide_index=True, width="stretch")

    if user.get("role") == "manajer":
        disetujui = [
            rencana for rencana in daftar if rencana["status"] == "disetujui"
        ]
        if disetujui:
            st.markdown("#### Batalkan persetujuan")
            st.caption(
                "Pembatalan mengembalikan rencana ke status Draf dan harus "
                "dikonfirmasi."
            )
            for rencana in disetujui:
                with st.expander(
                    f"Batalkan persetujuan: {rencana['varian']}"
                ):
                    konfirmasi = st.checkbox(
                        "Saya yakin ingin membatalkan persetujuan rencana ini.",
                        key=f"konfirmasi_batal_{rencana['id']}",
                    )
                    if st.button(
                        "Batalkan persetujuan",
                        key=f"tombol_batal_{rencana['id']}",
                        disabled=not konfirmasi,
                    ):
                        berhasil, pesan_batal = batalkan_persetujuan(
                            rencana["id"],
                            True,
                            user,
                            db_path=config.DB_PATH,
                        )
                        if berhasil:
                            _pesan_sukses(pesan_batal)
                        else:
                            st.error(pesan_batal)
