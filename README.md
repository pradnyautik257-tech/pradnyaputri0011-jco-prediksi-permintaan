# J.CO SmartBake

Aplikasi prediksi permintaan dan rekomendasi produksi donat untuk studi kasus akademik UAS AI dalam Bisnis (Opsi A). **Ini bukan produk resmi J.CO dan seluruh data adalah data simulasi.**

Fitur utama:
- Login dengan peran `staf` dan `manajer`, batas 5 kali gagal login per 15 menit, dan pemeriksaan peran di setiap layar.
- Sidebar modern oranye/cokelat/putih dengan menu berikon: Dashboard, Data Produk, Data Penjualan, Prediksi Permintaan AI, Rekomendasi Produksi, Persediaan Stok, dan Laporan.
- Pengelolaan produk donat (nama, kategori, harga, tambah/ubah/nonaktifkan) khusus manajer.
- Data Penjualan harian manual atau unggah CSV (hanya `.csv`, maksimal 2 MB), validasi per baris, perubahan data lama melalui ubah, dan riwayat transaksi.
- Prediksi Permintaan AI memakai `RandomForestRegressor(random_state=42)` dengan fitur varian, hari, bulan, promo, libur, penjualan 7 hari sebelumnya, dan rata-rata 4 minggu hari yang sama, dilengkapi grafik prediksi.
- Rekomendasi Produksi = prediksi x 1,05 dibulatkan ke atas, menampilkan prediksi, stok tersedia, indikator perlu produksi, persetujuan manajer, dan pembatalan dengan konfirmasi.
- Dashboard manajer: sapaan, tanggal, profil, kartu penjualan/produk/stok/rekomendasi, grafik penjualan, prediksi vs realisasi, stok, permintaan tertinggi, MAE, dan unduh CSV.
- Persediaan Stok dan Laporan (penjualan, prediksi, produksi, stok) khusus manajer; stok tersedia dihitung dari sisa penjualan terakhir tiap varian dengan ambang stok rendah ≤ 10.

## 1. Instalasi di Windows (OP-01)

Kebutuhan:
- Windows 10/11, Python 3.11 atau lebih baru (diuji pada Python 3.12.10), PowerShell.
- Git hanya diperlukan bila ingin mengkloning repositori.

Buka PowerShell di folder proyek, lalu jalankan:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
notepad .env
```

Jika PowerShell menolak aktivasi virtual environment, jalankan sekali:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Isi dua variabel di `.env` dengan password akun demo pilihan Anda:

```dotenv
DB_PATH=./data/jco_smartbake.db
DEMO_MANAGER_PASSWORD=isi_password_manajer
DEMO_STAFF_PASSWORD=isi_password_staf
```

Catatan:
- `scikit-learn` dikunci ke `1.6.1` di `requirements.txt` karena versi 1.10.0 gagal memuat DLL di lingkungan Windows yang memakai kebijakan Application Control.
- `.env` tidak boleh di-commit; contoh tanpa nilai rahasia tersedia di `.env.example`.
- Tanpa mengaktifkan venv, gunakan `.\.venv\Scripts\python.exe` untuk menjalankan perintah Python di bawah.

## 2. Mengisi data dummy

Dari folder proyek dengan virtual environment aktif:

```powershell
python scripts\seed.py
```

Skrip membuat:
- Akun demo `manajer` dan `staf` dengan password dari `.env` yang di-hash bcrypt.
- 8 varian aktif dengan harga dummy.
- 180 hari penjualan simulasi berakhir kemarin (1 gerai, dasar 30–80 per varian per hari, akhir pekan +30%, libur +25%, promo +40%, acak ±10%, seed tetap `42`), lengkap dengan `sisa` dan `stok_habis` yang konsisten.

Skrip aman dijalankan ulang: akun dan varian tidak digandakan, dan penjualan pada `(product_id, tanggal)` yang sama tidak ditimpa.

## 3. Menjalankan aplikasi

```powershell
streamlit run app.py
```

Atau tanpa aktivasi venv:

```powershell
.\.venv\Scripts\streamlit run app.py
```

Buka alamat lokal yang ditampilkan Streamlit (biasanya `http://localhost:8501`), lalu masuk dengan:
- `manajer` + `DEMO_MANAGER_PASSWORD` dari `.env` untuk semua menu.
- `staf` + `DEMO_STAFF_PASSWORD` dari `.env` untuk Data Penjualan dan Rekomendasi Produksi.

Halaman **Masuk** menampilkan username dan password akun demo tersebut secara otomatis dari `.env` lokal. Password tidak ditulis di kode; bila `.env` belum diisi, halaman menampilkan "Belum diatur di .env".

Contoh CSV berisi baris benar dan salah tersedia di `data/contoh_penjualan.csv`.

## 4. Menjalankan pengujian

