"""Layar Dashboard manajer (PRD bagian 10) beserta fungsi perhitungannya."""

import csv
import io
import math
from datetime import date, datetime, timedelta

import altair as alt
import pandas as pd
import streamlit as st

from core import config
from core.auth import periksa_peran
from core.db import get_connection
from core.plans import ambil_prediksi_terbaru_tanggal, hitung_rekomendasi
from core.sales import daftar_varian
from core.stock import (
    STATUS_RENDAH,
    ambil_stok_terakhir,
    ringkasan_stok,
)
from core.ui import WARNA

JUDUL = "Dashboard"
PERAN_DIIZINKAN = ("manajer",)

PESAN_BELUM_ADA_PENJUALAN = (
    "Belum ada data penjualan. Catat penjualan terlebih dahulu melalui "
    "layar Input penjualan."
)
PESAN_FILTER_KOSONG = (
    "Tidak ada data penjualan untuk filter tanggal/varian ini. "
    "Ubah rentang tanggal atau pilih varian lain."
)
PESAN_BELUM_ADA_PREDIKSI = (
    "Belum ada prediksi tersimpan untuk tanggal yang sudah lewat pada "
    "filter ini. Buat prediksi melalui layar Prediksi untuk tanggal yang "
    "sudah memiliki penjualan agar grafik perbandingan terisi."
)
PESAN_BELUM_ADA_MAE = (
    "Belum ada data pelatihan model. Jalankan prediksi melalui layar "
    "Prediksi untuk mengisi MAE."
)


# ---------- Fungsi data (dapat diuji tanpa antarmuka) ----------

def _tanggal_iso(nilai) -> str:
    if isinstance(nilai, datetime):
        return nilai.date().isoformat()
    if isinstance(nilai, date):
        return nilai.isoformat()
    return str(nilai)


def hitung_persentase_terbuang(total_terjual, total_sisa) -> float:
    """Persentase terbuang = sisa / (terjual + sisa) x 100.

    Bila total terjual + sisa = 0, hasilnya 0%.
    """
    total = total_terjual + total_sisa
    if total <= 0:
        return 0.0
    return (total_sisa / total) * 100.0


def ambil_rentang_tanggal(db_path=None) -> tuple[str, str] | None:
    """Rentang tanggal penjualan yang tersimpan, atau None bila kosong."""
    conn = get_connection(db_path)
    try:
        baris = conn.execute(
            "SELECT MIN(tanggal) AS awal, MAX(tanggal) AS akhir FROM sales"
        ).fetchone()
    finally:
        conn.close()
    if baris["awal"] is None:
        return None
    return baris["awal"], baris["akhir"]


def ambil_penjualan_dashboard(
    tanggal_mulai,
    tanggal_selesai,
    product_id: int | None = None,
    db_path=None,
) -> list[dict]:
    """Penjualan dalam rentang tanggal dan (opsional) satu varian."""
    sql = """
        SELECT s.id, s.tanggal, s.product_id, p.nama AS varian, p.harga,
               s.terjual, s.sisa, s.stok_habis, s.promo, s.libur
        FROM sales s
        JOIN products p ON p.id = s.product_id
        WHERE s.tanggal BETWEEN ? AND ?
    """
    params: list = [_tanggal_iso(tanggal_mulai), _tanggal_iso(tanggal_selesai)]
    if product_id is not None:
        sql += " AND s.product_id = ?"
        params.append(product_id)
    sql += " ORDER BY s.tanggal, p.nama COLLATE NOCASE"
    conn = get_connection(db_path)
    try:
        return [dict(baris) for baris in conn.execute(sql, params).fetchall()]
    finally:
        conn.close()


def ringkasan_penjualan(rows) -> dict:
    """DB-02: total terjual, total sisa, persentase terbuang, stok habis."""
    total_terjual = sum(int(baris["terjual"]) for baris in rows)
    total_sisa = sum(int(baris["sisa"]) for baris in rows)
    return {
        "total_terjual": total_terjual,
        "total_sisa": total_sisa,
        "persentase_terbuang": hitung_persentase_terbuang(
            total_terjual, total_sisa
        ),
        "kejadian_stok_habis": sum(
            1 for baris in rows if int(baris["stok_habis"]) == 1
        ),
    }


