# LOG_AGENT.md

## 2026-12-23 — Tahap 1: Struktur proyek, konfigurasi, dan skema database

### Prompt
1. "Baca AGENTS.md dan PRD.md sampai selesai. Kerjakan hanya Tahap 1: struktur folder sesuai AGENTS.md, requirements.txt, .gitignore, .env.example, core/config.py, dan core/db.py dengan skema PRD bagian 16 (termasuk semua aturan unik). Buat uji bahwa tabel terbentuk dan data ganda ditolak. Sebelum menulis kode, tampilkan rencana singkat dan tanyakan bagian PRD yang belum jelas. Setelah selesai, jalankan pytest, tampilkan hasil asli, catat di LOG_AGENT.md, usulkan pesan commit, lalu berhenti."
2. "pakai default" — menyetujui semua usulan default untuk bagian PRD yang belum jelas.

### File yang dibuat/diubah
- `requirements.txt` — streamlit, pandas, scikit-learn, bcrypt, python-dotenv, pytest.
- `.gitignore` — mengabaikan `.env`, `.venv/`, cache Python, database lokal, dan secrets Streamlit.
- `.env.example` — contoh `DB_PATH` dan password akun demo tanpa nilai rahasia.
- `core/config.py` — `BACKUP_RATE = 0.05`, parameter data dummy PRD bagian 11, path database dari `.env`, password demo dari `.env`.
- `core/db.py` — skema 7 tabel PRD bagian 16, `get_connection()` dengan `PRAGMA foreign_keys = ON`, `init_db()`.
- `core/__init__.py`, `tests/__init__.py` — penanda paket Python.
- `tests/test_db.py` — 11 uji tabel, foreign key, aturan unik, dan constraint PRD.
- `pages_app/.gitkeep`, `scripts/.gitkeep`, `data/.gitkeep` — folder struktur proyek.
- `LOG_AGENT.md` — catatan ini.

### Keputusan default yang dipakai
- `role` bernilai `'staf'`/`'manajer'`; `status` rencana `'draf'`/`'disetujui'`, keduanya dengan `CHECK`.
- `login_attempts` memakai primary key gabungan `(username, mulai_jendela)`.
- `products.harga` bertipe INTEGER rupiah dengan `CHECK (harga > 0)`.
- `production_plans`: `jumlah_disetujui`, `approved_by`, `approved_at` boleh `NULL` saat draf; saat disetujui ketiganya wajib terisi dan `alasan` boleh `NULL`; `prediction_id` boleh `NULL`.
- Tanggal disimpan sebagai TEXT `YYYY-MM-DD` dengan validasi pola; waktu sebagai TEXT ISO lokal `YYYY-MM-DD HH:MM:SS`.
- Tidak ada aturan unik tambahan di luar PRD bagian 16.
- Versi library tidak dikunci persis.

### Masalah dan perbaikan
1. `PRD.md` ber-encoding UTF-16 sehingga gagal dibaca alat baca teks biasa. Diperbaiki dengan membacanya memakai PowerShell `Get-Content -Encoding Unicode`.
2. Lingkungan Python belum memiliki `pytest`, `streamlit`, dan pustaka lain. Dibuat virtual environment `.venv` lalu `pip install -r requirements.txt`.
3. Draf awal `tests/test_db.py` memiliki kesalahan penulisan comprehension saat mengambil nama tabel. Diperbaiki menjadi `{r["name"] for r in baris}` sebelum uji pertama dijalankan.

### Hasil pytest (asli)
Perintah: `.\.venv\Scripts\python.exe -m pytest -v`

```text
============================= test session starts =============================
platform win32 -- Python 3.12.10, pytest-9.2.0, pluggy-1.7.0 -- C:\Users\wiguna\Documents\AI Dalam Bisnis UAS\.venv\Scripts\python.exe
cachedir: .pytest_cache
rootdir: C:\Users\wiguna\Documents\AI Dalam Bisnis UAS
plugins: anyio-4.16.0
collecting ... collected 11 items

tests/test_db.py::test_prd16_semua_tabel_terbentuk PASSED                [  9%]
tests/test_db.py::test_init_db_dua_kali_tidak_gagal PASSED               [ 18%]
tests/test_db.py::test_prd16_foreign_key_aktif_dan_menolak_relasi_salah PASSED [ 27%]
tests/test_db.py::test_prd16_username_unik_ditolak PASSED                [ 36%]
tests/test_db.py::test_prd16_login_attempts_unik_per_jendela PASSED      [ 45%]
tests/test_db.py::test_vr02_nama_varian_unik_tanpa_beda_huruf_besar_kecil PASSED [ 54%]
tests/test_db.py::test_pj03_satu_catatan_per_varian_per_tanggal PASSED   [ 63%]
tests/test_db.py::test_prd16_rencana_unik_per_varian_tanggal PASSED      [ 72%]
tests/test_db.py::test_vr02_harga_harus_lebih_dari_nol PASSED            [ 81%]
tests/test_db.py::test_pj04_stok_habis_maka_sisa_harus_nol PASSED        [ 90%]
tests/test_db.py::test_pj02_terjual_dan_sisa_tidak_boleh_negatif PASSED  [100%]

============================= 11 passed in 1.08s ==============================
```

### Usulan pesan commit
```text
feat: tambah struktur proyek, konfigurasi, skema database, dan uji Tahap 1
```

## 2026-12-23 — Tahap 2: Seed data dummy dan akun demo

### Prompt
"Kerjakan hanya Tahap 2: scripts/seed.py sesuai PRD bagian 11 (1 gerai, 8 varian, 180 hari berakhir kemarin; dasar 30–80; akhir pekan +30%, libur +25%, promo +40%, acak ±10%). Sertakan sisa dan stok_habis yang konsisten (stok habis berarti sisa 0). Buat akun demo manajer dan staf, password dari .env, di-hash bcrypt. Pakai seed acak tetap, taruh parameter di core/config.py, dan pastikan skrip aman dijalankan ulang tanpa data ganda. Uji, tampilkan ringkasan jumlah data, catat di LOG_AGENT.md, usulkan commit, lalu berhenti."

### File yang dibuat/diubah
- `core/config.py` — menambah parameter seed: `DUMMY_SEED`, daftar 8 varian dan harga, peluang promo/libur harian, rentang faktor stok.
- `scripts/seed.py` — membuat akun demo (`manajer`, `staf`) dengan hash bcrypt, 8 varian, dan penjualan 180 hari berakhir kemarin; aman dijalankan ulang.
- `tests/test_seed.py` — 5 uji seed (jumlah data, konsistensi sisa/stok habis, akun bcrypt, seed ulang tidak menggandakan, hasil acak tetap, password kosong ditolak).
- `scripts/.gitkeep` — dihapus karena folder `scripts/` sudah berisi `seed.py`.
- `LOG_AGENT.md` — catatan ini.

### Asumsi simulasi yang dipakai
- Tanggal acuan adalah hari ini; tanggal akhir data = kemarin. Untuk 23 Desember 2026: 26 Juni 2026 s.d. 22 Desember 2026 (180 hari).
- Nama dan harga 8 varian dummy ditetapkan di `core/config.py`.
- Akhir pekan = Sabtu/Minggu. Faktor akhir pekan, libur, dan promo digabung dengan perkalian, lalu dikali angka acak 0,90–1,10.
- Peluang harian promo 15% dan libur 6%, ditentukan per tanggal dengan seed tetap `42`.
- Permintaan dihitung dari basis per varian (30–80) dikali faktor hari dan angka acak. Stok tersedia disimulasikan 98%–120% dari permintaan; `terjual = min(permintaan, stok)`, `sisa = stok - terjual`, dan `stok_habis = 1` tepat ketika `sisa = 0`.
- `sales.user_id` diisi akun staf karena staf yang mencatat penjualan.
- Seed ulang: akun demo diperbarui hash/perannya, varian yang sudah ada tidak diduplikasi, dan baris penjualan dengan `(product_id, tanggal)` yang sudah ada tidak ditimpa.

### Masalah dan perbaikan
1. `.env` belum ada, sedangkan password demo wajib berasal dari `.env` (SEC-03). Dibuat `.env` lokal dari `.env.example` berisi password demo sementara; file ini diabaikan `.gitignore` dan tidak di-commit. Tanpa password, `seed()` menolak berjalan dengan pesan jelas sebelum membuat database.
2. Tidak ada uji yang gagal pada Tahap 2; seluruh uji lulus pada eksekusi pertama.

### Hasil seed pada database lokal (asli)
Perintah: `.\.venv\Scripts\python.exe scripts\seed.py`

Run pertama:
```text
Seed selesai. Ringkasan data:
- Gerai (simulasi): 1
- Akun: 2 (manajer, staf)
- Varian aktif: 8
- Rentang tanggal: 2026-06-26 s.d. 2026-12-22 (180 hari)
- Baris penjualan: 1440 (baru: 1440)
- Total terjual: 81849
- Total sisa: 7532
- Baris stok habis: 196
- Hari promo: 23
- Hari libur: 17
```

Run kedua (uji aman dijalankan ulang):
```text
Seed selesai. Ringkasan data:
- Gerai (simulasi): 1
- Akun: 2 (manajer, staf)
- Varian aktif: 8
- Rentang tanggal: 2026-06-26 s.d. 2026-12-22 (180 hari)
- Baris penjualan: 1440 (baru: 0)
- Total terjual: 81849
- Total sisa: 7532
- Baris stok habis: 196
- Hari promo: 23
- Hari libur: 17
```

### Hasil pytest (asli)
Perintah: `.\.venv\Scripts\python.exe -m pytest -v`

```text
============================= test session starts =============================
platform win32 -- Python 3.12.10, pytest-9.2.0, pluggy-1.7.0 -- C:\Users\wiguna\Documents\AI Dalam Bisnis UAS\.venv\Scripts\python.exe
cachedir: .pytest_cache
rootdir: C:\Users\wiguna\Documents\AI Dalam Bisnis UAS
plugins: anyio-4.16.0
collecting ... collected 16 items

tests/test_db.py::test_prd16_semua_tabel_terbentuk PASSED                [  6%]
tests/test_db.py::test_init_db_dua_kali_tidak_gagal PASSED               [ 12%]
tests/test_db.py::test_prd16_foreign_key_aktif_dan_menolak_relasi_salah PASSED [ 18%]
tests/test_db.py::test_prd16_username_unik_ditolak PASSED                [ 25%]
tests/test_db.py::test_prd16_login_attempts_unik_per_jendela PASSED      [ 31%]
tests/test_db.py::test_vr02_nama_varian_unik_tanpa_beda_huruf_besar_kecil PASSED [ 37%]
tests/test_db.py::test_pj03_satu_catatan_per_varian_per_tanggal PASSED   [ 43%]
tests/test_db.py::test_prd16_rencana_unik_per_varian_tanggal PASSED      [ 50%]
tests/test_db.py::test_vr02_harga_harus_lebih_dari_nol PASSED            [ 56%]
tests/test_db.py::test_pj04_stok_habis_maka_sisa_harus_nol PASSED        [ 62%]
tests/test_db.py::test_pj02_terjual_dan_sisa_tidak_boleh_negatif PASSED  [ 68%]
tests/test_seed.py::test_prd11_seed_menghasilkan_8_varian_180_hari PASSED [ 75%]
tests/test_seed.py::test_prd11_seed_ulang_tidak_menggandakan_data PASSED [ 81%]
tests/test_seed.py::test_prd11_seed_acak_tetap_menghasilkan_data_sama PASSED [ 87%]
tests/test_seed.py::test_sec03_seed_tanpa_password_env_ditolak[DEMO_MANAGER_PASSWORD] PASSED [ 93%]
tests/test_seed.py::test_sec03_seed_tanpa_password_env_ditolak[DEMO_STAFF_PASSWORD] PASSED [100%]

============================= 16 passed in 9.34s =============================
```

### Usulan pesan commit
```text
feat: tambah seed data dummy dan akun demo Tahap 2
```

## 2026-12-23 — Tahap 3: Login, batas percobaan, peran, dan navigasi

### Prompt
"Kerjakan hanya Tahap 3: core/auth.py, app.py, dan navigasi sesuai PRD bagian 4, 5, dan 12. Penuhi AK-01 sampai AK-04 serta SEC-01 sampai SEC-03. Batas login disimpan di tabel login_attempts, bukan di sesi. Setiap halaman memeriksa peran. Pesan memakai teks persis dari PRD bagian 12. Buat uji per ID kebutuhan, beri saya langkah coba manual, catat di LOG_AGENT.md, usulkan commit, lalu berhenti."

### File yang dibuat/diubah
- `core/auth.py` — `login()` dengan bcrypt dan batas 5 kegagalan per 15 menit di tabel `login_attempts`; `periksa_peran()`; konstanta pesan persis PRD bagian 12.
- `app.py` — memeriksa sesi sebelum menampilkan halaman (AK-01), navigasi sidebar sesuai peran, tombol Keluar menghapus sesi (AK-04).
- `pages_app/__init__.py` — penanda paket layar.
- `pages_app/masuk.py` — layar Masuk dengan username, password, tombol Masuk, dan pesan gagal.
- `pages_app/input_penjualan.py`, `rencana_produksi.py` — layar untuk staf dan manajer (isi fitur menyusul pada tahap terkait).
- `pages_app/varian.py`, `prediksi.py`, `dashboard.py` — layar khusus manajer (isi fitur menyusul pada tahap terkait).
- `pages_app/.gitkeep` — dihapus karena folder sudah berisi modul layar.
- `tests/test_auth.py` — uji AK-01, AK-02, SEC-01, SEC-02, SEC-03.
- `tests/test_app.py` — uji AppTest AK-01 s.d. AK-04, pesan PRD bagian 12, navigasi, dan penjagaan peran tiap layar.
- `LOG_AGENT.md` — catatan ini.

### Perilaku yang diterapkan
- Login berhasil mengembalikan `{id, username, role}` tanpa `password_hash` dan menghapus riwayat kegagalan username tersebut.
- Setiap kegagalan login (termasuk username yang tidak terdaftar) dicatat di `login_attempts`; jendela 15 menit dimulai dari kegagalan pertama. Setelah 5 kegagalan, percobaan berikutnya ditolak dengan pesan "Terlalu banyak percobaan. Coba lagi dalam 15 menit." walau password benar. Setelah 15 menit jendela lama dibuang.
- Pesan login salah: "Username atau password tidak cocok."
- Peran `staf` hanya melihat menu Input penjualan dan Rencana produksi; peran `manajer` melihat kelima menu. Setiap fungsi `tampilkan(user)` di `pages_app/` memanggil `periksa_peran()`, sehingga akses langsung ke layar manajer oleh staf tetap ditolak.
- Semua query di `core/auth.py` memakai placeholder `?`. Password demo tetap berasal dari `.env`; tidak ada password asli di kode atau file yang di-commit.

### Masalah dan perbaikan
1. Eksekusi pytest pertama: 5 uji gagal karena helper uji `hitung_gagal()` mengembalikan `sqlite3.Row`, bukan tuple. Helper diperbaiki menjadi `tuple(baris)`; tidak ada perubahan pada kode aplikasi.
2. `.env` lokal sudah ada dari Tahap 2 dan tetap diabaikan `.gitignore` (`git check-ignore` mengonfirmasi `.env` dan `data/*.db` terabaikan).

### Hasil pytest (asli)
Perintah: `.\.venv\Scripts\python.exe -m pytest -v`

