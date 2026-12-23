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