def ringkas_harian(rows) -> list[dict]:
    """Jumlahkan penjualan per tanggal untuk grafik harian."""
    per_tanggal: dict[str, dict] = {}
    for baris in rows:
        tanggal = baris["tanggal"]
        if tanggal not in per_tanggal:
            per_tanggal[tanggal] = {
                "tanggal": tanggal,
                "terjual": 0,
                "sisa": 0,
                "stok_habis": 0,
            }
        per_tanggal[tanggal]["terjual"] += int(baris["terjual"])
        per_tanggal[tanggal]["sisa"] += int(baris["sisa"])
        per_tanggal[tanggal]["stok_habis"] += int(baris["stok_habis"])
    return [per_tanggal[tgl] for tgl in sorted(per_tanggal)]


def ringkas_per_varian(rows) -> list[dict]:
    """DB-03: persentase donat terbuang tiap varian, urut terbesar."""
    per_varian: dict[str, dict] = {}
    for baris in rows:
        nama = baris["varian"]
        if nama not in per_varian:
            per_varian[nama] = {"varian": nama, "terjual": 0, "sisa": 0}
        per_varian[nama]["terjual"] += int(baris["terjual"])
        per_varian[nama]["sisa"] += int(baris["sisa"])
    hasil = [
        {
            **data,
            "persentase_terbuang": hitung_persentase_terbuang(
                data["terjual"], data["sisa"]
            ),
        }
        for data in per_varian.values()
    ]
    hasil.sort(
        key=lambda baris: (
            -baris["persentase_terbuang"],
            -baris["sisa"],
            baris["varian"],
        )
    )
    return hasil


def ambil_perbandingan_prediksi(
    tanggal_mulai,
    tanggal_selesai,
    product_id: int | None = None,
    db_path=None,
) -> list[dict]:
    """DB-03: prediksi tersimpan vs realisasi hanya untuk data yang ada.

    Prediksi terbaru per (product_id, tanggal) dipakai; hanya pasangan yang
    punya prediksi dan penjualan tersimpan yang dihitung.
    """
    sql = """
        SELECT s.tanggal,
               SUM(pr.prediksi) AS total_prediksi,
               SUM(s.terjual) AS total_realisasi,
               COUNT(*) AS jumlah_varian
        FROM sales s
        JOIN (
            SELECT product_id, tanggal, MAX(id) AS prediction_id
            FROM predictions
            GROUP BY product_id, tanggal
        ) pilih
          ON pilih.product_id = s.product_id
         AND pilih.tanggal = s.tanggal
        JOIN predictions pr ON pr.id = pilih.prediction_id
        WHERE s.tanggal BETWEEN ? AND ?
    """
    params: list = [_tanggal_iso(tanggal_mulai), _tanggal_iso(tanggal_selesai)]
    if product_id is not None:
        sql += " AND s.product_id = ?"
        params.append(product_id)
    sql += " GROUP BY s.tanggal ORDER BY s.tanggal"
    conn = get_connection(db_path)
    try:
        return [
            {
                "tanggal": baris["tanggal"],
                "total_prediksi": float(baris["total_prediksi"]),
                "total_realisasi": int(baris["total_realisasi"]),
                "jumlah_varian": int(baris["jumlah_varian"]),
            }
            for baris in conn.execute(sql, params).fetchall()
        ]
    finally:
        conn.close()


def ambil_mae_terakhir(db_path=None) -> dict | None:
    """DB-04: MAE model dan baseline dari pelatihan terakhir."""
    conn = get_connection(db_path)
    try:
        baris = conn.execute(
            "SELECT id, dilatih_pada, mae_model, mae_baseline "
            "FROM model_runs ORDER BY id DESC LIMIT 1"
        ).fetchone()
    finally:
        conn.close()
    return dict(baris) if baris is not None else None


def buat_csv_data(rows) -> str:
    """DB-05: ubah baris penjualan terfilter menjadi teks CSV."""
    keluaran = io.StringIO()
    penulis = csv.writer(keluaran, lineterminator="\n")
    penulis.writerow(
        ["tanggal", "varian", "terjual", "sisa", "stok_habis", "promo", "libur"]
    )
    for baris in rows:
        penulis.writerow(
            [
                baris["tanggal"],
                baris["varian"],
                baris["terjual"],
                baris["sisa"],
                baris["stok_habis"],
                baris["promo"],
                baris["libur"],
            ]
        )
    return keluaran.getvalue()