```text
============================= test session starts =============================
platform win32 -- Python 3.12.10, pytest-9.2.0, pluggy-1.7.0 -- C:\Users\wiguna\Documents\AI Dalam Bisnis UAS\.venv\Scripts\python.exe
cachedir: .pytest_cache
rootdir: C:\Users\wiguna\Documents\AI Dalam Bisnis UAS
plugins: anyio-4.16.0
collecting ... collected 50 items

tests/test_app.py::test_ak01_sebelum_login_hanya_layar_masuk PASSED      [  2%]
tests/test_app.py::test_prd12_login_salah_pesan_persis PASSED            [  4%]
tests/test_app.py::test_ak02_app_menampilkan_pesan_dibatasi_setelah_lima_gagal PASSED [  6%]
tests/test_app.py::test_ak03_staf_hanya_melihat_menu_yang_diizinkan PASSED [  8%]
tests/test_app.py::test_ak03_manajer_mendapat_semua_menu_dan_bisa_membukanya PASSED [ 10%]
tests/test_app.py::test_ak04_keluar_menghapus_sesi_dan_kembali_ke_layar_masuk PASSED [ 12%]
tests/test_app.py::test_ak03_setiap_halaman_memeriksa_peran[None-input_penjualan] PASSED [ 14%]
tests/test_app.py::test_ak03_setiap_halaman_memeriksa_peran[None-rencana_produksi] PASSED [ 16%]
tests/test_app.py::test_ak03_setiap_halaman_memeriksa_peran[None-varian] PASSED [ 18%]
tests/test_app.py::test_ak03_setiap_halaman_memeriksa_peran[None-prediksi] PASSED [ 20%]
tests/test_app.py::test_ak03_setiap_halaman_memeriksa_peran[None-dashboard] PASSED [ 22%]
tests/test_app.py::test_ak03_setiap_halaman_memeriksa_peran[staf-input_penjualan] PASSED [ 24%]
tests/test_app.py::test_ak03_setiap_halaman_memeriksa_peran[staf-rencana_produksi] PASSED [ 26%]
tests/test_app.py::test_ak03_setiap_halaman_memeriksa_peran[staf-varian] PASSED [ 28%]
tests/test_app.py::test_ak03_setiap_halaman_memeriksa_peran[staf-prediksi] PASSED [ 30%]
tests/test_app.py::test_ak03_setiap_halaman_memeriksa_peran[staf-dashboard] PASSED [ 32%]
tests/test_app.py::test_ak03_setiap_halaman_memeriksa_peran[manajer-input_penjualan] PASSED [ 34%]
tests/test_app.py::test_ak03_setiap_halaman_memeriksa_peran[manajer-rencana_produksi] PASSED [ 36%]
tests/test_app.py::test_ak03_setiap_halaman_memeriksa_peran[manajer-varian] PASSED [ 38%]
tests/test_app.py::test_ak03_setiap_halaman_memeriksa_peran[manajer-prediksi] PASSED [ 40%]
tests/test_app.py::test_ak03_setiap_halaman_memeriksa_peran[manajer-dashboard] PASSED [ 42%]
tests/test_auth.py::test_ak01_login_berhasil_mengembalikan_pengguna_tanpa_hash PASSED [ 44%]
tests/test_auth.py::test_ak02_lima_gagal_dalam_15_menit_lalu_percobaan_berikutnya_ditolak PASSED [ 46%]
tests/test_auth.py::test_ak02_batas_login_tersimpan_di_tabel_bukan_sesi PASSED [ 48%]
tests/test_auth.py::test_ak02_blokir_berakhir_setelah_15_menit PASSED    [ 50%]
tests/test_auth.py::test_ak02_username_lain_tidak_terdampak PASSED       [ 52%]
tests/test_auth.py::test_ak02_username_tidak_terdaftar_juga_dibatasi PASSED [ 54%]
tests/test_auth.py::test_ak02_login_berhasil_sebelum_batas_menghapus_riwayat_gagal PASSED [ 56%]
tests/test_auth.py::test_sec01_password_di_hash_bcrypt_bukan_teks_biasa PASSED [ 58%]
tests/test_auth.py::test_sec02_query_berparameter_menolak_sql_injection[manajer' OR '1'='1] PASSED [ 60%]
tests/test_auth.py::test_sec02_query_berparameter_menolak_sql_injection[manajer' --] PASSED [ 62%]
tests/test_auth.py::test_sec02_query_berparameter_menolak_sql_injection[' OR 1=1 --] PASSED [ 64%]
tests/test_auth.py::test_sec02_query_berparameter_menolak_sql_injection[" OR "1"="1] PASSED [ 66%]
tests/test_auth.py::test_sec03_password_demo_dari_env_tidak_ditulis_di_kode PASSED [ 68%]
tests/test_db.py::test_prd16_semua_tabel_terbentuk PASSED                [ 70%]
tests/test_db.py::test_init_db_dua_kali_tidak_gagal PASSED               [ 72%]
tests/test_db.py::test_prd16_foreign_key_aktif_dan_menolak_relasi_salah PASSED [ 74%]
tests/test_db.py::test_prd16_username_unik_ditolak PASSED                [ 76%]
tests/test_db.py::test_prd16_login_attempts_unik_per_jendela PASSED      [ 78%]
tests/test_db.py::test_vr02_nama_varian_unik_tanpa_beda_huruf_besar_kecil PASSED [ 80%]
tests/test_db.py::test_pj03_satu_catatan_per_varian_per_tanggal PASSED   [ 82%]
tests/test_db.py::test_prd16_rencana_unik_per_varian_tanggal PASSED      [ 84%]
tests/test_db.py::test_vr02_harga_harus_lebih_dari_nol PASSED            [ 86%]
tests/test_db.py::test_pj04_stok_habis_maka_sisa_harus_nol PASSED        [ 88%]
tests/test_db.py::test_pj02_terjual_dan_sisa_tidak_boleh_negatif PASSED  [ 90%]
tests/test_seed.py::test_prd11_seed_menghasilkan_8_varian_180_hari PASSED [ 92%]
tests/test_seed.py::test_prd11_seed_ulang_tidak_menggandakan_data PASSED [ 94%]
tests/test_seed.py::test_prd11_seed_acak_tetap_menghasilkan_data_sama PASSED [ 96%]
tests/test_seed.py::test_sec03_seed_tanpa_password_env_ditolak[DEMO_MANAGER_PASSWORD] PASSED [ 98%]
tests/test_seed.py::test_sec03_seed_tanpa_password_env_ditolak[DEMO_STAFF_PASSWORD] PASSED [100%]

============================= 50 passed in 31.10s =============================
```

### Langkah coba manual
1. Pastikan `.env` lokal berisi `DEMO_MANAGER_PASSWORD` dan `DEMO_STAFF_PASSWORD`, lalu jalankan `python scripts/seed.py` bila database belum berisi akun demo.
2. Jalankan `.\.venv\Scripts\streamlit run app.py`, buka alamat lokal yang ditampilkan Streamlit.
3. Sebelum login, pastikan hanya layar Masuk yang tampil dan sidebar navigasi belum ada.
4. Coba password salah: harus muncul "Username atau password tidak cocok." Lakukan 5 kali; percobaan berikutnya walau password benar harus menampilkan "Terlalu banyak percobaan. Coba lagi dalam 15 menit." Tunggu 15 menit sejak kegagalan pertama untuk bisa mencoba lagi.
5. Login sebagai `staf` dengan password dari `.env`: sidebar hanya memuat Input penjualan dan Rencana produksi.
6. Klik Keluar: kembali ke layar Masuk dan sesi hilang.
7. Login sebagai `manajer`: sidebar memuat Input penjualan, Rencana produksi, Varian, Prediksi, dan Dashboard; kelima layar dapat dibuka dan menampilkan keterangan tahap berikutnya.

### Usulan pesan commit
```text
feat: tambah login, batas percobaan, peran, dan navigasi Tahap 3
```

## 2026-12-23 — Tahap 4: Layar Varian dan Input penjualan

### Prompt
"Kerjakan hanya Tahap 4: layar Varian dan Input penjualan sesuai PRD bagian 6, 7, dan 12. Penuhi VR-01 sampai VR-04, PJ-01 sampai PJ-06, dan SEC-05 (hanya CSV, maksimal 2 MB). Validasi ada di core/sales.py supaya bisa diuji tanpa antarmuka. Perubahan data lama lewat ubah, bukan baris baru. Sediakan contoh CSV berisi baris benar dan salah. Uji, termasuk angka negatif, pecahan, tanggal masa depan, dan data ganda. Catat di LOG_AGENT.md, usulkan commit, lalu berhenti."

### File yang dibuat/diubah
- `core/sales.py` — pengelolaan varian (`daftar_varian`, `tambah_varian`, `ubah_varian`, `nonaktifkan_varian`), validasi dan penyimpanan penjualan (`save_sales`, `ubah_penjualan`, `ambil_penjualan_tanggal`), validasi CSV (`validasi_csv`), konstanta batas 2 MB.
- `pages_app/varian.py` — layar Varian: daftar, tambah, ubah, nonaktifkan (khusus manajer).
- `pages_app/input_penjualan.py` — layar Input penjualan: tabel manual per tanggal (baris lama berstatus Ubah, baris baru berstatus Baru), unggah CSV dengan pratinjau jumlah valid/tidak valid, alasan per baris, dan tombol simpan baris valid.
- `data/contoh_penjualan.csv` — contoh CSV berisi 3 baris benar dan 8 baris salah.
- `tests/test_sales.py` — uji tanpa antarmuka untuk VR-01 s.d. VR-04, PJ-01 s.d. PJ-06, SEC-05, dan isi contoh CSV.
- `tests/test_pages_tahap4.py` — uji AppTest layar Varian dan Input penjualan.
- `tests/test_app.py` — uji peran tiap halaman kini memakai database sementara agar tidak bergantung pada database lokal.
- `LOG_AGENT.md` — catatan ini.

### Aturan yang diterapkan
- VR-01/VR-02: manajer dapat menambah dan mengubah nama/harga varian; nama kosong ditolak, harga harus bilangan bulat > 0, nama unik tanpa membedakan huruf besar/kecil (dijaga juga oleh constraint database).
- VR-03/VR-04: nonaktifkan hanya mengubah `aktif = 0` (tidak ada penghapusan); varian nonaktif tidak muncul di tabel input manual dan ditolak di `save_sales()` maupun `validasi_csv()`.
- PJ-01/PJ-02: tanggal wajib `YYYY-MM-DD` dan tidak boleh setelah hari ini; `terjual` dan `sisa` harus bilangan bulat >= 0; pecahan seperti `1.5`, teks bukan angka, dan angka negatif ditolak dengan alasan per baris.
- PJ-03: `save_sales()` menolak `(product_id, tanggal)` yang sudah ada atau ganda dalam satu batch dengan pesan persis "Data varian ini pada tanggal tersebut sudah ada."; perubahan data lama memakai `ubah_penjualan()` yang menjalankan `UPDATE` berdasarkan id sehingga jumlah baris tidak bertambah.
- PJ-04: `stok_habis = 1` mewajibkan `sisa = 0`; flag hanya 0/1.
- PJ-05/PJ-06: CSV divalidasi per baris; baris salah tidak disimpan dan ditampilkan nomor baris, varian, serta alasannya; jumlah baris valid dan tidak valid ditampilkan sebelum tombol simpan. Kolom yang kurang disebut namanya.
- SEC-05: file wajib berekstensi `.csv` dan ukuran maksimal 2 MB (`2 * 1024 * 1024` byte), diperiksa di `validasi_csv()` sehingga dapat diuji tanpa antarmuka.

### Isi contoh CSV (`data/contoh_penjualan.csv`)
Dengan `hari_ini = 2026-12-23` dan 8 varian aktif hasil seed:
- Baris valid: 2 (Alcapone, promo), 3 (Coklat Keju, stok habis sisa 0), 7 (Blueberry, libur).
- Baris tidak valid: 4 (terjual negatif), 5 (sisa pecahan 1.5), 6 (stok habis tetapi sisa 4), 8 (tanggal 2099-12-31 di masa depan), 9 (promo 2), 10 (Alcapone ganda pada tanggal yang sama), 11 (varian Donat Hantu tidak ada), 12 (sisa negatif).
- Tanggal 2026-06-25 dipilih karena berada sebelum rentang data seed (26 Juni–22 Desember 2026), sehingga baris valid contoh tidak langsung dianggap ganda di database lokal.

### Masalah dan perbaikan
1. Tidak ada uji Tahap 4 yang gagal pada eksekusi pertama.
2. Uji peran halaman di `tests/test_app.py` disesuaikan agar halaman yang diizinkan membaca database sementara; sebelumnya uji tersebut akan membaca database lokal ketika halaman mulai memakai data.

### Hasil pytest (asli)
Perintah: `.\.venv\Scripts\python.exe -m pytest -v`