```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

Seluruh pengujian menggunakan database sementara sehingga tidak mengubah database lokal.

### Tabel kriteria penerimaan PRD bagian 19

| ID | Skenario | Cara uji | Hasil |
|---|---|---|---|
| AK-02 | Password salah 5 kali → percobaan berikutnya ditolak | `tests/test_auth.py::test_ak02_lima_gagal_dalam_15_menit_lalu_percobaan_berikutnya_ditolak`; `tests/test_app.py::test_ak02_app_menampilkan_pesan_dibatasi_setelah_lima_gagal` | Lulus |
| AK-03 | Staf membuka prediksi → ditolak | `tests/test_acceptance.py::test_ak03_staf_membuka_prediksi_ditolak`; `tests/test_app.py::test_ak03_setiap_halaman_memeriksa_peran[staf-prediksi]` | Lulus |
| VR-02 | Varian bernama sama → ditolak | `tests/test_sales.py::test_vr02_nama_unik_tanpa_beda_huruf_dan_harga_positif`; `tests/test_db.py::test_vr02_nama_varian_unik_tanpa_beda_huruf_besar_kecil` | Lulus |
| PJ-02, PJ-05 | CSV angka negatif → baris ditolak dengan alasan | `tests/test_sales.py::test_pj05_pj06_csv_memisahkan_baris_valid_dan_tidak_valid` (baris `Oreo,-3,...` mendapat alasan "Terjual harus bilangan bulat >= 0."); `tests/test_pages_tahap4.py::test_pj05_pj06_layar_csv_menampilkan_jumlah_lalu_menyimpan_valid` | Lulus |
| AI-01, AI-02 | Prediksi data cukup → semua varian aktif mendapat angka | `tests/test_model.py::test_ai01_model_dilatih_dari_data_tersimpan_dengan_randomforest_42`; `tests/test_model.py::test_ai02_nf01_prediksi_8_varian_non_negatif_dan_di_bawah_5_detik` | Lulus |
| AI-03 | Varian baru → label "data belum cukup" | `tests/test_model.py::test_ai03_riwayat_kurang_28_hari_rata_rata_dan_tanpa_riwayat_manual` | Lulus |
| RP-03 | Ubah jumlah tanpa alasan → ditolak | `tests/test_plans.py::test_rp03_ubah_jumlah_tanpa_alasan_ditolak`; `tests/test_pages_tahap6.py::test_rp03_layar_prediksi_menolak_ubah_jumlah_tanpa_alasan` | Lulus |
| RP-05 | Prediksi ulang setelah disetujui → rencana lama tetap | `tests/test_plans.py::test_rp05_rencana_disetujui_tidak_tertimpa_dan_pembatalan_dikonfirmasi`; `tests/test_pages_tahap6.py::test_rp05_rp06_layar_rencana_produksi_staf_dan_manajer` | Lulus |
| NF-03 | Mulai ulang aplikasi → data tetap ada | `tests/test_acceptance.py::test_nf03_data_tetap_ada_setelah_aplikasi_dimulai_ulang` (tulis di satu proses Python, baca di proses Python baru) | Lulus |

### Pengukuran nonfungsional NF-01 dan NF-02

| ID | Target | Metode pengukuran | Hasil |
|---|---|---|---|
| NF-01 | Prediksi 8 varian ≤ 5 detik | `predict()` pada database seed sementara, 3 kali berturut-turut (termasuk latih, prediksi, dan simpan) | 0,8031 / 0,7875 / 0,7345 detik; median 0,7875 detik; maksimum 0,8031 detik → memenuhi target |
| NF-02 | Halaman utama dapat dipakai ≤ 3 detik | Proksi render via `streamlit.testing.v1.AppTest` pada database lokal di mesin ini; **bukan** pengukuran browser/HP nyata dengan jaringan | Layar Masuk 2,4673 detik (termasuk start awal), setelah login/halaman utama 0,3224 detik, Dashboard 0,1222 detik → di bawah 3 detik secara proksi. Pengukuran browser dan perangkat nyata: **belum diukur** |

## 5. Langkah uji manual NF-03 dan NF-04

### NF-03 — mulai ulang aplikasi, data tetap ada

1. Jalankan `streamlit run app.py`, masuk sebagai `manajer`.
2. Catat data yang ada: jumlah baris di Dashboard, daftar di layar Data Produk, dan rencana produksi pada suatu tanggal.
3. Tambahkan satu produk baru atau satu data penjualan, simpan, dan pastikan pesan berhasil muncul.
4. Hentikan aplikasi di terminal dengan `Ctrl+C`.
5. Jalankan lagi `streamlit run app.py`, lalu masuk kembali (browser boleh meminta login lagi).
6. Periksa Dashboard, Data Produk, dan Rekomendasi Produksi: data yang dicatat sebelumnya harus tetap ada.

### NF-04 — dipakai di laptop dan tetap terbaca di ponsel

1. Jalankan aplikasi dan buka di browser laptop. Periksa layar Masuk, Dashboard, Data Produk, Data Penjualan, Prediksi Permintaan AI, Rekomendasi Produksi, Persediaan Stok, dan Laporan.
2. Buka DevTools browser (F12), aktifkan mode perangkat ponsel, pilih lebar sekitar 360–390 px (atau perkecil lebar jendela).
3. Periksa Dashboard: filter tanggal/varian dapat dipilih, kartu ringkasan tidak terpotong, grafik memenuhi lebar layar, label tanggal terbaca, dan tabel dapat digeser horizontal tanpa memotong teks penting.
4. Periksa Data Penjualan: tabel dapat digulir, tombol Simpan dan unggah CSV dapat dijangkau.
5. Periksa Prediksi Permintaan AI dan Rekomendasi Produksi: teks peringatan/status terbaca dan tombol dapat ditekan.
6. Periksa NF-05: status stok habis/promo/libur tampil sebagai teks `Ya`/`Tidak` di tabel, dan grafik prediksi vs realisasi memiliki legenda teks serta pola garis/bentuk titik yang berbeda, bukan hanya warna.

## 6. Cadangan database (OP-03)

Cadangan disalin saat aplikasi **berhenti** agar file SQLite tidak setengah tertulis. Hentikan aplikasi dengan `Ctrl+C`, lalu di PowerShell:

```powershell
$tujuan = Join-Path $env:USERPROFILE "Documents\Backup-SmartBake"
New-Item -ItemType Directory -Force -Path $tujuan | Out-Null
$nama = "jco_smartbake_" + (Get-Date -Format "yyyyMMdd_HHmmss") + ".db"
Copy-Item "data\jco_smartbake.db" (Join-Path $tujuan $nama)
```

Bila `DB_PATH` di `.env` memakai lokasi lain, sesuaikan path sumbernya. Simpan cadangan di luar folder proyek agar tidak ikut ter-commit.

Mengembalikan cadangan (aplikasi harus berhenti):

```powershell
Copy-Item "$env:USERPROFILE\Documents\Backup-SmartBake\jco_smartbake_YYYYMMDD_HHMMSS.db" "data\jco_smartbake.db" -Force
```

## 7. Deploy opsional (OP-02)

Deploy ke Streamlit Community Cloud bersifat opsional dan bukan syarat presentasi.

1. Pastikan repositori berisi kode dan `requirements.txt`, tanpa `.env` dan tanpa file database.
2. Di Streamlit Community Cloud, buat aplikasi dari repositori dan arahkan ke `app.py`.
3. Isi Secrets dengan `DEMO_MANAGER_PASSWORD` dan `DEMO_STAFF_PASSWORD`; jangan menaruh password di kode.
4. Penyimpanan lokal SQLite di Cloud **tidak dijamin permanen**. Setelah redeploy/restart, data dummy perlu diisi ulang dengan menjalankan `python scripts/seed.py` di lingkungan aplikasi tersebut.
5. Untuk presentasi dengan data yang tetap, gunakan versi lokal (OP-04).

## 8. Versi lokal untuk presentasi (OP-04)

Sebelum presentasi, siapkan di laptop:

1. Aktifkan virtual environment dan pastikan dependensi terpasang.
2. Pastikan `.env` berisi password demo.
3. Jalankan `python scripts\seed.py` bila database belum ada atau ingin memastikan data dummy lengkap.
4. Jalankan `streamlit run app.py` dan uji login `manajer` serta `staf`.
5. Siapkan contoh CSV `data/contoh_penjualan.csv` dan cadangkan database sebelum presentasi.
6. Versi lokal tidak membutuhkan internet. Database lokal saat ini juga berisi data demo prediksi historis 16–22 Desember 2026 untuk grafik Dashboard; data tersebut tidak ikut di-commit dan akan hilang jika database dibuat ulang.

## 9. Keterbatasan

- **Data simulasi, bukan produk resmi J.CO.** Seluruh angka penjualan, varian, harga, dan hasil prediksi berasal dari data dummy untuk pembelajaran.
- Akurasi model diukur pada data simulasi sehingga tidak boleh dianggap sebagai jaminan performa di gerai nyata.
- Saat stok habis, nilai `terjual` adalah batas bawah permintaan; model memakai `terjual` sebagai target.
- KPI bagian 18 (donat terbuang 6%, stok habis 5%, waktu menyusun rencana 5 menit) adalah **target yang belum terbukti**, bukan hasil yang sudah tercapai.
- Satu gerai, satu pengguna per sesi, tanpa registrasi publik, reset password, kasir, pembayaran, pesanan pelanggan, atau pengelolaan bahan baku.
- SQLite cocok untuk penggunaan lokal satu laptop; bukan untuk banyak pengguna yang menulis bersamaan.
- NF-02 baru diukur sebagai proksi render AppTest, belum di browser atau ponsel nyata.
- Model dilatih ulang setiap kali prediksi dijalankan; belum ada penyimpanan artefak model terpisah di database.

## 10. Keamanan dan file yang tidak di-commit

- `.env`, `.venv/`, `data/*.db`, `.streamlit/secrets.toml`, dan cache pengujian ada di `.gitignore`.
- Password di-hash dengan bcrypt; query database memakai parameter.
- Periksa dengan:

```powershell
git ls-files | Select-String -Pattern "^\.env$|\.db$|secrets\.toml"
git check-ignore -v .env data/jco_smartbake.db
```

Perintah pertama tidak boleh menampilkan `.env` atau file database.