def hitung_total_penjualan(rows) -> int:
    """Total nilai penjualan (rupiah) = jumlah terjual x harga varian."""
    return sum(int(baris["terjual"]) * int(baris["harga"]) for baris in rows)


def permintaan_tertinggi(rows) -> list[dict]:
    """Peringkat varian berdasarkan total terjual pada filter aktif."""
    total: dict[str, int] = {}
    for baris in rows:
        total[baris["varian"]] = total.get(baris["varian"], 0) + int(
            baris["terjual"]
        )
    urut = sorted(total.items(), key=lambda item: (-item[1], item[0]))
    return [
        {"peringkat": nomor, "varian": nama, "total_terjual": nilai}
        for nomor, (nama, nilai) in enumerate(urut, start=1)
    ]


def ambil_rekomendasi_terbaru(db_path=None) -> dict:
    """Total rekomendasi produksi dari tanggal prediksi tersimpan terbaru."""
    conn = get_connection(db_path)
    try:
        baris = conn.execute(
            "SELECT MAX(tanggal) AS tanggal FROM predictions"
        ).fetchone()
    finally:
        conn.close()
    tanggal = baris["tanggal"]
    if tanggal is None:
        return {
            "tanggal": None,
            "total_rekomendasi": 0,
            "jumlah_varian": 0,
        }
    prediksi = ambil_prediksi_terbaru_tanggal(tanggal, db_path=db_path)
    return {
        "tanggal": tanggal,
        "total_rekomendasi": sum(
            hitung_rekomendasi(item["prediksi"]) for item in prediksi
        ),
        "jumlah_varian": len(prediksi),
    }


def _tanggal_indonesia(tanggal: date) -> str:
    hari = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
    bulan = [
        "Januari",
        "Februari",
        "Maret",
        "April",
        "Mei",
        "Juni",
        "Juli",
        "Agustus",
        "September",
        "Oktober",
        "November",
        "Desember",
    ]
    return (
        f"{hari[tanggal.weekday()]}, {tanggal.day} "
        f"{bulan[tanggal.month - 1]} {tanggal.year}"
    )


def _tabel_penjualan(rows) -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "Tanggal": baris["tanggal"],
                "Varian": baris["varian"],
                "Terjual": int(baris["terjual"]),
                "Sisa": int(baris["sisa"]),
                # NF-05: status ditulis sebagai teks, bukan hanya warna.
                "Stok habis": "Ya" if int(baris["stok_habis"]) == 1 else "Tidak",
                "Promo": "Ya" if int(baris["promo"]) == 1 else "Tidak",
                "Libur": "Ya" if int(baris["libur"]) == 1 else "Tidak",
            }
            for baris in rows
        ]
    )


# ---------- Antarmuka ----------

def _tampilkan_kartu_metrik(
    kolom, kunci: str, label: str, nilai: str, keterangan: str
) -> None:
    """Kartu metrik dengan ikon tema dan baris keterangan (DB-02)."""
    with kolom:
        with st.container(key=f"kartu_metrik_{kunci}"):
            st.metric(
                label,
                nilai,
                delta=keterangan,
                delta_color="off",
                delta_arrow="off",
            )