```text
============================= test session starts =============================
platform win32 -- Python 3.12.10, pytest-9.2.0, pluggy-1.7.0 -- C:\Users\wiguna\Documents\AI Dalam Bisnis UAS\.venv\Scripts\python.exe
cachedir: .pytest_cache
rootdir: C:\Users\wiguna\Documents\AI Dalam Bisnis UAS
plugins: anyio-4.16.0
collecting ... collected 80 items

tests/test_app.py::test_ak01_sebelum_login_hanya_layar_masuk PASSED      [  1%]
tests/test_app.py::test_prd12_login_salah_pesan_persis PASSED            [  2%]
tests/test_app.py::test_ak02_app_menampilkan_pesan_dibatasi_setelah_lima_gagal PASSED [  3%]
tests/test_app.py::test_ak03_staf_hanya_melihat_menu_yang_diizinkan PASSED [  5%]
tests/test_app.py::test_ak03_manajer_mendapat_semua_menu_dan_bisa_membukanya PASSED [  6%]
tests/test_app.py::test_ak04_keluar_menghapus_sesi_dan_kembali_ke_layar_masuk PASSED [  7%]
tests/test_app.py::test_ak03_setiap_halaman_memeriksa_peran[None-input_penjualan] PASSED [  8%]
tests/test_app.py::test_ak03_setiap_halaman_memeriksa_peran[None-rencana_produksi] PASSED [ 10%]
tests/test_app.py::test_ak03_setiap_halaman_memeriksa_peran[None-varian] PASSED [ 11%]
tests/test_app.py::test_ak03_setiap_halaman_memeriksa_peran[None-prediksi] PASSED [ 12%]
tests/test_app.py::test_ak03_setiap_halaman_memeriksa_peran[None-dashboard] PASSED [ 13%]
tests/test_app.py::test_ak03_setiap_halaman_memeriksa_peran[staf-input_penjualan] PASSED [ 15%]
tests/test_app.py::test_ak03_setiap_halaman_memeriksa_peran[staf-rencana_produksi] PASSED [ 16%]
tests/test_app.py::test_ak03_setiap_halaman_memeriksa_peran[staf-varian] PASSED [ 17%]
tests/test_app.py::test_ak03_setiap_halaman_memeriksa_peran[staf-prediksi] PASSED [ 18%]
tests/test_app.py::test_ak03_setiap_halaman_memeriksa_peran[staf-dashboard] PASSED [ 20%]
tests/test_app.py::test_ak03_setiap_halaman_memeriksa_peran[manajer-input_penjualan] PASSED [ 21%]
tests/test_app.py::test_ak03_setiap_halaman_memeriksa_peran[manajer-rencana_produksi] PASSED [ 22%]
tests/test_app.py::test_ak03_setiap_halaman_memeriksa_peran[manajer-varian] PASSED [ 23%]
tests/test_app.py::test_ak03_setiap_halaman_memeriksa_peran[manajer-prediksi] PASSED [ 25%]
tests/test_app.py::test_ak03_setiap_halaman_memeriksa_peran[manajer-dashboard] PASSED [ 26%]
tests/test_auth.py::test_ak01_login_berhasil_mengembalikan_pengguna_tanpa_hash PASSED [ 27%]
tests/test_auth.py::test_ak02_lima_gagal_dalam_15_menit_lalu_percobaan_berikutnya_ditolak PASSED [ 28%]
tests/test_auth.py::test_ak02_batas_login_tersimpan_di_tabel_bukan_sesi PASSED [ 30%]
tests/test_auth.py::test_ak02_blokir_berakhir_setelah_15_menit PASSED    [ 31%]
tests/test_auth.py::test_ak02_username_lain_tidak_terdampak PASSED       [ 32%]
tests/test_auth.py::test_ak02_username_tidak_terdaftar_juga_dibatasi PASSED [ 33%]
tests/test_auth.py::test_ak02_login_berhasil_sebelum_batas_menghapus_riwayat_gagal PASSED [ 35%]
tests/test_auth.py::test_sec01_password_di_hash_bcrypt_bukan_teks_biasa PASSED [ 36%]
tests/test_auth.py::test_sec02_query_berparameter_menolak_sql_injection[manajer' OR '1'='1] PASSED [ 37%]
tests/test_auth.py::test_sec02_query_berparameter_menolak_sql_injection[manajer' --] PASSED [ 38%]
tests/test_auth.py::test_sec02_query_berparameter_menolak_sql_injection[' OR 1=1 --] PASSED [ 40%]
tests/test_auth.py::test_sec02_query_berparameter_menolak_sql_injection[" OR "1"="1] PASSED [ 41%]
tests/test_auth.py::test_sec03_password_demo_dari_env_tidak_ditulis_di_kode PASSED [ 42%]
tests/test_db.py::test_prd16_semua_tabel_terbentuk PASSED                [ 43%]
tests/test_db.py::test_init_db_dua_kali_tidak_gagal PASSED               [ 45%]
tests/test_db.py::test_prd16_foreign_key_aktif_dan_menolak_relasi_salah PASSED [ 46%]
tests/test_db.py::test_prd16_username_unik_ditolak PASSED                [ 47%]
tests/test_db.py::test_prd16_login_attempts_unik_per_jendela PASSED      [ 48%]
tests/test_db.py::test_vr02_nama_varian_unik_tanpa_beda_huruf_besar_kecil PASSED [ 50%]
tests/test_db.py::test_pj03_satu_catatan_per_varian_per_tanggal PASSED   [ 51%]
tests/test_db.py::test_prd16_rencana_unik_per_varian_tanggal PASSED      [ 52%]
tests/test_db.py::test_vr02_harga_harus_lebih_dari_nol PASSED            [ 53%]
tests/test_db.py::test_pj04_stok_habis_maka_sisa_harus_nol PASSED        [ 55%]
tests/test_db.py::test_pj02_terjual_dan_sisa_tidak_boleh_negatif PASSED  [ 56%]
tests/test_pages_tahap4.py::test_vr01_vr02_vr03_layar_varian_tambah_ubah_nonaktifkan PASSED [ 57%]
tests/test_pages_tahap4.py::test_pj03_layar_input_simpan_lalu_ubah_tanpa_baris_baru PASSED [ 58%]
tests/test_pages_tahap4.py::test_pj05_pj06_layar_csv_menampilkan_jumlah_lalu_menyimpan_valid PASSED [ 60%]
tests/test_sales.py::test_vr01_manajer_menambah_dan_mengubah_varian PASSED [ 61%]
tests/test_sales.py::test_vr02_nama_unik_tanpa_beda_huruf_dan_harga_positif PASSED [ 62%]
tests/test_sales.py::test_vr03_varian_dinonaktifkan_bukan_dihapus PASSED [ 63%]
tests/test_sales.py::test_vr04_varian_nonaktif_tidak_dipakai_input_baru PASSED [ 65%]
tests/test_sales.py::test_pj01_pj02_simpan_data_valid_dan_tanggal_hari_ini_diterima PASSED [ 66%]
tests/test_sales.py::test_pj02_input_tidak_valid_ditolak[perubahan0-Terjual harus bilangan bulat >= 0.] PASSED [ 67%]
tests/test_sales.py::test_pj02_input_tidak_valid_ditolak[perubahan1-Sisa harus bilangan bulat >= 0.] PASSED [ 68%]
tests/test_sales.py::test_pj02_input_tidak_valid_ditolak[perubahan2-Terjual harus bilangan bulat >= 0.] PASSED [ 70%]
tests/test_sales.py::test_pj02_input_tidak_valid_ditolak[perubahan3-Sisa harus bilangan bulat >= 0.] PASSED [ 71%]
tests/test_sales.py::test_pj02_input_tidak_valid_ditolak[perubahan4-Terjual harus bilangan bulat >= 0.] PASSED [ 72%]
tests/test_sales.py::test_pj02_input_tidak_valid_ditolak[perubahan5-Sisa harus bilangan bulat >= 0.] PASSED [ 73%]
tests/test_sales.py::test_pj02_input_tidak_valid_ditolak[perubahan6-Terjual harus bilangan bulat >= 0.] PASSED [ 75%]
tests/test_sales.py::test_pj02_input_tidak_valid_ditolak[perubahan7-Sisa harus bilangan bulat >= 0.] PASSED [ 76%]
tests/test_sales.py::test_pj02_input_tidak_valid_ditolak[perubahan8-Tanggal tidak boleh di masa depan.] PASSED [ 77%]
tests/test_sales.py::test_pj02_input_tidak_valid_ditolak[perubahan9-Tanggal harus berformat YYYY-MM-DD.] PASSED [ 78%]
tests/test_sales.py::test_pj02_input_tidak_valid_ditolak[perubahan10-Tanggal tidak valid.] PASSED [ 80%]
tests/test_sales.py::test_pj02_input_tidak_valid_ditolak[perubahan11-Stok habis harus 0 atau 1.] PASSED [ 81%]
tests/test_sales.py::test_pj02_input_tidak_valid_ditolak[perubahan12-Promo harus 0 atau 1.] PASSED [ 82%]
tests/test_sales.py::test_pj02_input_tidak_valid_ditolak[perubahan13-Libur harus 0 atau 1.] PASSED [ 83%]
tests/test_sales.py::test_pj02_input_tidak_valid_ditolak[perubahan14-Varian tidak ditemukan.] PASSED [ 85%]
tests/test_sales.py::test_pj04_stok_habis_sisa_harus_nol PASSED          [ 86%]
tests/test_sales.py::test_pj03_satu_catatan_per_varian_tanggal_dan_ubah_bukan_baris_baru PASSED [ 87%]
tests/test_sales.py::test_pj03_data_ganda_dalam_satu_batch_ditolak PASSED [ 88%]
tests/test_sales.py::test_pj05_pj06_csv_memisahkan_baris_valid_dan_tidak_valid PASSED [ 90%]
tests/test_sales.py::test_pj05_csv_kolom_tidak_lengkap_menyebut_kolom PASSED [ 91%]
tests/test_sales.py::test_sec05_hanya_csv_dan_maksimal_2mb PASSED        [ 92%]
tests/test_sales.py::test_contoh_csv_berisi_baris_benar_dan_salah PASSED  [ 93%]
tests/test_seed.py::test_prd11_seed_menghasilkan_8_varian_180_hari PASSED [ 95%]
tests/test_seed.py::test_prd11_seed_ulang_tidak_menggandakan_data PASSED  [ 96%]
tests/test_seed.py::test_prd11_seed_acak_tetap_menghasilkan_data_sama PASSED [ 97%]
tests/test_seed.py::test_sec03_seed_tanpa_password_env_ditolak[DEMO_MANAGER_PASSWORD] PASSED [ 98%]
tests/test_seed.py::test_sec03_seed_tanpa_password_env_ditolak[DEMO_STAFF_PASSWORD] PASSED [100%]

============================= 80 passed in 34.75s =============================
```

### Usulan pesan commit
```text
feat: tambah layar varian, input penjualan, validasi, dan contoh CSV Tahap 4
```

## 2026-12-23 — Tahap 5: Model prediksi dan layar Prediksi

### Prompt
"Kerjakan hanya Tahap 5: core/model.py dan layar Prediksi sesuai PRD bagian 8. Pakai RandomForestRegressor(random_state=42) dengan fitur persis seperti PRD. Fitur hanya dari data sebelum tanggal target. Data uji adalah 30 hari terakhir, dibagi menurut waktu. Simpan MAE model dan baseline setiap pelatihan. Penuhi AI-01 sampai AI-06 dan ukur waktu prediksi untuk NF-01. Tombol Setujui dikerjakan di Tahap 6. Buat uji kebocoran data: mengubah data pada atau setelah tanggal target tidak boleh mengubah hasil prediksi. Laporkan MAE asli; jika model kalah dari baseline, tampilkan apa adanya dan jangan mengubah data agar hasilnya terlihat bagus. Catat di LOG_AGENT.md, usulkan commit, lalu berhenti."

### File yang dibuat/diubah
- `core/model.py` — fitur, `train_model()`, `predict()`, peringatan H-1, penyimpanan `model_runs` dan `predictions`.
- `pages_app/prediksi.py` — layar Prediksi manajer: tanggal target, promo, libur, tombol Prediksi, hasil per varian, MAE model vs baseline, peringatan, waktu prediksi. Tombol Setujui belum dibuat (Tahap 6).
- `requirements.txt` — `scikit-learn` dikunci ke `1.6.1` karena versi 1.10.0 gagal memuat DLL di lingkungan ini akibat kebijakan Application Control Windows.
- `tests/test_model.py` — uji AI-01 s.d. AI-06, kebocoran data, NF-01, dan data sintetis.
- `tests/test_pages_tahap5.py` — uji AppTest layar Prediksi dan tampilan model yang lebih buruk dari baseline.
- `LOG_AGENT.md` — catatan ini.

### Model dan fitur yang diterapkan
- Algoritma: `RandomForestRegressor(random_state=42)` dengan parameter lain bawaan; tidak ada tuning untuk mempercantik hasil.
- Fitur (13 kolom, urutan tetap `FITUR`): `varian` (dikodekan sebagai id varian), `hari` (0 Senin–6 Minggu), `bulan` (1–12), `promo`, `libur`, `lag_1` s.d. `lag_7` (terjual 1–7 hari sebelum tanggal baris), dan `rata4minggu` (rata-rata terjual pada hari yang sama 4 minggu sebelumnya: H-7, H-14, H-21, H-28).
- Hanya penjualan varian aktif dengan `tanggal < tanggal_target` yang diambil; baris fitur hanya dibuat bila seluruh tanggal H-1 s.d. H-7 dan H-7, H-14, H-21, H-28 tersedia.
- 28 hari pertama menjadi pembentuk fitur. Dari 180 hari: 152 tanggal berfitur; 30 tanggal terakhir menjadi data uji dan sisanya data latih. Untuk 8 varian: 976 baris latih, 240 baris uji (122 hari latih dan 30 hari uji per varian).
- Baseline: rata-rata terjual hari yang sama 4 minggu sebelumnya (`rata4minggu`). MAE model dan baseline dihitung dengan `mean_absolute_error` pada data uji dan disimpan ke `model_runs` setiap pelatihan berhasil.
- `predict()` melatih model dari data sebelum tanggal target lalu menyimpan satu baris `model_runs` dan baris `predictions`. Varian dengan riwayat < 28 hari memakai rata-rata terjual yang tersedia berlabel "data belum cukup" dengan `run_id` NULL. Varian tanpa riwayat tidak diberi angka, berlabel "Belum ada riwayat; isi manual." dan tidak disimpan ke `predictions` (untuk input manual Tahap 6). Semua angka prediksi dijaga >= 0.
- AI-06: `predict()` memeriksa apakah semua varian aktif memiliki data pada H-1; bila tidak, hasil berisi peringatan "Data hari sebelumnya belum diisi."
- Bila model tidak dapat membentuk fitur untuk tanggal target karena lag kalender belum lengkap (misalnya target besok tetapi data hari ini belum diisi), varian memakai rata-rata tersedia berlabel "data belum cukup" disertai peringatan H-1. Tanggal target default layar adalah hari ini karena data seed berakhir kemarin (H+1).

### Hasil model asli pada data seed (180 hari, target 2026-12-23)
Dijalankan pada database sementara berisi data seed:
```text
target=2026-12-23 MAE_model=3.444208 MAE_baseline=5.686458 waktu=0.7340s latih=976 uji=240 peringatan=None
  label: ['Model RandomForest']
target=2026-12-24 MAE_model=3.444208 MAE_baseline=5.686458 waktu=0.6668s latih=976 uji=240 peringatan='Data hari sebelumnya belum diisi.'
  label: ['data belum cukup']
```
- MAE dilaporkan apa adanya: model 3,444208 dan baseline 5,686458 pada data uji 30 hari terakhir. Tidak ada data yang diubah untuk memperbaiki angka.
- NF-01: prediksi 8 varian (termasuk pelatihan) selesai sekitar 0,67–0,73 detik, di bawah target 5 detik.
- Uji kebocoran AI-04: mengubah data pada dan setelah tanggal target (termasuk menambah data 8888) tidak mengubah prediksi, MAE, maupun jumlah baris latih/uji.

### Masalah dan perbaikan
1. `scikit-learn 1.10.0` (versi terbaru hasil `pip install`) gagal diimpor karena DLL `_radius_neighbors_classmode` dan `_target_encoder_fast` diblokir kebijakan Application Control Windows. Diperbaiki dengan memasang `scikit-learn==1.6.1` di `.venv` dan mengunci versi di `requirements.txt`; impor dan pelatihan berhasil.
2. Uji AI-04 awalnya gagal karena kesalahan uji: salinan database dibuat sebelum prediksi pertama sehingga `run_id` kedua database sama-sama 1. Uji diperbaiki dengan menyalin database setelah prediksi pertama; kode model tidak berubah dan uji lulus.

### Hasil pytest (asli)
Perintah: `.\.venv\Scripts\python.exe -m pytest -v`

