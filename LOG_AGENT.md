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
