"""Layar Prediksi: tanggal target, promo, libur, hasil, Setujui.

Aturan mengikuti PRD bagian 4, 8, dan 9.
"""

from datetime import date

import altair as alt
import pandas as pd
import streamlit as st

from core import config
from core.auth import periksa_peran
from core.model import predict
from core.plans import hitung_rekomendasi, setujui_prediksi
from core.ui import WARNA

JUDUL = "Prediksi Permintaan AI"
PERAN_DIIZINKAN = ("manajer",)
PESAN_PROSES_GAGAL = "Proses gagal. Coba lagi."


def tampilkan(user: dict | None) -> None:
    boleh, pesan = periksa_peran(user, PERAN_DIIZINKAN)
    if not boleh:
        st.error(pesan)
        return

    st.subheader(JUDUL)
    st.markdown(
        '<p class="halaman-sub">Pilih tanggal target, promo, dan libur untuk '
        "melihat prediksi permintaan tiap varian.</p>",
        unsafe_allow_html=True,
    )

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
        if st.form_submit_button(
            "Prediksi",
            key="tombol_prediksi",
            type=(
                "primary"
                if st.session_state.get("hasil_prediksi") is None
                else "secondary"
            ),
        ):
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

    angka_prediksi = [
        float(baris["prediksi"])
        for baris in hasil["hasil"]
        if baris["prediksi"] is not None
    ]
    ringkasan_prediksi = st.columns(3)
    ringkasan_prediksi[0].metric(
        "Total prediksi", f"{sum(angka_prediksi):,.2f}"
    )
    ringkasan_prediksi[1].metric(
        "Total rekomendasi produksi",
        f"{sum(hitung_rekomendasi(n) for n in angka_prediksi)}",
    )
    ringkasan_prediksi[2].metric(
        "Varian tanpa riwayat",
        f"{sum(1 for b in hasil['hasil'] if b['prediksi'] is None)} varian",
    )

    tabel = []
    for baris in hasil["hasil"]:
        prediksi = baris["prediksi"]
        rata = baris.get("rata4minggu")
        rekomendasi = (
            hitung_rekomendasi(prediksi) if prediksi is not None else None
        )
        tabel.append(
            {
                "Varian": baris["varian"],
                "Prediksi terjual": (
                    round(prediksi, 2) if prediksi is not None else "-"
                ),
                "Rata-rata 4 minggu": (
                    round(rata, 2) if rata is not None else "-"
                ),
                "Rekomendasi": (
                    rekomendasi if rekomendasi is not None else "-"
                ),
                "Keterangan": baris["label"],
            }
        )
    st.dataframe(pd.DataFrame(tabel), hide_index=True, width="stretch")
    st.caption(
        f"Waktu prediksi: {hasil['waktu_detik']:.3f} detik "
        f"(latih {hasil['jumlah_latih']} baris, uji {hasil['jumlah_uji']} baris)."
    )

    data_grafik = []
    for baris in hasil["hasil"]:
        if baris["prediksi"] is not None:
            data_grafik.append(
                {
                    "Varian": baris["varian"],
                    "Seri": "Prediksi",
                    "Nilai": float(baris["prediksi"]),
                }
            )
        if baris.get("rata4minggu") is not None:
            data_grafik.append(
                {
                    "Varian": baris["varian"],
                    "Seri": "Rata-rata 4 minggu",
                    "Nilai": float(baris["rata4minggu"]),
                }
            )
    if data_grafik:
        st.markdown("#### Grafik prediksi vs rata-rata 4 minggu")
        grafik = (
            alt.Chart(pd.DataFrame(data_grafik))
            .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
            .encode(
                x=alt.X(
                    "Varian:N",
                    title="Varian",
                    sort=None,
                    axis=alt.Axis(
                        labelAngle=-35,
                        labelLimit=140,
                        labelColor=WARNA["espresso"],
                        titleColor=WARNA["cokelat"],
                    ),
                ),
                y=alt.Y(
                    "Nilai:Q",
                    title="Jumlah terjual",
                    axis=alt.Axis(
                        labelColor=WARNA["espresso"],
                        titleColor=WARNA["cokelat"],
                        gridColor=WARNA["garis"],
                    ),
                ),
                xOffset=alt.XOffset("Seri:N", title="Keterangan"),
                color=alt.Color(
                    "Seri:N",
                    title="Keterangan",
                    scale=alt.Scale(
                        domain=["Prediksi", "Rata-rata 4 minggu"],
                        range=[WARNA["cokelat_grafik"], WARNA["oranye"]],
                    ),
                ),
                tooltip=[
                    alt.Tooltip("Varian:N", title="Varian"),
                    alt.Tooltip("Seri:N", title="Keterangan"),
                    alt.Tooltip("Nilai:Q", title="Jumlah", format=".2f"),
                ],
            )
            .properties(height=300, background=WARNA["kartu"])
        )
        st.altair_chart(
            grafik, width="stretch", key="grafik_prediksi_varian"
        )

    st.markdown("#### Tinjau dan setujui rencana")
    st.caption(
        "Rekomendasi = prediksi x 1,05 dibulatkan ke atas. Alasan wajib "
        "diisi bila jumlah diubah dari rekomendasi."
    )
    kunci_dasar = f"{hasil['tanggal']}_{hasil['run_id']}"
    input_rencana = []
    with st.form(f"form_setujui_{kunci_dasar}"):
        for baris in hasil["hasil"]:
            product_id = baris["product_id"]
            prediksi = baris["prediksi"]
            rata = baris.get("rata4minggu")
            kolom_info, kolom_jumlah, kolom_alasan = st.columns([3, 2, 2])
            with kolom_info:
                st.markdown(f"**{baris['varian']}**")
                st.caption(
                    "Prediksi: "
                    + (f"{prediksi:.2f}" if prediksi is not None else "-")
                    + " | Rata-rata 4 minggu: "
                    + (f"{rata:.2f}" if rata is not None else "-")
                )
            with kolom_jumlah:
                if prediksi is not None:
                    rekomendasi = hitung_rekomendasi(prediksi)
                    jumlah = st.number_input(
                        "Jumlah disetujui",
                        min_value=0,
                        step=1,
                        value=int(rekomendasi),
                        key=f"jumlah_{kunci_dasar}_{product_id}",
                    )
                else:
                    jumlah = st.number_input(
                        "Jumlah manual",
                        min_value=0,
                        step=1,
                        value=None,
                        key=f"jumlah_{kunci_dasar}_{product_id}",
                    )
            with kolom_alasan:
                alasan = st.text_input(
                    "Alasan perubahan"
                    + ("" if prediksi is not None else " (opsional)"),
                    key=f"alasan_{kunci_dasar}_{product_id}",
                )
            input_rencana.append(
                {
                    "product_id": product_id,
                    "jumlah": jumlah,
                    "alasan": alasan,
                }
            )

        if st.form_submit_button(
            "Setujui", key="tombol_setujui_prediksi", type="primary"
        ):
            penyesuaian = {
                item["product_id"]: {
                    "jumlah": item["jumlah"],
                    "alasan": item["alasan"],
                }
                for item in input_rencana
            }
            try:
                hasil_setujui = setujui_prediksi(
                    hasil,
                    user,
                    penyesuaian=penyesuaian,
                    db_path=config.DB_PATH,
                )
            except PermissionError:
                st.error("Akses ditolak.")
            except Exception:
                st.error(PESAN_PROSES_GAGAL)
            else:
                for kesalahan in hasil_setujui["kesalahan"]:
                    st.error(kesalahan)
                if hasil_setujui["disetujui"]:
                    st.success(
                        f"{hasil_setujui['disetujui']} rencana produksi "
                        "disetujui."
                    )
                if hasil_setujui["dilewati"]:
                    st.info(
                        f"{hasil_setujui['dilewati']} rencana sudah "
                        "disetujui sebelumnya dan tidak diubah."
                    )