```text
============================= test session starts =============================
platform win32 -- Python 3.12.10, pytest-9.2.0, pluggy-1.7.0 -- C:\Users\wiguna\Documents\AI Dalam Bisnis UAS\.venv\Scripts\python.exe
cachedir: .pytest_cache
rootdir: C:\Users\wiguna\Documents\AI Dalam Bisnis UAS
plugins: anyio-4.16.0
collecting ... collected 88 items

tests/test_app.py::test_ak01_sebelum_login_hanya_layar_masuk PASSED      [  1%]
tests/test_app.py::test_prd12_login_salah_pesan_persis PASSED            [  2%]
tests/test_app.py::test_ak02_app_menampilkan_pesan_dibatasi_setelah_lima_gagal PASSED [  3%]
tests/test_app.py::test_ak03_staf_hanya_melihat_menu_yang_diizinkan PASSED [  4%]
tests/test_app.py::test_ak03_manajer_mendapat_semua_menu_dan_bisa_membukanya PASSED [  5%]
tests/test_app.py::test_ak04_keluar_menghapus_sesi_dan_kembali_ke_layar_masuk PASSED [  6%]
tests/test_app.py::test_ak03_setiap_halaman_memeriksa_peran[None-input_penjualan] PASSED [  7%]
tests/test_app.py::test_ak03_setiap_halaman_memeriksa_peran[None-rencana_produksi] PASSED [  9%]
tests/test_app.py::test_ak03_setiap_halaman_memeriksa_peran[None-varian] PASSED [ 10%]
tests/test_app.py::test_ak03_setiap_halaman_memeriksa_peran[None-prediksi] PASSED [ 11%]
tests/test_app.py::test_ak03_setiap_halaman_memeriksa_peran[None-dashboard] PASSED [ 12%]
tests/test_app.py::test_ak03_setiap_halaman_memeriksa_peran[staf-input_penjualan] PASSED [ 13%]
tests/test_app.py::test_ak03_setiap_halaman_memeriksa_peran[staf-rencana_produksi] PASSED [ 14%]
tests/test_app.py::test_ak03_setiap_halaman_memeriksa_peran[staf-varian] PASSED [ 15%]
tests/test_app.py::test_ak03_setiap_halaman_memeriksa_peran[staf-prediksi] PASSED [ 17%]
tests/test_app.py::test_ak03_setiap_halaman_memeriksa_peran[staf-dashboard] PASSED [ 18%]
tests/test_app.py::test_ak03_setiap_halaman_memeriksa_peran[manajer-input_penjualan] PASSED [ 19%]
tests/test_app.py::test_ak03_setiap_halaman_memeriksa_peran[manajer-rencana_produksi] PASSED [ 20%]
tests/test_app.py::test_ak03_setiap_halaman_memeriksa_peran[manajer-varian] PASSED [ 21%]
tests/test_app.py::test_ak03_setiap_halaman_memeriksa_peran[manajer-prediksi] PASSED [ 22%]
tests/test_app.py::test_ak03_setiap_halaman_memeriksa_peran[manajer-dashboard] PASSED [ 23%]
tests/test_auth.py::test_ak01_login_berhasil_mengembalikan_pengguna_tanpa_hash PASSED [ 25%]
tests/test_auth.py::test_ak02_lima_gagal_dalam_15_menit_lalu_percobaan_berikutnya_ditolak PASSED [ 26%]
tests/test_auth.py::test_ak02_batas_login_tersimpan_di_tabel_bukan_sesi PASSED [ 27%]
tests/test_auth.py::test_ak02_blokir_berakhir_setelah_15_menit PASSED    [ 28%]
tests/test_auth.py::test_ak02_username_lain_tidak_terdampak PASSED       [ 29%]
tests/test_auth.py::test_ak02_username_tidak_terdaftar_juga_dibatasi PASSED [ 30%]
tests/test_auth.py::test_ak02_login_berhasil_sebelum_batas_menghapus_riwayat_gagal PASSED [ 31%]
tests/test_auth.py::test_sec01_password_di_hash_bcrypt_bukan_teks_biasa PASSED [ 32%]
tests/test_auth.py::test_sec02_query_berparameter_menolak_sql_injection[manajer' OR '1'='1] PASSED [ 34%]
tests/test_auth.py::test_sec02_query_berparameter_menolak_sql_injection[manajer' --] PASSED [ 35%]
tests/test_auth.py::test_sec02_query_berparameter_menolak_sql_injection[' OR 1=1 --] PASSED [ 36%]
tests/test_auth.py::test_sec02_query_berparameter_menolak_sql_injection[" OR "1"="1] PASSED [ 37%]
tests/test_auth.py::test_sec03_password_demo_dari_env_tidak_ditulis_di_kode PASSED [ 38%]
tests/test_db.py::test_prd16_semua_tabel_terbentuk PASSED                [ 39%]
tests/test_db.py::test_init_db_dua_kali_tidak_gagal PASSED               [ 40%]
tests/test_db.py::test_prd16_foreign_key_aktif_dan_menolak_relasi_salah PASSED [ 42%]
tests/test_db.py::test_prd16_username_unik_ditolak PASSED                [ 43%]
tests/test_db.py::test_prd16_login_attempts_unik_per_jendela PASSED      [ 44%]
tests/test_db.py::test_vr02_nama_varian_unik_tanpa_beda_huruf_besar_kecil PASSED [ 45%]
tests/test_db.py::test_pj03_satu_catatan_per_varian_per_tanggal PASSED   [ 46%]
tests/test_db.py::test_prd16_rencana_unik_per_varian_tanggal PASSED      [ 47%]
tests/test_db.py::test_vr02_harga_harus_lebih_dari_nol PASSED            [ 48%]
tests/test_db.py::test_pj04_stok_habis_maka_sisa_harus_nol PASSED        [ 50%]
tests/test_db.py::test_pj02_terjual_dan_sisa_tidak_boleh_negatif PASSED  [ 51%]
tests/test_model.py::test_ai01_model_dilatih_dari_data_tersimpan_dengan_randomforest_42 PASSED [ 52%]
tests/test_model.py::test_ai05_mae_model_dan_baseline_disimpan_setiap_pelatihan PASSED [ 53%]
tests/test_model.py::test_ai02_nf01_prediksi_8_varian_non_negatif_dan_di_bawah_5_detik PASSED [ 54%]
tests/test_model.py::test_ai03_riwayat_kurang_28_hari_rata_rata_dan_tanpa_riwayat_manual PASSED [ 55%]
tests/test_model.py::test_ai04_data_pada_atau_setelah_tanggal_target_tidak_mempengaruhi_prediksi PASSED [ 56%]
tests/test_model.py::test_ai06_peringatan_bila_data_hari_sebelumnya_belum_diisi PASSED [ 57%]
tests/test_pages_tahap4.py::test_vr01_vr02_vr03_layar_varian_tambah_ubah_nonaktifkan PASSED [ 59%]
tests/test_pages_tahap4.py::test_pj03_layar_input_simpan_lalu_ubah_tanpa_baris_baru PASSED [ 60%]
tests/test_pages_tahap4.py::test_pj05_pj06_layar_csv_menampilkan_jumlah_lalu_menyimpan_valid PASSED [ 61%]
tests/test_pages_tahap5.py::test_ai01_ai02_ai06_layar_prediksi_menampilkan_hasil_dan_peringatan PASSED [ 62%]
tests/test_pages_tahap5.py::test_prd8_model_lebih_buruk_ditampilkan_apa_adanya PASSED [ 63%]
tests/test_sales.py::test_vr01_manajer_menambah_dan_mengubah_varian PASSED [ 64%]
tests/test_sales.py::test_vr02_nama_unik_tanpa_beda_huruf_dan_harga_positif PASSED [ 65%]
tests/test_sales.py::test_vr03_varian_dinonaktifkan_bukan_dihapus PASSED [ 67%]
tests/test_sales.py::test_vr04_varian_nonaktif_tidak_dipakai_input_baru PASSED [ 68%]
tests/test_sales.py::test_pj01_pj02_simpan_data_valid_dan_tanggal_hari_ini_diterima PASSED [ 69%]
tests/test_sales.py::test_pj02_input_tidak_valid_ditolak[perubahan0-Terjual harus bilangan bulat >= 0.] PASSED [ 70%]
tests/test_sales.py::test_pj02_input_tidak_valid_ditolak[perubahan1-Sisa harus bilangan bulat >= 0.] PASSED [ 71%]
tests/test_sales.py::test_pj02_input_tidak_valid_ditolak[perubahan2-Terjual harus bilangan bulat >= 0.] PASSED [ 72%]
tests/test_sales.py::test_pj02_input_tidak_valid_ditolak[perubahan3-Sisa harus bilangan bulat >= 0.] PASSED [ 73%]
tests/test_sales.py::test_pj02_input_tidak_valid_ditolak[perubahan4-Terjual harus bilangan bulat >= 0.] PASSED [ 75%]
tests/test_sales.py::test_pj02_input_tidak_valid_ditolak[perubahan5-Sisa harus bilangan bulat >= 0.] PASSED [ 76%]
tests/test_sales.py::test_pj02_input_tidak_valid_ditolak[perubahan6-Terjual harus bilangan bulat >= 0.] PASSED [ 77%]
tests/test_sales.py::test_pj02_input_tidak_valid_ditolak[perubahan7-Sisa harus bilangan bulat >= 0.] PASSED [ 78%]
tests/test_sales.py::test_pj02_input_tidak_valid_ditolak[perubahan8-Tanggal tidak boleh di masa depan.] PASSED [ 79%]
tests/test_sales.py::test_pj02_input_tidak_valid_ditolak[perubahan9-Tanggal harus berformat YYYY-MM-DD.] PASSED [ 80%]
tests/test_sales.py::test_pj02_input_tidak_valid_ditolak[perubahan10-Tanggal tidak valid.] PASSED [ 81%]
tests/test_sales.py::test_pj02_input_tidak_valid_ditolak[perubahan11-Stok habis harus 0 atau 1.] PASSED [ 82%]
tests/test_sales.py::test_pj02_input_tidak_valid_ditolak[perubahan12-Promo harus 0 atau 1.] PASSED [ 84%]
tests/test_sales.py::test_pj02_input_tidak_valid_ditolak[perubahan13-Libur harus 0 atau 1.] PASSED [ 85%]
tests/test_sales.py::test_pj02_input_tidak_valid_ditolak[perubahan14-Varian tidak ditemukan.] PASSED [ 86%]
tests/test_sales.py::test_pj04_stok_habis_sisa_harus_nol PASSED          [ 87%]
tests/test_sales.py::test_pj03_satu_catatan_per_varian_tanggal_dan_ubah_bukan_baris_baru PASSED [ 88%]
tests/test_sales.py::test_pj03_data_ganda_dalam_satu_batch_ditolak PASSED [ 89%]
tests/test_sales.py::test_pj05_pj06_csv_memisahkan_baris_valid_dan_tidak_valid PASSED [ 90%]
tests/test_sales.py::test_pj05_csv_kolom_tidak_lengkap_menyebut_kolom PASSED [ 92%]
tests/test_sales.py::test_sec05_hanya_csv_dan_maksimal_2mb PASSED        [ 93%]
tests/test_sales.py::test_contoh_csv_berisi_baris_benar_dan_salah PASSED  [ 94%]
tests/test_seed.py::test_prd11_seed_menghasilkan_8_varian_180_hari PASSED [ 95%]
tests/test_seed.py::test_prd11_seed_ulang_tidak_menggandakan_data PASSED  [ 96%]
tests/test_seed.py::test_prd11_seed_acak_tetap_menghasilkan_data_sama PASSED [ 97%]
tests/test_seed.py::test_sec03_seed_tanpa_password_env_ditolak[DEMO_MANAGER_PASSWORD] PASSED [ 98%]
tests/test_seed.py::test_sec03_seed_tanpa_password_env_ditolak[DEMO_STAFF_PASSWORD] PASSED [100%]

============================= 88 passed in 46.46s =============================
```

### Usulan pesan commit
```text
feat: tambah model prediksi RandomForest dan layar Prediksi Tahap 5
```

## 2026-12-23 — Tahap 6: Rekomendasi, persetujuan, dan layar Rencana produksi

### Prompt
"Kerjakan hanya Tahap 6: core/plans.py, tombol Setujui di layar Prediksi, dan layar Rencana produksi sesuai PRD bagian 9. Rekomendasi = prediksi x 1,05 dibulatkan ke atas (62,4 menjadi 66). Tampilkan prediksi dan rata-rata 4 minggu berdampingan. Penuhi RP-01 sampai RP-06, termasuk isian manual untuk varian tanpa riwayat. Uji terutama RP-03, RP-05, dan RP-06. Catat di LOG_AGENT.md, usulkan commit, lalu berhenti."

### File yang dibuat/diubah
- `core/plans.py` — `hitung_rekomendasi()`, `buat_rencana_draf()`, `approve_plan()`, `setujui_prediksi()`, `batalkan_persetujuan()`, `ambil_rencana_tanggal()`.
- `pages_app/prediksi.py` — tabel hasil menampilkan prediksi, rata-rata 4 minggu, dan rekomendasi berdampingan; formulir tinjau jumlah/alasan dan tombol Setujui; isian manual untuk varian tanpa riwayat.
- `pages_app/rencana_produksi.py` — rencana per tanggal; staf hanya melihat rencana disetujui; manajer melihat draf dan disetujui serta dapat membatalkan persetujuan setelah konfirmasi.
- `core/model.py` — hasil `predict()` menyertakan `rata4minggu` per varian agar dapat ditampilkan berdampingan dengan prediksi.
- `tests/test_plans.py` — uji RP-01 s.d. RP-06 dan isian manual tanpa antarmuka.
- `tests/test_pages_tahap6.py` — uji AppTest tombol Setujui, RP-03, RP-05, RP-06, dan isian manual.
- `LOG_AGENT.md` — catatan ini.

### Aturan yang diterapkan
- RP-01: rekomendasi = prediksi x 1,05 dibulatkan ke atas memakai `Decimal` + `ROUND_CEILING`; contoh 62,4 menjadi 66.
- RP-02: `buat_rencana_draf()` menyimpan rencana baru dengan status `draf`, `jumlah_disetujui`/`approved_by`/`approved_at` NULL. Draf yang sudah ada diperbarui; rencana berstatus `disetujui` tidak ditimpa.
- RP-03: bila jumlah yang disetujui berbeda dari rekomendasi, alasan wajib diisi. Tanpa alasan, `approve_plan()` dan `setujui_prediksi()` menolak dengan pesan "Alasan perubahan jumlah wajib diisi." Pada `setujui_prediksi()`, satu baris salah membatalkan seluruh penyimpanan (tidak ada persetujuan sebagian).
- RP-04: persetujuan mengisi `approved_by` dengan id manajer dan `approved_at` dengan waktu lokal `YYYY-MM-DD HH:MM:SS`. Hanya peran manajer yang boleh menyetujui atau membatalkan (dijaga di halaman dan di `core/plans.py`).
- RP-05: prediksi ulang lalu klik Setujui tidak mengubah baris `production_plans` yang sudah `disetujui` (jumlah, alasan, `prediction_id`, `approved_by`, `approved_at` tetap); baris tersebut dihitung sebagai `dilewati`. Pembatalan persetujuan wajib dikonfirmasi dan mengembalikan status ke `draf` serta mengosongkan `approved_by`/`approved_at`.
- RP-06: layar Rencana produksi memanggil `ambil_rencana_tanggal(..., hanya_disetujui=True)` untuk staf, sehingga draf tidak tampil dan tidak ada tombol pembatalan. Manajer dapat melihat draf dan disetujui.
- Isian manual: varian tanpa riwayat tidak punya angka prediksi; jumlah manual wajib diisi. Rencana manual memakai `prediction_id = NULL`, `rekomendasi = jumlah manual`, dan alasan default "Diisi manual (tanpa riwayat)." Jumlah manual pecahan, negatif, atau kosong ditolak.
- Tampilan Prediksi: kolom Prediksi terjual, Rata-rata 4 minggu, dan Rekomendasi tampil berdampingan pada tabel hasil; formulir Setujui menampilkan jumlah default sesuai rekomendasi dan kolom alasan perubahan.

### Masalah dan perbaikan
1. Tidak ada uji Tahap 6 yang gagal pada eksekusi pertama.
2. Validasi string jumlah di `_ke_jumlah()` diperketat dengan regex `[+-]?\d+` agar input seperti `"--5"` tidak menimbulkan pesan error internal.

### Hasil pytest (asli)
Perintah: `.\.venv\Scripts\python.exe -m pytest -v`

```text
collected 99 items
tests/test_pages_tahap6.py::test_setujui_di_layar_prediksi_membuat_rencana_disetujui PASSED
tests/test_pages_tahap6.py::test_rp03_layar_prediksi_menolak_ubah_jumlah_tanpa_alasan PASSED
tests/test_pages_tahap6.py::test_rp05_rp06_layar_rencana_produksi_staf_dan_manajer PASSED
tests/test_pages_tahap6.py::test_isian_manual_varian_tanpa_riwayat_di_layar_prediksi PASSED
tests/test_plans.py::test_rp01_rekomendasi_prediksi_kali_1_05_dibulatkan_ke_atas PASSED
tests/test_plans.py::test_rp02_rp04_draf_lalu_disetujui_mencatat_siapa_dan_kapan PASSED
tests/test_plans.py::test_rp03_ubah_jumlah_tanpa_alasan_ditolak PASSED
tests/test_plans.py::test_rp05_rencana_disetujui_tidak_tertimpa_dan_pembatalan_dikonfirmasi PASSED
tests/test_plans.py::test_rp06_hanya_rencana_disetujui_yang_dikembalikan_untuk_staf PASSED
tests/test_plans.py::test_isian_manual_untuk_varian_tanpa_riwayat PASSED
tests/test_plans.py::test_rata_rata_4_minggu_hasil_prediksi_berdampingan_dengan_prediksi PASSED
...
============================= 99 passed in 49.42s =============================
```

### Usulan pesan commit
```text
feat: tambah rekomendasi, persetujuan, dan layar Rencana produksi Tahap 6
```

## 2026-12-23 — Tahap 7: Layar Dashboard dan data demo prediksi historis