def tampilkan(user: dict | None) -> None:
    boleh, pesan = periksa_peran(user, PERAN_DIIZINKAN)
    if not boleh:
        st.error(pesan)
        return

    st.subheader(JUDUL)
    hari_ini = date.today()
    tanggal_hari_ini = _tanggal_indonesia(hari_ini)
    st.markdown(
        '<p class="halaman-sub">Lihat penjualan, sisa produksi, dan seberapa '
        "tepat perkiraan penjualan gerai. "
        f"Hari ini: {tanggal_hari_ini}.</p>",
        unsafe_allow_html=True,
    )

    rentang = ambil_rentang_tanggal(db_path=config.DB_PATH)
    if rentang is None:
        default_selesai = hari_ini
        default_mulai = hari_ini - timedelta(days=29)
    else:
        default_selesai = date.fromisoformat(rentang[1])
        default_mulai = max(
            default_selesai - timedelta(days=29),
            date.fromisoformat(rentang[0]),
        )

    with st.container(key="filter_dashboard"):
        st.markdown(
            '<p class="filter-label">Rentang waktu &amp; varian</p>',
            unsafe_allow_html=True,
        )
        kolom_mulai, kolom_selesai, kolom_varian = st.columns(
            [1, 1, 1.15]
        )
        with kolom_mulai:
            tanggal_mulai = st.date_input(
                "Dari tanggal", value=default_mulai, key="dashboard_mulai"
            )
        with kolom_selesai:
            tanggal_selesai = st.date_input(
                "Sampai tanggal",
                value=default_selesai,
                key="dashboard_selesai",
            )
        daftar = daftar_varian(db_path=config.DB_PATH)
        pilihan_varian = ["Semua varian"] + [
            varian["nama"] for varian in daftar
        ]
        with kolom_varian:
            nama_varian = st.selectbox(
                "Varian", pilihan_varian, key="dashboard_varian"
            )
    peta_id = {varian["nama"]: varian["id"] for varian in daftar}
    product_id = None if nama_varian == "Semua varian" else peta_id[nama_varian]

    if tanggal_mulai > tanggal_selesai:
        st.error("Tanggal mulai tidak boleh setelah tanggal akhir.")
        return

    rows = ambil_penjualan_dashboard(
        tanggal_mulai,
        tanggal_selesai,
        product_id=product_id,
        db_path=config.DB_PATH,
    )
    if not rows:
        st.info(
            PESAN_BELUM_ADA_PENJUALAN if rentang is None else PESAN_FILTER_KOSONG
        )
        return

    ringkasan = ringkasan_penjualan(rows)
    total_penjualan = hitung_total_penjualan(rows)
    stok_aktif = ambil_stok_terakhir(db_path=config.DB_PATH)
    ringkasan_stok_aktif = ringkasan_stok(db_path=config.DB_PATH)
    rekomendasi = ambil_rekomendasi_terbaru(db_path=config.DB_PATH)
    mae = ambil_mae_terakhir(db_path=config.DB_PATH)

    # Kartu statistik utama dengan ikon dan keterangan ringkas.
    kartu = st.columns(4)
    _tampilkan_kartu_metrik(
        kartu[0],
        "total_penjualan",
        "Total penjualan",
        f"Rp {total_penjualan:,.0f}".replace(",", "."),
        "Omzet rentang tanggal aktif.",
    )
    _tampilkan_kartu_metrik(
        kartu[1],
        "total_produk_terjual",
        "Total produk terjual",
        f"{ringkasan['total_terjual']:,}".replace(",", "."),
        "Donat terjual pada rentang aktif.",
    )
    _tampilkan_kartu_metrik(
        kartu[2],
        "total_stok_tersedia",
        "Total stok tersedia",
        f"{ringkasan_stok_aktif['total_stok']:,}".replace(",", "."),
        "Sisa stok terakhir tiap varian.",
    )
    _tampilkan_kartu_metrik(
        kartu[3],
        "rekomendasi_produksi",
        "Rekomendasi produksi",
        (
            f"{rekomendasi['total_rekomendasi']:,}".replace(",", ".")
            if rekomendasi["total_rekomendasi"] > 0
            else "-"
        ),
        (
            f"Prediksi terbaru {rekomendasi['tanggal']}."
            if rekomendasi["tanggal"]
            else "Belum ada prediksi tersimpan."
        ),
    )
    keterangan_rekomendasi = (
        f"Rekomendasi dari prediksi terbaru {rekomendasi['tanggal']}."
        if rekomendasi["tanggal"]
        else "Belum ada prediksi tersimpan untuk rekomendasi produksi."
    )
    st.caption(
        f"{keterangan_rekomendasi} {ringkasan_stok_aktif['jumlah_rendah']} "
        f"varian berstok rendah (≤ {config.STOK_RENDAH})."
    )

    # DB-02: ringkasan pemborosan aktual; KPI bagian 18 bukan capaian.
    st.markdown("#### Ringkasan pemborosan & stok")
    operasional = st.columns(3)
    _tampilkan_kartu_metrik(
        operasional[0],
        "total_sisa",
        "Total sisa",
        f"{ringkasan['total_sisa']:,}".replace(",", "."),
        "Sisa donat tidak terjual.",
    )
    _tampilkan_kartu_metrik(
        operasional[1],
        "persentase_terbuang",
        "Persentase terbuang",
        f"{ringkasan['persentase_terbuang']:.2f}%",
        "Dari total donat yang dibuat.",
    )
    _tampilkan_kartu_metrik(
        operasional[2],
        "kejadian_stok_habis",
        "Kejadian stok habis",
        f"{ringkasan['kejadian_stok_habis']} kejadian",
        "Hari-varian dengan stok habis.",
    )
    st.caption(
        "Angka di atas dihitung dari data penjualan tersimpan, bukan target KPI."
    )

    sumbu_tanggal = alt.Axis(
        labelAngle=-45,
        labelOverlap=False,
        labelColor=WARNA["espresso"],
        titleColor=WARNA["cokelat"],
        format="%d %b",
        tickCount={"interval": "day", "step": 2},
    )
    sumbu_nilai = alt.Axis(
        labelColor=WARNA["espresso"],
        titleColor=WARNA["cokelat"],
        gridColor=WARNA["garis"],
    )

    # DB-03 grafik 1: tren penjualan harian (Terjual cokelat, Sisa oranye).
    df_harian = pd.DataFrame(ringkas_harian(rows))
    df_harian["tanggal"] = pd.to_datetime(df_harian["tanggal"])
    panjang_harian = df_harian.melt(
        id_vars=["tanggal"],
        value_vars=["terjual", "sisa"],
        var_name="Seri",
        value_name="nilai",
    )
    panjang_harian["Seri"] = panjang_harian["Seri"].map(
        {"terjual": "Terjual", "sisa": "Sisa"}
    )
    dasar_harian = alt.Chart(panjang_harian).encode(
        x=alt.X("tanggal:T", title="Tanggal", axis=sumbu_tanggal),
        y=alt.Y("nilai:Q", title="Jumlah donat", axis=sumbu_nilai),
        color=alt.Color(
            "Seri:N",
            title="Keterangan",
            scale=alt.Scale(
                domain=["Terjual", "Sisa"],
                range=[WARNA["cokelat_grafik"], WARNA["oranye"]],
            ),
            legend=alt.Legend(
                orient="top",
                title=None,
                labelColor=WARNA["espresso"],
                titleColor=WARNA["cokelat"],
                symbolOpacity=1,
                symbolStrokeWidth=2.5,
            ),
        ),
        tooltip=[
            alt.Tooltip("tanggal:T", title="Tanggal", format="%Y-%m-%d"),
            alt.Tooltip("Seri:N", title="Keterangan"),
            alt.Tooltip("nilai:Q", title="Jumlah", format=","),
        ],
    )
    area_terjual = (
        dasar_harian.transform_filter(alt.datum.Seri == "Terjual")
        .mark_area(
            opacity=0.18,
            line=alt.OverlayMarkDef(strokeWidth=2.5),
        )
    )
    garis_sisa = (
        dasar_harian.transform_filter(alt.datum.Seri == "Sisa")
        .mark_line(
            strokeWidth=2.5,
            point=alt.OverlayMarkDef(size=55, filled=True),
        )
    )
    grafik_harian = alt.layer(area_terjual, garis_sisa).properties(
        height=300, background=WARNA["kartu"]
    )

    # DB-03 grafik 2: donat terbuang per varian (batang oranye).
    data_varian = ringkas_per_varian(rows)
    df_varian = pd.DataFrame(data_varian)
    df_varian["label_persen"] = [
        f"{nilai:.1f}%".replace(".", ",")
        for nilai in df_varian["persentase_terbuang"]
    ]
    urutan_varian = [baris["varian"] for baris in data_varian]
    persen_maks = max(
        (baris["persentase_terbuang"] for baris in data_varian), default=0.0
    )
    batas_atas = min(
        100.0, max(10.0, math.ceil(persen_maks * 1.2 / 5) * 5)
    )
    ukuran_batang = max(12, min(20, int(240 / max(len(data_varian), 1))))
    sumbu_varian = alt.Axis(
        labelColor=WARNA["espresso"],
        labelLimit=150,
        labelFontSize=12,
        domain=False,
        ticks=False,
        title=None,
    )
    sumbu_persen = alt.Axis(
        labelColor=WARNA["espresso"],
        gridColor=WARNA["garis"],
        titleColor=WARNA["cokelat"],
        format=".0f",
    )
    batang_buang = (
        alt.Chart(df_varian)
        .mark_bar(
            color=WARNA["oranye"],
            cornerRadiusEnd=5,
            size=ukuran_batang,
        )
        .encode(
            y=alt.Y("varian:N", title=None, sort=urutan_varian, axis=sumbu_varian),
            x=alt.X(
                "persentase_terbuang:Q",
                title=None,
                scale=alt.Scale(domain=[0, batas_atas], nice=False),
                axis=sumbu_persen,
            ),
            tooltip=[
                alt.Tooltip("varian:N", title="Varian"),
                alt.Tooltip("terjual:Q", title="Terjual", format=","),
                alt.Tooltip("sisa:Q", title="Sisa", format=","),
                alt.Tooltip(
                    "persentase_terbuang:Q",
                    title="Terbuang (%)",
                    format=".2f",
                ),
            ],
        )
    )
    label_buang = (
        alt.Chart(df_varian)
        .mark_text(
            align="left",
            baseline="middle",
            dx=4,
            color=WARNA["espresso"],
            fontSize=11,
            fontWeight=600,
        )
        .encode(
            y=alt.Y("varian:N", sort=urutan_varian),
            x=alt.X("persentase_terbuang:Q"),
            text=alt.Text("label_persen:N"),
        )
    )
    grafik_buang = (batang_buang + label_buang).properties(
        height=300, background=WARNA["kartu"]
    )

    # Dua kartu grafik sejajar seperti ringkasan dashboard referensi.
    kolom_tren, kolom_buang = st.columns([1.55, 1])
    with kolom_tren:
        with st.container(border=True, key="kartu_tren_penjualan"):
            st.markdown("#### Tren penjualan harian")
            st.markdown(
                '<p class="kartu-sub">Total donat terjual dan sisa per hari '
                "pada rentang waktu terpilih.</p>",
                unsafe_allow_html=True,
            )
            st.altair_chart(
                grafik_harian,
                width="stretch",
                key="grafik_penjualan_harian",
            )
    with kolom_buang:
        with st.container(border=True, key="kartu_donat_terbuang"):
            st.markdown("#### Donat terbuang per varian")
            st.markdown(
                '<p class="kartu-sub">Persentase donat sisa dibanding '
                "total donat yang dibuat.</p>",
                unsafe_allow_html=True,
            )
            st.altair_chart(
                grafik_buang,
                width="stretch",
                key="grafik_donat_terbuang",
            )

    # DB-03 grafik 3: prediksi vs realisasi dari data tersimpan.
    st.markdown("#### Prediksi vs realisasi")
    perbandingan = ambil_perbandingan_prediksi(
        tanggal_mulai,
        tanggal_selesai,
        product_id=product_id,
        db_path=config.DB_PATH,
    )
    if not perbandingan:
        st.info(PESAN_BELUM_ADA_PREDIKSI)
    else:
        df_banding = pd.DataFrame(perbandingan)
        df_banding["tanggal"] = pd.to_datetime(df_banding["tanggal"])
        panjang = df_banding.melt(
            id_vars=["tanggal", "jumlah_varian"],
            value_vars=["total_prediksi", "total_realisasi"],
            var_name="Seri",
            value_name="nilai",
        )
        panjang["Seri"] = panjang["Seri"].map(
            {
                "total_prediksi": "Prediksi tersimpan",
                "total_realisasi": "Realisasi (terjual)",
            }
        )
        # NF-05: pola garis dan bentuk titik membedakan seri, bukan warna saja.
        grafik_banding = (
            alt.Chart(panjang)
            .mark_line(
                point=alt.OverlayMarkDef(
                    size=80, filled=True, strokeWidth=1.5
                ),
                strokeWidth=2.5,
            )
            .encode(
                x=alt.X("tanggal:T", title="Tanggal", axis=sumbu_tanggal),
                y=alt.Y("nilai:Q", title="Jumlah terjual", axis=sumbu_nilai),
                color=alt.Color(
                    "Seri:N",
                    title="Keterangan",
                    scale=alt.Scale(
                        domain=[
                            "Prediksi tersimpan",
                            "Realisasi (terjual)",
                        ],
                        range=[WARNA["oranye"], WARNA["cokelat_grafik"]],
                    ),
                    legend=alt.Legend(
                        labelColor=WARNA["espresso"],
                        titleColor=WARNA["cokelat"],
                        symbolOpacity=1,
                        symbolStrokeWidth=2.5,
                    ),
                ),
                strokeDash=alt.StrokeDash("Seri:N", title="Keterangan"),
                shape=alt.Shape("Seri:N", title="Keterangan"),
                tooltip=[
                    alt.Tooltip(
                        "tanggal:T", title="Tanggal", format="%Y-%m-%d"
                    ),
                    alt.Tooltip("Seri:N", title="Keterangan"),
                    alt.Tooltip("nilai:Q", title="Jumlah", format=".2f"),
                ],
            )
            .properties(height=300, background=WARNA["kartu"])
        )
        st.altair_chart(
            grafik_banding,
            width="stretch",
            key="grafik_prediksi_vs_realisasi",
        )
        st.caption(
            "Hanya varian dan tanggal yang memiliki prediksi serta penjualan "
            "tersimpan. Bila ada beberapa prediksi, dipakai prediksi terbaru."
        )
        st.dataframe(
            pd.DataFrame(
                [
                    {
                        "Tanggal": baris["tanggal"],
                        "Prediksi tersimpan": round(
                            baris["total_prediksi"], 2
                        ),
                        "Realisasi (terjual)": baris["total_realisasi"],
                        "Jumlah varian": baris["jumlah_varian"],
                    }
                    for baris in perbandingan
                ]
            ),
            hide_index=True,
            width="stretch",
        )

    # Grafik stok produk dari sisa penjualan terakhir tiap varian aktif.
    st.markdown("#### Grafik stok produk")
    if not stok_aktif:
        st.info("Belum ada varian aktif untuk ditampilkan stoknya.")
    else:
        df_stok = pd.DataFrame(
            [
                {
                    "Varian": baris["nama"],
                    "Stok": baris["stok_tersedia"],
                    "Status": baris["status_stok"],
                }
                for baris in stok_aktif
            ]
        )
        grafik_stok = (
            alt.Chart(df_stok)
            .mark_bar(
                color=WARNA["oranye"],
                cornerRadiusTopLeft=4,
                cornerRadiusTopRight=4,
            )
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
                y=alt.Y("Stok:Q", title="Stok tersedia", axis=sumbu_nilai),
                tooltip=[
                    alt.Tooltip("Varian:N", title="Varian"),
                    alt.Tooltip("Stok:Q", title="Stok tersedia"),
                    alt.Tooltip("Status:N", title="Status"),
                ],
            )
            .properties(height=280, background=WARNA["kartu"])
        )
        st.altair_chart(
            grafik_stok, width="stretch", key="grafik_stok_produk"
        )
        st.caption(
            f"Stok tersedia = sisa pada catatan penjualan terakhir tiap varian. "
            f"Stok rendah bila ≤ {config.STOK_RENDAH}."
        )

    # DB-04: MAE model dan baseline dari pelatihan terakhir.
    st.markdown("#### MAE model dan baseline")
    if mae is None:
        st.info(PESAN_BELUM_ADA_MAE)
    else:
        kolom_mae, kolom_baseline = st.columns(2)
        kolom_mae.metric("MAE model", f"{mae['mae_model']:.4f}")
        kolom_baseline.metric("MAE baseline", f"{mae['mae_baseline']:.4f}")
        st.caption(
            f"Dari pelatihan terakhir yang tersimpan pada {mae['dilatih_pada']}."
        )
        if mae["mae_model"] > mae["mae_baseline"]:
            st.warning(
                "Model lebih buruk daripada baseline. Angka ditampilkan apa adanya."
            )

    # Informasi produk dengan permintaan tertinggi pada filter aktif.
    st.markdown("#### Produk dengan permintaan tertinggi")
    peringkat = permintaan_tertinggi(rows)[:3]
    if peringkat:
        st.dataframe(
            pd.DataFrame(
                [
                    {
                        "Peringkat": baris["peringkat"],
                        "Varian": baris["varian"],
                        "Total terjual": baris["total_terjual"],
                    }
                    for baris in peringkat
                ]
            ),
            hide_index=True,
            width="stretch",
        )
        st.caption("Berdasarkan total terjual pada filter tanggal/varian.")

    # DB-05: tabel data terfilter dan unduhan CSV.
    st.markdown("#### Tabel data penjualan")
    st.dataframe(_tabel_penjualan(rows), hide_index=True, width="stretch")
    st.download_button(
        "Unduh data tabel (CSV)",
        data=buat_csv_data(rows).encode("utf-8"),
        file_name=(
            f"penjualan_{tanggal_mulai.isoformat()}_"
            f"{tanggal_selesai.isoformat()}.csv"
        ),
        mime="text/csv",
        key="unduh_csv_dashboard",
    )
