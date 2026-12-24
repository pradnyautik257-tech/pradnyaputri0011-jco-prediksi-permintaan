"""Layar Input penjualan: tabel manual, ubah data, dan unggah CSV.

Aturan mengikuti PRD bagian 4, 7, dan 12.
"""

import hashlib
from datetime import date

import pandas as pd
import streamlit as st

from core import config
from core.auth import periksa_peran
from core.sales import (
    ambil_penjualan_tanggal,
    ambil_riwayat_penjualan,
    daftar_varian,
    save_sales,
    ubah_penjualan,
    validasi_csv,
)

JUDUL = "Data Penjualan"
PERAN_DIIZINKAN = ("staf", "manajer")
PESAN_PROSES_GAGAL = "Proses gagal. Coba lagi."


def _pesan_flash(sukses: str = "", kesalahan: list[str] | None = None) -> None:
    """Simpan pesan untuk ditampilkan setelah halaman dimuat ulang."""
    st.session_state["flash_input"] = {
        "sukses": sukses,
        "kesalahan": list(kesalahan or []),
    }
    st.rerun()


def _tampilkan_flash() -> None:
    flash = st.session_state.pop("flash_input", None)
    if not flash:
        return
    if flash["sukses"]:
        st.success(flash["sukses"])
    for pesan in flash["kesalahan"]:
        st.error(pesan)