### Prompt
1. "Kerjakan hanya Tahap 7: layar Dashboard khusus manajer sesuai PRD bagian 10, DB-01 sampai DB-05, dengan tampilan kosong yang jelas jika belum ada data (bagian 12). Grafik prediksi vs realisasi hanya memakai data yang benar-benar tersimpan. Jika belum ada prediksi untuk tanggal yang sudah lewat, jelaskan pilihannya dan tanyakan saya dulu. Penuhi NF-04 dan NF-05. KPI bagian 18 adalah target, jadi jangan ditampilkan sebagai hasil yang sudah tercapai. Uji perhitungan persentase terbuang, catat di LOG_AGENT.md, usulkan commit, lalu berhenti."
2. Sebelum kode ditulis, dicek bahwa `data/jco_smartbake.db` berisi 1.440 penjualan tetapi 0 `model_runs` dan 0 `predictions`. Diberikan tiga pilihan; pengguna memilih **B**: isi data demo prediksi historis ke database lokal dan beri label data demo/simulasi.

### File yang dibuat/diubah
- `pages_app/dashboard.py` — layar Dashboard manajer dan fungsi data yang dapat diuji tanpa antarmuka: `hitung_persentase_terbuang()`, `ambil_rentang_tanggal()`, `ambil_penjualan_dashboard()`, `ringkasan_penjualan()`, `ringkas_harian()`, `ambil_perbandingan_prediksi()`, `ambil_mae_terakhir()`, `buat_csv_data()`.
- `requirements.txt` — menambah `altair>=5.0` untuk grafik dashboard.
- `tests/test_dashboard.py` — uji DB-01 s.d. DB-05 dan rumus persentase terbuang.
- `tests/test_pages_tahap7.py` — uji AppTest tampilan kosong, filter, ringkasan, grafik, MAE, tabel, dan tombol unduh CSV.
- `LOG_AGENT.md` — catatan ini.
- Database lokal `data/jco_smartbake.db` (tidak di-commit) — diisi data demo prediksi historis.

### Aturan yang diterapkan
- DB-01: filter rentang tanggal ("Dari tanggal", "Sampai tanggal") dan filter varian (termasuk "Semua varian"). Tanggal mulai setelah tanggal akhir ditolak dengan pesan jelas. Filter yang tidak menghasilkan data menampilkan pesan kosong dengan tindakan berikutnya.
- DB-02: total terjual, total sisa, persentase terbuang = `sisa / (terjual + sisa) x 100%` (0% bila penyebut 0), dan jumlah kejadian stok habis (baris dengan `stok_habis = 1`). Tidak ada angka target KPI bagian 18 yang ditampilkan; ada keterangan "Angka di atas dihitung dari data penjualan tersimpan, bukan target KPI."
- DB-03: grafik penjualan harian (total terjual per tanggal) dan grafik prediksi vs realisasi. Grafik prediksi vs realisasi hanya memakai pasangan `predictions` dan `sales` yang tersimpan; prediksi terbaru per `(product_id, tanggal)` dipakai; varian/tanggal tanpa pasangan tidak dihitung. Jika belum ada prediksi pada filter, tampil pesan yang menjelaskan cara mengisinya.
- DB-04: MAE model dan MAE baseline dari baris `model_runs` terakhir ditampilkan berdampingan; bila model lebih buruk daripada baseline, diberi peringatan dan angka ditampilkan apa adanya.
- DB-05: tabel data penjualan terfilter ditampilkan dan dapat diunduh sebagai CSV (`tanggal,varian,terjual,sisa,stok_habis,promo,libur`).
- Tampilan kosong: database tanpa penjualan menampilkan pesan "Belum ada data penjualan. Catat penjualan terlebih dahulu melalui layar Input penjualan."; tanpa MAE menampilkan pesan untuk menjalankan prediksi; tanpa prediksi menampilkan pesan cara mengisi grafik perbandingan.
- NF-04: kartu ringkasan disusun dua kolom per baris, grafik dan tabel memakai lebar penuh kontainer (`width="stretch"`), sudut label sumbu tanggal dimiringkan agar terbaca di layar sempit.
- NF-05: status stok habis/promo/libur ditulis sebagai teks "Ya"/"Tidak" di tabel; grafik prediksi vs realisasi membedakan seri dengan pola garis putus-putus, bentuk titik, dan legenda teks, bukan hanya warna.
- Dashboard khusus manajer: halaman memeriksa peran manajer; staf ditolak oleh penjagaan halaman dan tidak melihat menu Dashboard.

### Data demo prediksi historis (pilihan B)
- Dibuat melalui `predict(target, 0, 0)` untuk 7 tanggal lampau: 16–22 Desember 2026. Semua tanggal tersebut memiliki penjualan aktual dan bendera promo/libur 0 pada data seed.
- Model dilatih hanya dari data sebelum masing-masing tanggal target. Hasil tersimpan di database lokal: **7 baris `model_runs`, 56 baris `predictions`** (8 varian x 7 tanggal), rentang prediksi 2026-12-16 s.d. 2026-12-22. Jumlah baris `sales` tetap 1.440 (data penjualan tidak diubah).
- Ini adalah **data demo/simulasi**: prediksi dibuat setelah tanggalnya lewat untuk keperluan tampilan dashboard, bukan ramalan yang dibuat pada hari itu.
- Contoh hasil pelatihan terakhir (target 2026-12-22): run id 7, MAE model 3,527792, MAE baseline 6,047917. Dashboard menampilkan MAE terakhir ini dan semua angka apa adanya.
- Jika database dikosongkan/dibuat ulang, dashboard kembali menampilkan pesan kosong sampai ada prediksi tersimpan.

### Masalah dan perbaikan
1. Uji antarmuka Tahap 7 sempat gagal satu kali karena mencoba mengakses `download_button` melalui `at.button`; diperbaiki memakai `at.get("download_button")`. Kode dashboard tidak bermasalah; setelah perbaikan 9 uji Tahap 7 lulus.
2. Tidak ada masalah lain; 108 uji penuh lulus.

### Hasil pytest (asli)
Perintah: `.\.venv\Scripts\python.exe -m pytest -v`

```text
collected 108 items
...
tests/test_dashboard.py::test_db02_hitung_persentase_terbuang PASSED
tests/test_dashboard.py::test_db01_filter_rentang_tanggal_dan_varian PASSED
tests/test_dashboard.py::test_db03_ringkas_harian PASSED
tests/test_dashboard.py::test_db03_prediksi_vs_realisasi_hanya_data_tersimpan PASSED
tests/test_dashboard.py::test_db04_mae_terakhir_dan_tanpa_data PASSED
tests/test_dashboard.py::test_db05_csv_data_terfilter PASSED
tests/test_pages_tahap7.py::test_dashboard_tampilan_kosong_jelas_dan_ada_tindak_lanjut PASSED
tests/test_pages_tahap7.py::test_db01_db02_db03_db05_dashboard_tanpa_prediksi_tetap_menampilkan_data PASSED
tests/test_pages_tahap7.py::test_db03_db04_dashboard_dengan_prediksi_tersimpan PASSED
...
============================ 108 passed in 51.81s =============================
```

### Usulan pesan commit
```text
feat: tambah layar Dashboard dan pengujian Tahap 7
```

## 2026-12-23 — Tahap 8: Kriteria penerimaan, pengukuran NF, README, dan pemeriksaan commit

### Prompt
"Kerjakan Tahap 8. Periksa setiap skenario PRD bagian 19 dan buat tabel: ID, cara uji, hasil (lulus/gagal/belum diuji). Tambahkan uji yang belum ada, jalankan seluruh pytest, dan tampilkan keluaran aslinya. Ukur NF-01 dan NF-02; tandai "belum diukur" jika tidak bisa. Buat daftar langkah uji manual untuk NF-03 dan NF-04. Tulis README.md (OP-01 sampai OP-04): instalasi di Windows, mengisi data, menjalankan, menguji, cadangan database, deploy opsional, serta keterbatasan (data simulasi, bukan produk resmi J.CO). Periksa bahwa .env dan database tidak ikut di-commit. Jangan menambah fitur. Perbaiki kegagalan satu per satu dan jelaskan penyebabnya. Catat di LOG_AGENT.md dan usulkan commit."

### File yang dibuat/diubah
- `README.md` — dokumentasi OP-01 s.d. OP-04, tabel kriteria penerimaan PRD bagian 19, hasil NF-01/NF-02, langkah manual NF-03/NF-04, cadangan database, deploy opsional, versi lokal presentasi, keterbatasan, dan pemeriksaan file rahasia.
- `tests/test_acceptance.py` — uji eksplisit AK-03 (staf membuka Prediksi ditolak) dan NF-03 (data tetap ada setelah aplikasi dimulai ulang, diuji lintas dua proses Python).
- `LOG_AGENT.md` — catatan ini.
- Tidak ada kode fitur aplikasi yang diubah pada Tahap 8.

### Tabel kriteria penerimaan PRD bagian 19

| ID | Skenario | Cara uji | Hasil |
|---|---|---|---|
| AK-02 | Password salah 5 kali → percobaan berikutnya ditolak | `tests/test_auth.py::test_ak02_lima_gagal_dalam_15_menit_lalu_percobaan_berikutnya_ditolak`; `tests/test_app.py::test_ak02_app_menampilkan_pesan_dibatasi_setelah_lima_gagal` | Lulus |
| AK-03 | Staf membuka prediksi → ditolak | `tests/test_acceptance.py::test_ak03_staf_membuka_prediksi_ditolak`; `tests/test_app.py::test_ak03_setiap_halaman_memeriksa_peran[staf-prediksi]` | Lulus |
| VR-02 | Varian bernama sama → ditolak | `tests/test_sales.py::test_vr02_nama_unik_tanpa_beda_huruf_dan_harga_positif`; `tests/test_db.py::test_vr02_nama_varian_unik_tanpa_beda_huruf_besar_kecil` | Lulus |
| PJ-02, PJ-05 | CSV angka negatif → baris ditolak dengan alasan | `tests/test_sales.py::test_pj05_pj06_csv_memisahkan_baris_valid_dan_tidak_valid`; `tests/test_pages_tahap4.py::test_pj05_pj06_layar_csv_menampilkan_jumlah_lalu_menyimpan_valid` | Lulus |
| AI-01, AI-02 | Prediksi data cukup → semua varian aktif mendapat angka | `tests/test_model.py::test_ai01_model_dilatih_dari_data_tersimpan_dengan_randomforest_42`; `tests/test_model.py::test_ai02_nf01_prediksi_8_varian_non_negatif_dan_di_bawah_5_detik` | Lulus |
| AI-03 | Varian baru → label "data belum cukup" | `tests/test_model.py::test_ai03_riwayat_kurang_28_hari_rata_rata_dan_tanpa_riwayat_manual` | Lulus |
| RP-03 | Ubah jumlah tanpa alasan → ditolak | `tests/test_plans.py::test_rp03_ubah_jumlah_tanpa_alasan_ditolak`; `tests/test_pages_tahap6.py::test_rp03_layar_prediksi_menolak_ubah_jumlah_tanpa_alasan` | Lulus |
| RP-05 | Prediksi ulang setelah disetujui → rencana lama tetap | `tests/test_plans.py::test_rp05_rencana_disetujui_tidak_tertimpa_dan_pembatalan_dikonfirmasi`; `tests/test_pages_tahap6.py::test_rp05_rp06_layar_rencana_produksi_staf_dan_manajer` | Lulus |
| NF-03 | Mulai ulang aplikasi → data tetap ada | `tests/test_acceptance.py::test_nf03_data_tetap_ada_setelah_aplikasi_dimulai_ulang` | Lulus |

### Hasil pengukuran NF-01 dan NF-02
- **NF-01 (prediksi 8 varian ≤ 5 detik):** diukur pada database seed sementara dengan `predict("2026-12-23", 0, 0)` tiga kali (termasuk latih, prediksi, simpan). Hasil: 0,8031 / 0,7875 / 0,7345 detik; median 0,7875; maksimum 0,8031 detik → memenuhi target. MAE pada pengukuran ini: model 3,444208, baseline 5,686458.
- **NF-02 (halaman utama ≤ 3 detik):** diukur sebagai proksi render `AppTest` di lingkungan lokal pada database lokal (bukan browser/HP nyata): layar Masuk 2,4673 detik (termasuk start awal), setelah login/halaman utama 0,3224 detik, Dashboard 0,1222 detik, Prediksi 0,0102 detik, Rencana produksi 0,0103 detik. Semua di bawah 3 detik secara proksi. **Pengukuran browser/perangkat nyata dengan jaringan: belum diukur.**

### Langkah manual NF-03 dan NF-04
- NF-03: jalankan aplikasi → login manajer → catat data Dashboard/Varian/Rencana → tambah satu data → hentikan `Ctrl+C` → jalankan ulang → login → pastikan data tetap ada. (Detail ada di README bagian 5.)
- NF-04: buka aplikasi di laptop → buka DevTools mode ponsel lebar 360–390 px → periksa filter, kartu ringkasan, grafik, tabel dapat digulir, tombol dapat dijangkau, teks status terbaca, dan legenda grafik tidak hanya mengandalkan warna. (Detail ada di README bagian 5.)

### Pemeriksaan file rahasia dan database
Perintah:
```powershell
git ls-files | Select-String -Pattern '^\.env$|\.db$|secrets\.toml'
git check-ignore -v .env data/jco_smartbake.db
```
Hasil:
- `git ls-files` tidak menemukan `.env`, file `.db`, atau `secrets.toml` yang terlacak.
- `.env` diabaikan oleh `.gitignore` baris 2; `data/jco_smartbake.db` diabaikan oleh `.gitignore` baris 16.
- Sebelum commit, status hanya menunjukkan `README.md` dan `tests/test_acceptance.py` sebagai file baru (ditambah perubahan `LOG_AGENT.md`).

### Masalah dan perbaikan
1. Tidak ada uji yang gagal pada Tahap 8; tidak ada kegagalan yang perlu diperbaiki.
2. Tidak ada fitur baru yang ditambahkan; hanya uji penerimaan, README, dan catatan.

### Hasil pytest (asli)
Perintah: `.\.venv\Scripts\python.exe -m pytest -v`

```text
============================= test session starts =============================
platform win32 -- Python 3.12.10, pytest-9.2.0, pluggy-1.7.0 -- C:\Users\wiguna\Documents\AI Dalam Bisnis UAS\.venv\Scripts\python.exe
cachedir: .pytest_cache
rootdir: C:\Users\wiguna\Documents\AI Dalam Bisnis UAS
plugins: anyio-4.16.0
collecting ... collected 110 items

tests/test_acceptance.py::test_ak03_staf_membuka_prediksi_ditolak PASSED [  0%]
tests/test_acceptance.py::test_nf03_data_tetap_ada_setelah_aplikasi_dimulai_ulang PASSED [  1%]
... (seluruh uji Tahap 1 s.d. Tahap 7 juga PASSED) ...
tests/test_seed.py::test_sec03_seed_tanpa_password_env_ditolak[DEMO_STAFF_PASSWORD] PASSED [100%]

============================ 110 passed in 51.99s =============================
```

### Usulan pesan commit
```text
docs: tambah README dan uji kriteria penerimaan Tahap 8
```

## 2026-12-23 — Perapihan UI/UX J.CO SmartBake (hanya tampilan)

