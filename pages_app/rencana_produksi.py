"""Layar Rekomendasi Produksi: rencana dan persetujuan (PRD bagian 4, 9)."""

from datetime import date

import pandas as pd
import streamlit as st

from core import config
from core.auth import periksa_peran
from core.plans import (
    ambil_prediksi_terbaru_tanggal,
    ambil_rencana_tanggal,
    batalkan_persetujuan,
    hitung_rekomendasi,
    setujui_prediksi,
)
from core.stock import peta_stok_terakhir

JUDUL = "Rekomendasi Produksi"
PERAN_DIIZINKAN = ("staf", "manajer")


def _pesan_sukses(pesan: str) -> None:
    st.session_state["flash_rencana"] = pesan
    st.rerun()


def _tampilkan_rekomendasi_terbaru(user, tanggal_iso, daftar_rencana):
    """Manajer melihat rekomendasi dari prediksi tersimpan dan bisa menyetujui."""
    if user.get("role") != "manajer":
        return
    prediksi_terbaru = ambil_prediksi_terbaru_tanggal(
        tanggal_iso, db_path=config.DB_PATH
    )
    st.markdown("#### Rekomendasi dari prediksi terbaru")
    if not prediksi_terbaru:
        st.info(
            "Belum ada prediksi tersimpan untuk tanggal ini. Buat prediksi "
            "di layar Prediksi Permintaan AI."
        )
        return

    peta_stok = peta_stok_terakhir(db_path=config.DB_PATH)
    peta_rencana = {r["product_id"]: r for r in daftar_rencana}
    baris = []
    for prediksi in prediksi_terbaru:
        rekomendasi = hitung_rekomendasi(prediksi["prediksi"])
        stok = peta_stok.get(prediksi["product_id"], 0)
        rencana = peta_rencana.get(prediksi["product_id"])
        if rencana is None:
            status_rencana = "Belum disetujui"
        elif rencana["status"] == "disetujui":
            status_rencana = "✓ Disetujui"
        else:
            status_rencana = "● Draf"
        indikator = (
            "⚠ Perlu produksi" if rekomendasi > stok else "✓ Stok mencukupi"
        )
        baris.append(
            {
                "Nama Varian": prediksi["varian"],
                "Prediksi Permintaan": round(float(prediksi["prediksi"]), 2),
                "Stok Tersedia": stok,
                "Rekomendasi Produksi": rekomendasi,
                "Status Rencana": status_rencana,
                "Indikator Stok": indikator,
            }
        )
    st.dataframe(pd.DataFrame(baris), hide_index=True, width="stretch")
    st.caption(
        "⚠ Perlu produksi bila rekomendasi melebihi stok tersedia; "
        "✓ Stok mencukupi bila sebaliknya. Varian tanpa riwayat diisi manual "
        "melalui layar Prediksi Permintaan AI."
    )

    if st.button(
        "Setujui rekomendasi produksi",
        key="tombol_setujui_rekomendasi",
        type="primary",
    ):
        hasil_prediksi = {
            "tanggal": tanggal_iso,
            "hasil": [
                {
                    "product_id": p["product_id"],
                    "varian": p["varian"],
                    "prediksi": p["prediksi"],
                    "prediction_id": p["prediction_id"],
                }
                for p in prediksi_terbaru
            ],
        }
        try:
            hasil = setujui_prediksi(
                hasil_prediksi,
                user,
                penyesuaian=None,
                db_path=config.DB_PATH,
            )
        except PermissionError:
            st.error("Akses ditolak.")
        except Exception:
            st.error("Proses gagal. Coba lagi.")
        else:
            for pesan in hasil["kesalahan"]:
                st.error(pesan)
            if hasil["disetujui"]:
                _pesan_sukses(
                    f"{hasil['disetujui']} rencana produksi disetujui."
                )
            elif hasil["dilewati"]:
                _pesan_sukses(
                    "Semua rekomendasi sudah disetujui sebelumnya dan "
                    "tidak diubah."
                )


def tampilkan(user: dict | None) -> None:
    boleh, pesan = periksa_peran(user, PERAN_DIIZINKAN)
    if not boleh:
        st.error(pesan)
        return

    st.subheader(JUDUL)
    st.markdown(
        '<p class="halaman-sub">Tinjau rekomendasi produksi dan setujui '
        "rencana untuk tanggal terpilih.</p>",
        unsafe_allow_html=True,
    )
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

    _tampilkan_rekomendasi_terbaru(user, tanggal_iso, daftar)

    st.markdown("#### Rencana produksi tersimpan")
    if not daftar:
        if hanya_disetujui:
            st.info(
                "Belum ada rencana produksi yang disetujui untuk tanggal ini."
            )
        else:
            st.info(
                "Belum ada rencana produksi untuk tanggal ini. Buat prediksi "
                "lalu klik Setujui di layar Prediksi Permintaan AI."
            )
        return

    tabel = []
    for rencana in daftar:
        tabel.append(
            {
                "Varian": rencana["varian"],
                "Kategori": rencana.get("kategori", "Donat"),
                "Prediksi Permintaan": (
                    round(float(rencana["prediksi"]), 2)
                    if rencana.get("prediksi") is not None
                    else "-"
                ),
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
