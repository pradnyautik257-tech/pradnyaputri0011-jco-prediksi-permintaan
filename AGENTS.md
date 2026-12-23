# AGENTS.md

Panduan untuk AI coding agent. Baca `PRD.md` sebelum mengubah kode. PRD adalah acuan utama.

## Teknologi
Python 3.11+, Streamlit, SQLite (`sqlite3`), pandas, scikit-learn, bcrypt, python-dotenv, pytest.

## Struktur
```
app.py              # login dan navigasi
pages_app/          # satu file per layar (PRD bagian 4)
core/config.py      # cadangan 5% dan parameter data dummy
core/db.py          # skema dan query (PRD bagian 16)
core/auth.py        # hash, batas login, cek peran
core/sales.py       # validasi input dan CSV
core/model.py       # fitur, latih, prediksi, evaluasi
core/plans.py       # rekomendasi dan persetujuan
scripts/seed.py     # data dummy dan akun demo
tests/
```

## Perintah
- Pasang: `pip install -r requirements.txt`
- Isi data: `python scripts/seed.py`
- Jalankan: `streamlit run app.py`
- Uji: `pytest`

## Aturan
- Kerjakan satu tahap, uji, lalu berhenti dan tunggu konfirmasi.
- Sebut ID kebutuhan PRD (mis. AK-02) pada nama atau komentar uji.
- Kode sederhana, fungsi pendek, komentar bahasa Indonesia; pemilik harus bisa menjelaskannya.
- Query berparameter. Cek peran di setiap halaman.
- Jangan commit `.env`; sediakan `.env.example`.
- Hanya data dummy.
- AI harus benar-benar melatih dan memprediksi. Fitur hanya dari data sebelum tanggal target; data uji dibagi menurut waktu.
- Jangan mengarang hasil uji atau angka akurasi.
- Jangan menambah fitur di luar PRD. Jika PRD tidak jelas, tanyakan.

## Tahapan
1. Struktur proyek, `requirements.txt`, `.gitignore`, skema database.
2. `scripts/seed.py` (bagian 11).
3. Login, batas percobaan, peran (bagian 5).
4. Varian dan penjualan, termasuk CSV (bagian 6–7).
5. Model, evaluasi, prediksi (bagian 8).
6. Rekomendasi dan persetujuan (bagian 9).
7. Dashboard (bagian 10).
8. Uji kriteria penerimaan (bagian 19) dan README (bagian 21).

## Setelah tiap tahap
Jelaskan file yang berubah dan cara kerjanya, catat tanggal, prompt, hasil, masalah, dan perbaikan di `LOG_AGENT.md`, lalu usulkan pesan commit.