### Prompt
"Baca AGENTS.md dan PRD.md. Percantik tampilan UI/UX aplikasi J.CO SmartBake agar elegan, modern, dan hangat. Hanya ubah tampilan: jangan menambah fitur atau mengubah logika, database, model, dan hak akses. Warna: cokelat glasir #5A3324, espresso #2A1B14, krem almond #F3E6D3, putih hangat #FAF7F2, emas karamel #B8863B. Logo assets/logo_jco.png di halaman Masuk dan sidebar; jangan digambar ulang/diubah warna/direnggangkan; bila tidak ada tampilkan teks 'J.CO SmartBake' dan beri tahu. Tambahkan keterangan 'Studi kasus akademik, bukan produk resmi J.CO'. Desain: kartu Masuk di tengah, sidebar gelap dengan menu aktif jelas, kartu Dashboard sejajar, tabel rapi, satu tombol utama per halaman, sudut membulat, bayangan halus, satu font, tanpa animasi berlebihan. Pakai .streamlit/config.toml dan satu file CSS/fungsi tema bersama. Terbaca di laptop/ponsel (NF-04), status tidak hanya warna (NF-05), kontras cukup. Tampilkan rencana dulu dan tunggu persetujuan; setelah dikerjakan jalankan pytest, tampilkan hasil asli, beri daftar halaman untuk dicek, catat di LOG_AGENT.md, usulkan pesan commit."

### File yang dibuat/diubah
- `.streamlit/config.toml` — tema dasar Streamlit: latar `#FAF7F2`, warna utama `#5A3324`, latar sekunder `#F3E6D3`, teks `#2A1B14`, font sans serif, statistik penggunaan nonaktif.
- `core/ui.py` — satu sumber tema bersama: token warna, CSS global, helper `muat_tema()`, `tampilkan_merek()`, `tampilkan_keterangan()`, `logo_tersedia()`, `ikon_halaman()`.
- `assets/.gitkeep` — folder untuk logo asli `assets/logo_jco.png`.
- `app.py` — memuat tema, ikon halaman dari logo/fallback, sidebar memakai merek dan keterangan akademik; logika menu/peran/keluar tidak berubah.
- `pages_app/masuk.py` — kartu masuk di tengah dengan merek/logo, keterangan akademik, subjudul, form lega, tombol Masuk utama.
- `pages_app/dashboard.py` — warna grafik memakai palet tema; kartu metrik, tabel, dan unduhan mengikuti CSS bersama; perhitungan dan query tidak berubah.
- `pages_app/input_penjualan.py` — tombol Simpan menjadi tombol utama, tabel lebar penuh, label unggahan diperjelas "(maksimal 2 MB)".
- `pages_app/varian.py` — tombol Tambah menjadi tombol utama, tabel lebar penuh.
- `pages_app/prediksi.py` — tombol Setujui menjadi tombol utama, tabel lebar penuh.
- `pages_app/rencana_produksi.py` — tabel lebar penuh, tombol pembatalan tetap sekunder dan tetap memerlukan konfirmasi.
- `LOG_AGENT.md` — catatan ini.
- Tidak ada perubahan pada database, `core/auth.py`, `core/sales.py`, `core/model.py`, `core/plans.py`, atau aturan hak akses.

### Desain yang diterapkan
- Palet: cokelat glasir `#5A3324` untuk tombol utama/judul, espresso `#2A1B14` untuk sidebar/teks, krem almond `#F3E6D3` untuk kartu/metrik/sorotan, putih hangat `#FAF7F2` untuk latar, emas karamel `#B8863B` hanya untuk aksen garis/tepi dan garis grafik.
- Font: satu stack sans-serif bersih (`Segoe UI`, `Inter`, `system-ui`, sans-serif); tidak memuat font eksternal.
- Sudut membulat 12–24 px, bayangan halus, tanpa animasi berlebihan.
- Halaman Masuk: kartu terpusat maksimal 440 px dengan logo/teks merek, keterangan akademik, subjudul, input lega, tombol Masuk cokelat penuh lebar.
- Sidebar: latar espresso, teks terang kontras tinggi, merek dan keterangan akademik di atas, garis pemisah halus; menu aktif ditandai latar krem, garis kiri emas, teks tebal, dan penanda teks `▸` (bukan hanya warna).
- Dashboard: kartu ringkasan krem dengan tepi atas emas, grafik Altair dengan teks/sumbu cokelat dan latar kartu; seri prediksi vs realisasi tetap memakai pola garis putus-putus, bentuk titik, dan legenda teks (NF-05).
- Tombol utama per halaman: Masuk, Simpan (Input penjualan), Tambah (Varian), Setujui (Prediksi). Tombol lain bergaya sekunder/outline.
- NF-04: media query `max-width: 760px` menumpuk kolom, mengecilkan padding/judul, memberi jarak atas 3,8 rem agar judul tidak tertutup header, serta menjaga grafik/tabel tetap dalam lebar kontainer.
- NF-05: status di tabel tetap teks `Ya`/`Tidak`; menu aktif memakai penanda teks dan garis tepi; grafik tidak hanya mengandalkan warna.
- Kontras: teks terang di sidebar gelap dan teks krem di tombol cokelat memiliki kontras tinggi; emas dipakai untuk aksen non-teks.

### Logo
- Saat pengerjaan, `assets/logo_jco.png` **tidak ditemukan** di workspace (folder `assets/` belum ada; gambar yang ditempel di percakapan tidak tersimpan sebagai file proyek).
- Sesuai instruksi, UI memakai fallback teks **"J.CO SmartBake"** dan tidak menggambar ulang/mengubah logo.
- `tampilkan_merek()` memeriksa `assets/logo_jco.png` setiap kali halaman dijalankan; begitu file asli diletakkan di path tersebut, logo otomatis tampil di kartu Masuk dan sidebar dengan `st.image(..., width=angka)` sehingga rasio aslinya terjaga.
- Pengguna sudah diberi tahu bahwa file logo belum ada di workspace.

### Masalah dan perbaikan saat pemeriksaan visual
1. Aturan font awal memakai `.stApp *` sehingga menimpa font ikon Material: ikon mata password dan ikon sidebar berubah menjadi teks ligatur ("visibility", "keyboard_double_arrow_left"). Penyebab: selector terlalu luas. Diperbaiki dengan membatasi font ke elemen teks/input dan `button p`, bukan seluruh elemen. Ikon kembali normal.
2. Teks tombol utama sempat gelap di atas cokelat karena aturan global `stMarkdownContainer p` mengalahkan warna tombol. Penyebab: warna `<p>` di dalam tombol tidak diatur khusus. Diperbaiki dengan aturan `[data-testid="stBaseButton-primary"] p` berwarna `#FAF7F2` dan aturan terpisah untuk tombol sekunder/sidebar. Tombol Masuk kini kontras.
3. Judul halaman di layar ponsel tertutup header Streamlit karena padding atas mobile 1,2 rem. Diperbaiki menjadi 3,8 rem pada media query.
4. Label bawaan file uploader menampilkan "200MB per file" yang membingungkan dibanding batas validasi 2 MB. Label diubah menjadi "Pilih file CSV (maksimal 2 MB)" (hanya teks tampilan; validasi tetap di `core/sales.py`).
5. Kartu Masuk sempat menampilkan urutan keterangan sebelum subjudul; dirapikan menjadi merek → keterangan akademik → subjudul → form.

### Verifikasi
- Pemeriksaan visual browser desktop: halaman Masuk, Input penjualan, Varian, Prediksi, Dashboard; sidebar dan menu aktif tampil benar, tombol utama kontras, tabel/kartu rapi.
- Pemeriksaan visual browser mobile 390×844: kartu Masuk tidak terpotong, form dan tombol penuh lebar, halaman Input penjualan dapat digulir dan tabel tetap terbaca. Media query yang sama berlaku untuk semua halaman.
- Pemeriksaan teknis: `110 passed` pada pytest setelah perubahan tampilan.

### Hasil pytest (asli)
Perintah: `.\.venv\Scripts\python.exe -m pytest -q`

```text
........................................................................ [ 65%]
...................................... [100%]
110 passed in 51.24s
```

### Daftar halaman untuk dicek pengguna
1. Masuk (desktop dan ponsel) — kartu terpusat, logo/teks merek, keterangan akademik, tombol Masuk kontras.
2. Input penjualan — tanggal, tabel manual, tombol Simpan utama, area unggah CSV.
3. Rencana produksi — filter tanggal, tabel rencana, tombol pembatalan khusus manajer.
4. Varian — tabel varian, form tambah, expander ubah/nonaktifkan.
5. Prediksi — form target, hasil, tombol Setujui utama.
6. Dashboard — kartu ringkasan, grafik bertema, MAE, tabel, unduh CSV.
7. Sidebar — menu sesuai peran staf/manajer, menu aktif, tombol Keluar.
8. Setelah menaruh file asli di `assets/logo_jco.png` — logo tampil di Masuk dan sidebar tanpa mengubah kode.

### Usulan pesan commit
```text
style: percantik tampilan UI dengan tema krem dan cokelat
```

## 2026-12-24 — Redesign UI/UX oranye-cokelat-putih dan halaman baru

### Prompt
"Redesign UI/UX aplikasi J.CO SmartBake AI agar modern, profesional, minimalis, elegan seperti dashboard SaaS. Warna utama oranye, cokelat, putih; background putih; card rounded dengan shadow halus; tipografi modern; ikon konsisten; responsif desktop/tablet/mobile. Sidebar dengan logo, Dashboard, Data Produk, Data Penjualan, Prediksi Permintaan, Rekomendasi Produksi, Persediaan Stok, Laporan, Logout, ikon setiap menu, menu aktif jelas, dapat diciutkan. Dashboard berisi sapaan, tanggal, profil, kartu statistik, grafik tren penjualan, prediksi vs aktual, stok, produk permintaan tertinggi. Data Produk dengan kategori; Data Penjualan dengan form, riwayat, CSV; Prediksi dengan ringkasan, grafik, perbandingan rata-rata, MAE; Rekomendasi Produksi dengan prediksi, stok, rekomendasi, status, tombol persetujuan; Persediaan Stok dengan daftar stok, status, indikator stok rendah, riwayat; Laporan dengan laporan penjualan/prediksi/produksi/stok, grafik performa, unduh laporan. Pertahankan backend/database/Random Forest, jangan hapus fitur, jangan ubah struktur database tanpa alasan, pisahkan komponen UI, pastikan semua tombol/menu berfungsi dan hak akses staf/manajer sesuai. Periksa struktur dan fitur dulu, redesign bertahap."

### Keputusan yang disetujui pengguna ("pakai semua saran")
1. Perubahan tema sebelumnya di-commit dulu sebagai baseline: commit `3e0e09c` (`style: percantik tampilan UI dengan tema krem dan cokelat`).
2. Kolom `kategori` ditambahkan ke tabel `products` melalui migrasi aman di `init_db()` dengan default `"Donat"`; form tambah/ubah produk dapat mengisi kategori.
3. Stok tersedia = nilai `sisa` pada catatan penjualan terakhir tiap varian; stok rendah bila `sisa <= 10` (`STOK_RENDAH` di `core/config.py`); riwayat stok diambil dari data penjualan.
4. "Total penjualan" di Dashboard = omzet rupiah (`terjual x harga`); "Total produk terjual" = unit terjual.
5. "Rekomendasi produksi" di Dashboard = total `ceil(prediksi x 1,05)` dari tanggal prediksi tersimpan terbaru.
6. Data Penjualan tetap memakai tabel harian semua varian (validasi PJ-01 s.d. PJ-06 tidak berubah) ditambah tabel riwayat transaksi terbaru.
7. Hak akses: Dashboard, Data Produk, Prediksi Permintaan AI, Persediaan Stok, Laporan = manajer; Data Penjualan dan Rekomendasi Produksi = staf + manajer (staf hanya melihat rencana disetujui).
8. Tombol Setujui di Prediksi tetap ada; di Rekomendasi Produksi manajer dapat menyetujui rekomendasi dari prediksi tersimpan terbaru memakai `setujui_prediksi` yang sudah ada.

### File yang dibuat/diubah
- `.streamlit/config.toml` — tema Streamlit oranye `#E87722`, latar putih `#FFFFFF`, sekunder `#FFF4EA`, teks `#2A1B14`.
- `core/ui.py` — palet oranye/cokelat/putih, CSS sidebar gelap, menu aktif dengan garis oranye + teks tebal, kartu, tombol, tabel, alert, header dashboard, media query tablet (2 kolom) dan ponsel (1 kolom), tombol ciutkan sidebar selalu terlihat.
- `app.py` — urutan menu baru berikon: 📊 Dashboard, 🍩 Data Produk, 🧾 Data Penjualan, 🔮 Prediksi Permintaan AI, 📦 Rekomendasi Produksi, 🏷️ Persediaan Stok, 📈 Laporan; tombol 🚪 Keluar; logika login/peran tidak berubah.
- `core/db.py` — kolom `kategori` di skema `products` dan migrasi `ALTER TABLE` untuk database lama.
- `core/config.py` — `STOK_RENDAH = 10`.
- `core/sales.py` — `daftar_varian` menyertakan kategori; `tambah_varian`/`ubah_varian` menerima kategori; `ambil_riwayat_penjualan()` untuk tabel riwayat.
- `core/stock.py` (baru) — `ambil_stok_terakhir()`, `peta_stok_terakhir()`, `ringkasan_stok()`, `ambil_riwayat_stok()`.
- `core/plans.py` — `ambil_prediksi_terbaru_tanggal()`, `ambil_rencana_rentang()`; `ambil_rencana_tanggal()` menyertakan kategori dan prediksi.
- `pages_app/masuk.py` — kartu masuk dengan merek "J.CO SmartBake AI", keterangan akademik, tombol oranye.
- `pages_app/varian.py` — judul "Data Produk", tabel dengan kolom Kategori, form tambah/ubah dengan kategori.
- `pages_app/input_penjualan.py` — judul "Data Penjualan", tambah bagian "Riwayat transaksi" (50 terbaru) dari data penjualan tersimpan.
- `pages_app/prediksi.py` — judul "Prediksi Permintaan AI", kartu ringkasan total prediksi/rekomendasi/varian tanpa riwayat, grafik batang prediksi vs rata-rata 4 minggu.
- `pages_app/rencana_produksi.py` — judul "Rekomendasi Produksi", bagian rekomendasi dari prediksi tersimpan terbaru (prediksi, stok, rekomendasi, status rencana, indikator "⚠ Perlu produksi"/"✓ Stok mencukupi"), tombol "Setujui rekomendasi produksi" untuk manajer; staf tetap hanya melihat rencana disetujui.
- `pages_app/dashboard.py` — header sapaan/tanggal/profil, empat kartu utama (Total penjualan, Total produk terjual, Total stok tersedia, Rekomendasi produksi), ringkasan pemborosan & stok, grafik penjualan harian, prediksi vs realisasi, grafik stok produk, MAE, produk permintaan tertinggi, tabel & unduh CSV.
- `pages_app/persediaan_stok.py` (baru) — kartu total stok/varian aktif/stok rendah, peringatan stok rendah, tabel status teks `⚠ Stok rendah`/`✓ Stok aman`, filter varian dan riwayat perubahan stok.
- `pages_app/laporan.py` (baru) — filter tanggal, tab Laporan Penjualan (dengan grafik performa), Prediksi, Produksi, Stok; tombol unduh CSV per laporan.
- `tests/test_redesign.py` (baru) — 8 uji untuk migrasi kategori, kategori tambah/ubah, stok/ringkasan, helper dashboard/rekomendasi, halaman Persediaan Stok, Laporan, persetujuan rekomendasi, riwayat penjualan.
- `tests/test_app.py`, `tests/test_pages_tahap4.py`, `tests/test_pages_tahap5.py`, `tests/test_pages_tahap7.py` — menyesuaikan label menu/judul baru, jumlah metrik/grafik, dan halaman baru dalam uji peran.
- `README.md` — daftar fitur dan nama menu diperbarui.
- `LOG_AGENT.md` — catatan ini.
- Tidak ada perubahan pada `core/auth.py`, `core/model.py`, algoritma Random Forest, atau aturan hak akses.

