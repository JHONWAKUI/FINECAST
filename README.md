<div align="center">

# FINECAST

### Financial & Sales Forecasting System

*Proyeksi penjualan yang terukur untuk keputusan usaha yang lebih tepat.*

Sistem web peramalan penjualan untuk **CV. Bonalia (Mitra Lapis Kukus Pahlawan Surabaya)**.

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-engine-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=black)](https://react.dev/)
[![TypeScript](https://img.shields.io/badge/TypeScript-Vite-3178C6?logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![Supabase](https://img.shields.io/badge/Supabase-PostgreSQL-3ECF8E?logo=supabase&logoColor=white)](https://supabase.com/)
[![Vercel](https://img.shields.io/badge/Deploy-Vercel-000000?logo=vercel&logoColor=white)](https://finecast-ucfg.vercel.app/)

[Aplikasi Web](https://finecast-ucfg.vercel.app/) · [Desain Figma](https://www.figma.com/design/3hWYs7v14t8bQknqFfeOQj/Finecast-Design) · [Repositori](https://github.com/JHONWAKUI/FINECAST)

</div>

---

## Daftar Isi

1. [Tentang Proyek](#tentang-proyek)
2. [Fitur Utama](#fitur-utama)
3. [Teknologi](#teknologi)
4. [Arsitektur dan Mode Operasi](#arsitektur-dan-mode-operasi)
5. [Struktur Repositori](#struktur-repositori)
6. [Memulai (Mode Lokal)](#memulai-mode-lokal)
7. [Mode Daring (Opsional)](#mode-daring-opsional)
8. [Format Data dan Impor](#format-data-dan-impor)
9. [Model Forecasting](#model-forecasting)
10. [Hasil Evaluasi](#hasil-evaluasi)
11. [Endpoint API](#endpoint-api)
12. [Pengujian](#pengujian)
13. [Keamanan](#keamanan)
14. [Keterbatasan yang Diketahui](#keterbatasan-yang-diketahui)
15. [Tim Pengembang](#tim-pengembang)

---

## Tentang Proyek

CV. Bonalia memiliki empat toko (**Kutisari, Dupak, Putat, Kebraon**) dengan data transaksi yang tercatat terpisah per toko dan sulit dikonsolidasikan karena penamaan produk berbeda. Perkiraan penjualan masih disusun manual berdasarkan pengalaman. Produk kategori **Cake** menyumbang sekitar **89,6%** omzet.

**FINECAST** memusatkan data penjualan empat toko ke satu basis data, lalu mengubahnya menjadi proyeksi harian, mingguan, dan bulanan yang memperhitungkan momen kalender (libur nasional, cuti bersama, Ramadan/Lebaran, dan lainnya). Hasilnya mendukung perencanaan produksi, stok, dan target penjualan.

Proyek ini dikerjakan sebagai Final Project mata kuliah **Manajemen Proyek Perangkat Lunak**, Program Studi S1 Teknik Informatika, Universitas Negeri Surabaya, dengan metode **Waterfall** selama 48 hari kerja (1 Oktober – 7 Desember 2026).

### Sasaran

| Sasaran | Status |
|---|---|
| Aplikasi web dapat diakses melalui browser paling lambat 7 Desember 2026 | Tercapai |
| Data 1 Januari 2024 – 7 Desember 2026 dari empat toko terkonsolidasi | Tercapai (1.072 hari) |
| MAPE proyeksi mingguan total Cake ≤ 20% | Tercapai (14,1%) |
| 100% kebutuhan prioritas tinggi lolos UAT | Menunggu pelaksanaan UAT bersama klien |
| Dokumentasi dan pelatihan pengguna | Dokumen tersedia; pelatihan sesuai jadwal serah terima |

---

## Fitur Utama

- **Impor data fleksibel**: PDF *Laporan Detail Produk Terjual*, Excel *Laporan Produk Terjual* (ringkas per toko per hari), CSV, dan Excel harian. Memilih file dan mengunggah adalah dua langkah terpisah, hasil ditampilkan per file, dan impor ulang tidak menggandakan data.
- **Master data produk**: nama baku hasil normalisasi, kategori, nama persis di tiap toko (alias), dan HPP opsional.
- **Dashboard**: KPI, tren (harian/mingguan/bulanan), filter toko, kategori, dan periode, perbandingan antar toko, komposisi kategori, serta produk terlaris.
- **Proyeksi**: Cake per produk, per toko, atau gabungan; kategori lain per kategori; target penjualan (Rp) atau jumlah terjual; periode dipilih lewat kalender; jendela data latih dapat diatur; tersedia proyeksi massal.
- **Pilihan model**: Gabungan (disarankan), LightGBM, dan Prophet; Holt-Winters (ETS) untuk skala bulanan.
- **Evaluasi**: MAPE, RMSE, MAE, pembanding baseline, perbandingan semua model, dan pelacakan galat realisasi proyeksi tersimpan.
- **Kalender momen**: libur nasional, cuti bersama, long weekend, Nataru, Ramadan/Lebaran, Idul Adha, libur sekolah, dan gajian dipakai sebagai fitur dan dicatat pada laporan.
- **Laporan PDF**: ringkasan, grafik dengan rentang kepercayaan, analisis data, momen penting beserta dampak historis, dan rekomendasi langkah.
- **Antarmuka**: bahasa Indonesia, mode terang/gelap, responsif (tab bawah di ponsel).
- **Dua mode operasi** dari satu basis kode: lokal (SQLite, tanpa login) dan daring (Supabase + Vercel).

---

## Teknologi

| Komponen | Teknologi |
|---|---|
| Frontend | React 18, Vite, TypeScript, Recharts |
| Backend / API | Python 3.11, FastAPI, SQLAlchemy, pandas, Uvicorn |
| Machine learning | LightGBM, Prophet, statsmodels (Holt-Winters) |
| Basis data | SQLite (lokal), PostgreSQL Supabase (daring) |
| Autentikasi | Supabase Auth (mode daring) |
| Laporan PDF | ReportLab, Matplotlib |
| Parsing PDF | `pdftotext` (Poppler) |
| Deployment | Vercel (web), Docker (engine) |
| Kolaborasi | Git, GitHub, GitHub Actions |
| Desain | Figma (Plus Jakarta Sans, palet hijau hutan dan emas) |

---

## Arsitektur dan Mode Operasi

FINECAST terdiri atas antarmuka web (React), engine (FastAPI), dan basis data. Engine menangani pekerjaan berat: impor dan parsing PDF, persiapan data, pelatihan model, dan pembuatan laporan PDF. Proyeksi berjalan sebagai *job* latar belakang sehingga antarmuka tidak terblokir.

| Aspek | Mode lokal (default) | Mode daring (opsional) |
|---|---|---|
| Basis data | SQLite (`engine/finecast.db`) | Supabase PostgreSQL |
| Login | Tanpa login | Supabase Auth |
| Antarmuka | Disajikan engine di `localhost:8000` | Dihosting di Vercel |
| Menjalankan | `JALANKAN_WINDOWS.bat` / `jalankan.sh` | Docker (engine), Vercel (web) |
| Kegunaan | Demonstrasi dan pemakaian satu komputer | Akses banyak perangkat |

Pada mode daring, web membaca data langsung dari Supabase dengan token login (dibatasi RLS) dan memanggil engine untuk impor, proyeksi, ringkasan, dan PDF dengan token yang sama. Engine memverifikasi token ke Supabase Auth sebelum bekerja dan menulis ke PostgreSQL dengan kredensial server yang tidak pernah dikirim ke browser.

---

## Struktur Repositori

```text
FINECAST/
├── .github/workflows/      # CI (pytest dan build web) dan backup basis data mingguan
├── data/processed/         # Data hasil konversi PDF (CSV)
├── docs/                   # Dokumentasi
├── engine/                 # Backend FastAPI
│   ├── main.py             # API, impor, model, evaluasi
│   ├── events.py           # Kalender momen
│   ├── ingest.py           # Parser PDF
│   ├── pdfreport.py        # Pembuat laporan PDF
│   ├── cuti_bersama.csv    # Cuti bersama dari SKB 3 Menteri
│   ├── schema_sqlite.sql   # Skema tabel mode lokal
│   ├── seed/               # Data awal (CSV) untuk mode lokal
│   ├── web/                # Hasil build frontend yang disajikan engine
│   ├── tests/              # Tes otomatis (pytest)
│   ├── Dockerfile          # Image engine
│   ├── Dockerfile.vercel
│   ├── requirements.txt
│   └── requirements-dev.txt
├── scripts/                # Konversi PDF, pengisian basis data, backup, restore
├── supabase/               # Skrip SQL mode daring (00_ALL_IN_ONE.sql, dll.)
├── web-source/             # Kode sumber frontend React + TypeScript
│   └── src/                # App.tsx, lib.ts, ui.tsx, components/, pages/
├── JALANKAN_WINDOWS.bat    # Menjalankan mode lokal (Windows)
├── jalankan.sh             # Menjalankan mode lokal (macOS/Linux)
├── PINDAH_KE_SUPABASE.bat  # Memindahkan data lokal ke Supabase (Windows)
├── pindah_ke_supabase.sh   # Memindahkan data lokal ke Supabase (macOS/Linux)
└── README.md
```

---

## Memulai (Mode Lokal)

Mode lokal adalah cara tercepat mencoba FINECAST. Seluruh aplikasi berjalan di satu komputer tanpa layanan daring.

### Prasyarat

- **Python 3.11** atau lebih baru
- **Poppler** (menyediakan `pdftotext`), hanya diperlukan untuk mengunggah PDF
- Browser modern

### Langkah

**Windows**

```powershell
git clone https://github.com/JHONWAKUI/FINECAST.git
cd FINECAST
.\JALANKAN_WINDOWS.bat
```

**macOS / Linux**

```bash
git clone https://github.com/JHONWAKUI/FINECAST.git
cd FINECAST
chmod +x jalankan.sh
./jalankan.sh
```

Setelah engine berjalan, buka **http://localhost:8000**. Saat basis data masih kosong, data awal dimuat otomatis dari `engine/seed/`.


### Pengembangan frontend

Kode sumber frontend ada di `web-source/`. Hasil build disalin ke `engine/web/` agar disajikan engine pada mode lokal.

```bash
cd web-source
npm install
npm run dev     
npm run build    
```

---

## Mode Daring (Opsional)

Mode daring dipakai bila aplikasi perlu diakses dari banyak perangkat.

1. **Basis data**: buat proyek Supabase, lalu jalankan `supabase/00_ALL_IN_ONE.sql`. Matikan pendaftaran publik dan buat akun pengguna dari dashboard Supabase.
2. **Engine**: deploy folder `engine/` sebagai container Docker ke layanan pilihan.
3. **Web**: deploy folder `web-source/` ke Vercel.
4. **Data awal**: gunakan `PINDAH_KE_SUPABASE.bat` atau `pindah_ke_supabase.sh` untuk memindahkan data lokal ke Supabase.

### Variabel lingkungan

| Komponen | Variabel |
|---|---|
| Engine | `DATABASE_URL`, `SUPABASE_URL`, `SUPABASE_ANON_KEY`, `ALLOWED_ORIGINS`, `SENTRY_DSN` |
| Web | `VITE_SUPABASE_URL`, `VITE_SUPABASE_ANON_KEY`, `VITE_ENGINE_URL`, `VITE_POSTHOG_KEY` |

Contoh isi tersedia pada `engine/.env.example` dan `web-source/.env.example`. **Wajib** mengisi `ALLOWED_ORIGINS` saat deployment karena nilai bawaannya mengizinkan semua asal.


## Format Data dan Impor

Data sumber berupa 12 berkas PDF *Laporan Detail Produk Terjual* (4 toko × 3 periode: 2024, 2025, dan 1 Januari – 7 Desember 2026), sekitar 18 ribu halaman.

| Ukuran | Nilai |
|---|---|
| Rentang data | 1 Januari 2024 – 7 Desember 2026 (1.072 hari) |
| Baris item transaksi terbaca | 418.242 (0 baris gagal) |
| Struk (transaksi) | 159.945 |
| Baris agregat harian (tanggal × toko × produk) | 83.735 |
| Penjualan kategori Cake | Rp 10,93 miliar (89,6% omzet), 24 produk Cake |

**Alur pengolahan:** parsing baris item → validasi omzet terhadap total struk → normalisasi nama produk (huruf kecil dan penghapusan tanda baca, nama asli tiap toko disimpan sebagai alias) → agregasi harian per toko dan produk → unggah dengan operasi *upsert*. Pada sisi model, nilai kosong di dalam rentang diinterpolasi dan pencilan di-*clip* terhadap median bergulir (tidak dibuang).

**Format impor yang didukung:** PDF Laporan Detail Produk Terjual, Excel Laporan Produk Terjual (ringkas), CSV, dan Excel harian. Batas ukuran unggahan 80 MB.

---

## Model Forecasting

Model **Gabungan** adalah rata-rata sederhana tiga peramal:

| Model | Keterangan |
|---|---|
| **LightGBM** | Gradient boosting dengan fitur kalender, momen, dan riwayat; prediksi rekursif |
| **Prophet** | Model tren dan musiman yang memperhitungkan hari libur |
| **Holt-Winters (ETS)** | Tren aditif teredam; musiman 7 hari (harian) atau 12 titik (mingguan) |

- Rentang kepercayaan model Gabungan diambil dari lebar interval Prophet.
- Skala bulanan (sekitar 35 titik data) selalu memakai Holt-Winters.
- Fitur dan target LightGBM dinyatakan sebagai **rasio terhadap level terkini** (rata-rata 28 hari atau 8 minggu). Pada toko dengan omzet menurun tajam, pendekatan ini menurunkan galat mingguan Kutisari dari 41,3% menjadi 11,7%.
- Data latih selalu data sebelum tanggal mulai proyeksi, tanpa kebocoran data masa depan.
- Cakupan: seluruh produk Cake diramal per produk, per toko, atau gabungan; produk kategori lain hanya per kategori.
- Proyeksi keuntungan belum tersedia karena laporan transaksi tidak memuat HPP.

**Protokol evaluasi:** data uji adalah periode terakhir (56 hari harian, 12 minggu, 6 bulan). MAPE mengabaikan periode bernilai nol. Baseline harian mengulang pola minggu terakhir; baseline mingguan dan bulanan memakai nilai periode yang sama setahun sebelumnya.

---

## Hasil Evaluasi

### Uji mundur (backtest) kategori Cake, model Gabungan

| Seri | Harian* | Baseline | Mingguan | Baseline | Bulanan (ETS) | Baseline |
|---|---|---|---|---|---|---|
| Total 4 toko | 4,7% | 5,5% | **14,1%** | 11,6% | 12,9% | 12,3% |
| Kutisari | 8,6% | 17,1% | 21,0% | 35,8% | 33,3% | 25,5% |
| Dupak | 8,0% | 19,6% | 10,6% | 5,7% | 5,6% | 9,4% |
| Putat | 9,7% | 10,3% | 9,8% | 14,8% | 7,9% | 13,4% |
| Kebraon | 13,8% | 14,9% | 12,9% | 16,5% | 8,6% | 8,0% |

\*Harian dinilai setelah dijumlahkan per minggu pada 56 hari uji.

Sasaran **MAPE mingguan total Cake ≤ 20% tercapai (14,1%)**. Mingguan Kutisari (21,0%) dan bulanan Kutisari (33,3%) masih di atas target.

### Perbandingan model (MAPE)

| Seri | Harian Gabungan | Harian LightGBM | Harian Prophet | Mingguan Gabungan | Mingguan LightGBM | Mingguan Prophet |
|---|---|---|---|---|---|---|
| Total 4 toko | 4,7% | 7,1% | 5,9% | 14,1% | 12,1% | 6,2% |
| Kutisari | 8,6% | 8,2% | 9,8% | 21,0% | 11,3% | 14,6% |
| Dupak | 8,0% | 8,3% | 8,3% | 10,6% | 9,3% | 6,9% |
| Putat | 9,7% | 15,5% | 10,8% | 9,8% | 12,0% | 9,5% |
| Kebraon | 13,8% | 13,1% | 15,9% | 12,9% | 12,8% | 11,1% |

Pilihan model sebaiknya disesuaikan dengan skala dan toko.

### Uji realisasi: proyeksi 1–7 Desember 2026

Model dilatih dengan data sampai 30 November 2026, lalu meramal 1–7 Desember 2026 dan dibandingkan dengan data aktual.

| Seri | MAPE harian | Selisih total 7 hari |
|---|---|---|
| Total 4 toko | 12,2% | +6,2% |
| Kutisari | 13,5% | +4,0% |
| Dupak | 13,5% | -4,8% |
| Putat | 38,8% | +28,3% |
| Kebraon | 32,3% | +12,1% |

Sampel hanya tujuh hari dan omzet harian toko kecil fluktuatif, sehingga angka ini merupakan indikasi awal, bukan ukuran akurasi yang mapan.

---

## Endpoint API

Dokumentasi interaktif FastAPI tersedia di `http://localhost:8000/docs` saat engine berjalan.

| Metode dan path | Fungsi |
|---|---|
| `GET /health` | Pemeriksaan layanan |
| `POST /import` | Impor PDF/CSV/Excel (banyak file); hasil per file |
| `GET /series` | Deret historis dengan filter toko, produk, kategori |
| `GET /summary` | Ringkasan per kategori, per toko, produk terlaris |
| `POST /forecast` | Proyeksi sinkron (untuk integrasi) |
| `POST /forecast/start` | Memulai job proyeksi latar belakang (termasuk proyeksi massal) |
| `GET /forecast/job/{id}` | Status dan hasil job |
| `GET /report/{run_id}` | Laporan proyeksi PDF |
| `GET /status` | Rentang data dan tanggal terakhir per toko |
| `GET /table/{name}` | Membaca tabel master dan riwayat impor |
| `PATCH /products/{id}` | Mengubah nama baku atau HPP |
| `DELETE /products/{id}` | Menghapus produk (perlu `force` bila ada penjualan) |
| `GET /accuracy` | Membandingkan proyeksi tersimpan dengan data aktual terbaru |
| `DELETE /runs/{id}` | Menghapus proyeksi tersimpan |
| `GET /imports` | Riwayat impor per toko dan periode |
| `DELETE /imports/{id}` | Menghapus impor |

Pada mode daring, semua endpoint selain `/health` memerlukan token login.

### Basis data

Tabel utama: `branches`, `products`, `product_aliases`, `sales_daily`, `sales_agg`, `import_history`, `forecast_runs`, `forecast_results`, dan `forecast_jobs`. Pada mode lokal, struktur yang sama dibuat otomatis di SQLite dari `engine/schema_sqlite.sql`.

---

## Pengujian

```bash
cd engine
pip install -r requirements.txt -r requirements-dev.txt
pytest
```

| Jenis pengujian | Hasil (14 Desember 2026, mode lokal) |
|---|---|
| Tes otomatis (pytest) | 10 dari 10 lulus |
| Build web (tipe TypeScript + Vite) | Berhasil |
| Uji beban | 50 permintaan serentak (100 permintaan): 100 berhasil, p95 2,73 detik |
| Waktu proyeksi dan PDF | Proyeksi 7 hari 4,5 detik; PDF 0,4 detik |
| Blackbox (20 skenario) | 12 lulus, 4 sebagian, 4 belum diuji |
| UAT (6 skenario bisnis) | Belum dilaksanakan bersama klien |

Skenario blackbox yang belum diuji mencakup login dan akses tanpa login (perlu mode daring) serta unggah PDF asli.

---

## Keamanan

- Mode daring: autentikasi Supabase Auth, pendaftaran publik dimatikan, akun dibuat oleh admin.
- Row Level Security: pengguna terautentikasi dapat membaca data dan mengubah master (produk, toko); penulisan data penjualan hanya dari engine.
- Engine memverifikasi token pada setiap permintaan data; CORS dibatasi lewat `ALLOWED_ORIGINS`.
- Kunci rahasia database tidak pernah ada di frontend; hanya *anon key* yang bersifat publik.
- Header keamanan (nosniff, frame deny, referrer policy) dipasang pada web.
- **Jangan** mengunggah berkas `.env` atau kredensial ke repositori.

---

## Keterbatasan yang Diketahui

Temuan berikut dicatat pada laporan pengujian dan menjadi bahan perbaikan:

- Pemangkasan pencilan dilakukan sebelum pembagian data latih dan uji, sehingga angka uji mundur dapat sedikit lebih optimis.
- Kalender halaman Proyeksi hanya mengizinkan tanggal setelah data terakhir; uji realisasi dari antarmuka menunggu data baru diimpor.
- Impor data menimpa nama baku produk, sehingga nama yang diubah di Master Data dapat kembali ke nama dari berkas.
- Produk yang lama tidak terjual atau datanya terlalu pendek tidak dapat diproyeksikan, dan pesan galatnya belum spesifik.
- Berkas berformat salah diabaikan tanpa pesan pada halaman Impor.
- Impor PDF di Windows perlu diverifikasi karena engine memakai berkas sementara yang dibaca `pdftotext`.
- Cuti bersama 2026–2027 (`engine/cuti_bersama.csv`) dan HPP belum lengkap; rekomendasi pada laporan PDF berbasis aturan dan perlu dibaca bersama pertimbangan pemilik usaha.
- Job build web pada CI masih menunjuk ke folder `web`, sedangkan folder sumbernya bernama `web-source`, sehingga perlu disesuaikan sebelum CI dipakai.
- Di luar lingkup: integrasi POS real-time, OCR nota, hak akses kompleks, aplikasi mobile native, dan proyeksi keuntungan.

---

## Tim Pengembang

**Kelompok 1**, Program Studi S1 Teknik Informatika, Fakultas Teknik, Universitas Negeri Surabaya.

| Nama | NIM | Peran |
|---|---|---|
| Muh Farkhan Baidlowi | 23051203352 | Project Manager, System Analyst, Frontend Developer, UI/UX Designer |
| M. Galih Rahmatulloh | 23051204343 | Machine Learning Engineer, Backend Developer |

**Dosen pengampu:** Martini Dwi Endah Susanti, S.Kom., M.Kom.
**Klien / sponsor:** Dini Oktavia, CV. Bonalia.

---

<div align="center">

FINECAST · Financial & Sales Forecasting System · CV. Bonalia · Surabaya, 2026

</div>