def tampilkan(user: dict | None) -> None:
    boleh, pesan = periksa_peran(user, PERAN_DIIZINKAN)
    if not boleh:
        st.error(pesan)
        return

    st.subheader(JUDUL)
    st.markdown(
        '<p class="halaman-sub">Catat penjualan harian, unggah CSV, dan '
        "lihat riwayat transaksi.</p>",
        unsafe_allow_html=True,
    )
    _tampilkan_flash()

    hari_ini = date.today()
    tanggal = st.date_input(
        "Tanggal",
        value=hari_ini,
        max_value=hari_ini,
        key="tanggal_penjualan",
    )
    tanggal_iso = tanggal.isoformat()

    varian_aktif = daftar_varian(db_path=config.DB_PATH, hanya_aktif=True)
    if not varian_aktif:
        st.info(
            "Belum ada varian aktif. Minta manajer menambah atau "
            "mengaktifkan varian terlebih dahulu."
        )
        return

    tersimpan = ambil_penjualan_tanggal(tanggal_iso, db_path=config.DB_PATH)
    peta_tersimpan = {baris["product_id"]: baris for baris in tersimpan}

    baris_tabel = []
    for varian in varian_aktif:
        lama = peta_tersimpan.get(varian["id"])
        if lama:
            baris_tabel.append(
                {
                    "Varian": varian["nama"],
                    "Terjual": int(lama["terjual"]),
                    "Sisa": int(lama["sisa"]),
                    "Stok habis": bool(lama["stok_habis"]),
                    "Promo": bool(lama["promo"]),
                    "Libur": bool(lama["libur"]),
                    "Status": "Ubah",
                }
            )
        else:
            baris_tabel.append(
                {
                    "Varian": varian["nama"],
                    "Terjual": 0,
                    "Sisa": 0,
                    "Stok habis": False,
                    "Promo": False,
                    "Libur": False,
                    "Status": "Baru",
                }
            )

    versi = st.session_state.get("versi_input", 0)
    editor = st.data_editor(
        pd.DataFrame(baris_tabel),
        key=f"editor_penjualan_{tanggal_iso}_{versi}",
        hide_index=True,
        disabled=["Varian", "Status"],
        column_config={
            "Terjual": st.column_config.NumberColumn(
                "Terjual", min_value=0, step=1, format="%d"
            ),
            "Sisa": st.column_config.NumberColumn(
                "Sisa", min_value=0, step=1, format="%d"
            ),
            "Stok habis": st.column_config.CheckboxColumn("Stok habis"),
            "Promo": st.column_config.CheckboxColumn("Promo"),
            "Libur": st.column_config.CheckboxColumn("Libur"),
        },
    )
    st.caption(
        "Baris berstatus Ubah memperbarui data lama; baris Baru menambah data."
    )

    if st.button("Simpan", key="tombol_simpan_penjualan", type="primary"):
        peta_id = {v["nama"].casefold(): v["id"] for v in varian_aktif}
        jumlah_tersimpan = 0
        daftar_kesalahan: list[str] = []
        try:
            for baris in editor.to_dict("records"):
                nama = str(baris.get("Varian", "")).strip()
                product_id = peta_id.get(nama.casefold())
                if product_id is None:
                    continue
                nilai = {
                    "terjual": baris.get("Terjual"),
                    "sisa": baris.get("Sisa"),
                    "stok_habis": 1 if baris.get("Stok habis") else 0,
                    "promo": 1 if baris.get("Promo") else 0,
                    "libur": 1 if baris.get("Libur") else 0,
                }
                lama = peta_tersimpan.get(product_id)
                if lama:
                    berhasil, pesan_ubah = ubah_penjualan(
                        lama["id"],
                        nilai,
                        user,
                        db_path=config.DB_PATH,
                        hari_ini=hari_ini,
                    )
                    if berhasil:
                        jumlah_tersimpan += 1
                    else:
                        daftar_kesalahan.append(f"{nama}: {pesan_ubah}")
                else:
                    hasil = save_sales(
                        [
                            {
                                "tanggal": tanggal_iso,
                                "varian": nama,
                                **nilai,
                            }
                        ],
                        user,
                        db_path=config.DB_PATH,
                        hari_ini=hari_ini,
                    )
                    jumlah_tersimpan += hasil["tersimpan"]
                    for kesalahan in hasil["kesalahan"]:
                        daftar_kesalahan.append(
                            f"{nama}: {kesalahan['alasan']}"
                        )
        except Exception:
            # Pesan singkat tanpa detail internal (PRD bagian 12).
            _pesan_flash(kesalahan=[PESAN_PROSES_GAGAL])

        sukses = (
            f"{jumlah_tersimpan} data penjualan tersimpan."
            if jumlah_tersimpan
            else ""
        )
        if jumlah_tersimpan:
            st.session_state["versi_input"] = versi + 1
        _pesan_flash(sukses=sukses, kesalahan=daftar_kesalahan)

    st.markdown("#### Riwayat transaksi")
    riwayat = ambil_riwayat_penjualan(db_path=config.DB_PATH, batas=50)
    if not riwayat:
        st.info("Belum ada transaksi penjualan yang tercatat.")
    else:
        st.dataframe(
            pd.DataFrame(
                [
                    {
                        "Tanggal": baris["tanggal"],
                        "Varian": baris["varian"],
                        "Kategori": baris["kategori"],
                        "Terjual": int(baris["terjual"]),
                        "Sisa": int(baris["sisa"]),
                        "Stok habis": (
                            "Ya" if int(baris["stok_habis"]) == 1 else "Tidak"
                        ),
                        "Promo": "Ya" if int(baris["promo"]) == 1 else "Tidak",
                        "Libur": "Ya" if int(baris["libur"]) == 1 else "Tidak",
                        "Dicatat oleh": baris["username"],
                    }
                    for baris in riwayat
                ]
            ),
            hide_index=True,
            width="stretch",
        )
        st.caption("Menampilkan maksimal 50 transaksi terbaru.")

    st.markdown("#### Unggah CSV")
    with st.expander("Format CSV"):
        st.code(
            "tanggal,varian,terjual,sisa,stok_habis,promo,libur\n"
            "2026-06-25,Alcapone,45,5,0,1,0",
            language="csv",
        )
        st.caption(
            "Hanya file .csv maksimal 2 MB. Baris salah tidak disimpan; "
            "data lama diubah lewat tabel di atas."
        )

    unggahan = st.file_uploader(
        "Pilih file CSV (maksimal 2 MB)",
        type=["csv"],
        key="unggah_csv",
    )
    if unggahan is None:
        for kunci in ("sidik_csv", "hasil_csv", "csv_tersimpan"):
            st.session_state.pop(kunci, None)
        return

    konten = unggahan.getvalue()
    sidik = (
        unggahan.name,
        len(konten),
        hashlib.sha256(konten).hexdigest(),
    )
    if st.session_state.get("sidik_csv") != sidik:
        st.session_state["sidik_csv"] = sidik
        st.session_state["hasil_csv"] = validasi_csv(
            unggahan.name,
            konten,
            db_path=config.DB_PATH,
            hari_ini=hari_ini,
        )
        st.session_state["csv_tersimpan"] = False

    hasil = st.session_state["hasil_csv"]
    if hasil["galat_file"]:
        st.error(hasil["galat_file"])
        return

    valid = hasil["valid"]
    tidak_valid = hasil["tidak_valid"]
    # PJ-06: jumlah baris valid/tidak valid tampil sebelum menyimpan.
    st.info(
        f"Baris valid: {len(valid)}. Baris tidak valid: {len(tidak_valid)}."
    )

    if tidak_valid:
        st.dataframe(
            pd.DataFrame(
                [
                    {
                        "Baris": baris["baris"],
                        "Varian": baris["varian"],
                        "Alasan": baris["alasan"],
                    }
                    for baris in tidak_valid
                ]
            ),
            hide_index=True,
            width="stretch",
        )

    if valid:
        with st.expander(f"Lihat {len(valid)} baris valid"):
            st.dataframe(
                pd.DataFrame(
                    [
                        {
                            "Baris": baris["baris"],
                            "Tanggal": baris["tanggal"],
                            "Varian": baris["varian"],
                            "Terjual": baris["terjual"],
                            "Sisa": baris["sisa"],
                            "Stok habis": baris["stok_habis"],
                            "Promo": baris["promo"],
                            "Libur": baris["libur"],
                        }
                        for baris in valid
                    ]
                ),
                hide_index=True,
                width="stretch",
            )

        if st.session_state.get("csv_tersimpan"):
            st.caption("Baris valid dari file ini sudah disimpan.")
        elif st.button("Simpan baris valid", key="tombol_simpan_csv"):
            try:
                simpan = save_sales(
                    valid,
                    user,
                    db_path=config.DB_PATH,
                    hari_ini=hari_ini,
                )
            except Exception:
                _pesan_flash(kesalahan=[PESAN_PROSES_GAGAL])

            daftar_kesalahan = [
                f"Baris {k['baris']}: {k['alasan']}"
                for k in simpan["kesalahan"]
            ]
            pesan_sukses = (
                f"{simpan['tersimpan']} baris valid tersimpan."
                if simpan["tersimpan"]
                else ""
            )
            st.session_state["csv_tersimpan"] = True
            if simpan["tersimpan"]:
                st.session_state["versi_input"] = versi + 1
            _pesan_flash(sukses=pesan_sukses, kesalahan=daftar_kesalahan)
    elif not tidak_valid:
        st.info("CSV tidak berisi baris data.")