### Masalah dan perbaikan
1. Uji baru `test_stok_terakhir_dari_sisa_penjualan_dan_ringkasan` sempat gagal karena helper uji `_buat_db_dasar()` membuat penjualan untuk semua produk termasuk "Tanpa Riwayat". Penyebab: fixture tidak bisa membuat varian tanpa penjualan. Diperbaiki dengan melewati produk bernama "Tanpa Riwayat" di helper; kode aplikasi tidak berubah.
2. Pada lebar browser 800 px, empat kartu metrik Dashboard terpotong karena dipaksa 4 kolom di area konten sempit. Penyebab: media query hanya menumpuk kolom di bawah 760 px. Diperbaiki dengan menambah breakpoint tablet ≤ 1100 px (2 kolom per baris), teks label/nilai metrik boleh membungkus, dan ponsel ≤ 760 px tetap 1 kolom.
3. Tombol ciutkan sidebar tersembunyi sampai hover. Diperbaiki dengan CSS agar selalu terlihat di sidebar gelap.
4. Tidak ada uji lain yang gagal; seluruh 124 uji lulus setelah perbaikan.

### Verifikasi
- Pemeriksaan visual browser desktop 800 px: halaman Masuk, Dashboard (header sapaan/profil, kartu 2 kolom, grafik), Persediaan Stok, Laporan (tab dan unduhan); sidebar baru dengan ikon, menu aktif, tombol ciutkan terlihat.
- Uji akhir: `124 passed in 55.25s`.
- Catatan logo: `assets/logo_jco.png` masih belum ada di workspace, jadi tampilan memakai teks "J.CO SmartBake AI"; helper otomatis memakai logo asli bila file diletakkan di path tersebut.

### Hasil pytest (asli)
Perintah: `.\.venv\Scripts\python.exe -m pytest -q`

```text
........................................................................ [ 58%]
.................................................... [100%]
124 passed in 55.25s
```

### Usulan pesan commit
```text
feat: redesign UI oranye-cokelat dan tambah halaman stok serta laporan
```

## 2026-12-24 — Penyesuaian layout mengikuti aplikasi referensi

### Prompt
"redesign http://localhost:8501/ agar ui/ux nya seperti ini https://prediksi-permintaan-appuksi-jco-veyq7qhksnxpvj6adajdow.streamlit.app/"

### Perubahan tampilan
- Halaman Masuk dibuat dua panel seperti referensi: panel merek cokelat gelap di kiri berisi identitas, headline "Produksi tepat, sisa lebih sedikit.", deskripsi, dan tiga poin fitur; kartu formulir putih di kanan berisi badge "Akses terbatas", judul "Masuk ke akun Anda", input "Nama pengguna"/"Kata sandi", tombol Masuk oranye penuh, dan catatan akun demo.
- Sidebar: merek di atas, menu berikon, kartu profil pengguna (avatar inisial, nama, peran) di bagian bawah sebelum tombol Keluar; tombol ciutkan selalu terlihat.
- Dashboard: header besar diganti judul + subjudul seperti referensi, kartu metrik putih tanpa garis atas oranye tebal, grafik tetap bertema oranye/cokelat.
- Semua halaman utama mendapat subjudul deskriptif (`halaman-sub`).
- Warna tetap oranye `#E87722`, cokelat `#5A3324`/`#241711`, putih `#FFFFFF` sesuai permintaan sebelumnya.
- Penyesuaian responsif: pada lebar ≤ 1000 px panel merek dan kartu masuk ditumpuk, daftar fitur di panel merek disembunyikan agar formulir cepat terlihat; ≤ 760 px tetap satu kolom.

### Verifikasi
- `pytest -q`: `124 passed in 54.37s` (setelah perubahan layout utama; perubahan CSS terakhir tidak mengubah logika).
- Pemeriksaan visual halaman Masuk lokal pada browser: panel merek, headline putih di latar cokelat, kartu formulir, dan tombol oranye tampil sesuai referensi dengan palet oranye/cokelat/putih.
- Perubahan belum di-commit; usulan pesan commit tetap `feat: redesign UI oranye-cokelat dan tambah halaman stok serta laporan`.

## 2026-12-24 — Penerapan palet oranye #F28C28, cokelat, putih krem

### Prompt
"Baca AGENTS.md. Ganti tema warna aplikasi J.CO SmartBake dari hijau menjadi oranye, cokelat, dan putih. Pertahankan tata letak, teks, menu, ikon, dan bentuk kartu yang sekarang. Jangan mengubah logika, database, model, atau hak akses. Warna: Sidebar #3E2317; menu aktif latar #5A3626, garis kiri dan ikon oranye #F28C28; kartu pengguna dan tombol Keluar #4C2C1D; 'SmartBake', avatar, tombol utama oranye #F28C28 dengan teks cokelat tua; latar halaman #FFF8F1; kartu #FFFFFF garis #F1E2D3; judul/angka #2F1A10; teks penjelasan #7A6254. Grafik: Terjual #6B3E26 dengan area transparan, Sisa #F28C28, Donat terbuang per varian batang oranye. Ikon kartu ringkasan latar oranye/cokelat muda; ikon Stok habis tetap merah. Terapkan semua halaman termasuk Masuk dan ponsel. Kumpulkan warna baru di satu file tema, pastikan kontras. Jalankan pytest, tampilkan hasil asli, sebutkan file, catat LOG, usulkan commit. Jangan push."

### File yang diubah
- `core/ui.py` — `WARNA` menjadi sumber palet tunggal: oranye `#F28C28`, cokelat tua `#3E2317`/`#2F1A10`, cokelat grafik `#6B3E26`, cokelat muda `#7A6254`/`#EADBCF`, oranye muda `#FDE7CF`, latar `#FFF8F1`, kartu `#FFFFFF`, garis `#F1E2D3`, sidebar aktif `#5A3626`, kartu sidebar `#4C2C1D`; CSS root/override diperbarui, nama merek "SmartBake" oranye, tombol utama/avatar teks cokelat tua, menu aktif latar `#5A3626`, kartu pengguna dan tombol Keluar `#4C2C1D`; warna hijau pada alert sukses dihapus; logo/teks fallback tetap.
- `.streamlit/config.toml` — primaryColor `#F28C28`, backgroundColor `#FFF8F1`, secondaryBackgroundColor `#FDE7CF`, textColor `#2F1A10`.
- `pages_app/dashboard.py` — grafik penjualan harian menjadi area/garis: Terjual cokelat `#6B3E26` dengan area transparan, Sisa oranye `#F28C28`; grafik prediksi vs realisasi memakai oranye vs cokelat; grafik stok memakai oranye; grid memakai warna tema.
- `pages_app/prediksi.py` — grafik prediksi vs rata-rata memakai cokelat grafik dan oranye; grid memakai warna tema.
- `pages_app/laporan.py` — grafik performa penjualan memakai area/garis cokelat `#6B3E26` transparan; grid memakai warna tema.
- `LOG_AGENT.md` — catatan ini.
- Tidak ada perubahan logika, database, model, menu, ikon, atau hak akses.

### Verifikasi
- `pytest -q`: `124 passed in 54.61s` (seluruh uji lulus).
- Pencarian warna hijau lama (`#2F6B4F`, `#EDF5EF`, `#243B2A`) sudah tidak ada di `.streamlit/config.toml`, CSS, maupun kode grafik.
- Server lokal dijalankan ulang dengan konfigurasi tema baru (`health: ok`).

### Usulan pesan commit
```text
style: ganti tema aplikasi menjadi oranye, cokelat, dan putih
```

## 2026-12-24 — Lanjutan redesign mengikuti aplikasi referensi

### Prompt
"buatkan desain nya yang elegan dan ubah semua ui uix nya seperti ini https://prediksi-permintaan-appuksi-jco-veyq7qhksnxpvj6adajdow.streamlit.app/", lalu "lanjutkan".

### File yang diubah pada lanjutan
- `core/ui.py` — area konten diperlebar (`max-width: 1320px`, padding samping 2rem); panel Masuk tetap dua kolom di laptop, lebih ringkas pada lebar ≤1100 px, dan baru ditumpuk pada ≤760 px; radio lingkaran bawaan sidebar disembunyikan sehingga menu tampil bersih dengan latar aktif `#5A3626` dan garis kiri oranye; input tanggal/select dibuat putih; nilai kartu metrik tidak terpotong; alert info/sukses/peringatan/error memakai latar hangat dan garis kiri tema (bukan biru bawaan), ikon peringatan merah; sisa warna oranye lama pada rgba diperbarui ke `rgba(242, 140, 40, ...)`.
- `pages_app/masuk.py` — rasio kolom panel merek dan formulir disesuaikan menjadi `[1.18, 1]`.
- `pages_app/prediksi.py` — tombol "Prediksi" memakai gaya primer oranye sebelum ada hasil, lalu sekunder setelah hasil agar tombol "Setujui" menjadi aksi utama.
- `pages_app/laporan.py` — angka "Total produk terjual" diformat dengan titik ribuan agar konsisten.
- `LOG_AGENT.md` — catatan ini.

### Verifikasi visual (browser lokal)
- Desktop 1280×900: halaman Masuk (dua panel sejajar), Dashboard (kartu metrik, sidebar bersih tanpa radio bulat, input putih, grafik penjualan), Data Produk, Data Penjualan, Prediksi Permintaan AI (kosong, hasil, dan formulir Setujui), Rekomendasi Produksi, Persediaan Stok, dan Laporan.
- Laptop 800 px: halaman Masuk tetap dua kolom seperti referensi; tidak ada overflow horizontal (`scrollWidth` = 800).
- Ponsel 390×844: Dashboard satu kolom dan nilai rupiah utuh; sidebar dapat dibuka dan menampilkan menu, kartu pengguna, serta tombol Keluar dengan rapi.
- Tidak ada perubahan pada database, model Random Forest, algoritma, atau hak akses.

### Hasil pytest (asli)
Perintah: `.\.venv\Scripts\python.exe -m pytest -q`

```text
........................................................................ [ 58%]
.................................................... [100%]
124 passed in 55.06s
```

### Status
- Seluruh perubahan redesign (termasuk lanjutan ini) belum di-commit dan belum di-push.

### Usulan pesan commit
```text
feat: redesign UI/UX oranye-cokelat mengikuti aplikasi referensi
```

## 2026-12-24 — Modernisasi UI/UX Dashboard mengikuti tampilan referensi

### Prompt
"moderninasiskan ui/ux nya seperti ini" dengan tangkapan layar aplikasi referensi (sidebar gelap, label "MASUK SEBAGAI", judul halaman besar, filter rentang waktu, empat kartu statistik berikon dan berdeskripsi, kartu "Tren penjualan harian" dan "Donat terbuang per varian" berdampingan).

### File yang diubah
- `core/ui.py` — judul halaman `h3` diperbesar (`clamp(1.85rem, 3.2vw, 2.2rem)`), subjudul `halaman-sub` diperjelas, jarak kartu dan tipografi disesuaikan; label sidebar "Masuk sebagai" bergaris pemisah; ikon garis menu dan tombol keluar ditata ulang (ikon menu aktif oranye `#F28C28`); kartu metrik memakai ikon Material Symbols, deskripsi abu-abu tanpa latar pil, dan tinggi seragam saat berdeskripsi; kartu grafik Dashboard dibuat satu wadah putih bergaris dengan subjudul; aturan responsif tablet/ponsel diperbarui untuk kartu, ikon, dan kartu grafik.
- `app.py` — label menu memakai ikon garis Material (`dashboard`, `bakery_dining`, `receipt_long`, `insights`, `fact_check`, `warehouse`, `bar_chart`) dan tombol "Keluar" memakai ikon `logout`; label "Masuk sebagai" ditambahkan di atas kartu pengguna. Urutan menu, peran, dan logika login/logout tidak berubah.
- `pages_app/dashboard.py` — fungsi baru `ringkas_per_varian(rows)` untuk menghitung persentase donat terbuang tiap varian (DB-03); grafik batang horizontal oranye "Donat terbuang per varian" dengan label persen; kartu grafik "Tren penjualan harian" dan "Donat terbuang per varian" disusun berdampingan; filter disusun satu baris dengan label "Rentang waktu & varian"; kartu metrik utama dan ringkasan memakai deskripsi singkat; format sumbu tanggal diperbaiki (`%d %b`, interval harian) dan opacity legenda disetel penuh. Grafik prediksi vs realisasi dan grafik stok tetap tersedia.
- `tests/test_dashboard.py` — uji unit baru `test_db03_ringkas_per_varian_urut_persentase_terbuang` untuk urutan dan nilai persentase per varian.
- `tests/test_pages_tahap7.py` — jumlah grafik Dashboard disesuaikan: 3 grafik tanpa prediksi (tren, donat terbuang, stok) dan 4 grafik dengan prediksi (ditambah prediksi vs realisasi).
- `tests/test_app.py` — label menu yang diharapkan pada AppTest disesuaikan dengan sintaks ikon Material; tidak ada perubahan aturan hak akses.
- Tidak ada perubahan pada database, model Random Forest, algoritma, atau aturan persetujuan.

### Masalah dan perbaikan
1. `st.metric(..., delta=...)` bawaan Streamlit menampilkan deskripsi sebagai pil abu-abu. Diperbaiki dengan latar transparan, padding nol, serta `delta_color="off"` dan `delta_arrow="off"` agar tampil sebagai teks keterangan biasa.
2. Tinggi kartu metrik berbeda saat deskripsi terpotong menjadi dua baris di lebar sempit. Diperbaiki dengan tinggi minimum khusus kartu yang memiliki deskripsi (`:has([data-testid="stMetricDelta"])`); kartu tanpa deskripsi di halaman lain tetap ringkas. Diverifikasi tinggi kartu Dashboard 156 px dan kartu Persediaan Stok 112 px pada desktop.
3. Legenda grafik harian tampak pucat karena mewarisi opacity area. Diperbaiki dengan `symbolOpacity=1` dan `symbolStrokeWidth=2.5`.
4. Sumbu tanggal grafik prediksi menampilkan label ganda "12 PM". Diperbaiki dengan format `%d %b` dan `tickCount` interval harian bertahap 2 hari.
5. Label radio sidebar mendukung ikon Material; diuji di browser dan AppTest, lalu semua label menu serta ekspektasi uji disesuaikan. Warna oranye pada ikon menu aktif tetap sesuai palet.

### Verifikasi visual
- Desktop 1440×1000: judul besar, label "Masuk sebagai", kartu statistik berikon dengan deskripsi, kartu grafik berdampingan, grafik batang donat terbuang oranye, legenda dan sumbu tanggal terbaca.
- Tablet 800 px dan ponsel 390×844: tidak ada overflow horizontal (`scrollWidth` sama dengan lebar viewport); kartu menumpuk rapi, filter terbaca, sidebar dapat dibuka/diciutkan.
- Persediaan Stok: kartu metrik ringkas, tabel dan pesan peringatan tetap terbaca; ikon menu garis konsisten.
- Catatan: `assets/logo_jco.png` masih belum tersedia; tampilan memakai teks "J.CO SmartBake AI" tanpa membuat logo pengganti.

### Hasil pytest (asli)
Perintah: `.\.venv\Scripts\python.exe -m pytest -q`

```text
........................................................................ [ 57%]
.....................................................                    [100%]
125 passed in 38.85s
```

### Status
- Seluruh perubahan belum di-commit dan belum di-push.

### Usulan pesan commit
```text
feat: modernisasi UI/UX dashboard dengan kartu ikon dan grafik donat terbuang
```

## 2026-12-24 — Hapus disclaimer sidebar, alur penggunaan, dan akun demo di login

### Prompt
1. "hilangkan tulisan Studi kasus akademik, bukan produk resmi J.CO yang berada dibawah tulisan smartbake ai"
2. "buatkan alur pengguanaan aplikasinya itu yang mudah dan tidak rumit"
3. "buatkan username dan password demo dibagian log in"

