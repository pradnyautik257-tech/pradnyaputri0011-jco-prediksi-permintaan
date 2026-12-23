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