### File yang diubah
- `core/ui.py` — menghapus konstanta, CSS, dan fungsi keterangan akademik; menambah gaya expander "Alur penggunaan" di sidebar dan kartu akun demo di halaman Masuk; menambah helper `html_alur_penggunaan(peran)` untuk langkah singkat manajer/staf.
- `app.py` — tidak lagi memanggil `tampilkan_keterangan()`; menambah expander sidebar "Alur penggunaan" yang isinya menyesuaikan peran pengguna.
- `pages_app/masuk.py` — panel kiri menampilkan 4 langkah alur penggunaan; kartu login menampilkan username dan password akun demo manajer/staf yang dibaca dari `.env` melalui `config.DEMO_MANAGER_PASSWORD` dan `config.DEMO_STAFF_PASSWORD` (di-escape dengan `html.escape`, tidak ditulis di kode sesuai SEC-03); bila `.env` kosong tampil "Belum diatur di .env".
- `tests/test_app.py` — menambah uji kredensial demo dari env, expander alur penggunaan sesuai peran, dan memastikan teks "Studi kasus akademik"/"bukan produk resmi J.CO" tidak tampil di aplikasi.
- `README.md` — menambah catatan akun demo tampil di halaman Masuk dan bagian "Alur penggunaan singkat".
- Tidak ada perubahan database, model, hak akses, atau alur backend.

### Masalah dan perbaikan
1. Password demo tidak boleh ditulis di sumber (SEC-03). Solusi: halaman Masuk membaca nilai dari `.env` saat runtime, sehingga tetap tampil di layar tanpa hardcode; jika env kosong muncul teks "Belum diatur di .env".
2. Teks disclaimer akademik muncul di sidebar melalui `tampilkan_keterangan()`; fungsi dan konstanta dihapus dari UI, sedangkan catatan akademik di README tetap dipertahankan sebagai dokumentasi.
3. Alur penggunaan perlu mudah dibaca untuk kedua peran; dibuat ringkas: 4 langkah untuk manajer dan 2 langkah untuk staf, tampil di halaman Masuk (desktop) dan expander sidebar yang bisa dibuka kapan saja.

### Verifikasi visual
- Desktop 1440×1000: halaman Masuk menampilkan kartu "Akun demo" (manajer/staf); sidebar setelah login tidak menampilkan teks disclaimer; expander "Alur penggunaan" terbuka dengan langkah manajer.
- Ponsel 390×844: kartu Masuk dan akun demo tetap terbaca tanpa overflow horizontal; langkah di panel merek disembunyikan agar formulir cepat terlihat; expander tersedia setelah login.
- Kredensial demo yang tampil berasal dari `.env` lokal.

### Hasil pytest (asli)
Perintah: `.\.venv\Scripts\python.exe -m pytest -q`

```text
........................................................................ [ 56%]
.......................................................                  [100%]
127 passed in 88.32s (0:01:28)
```

### Status
- Seluruh perubahan tahap ini belum di-commit dan belum di-push.

### Usulan pesan commit
```text
feat: tambah alur penggunaan dan akun demo di halaman masuk
```

## 2026-12-24 — Hapus alur penggunaan, tanggal grafik angka, landing satu layar

### Prompt
1. "hapus alur penggunaan"
2. "buatkan tanggal grafiknya menjadi angka saja seperti 12/266 agar terlihat lebih rapi"
3. "buat halaman landing sectionnya full section, gaperlu ada scroll kebawah lagi"

### File yang diubah
- `app.py` — menghapus expander sidebar "Alur penggunaan" dan impor `html_alur_penggunaan`.
- `pages_app/masuk.py` — menghapus blok langkah alur penggunaan dari panel merek; kartu akun demo tetap dipertahankan.
- `core/ui.py` — menghapus CSS dan helper alur penggunaan; menambahkan CSS halaman Masuk satu layar penuh (`min-height: 100dvh`, konten terpusat vertikal), memperbaiki margin `stMarkdownContainer` agar panel tidak tumpang tindih, dan menambah aturan ringkas ponsel agar akun demo serta formulir muat dalam satu layar.
- `pages_app/dashboard.py` — format sumbu tanggal grafik tren harian dan prediksi vs realisasi dari `%d %b` menjadi `%m/%d` (contoh 12/26).
- `pages_app/laporan.py` — format sumbu tanggal grafik performa penjualan menjadi `%m/%d` dengan jarak label 2 hari agar rapi.
- `tests/test_app.py` — mengganti uji alur penggunaan menjadi uji bahwa teks/expander alur penggunaan tidak tampil (di halaman Masuk, manajer, dan staf) serta disclaimer akademik tetap tidak tampil.
- `README.md` — menghapus bagian alur penggunaan singkat dan penyebutan menu alur di sidebar; catatan akun demo dari `.env` tetap ada.

### Masalah dan perbaikan
1. Contoh "12/266" ditafsirkan sebagai `12/26` (bulan/tanggal). Semua sumbu tanggal grafik memakai format angka `%m/%d`; tooltip tetap tanggal ISO angka.
2. Tumpang tindih panel merek dan kartu Masuk di ponsel disebabkan `margin-bottom: -16px` bawaan pada wadah markdown Streamlit; dinetralkan khusus panel merek.
3. Halaman Masuk sebelumnya belum benar-benar satu layar penuh; sekarang konten dipusatkan dalam `100dvh` dan versi ponsel dipadatkan (judul besar disembunyikan di panel merek, jarak kartu dirapatkan).

### Verifikasi visual
- Ukuran 1440×1000, 1366×768, 1280×720, 1024×768, 768×1024, 390×844, dan 360×740: `mainScrollHeight` sama dengan tinggi viewport (tanpa scroll halaman) dan tidak ada overflow horizontal; halaman Masuk terlihat satu layar penuh.
- Sidebar setelah login tidak memiliki expander "Alur penggunaan".
- Grafik Dashboard dan Laporan menampilkan label tanggal angka seperti `11/25`, `11/27`, ..., `12/23`.

### Hasil pytest (asli)
Perintah: `.\.venv\Scripts\python.exe -m pytest -q`

```text
........................................................................ [ 56%]
.......................................................                  [100%]
127 passed in 38.07s
```

### Status
- Semua perubahan tahap ini (dan tahap sebelumnya) belum di-commit dan belum di-push.

### Usulan pesan commit
```text
feat: hapus alur penggunaan, format tanggal grafik angka, dan landing satu layar
```

## 2026-12-24 - Landing mengikuti contoh: hijau gelap, fitur, kartu putih

### Prompt
1. "buatkan seperti ini contoh landing page nya" dengan gambar referensi panel hijau gelap, aksen kuning, tiga poin fitur, kartu login putih, tombol hijau, dan akun demo dua baris.

### File yang diubah
- `core/ui.py` - menambah blok CSS landing di akhir berkas: latar krem, panel merek hijau gelap `#103D2F` penuh satu layar dengan lingkaran dekoratif kuning-olive, judul putih, deskripsi, dan tiga poin fitur berikon SVG; kartu login putih penuh satu layar, badge hijau dengan ikon gembok, tombol hijau, input putih dengan fokus hijau, kotak akun demo baris peran + chip kredensial, catatan di bawah kotak demo. Header Streamlit dibuat transparan khusus landing. Aturan tablet 901-1100px menjaga dua panel berdampingan; aturan ponsel <=900px memakai panel merek ringkas dan kartu tetap muat satu layar.
- `pages_app/masuk.py` - panel merek menampilkan merek J.CO SmartBake AI, judul, deskripsi, dan tiga fitur (Prediksi per varian, Saran produksi + cadangan 5%, Keputusan tetap di manajer); badge memakai ikon SVG; tombol Masuk memakai ikon login; akun demo menjadi dua baris `Manajer gerai` / `manajer / password` dan `Staf gerai` / `staf / password`, dengan password tetap dibaca dari `.env` melalui `config` dan di-escape; catatan keamanan tampil di bawah kotak demo.
- `tests/test_app.py` - uji akun demo kini juga memastikan format chip `manajer / uji-manajer`, `staf / uji-staf`, dan ketiga judul fitur landing tampil.

### Masalah dan perbaikan
1. Kartu login awalnya hanya setinggi konten (626px), bukan penuh layar seperti referensi; penyebabnya `flex-basis` wadah Streamlit mengalahkan `height`. Solusi: aturan khusus landing memakai `flex: 0 0 auto !important` dan `height: calc(100dvh - 2rem) !important`, lalu di ponsel diubah menjadi `height: auto !important`.
2. Header Streamlit berlatar putih menutupi 36px atas panel hijau; dibuat transparan khusus halaman Masuk.
3. Input Streamlit versi ini memakai `stTextInputRootElement` dan `stTextInputField`, sehingga aturan lama `data-baseweb` tidak menjangkaunya dan ikon mata masih berlatar oranye; ditambah aturan khusus landing untuk latar putih, border abu-hijau, tinggi, fokus hijau, dan ikon mata netral.
4. Kolom landing menumpuk di 1024x768 karena jarak 2rem bertabrakan dengan basis 50% aturan tablet lama; ditambah media query tablet dengan gap lebih kecil dan `flex-wrap: nowrap`. Di bawah 900px landing memakai layout ponsel ringkas agar 768x1024 tetap satu layar.
5. Tiga poin fitur dikembalikan dari referensi; ini bukan "Alur penggunaan" sehingga tetap sesuai permintaan menghapus alur penggunaan.

### Verifikasi visual
- Ukuran 1440x1000, 1366x768, 1280x720, 1024x768, 768x1024, 390x844, dan 360x740: `mainScrollHeight` sama dengan tinggi viewport, `docScrollHeight` tidak melebihi viewport, dan tidak ada overflow horizontal.
- Desktop: panel hijau dan kartu putih sama tinggi penuh layar; fitur berada di bawah panel hijau; kartu menampilkan badge, judul, input, tombol hijau, akun demo, dan catatan.
- Ponsel: panel merek ringkas di atas kartu, tetap tanpa scroll dan tanpa overflow; kredensial demo dari `.env` terbaca.
- Uji interaksi browser: login `manajer` memakai password dari `.env` berhasil masuk ke dashboard; tombol Keluar mengembalikan ke halaman Masuk.
- Halaman lain tidak diubah paletnya; tema hijau hanya untuk landing.

### Hasil pytest (asli)
Perintah: `.\.venv\Scripts\python.exe -m pytest -q`

```text
........................................................................ [ 56%]
.......................................................                  [100%]
127 passed in 40.82s
```

### Status
- Semua perubahan tahap ini (dan tahap sebelumnya) belum di-commit dan belum di-push.

### Usulan pesan commit
```text
feat: sesuaikan landing page dengan contoh hijau gelap dan tiga fitur
```

## 2026-12-24 - Rapikan landing (akun demo tidak terpotong) dan tema hijau seluruh aplikasi

### Prompt
1. "buatkan tampilan nya lebih rapi lagi di landing pagenya karena akun demo nya itu terpotong dan sesuaikan semua warna yang didalam seperti warna yang hijau itu"

### File yang diubah
- `core/ui.py` - palet `WARNA` dan variabel CSS `:root` diubah dari oranye/cokelat ke hijau: aksen utama `#0E7C46`, hover `#0B693B`, hijau muda `#E9F4EE`, hijau gelap `#103D2F`, latar krem `#F4F2EC`, garis `#DDE6E0`, teks redup `#66756D`, grafik `#3E7A63`, sidebar `#103D2F`, menu aktif `#1B5642`, kartu sidebar `#184535`; merah bahaya tetap `#B23A2E`. Warna hardcoded cokelat/oranye di CSS (sidebar, tombol, alert sukses, shadow, hero dashboard) diganti hijau/krem; aksen kuning `#F5B82E` dipakai pada ikon merek, nama merek di sidebar, avatar sidebar, dan penanda menu aktif. Alert peringatan memakai amber `#FFF6E5`/`#D99A1E` dan error tetap merah agar maknanya tidak hilang. Ditambah CSS kompak tinggi untuk desktop/tablet (`min-width: 901px` dan `max-height: 740px`) agar akun demo dan catatan tidak terpotong di layar pendek.
- `.streamlit/config.toml` - tema Streamlit `primaryColor="#0E7C46"`, `backgroundColor="#F4F2EC"`, `secondaryBackgroundColor="#E9F0EC"`, `textColor="#17211D"` agar komponen bawaan (fokus, tautan, tombol) hijau.
- `pages_app/dashboard.py` dan `pages_app/laporan.py` - tidak perlu ubah logika; grafik otomatis mengikuti `WARNA` hijau.

### Masalah dan perbaikan
1. Akun demo terpotong pada viewport pendek (1093x614, 1366x657): kartu lebih tinggi dari ruang, `scrollHeight` kartu 593 sedangkan tinggi tersedia 580 sehingga baris catatan terpotong. Solusi: media query tinggi kompak merapatkan padding, jarak antarelemen, ukuran judul, input, tombol, kotak demo, dan catatan; panel memakai `height: calc(100dvh - 1.5rem)` dan `min-height: 0`.
2. Sebagian komponen bawaan Streamlit masih memakai warna oranye dari config lama, walau CSS landing sudah hijau. Solusi: config tema diubah hijau dan seluruh variabel/warna CSS internal diselaraskan hijau.
3. Beberapa teks/ikon sidebar dan alert memakai nilai hex/rgba cokelat-oranye hardcoded, bukan variabel. Solusi: semua nilai tersebut diganti eksplisit ke hijau/krem; warna semantik error merah dan peringatan amber dipertahankan.

### Verifikasi visual
- Landing diuji pada 1440x1000, 1366x768, 1366x657, 1280x650, 1093x614, 1024x768, 768x1024, 390x844, dan 360x740: `demoInsideCard=true`, `noteInsideCard=true`, `cardOverflow=0`, tanpa scroll vertikal/horizontal.
- Pemeriksaan warna elemen terlihat di landing: hanya aksen kuning `#F5B82E` yang tersisa sebagai warna non-hijau; tidak ada oranye/cokelat.
- Login `manajer` lalu membuka seluruh halaman (Dashboard, Data Produk, Data Penjualan, Prediksi Permintaan AI, Rekomendasi Produksi, Persediaan Stok, Laporan): pemindaian warna oranye/cokelat hasil 0 temuan; tombol utama terverifikasi `rgb(14, 124, 70)`; sidebar hijau gelap dan kartu putih/krem konsisten.

### Hasil pytest (asli)
Perintah: `.\.venv\Scripts\pytest.exe -q`

```text
........................................................................ [ 56%]
.......................................................                  [100%]
127 passed in 58.03s
```

### Status
- Semua perubahan tahap ini (dan tahap sebelumnya) belum di-commit dan belum di-push.

### Usulan pesan commit
```text
feat: rapikan landing pendek dan terapkan tema hijau ke seluruh aplikasi
```

## 2026-12-24 - Latar aplikasi disamakan dengan hijau muda referensi

### Prompt
1. "warna latarnya ubah menjadi seperti ini supaya warnanya nyambung" dengan gambar referensi latar hijau muda pucat, kartu putih, teks hijau gelap, dan tombol hijau.

### File yang diubah
- `core/ui.py` - warna latar `WARNA["krem"]`, `WARNA["latar"]`, variabel `--latar`, dan latar halaman Masuk diubah dari krem `#F4F2EC` menjadi hijau muda pucat `#F2F4F2`.
- `.streamlit/config.toml` - `backgroundColor` diubah menjadi `"#F2F4F2"` agar latar komponen bawaan Streamlit ikut sama.

### Verifikasi visual
- Landing 1366x657: latar `rgb(242, 244, 242)`, kartu tetap utuh, akun demo dan catatan tidak terpotong.
- Dashboard setelah login: latar `rgb(242, 244, 242)`, sidebar tetap `rgb(16, 61, 47)`, kartu putih dan tombol hijau; tampilan menyatu dengan referensi.

### Hasil pytest (asli)
Perintah: `.\.venv\Scripts\pytest.exe -q`

```text
........................................................................ [ 56%]
.......................................................                  [100%]
127 passed in 39.61s
```

### Status
- Semua perubahan tahap ini (dan tahap sebelumnya) belum di-commit dan belum di-push.

### Usulan pesan commit
```text
style: ubah latar aplikasi menjadi hijau muda agar menyatu dengan tema
```
