# Laporan Pengujian FINECAST (WBS 4.1, 4.2, 4.3)
Kolom "Hasil aktual" dan "Status" diisi saat pengujian. Lampirkan tangkapan layar tiap kasus.

## A. Pengujian otomatis (unit/integrasi)
Jalankan: `cd engine && pip install -r requirements-dev.txt && pytest -v` (tempel keluaran ke laporan).
Mencakup: MAPE (nol/tidak), fitur tanpa kebocoran data, panjang dan non-negatif proyeksi, MAPE mingguan < 20% pada deret bersih, endpoint wajib login.

## B. Blackbox
| ID | Skenario | Langkah | Hasil diharapkan | Hasil aktual | Status |
|---|---|---|---|---|---|
| BB-01 | Login valid | Isi email+sandi benar, Masuk | Masuk ke Dashboard | | |
| BB-02 | Login salah | Sandi salah | Pesan "Email atau kata sandi salah" | | |
| BB-03 | Akses tanpa login | Buka URL dalam jendela privat | Hanya form login tampil | | |
| BB-04 | Impor CSV valid | Unggah penjualan_sample.csv | Pesan sukses, baris gagal = 0, muncul di riwayat | | |
| BB-05 | Impor ulang file sama | Unggah file BB-04 lagi | Total penjualan di Dashboard tidak berubah (tidak ganda) | | |
| BB-06 | Kolom wajib hilang | Hapus kolom qty lalu unggah | Pesan "Kolom wajib tidak ada: ['qty']" | | |
| BB-07 | Baris tidak valid | Isi tanggal huruf di 2 baris | Baris lain masuk, 2 gagal beserta nomor baris | | |
| BB-08 | Format salah | Unggah .pdf | Ditolak (.csv/.xlsx saja) | | |
| BB-09 | Filter toko | Pilih satu toko | KPI dan grafik berubah sesuai toko | | |
| BB-10 | Granularitas | Harian, Mingguan, Bulanan | Jumlah titik grafik berubah | | |
| BB-11 | Master: tambah produk | Isi kode, nama, Tambah | Baris baru muncul | | |
| BB-12 | Master: hapus dipakai | Hapus produk yang punya penjualan | Ditolak dengan pesan jelas | | |
| BB-13 | Proyeksi LightGBM | Total, 90 hari, Buat proyeksi | Grafik, MAPE/RMSE/MAE, tabel mingguan+bulanan | | |
| BB-14 | Proyeksi Prophet | Model Prophet | Sama seperti BB-13; tidak macet | | |
| BB-15 | Data kurang | Database hanya 1 bulan data | Pesan "Data kurang dari ~4 bulan" | | |
| BB-16 | Bandingkan model | Evaluasi Model, Bandingkan | Dua baris baru, model terbaik tampil | | |
| BB-17 | Tampilan mobile | Lebar 390 px | Tidak ada scroll samping selain tabel | | |

## C. Evaluasi akurasi model (WBS 4.2)
| Model | Target | Cakupan | MAPE mingguan | RMSE | MAE | Memenuhi ≤ 20%? |
|---|---|---|---|---|---|---|
| LightGBM | Penjualan | Total | | | | |
| Prophet | Penjualan | Total | | | | |
Isi dari halaman Evaluasi Model memakai DATA ASLI klien (bukan sintetis). Jika di atas 20%, laporkan apa adanya dan konfirmasi ulang target dengan klien dan dosen sesuai Catatan Sasaran 3 KAK.

## D. UAT dengan klien (Berita Acara)
| ID | Skenario bisnis | Kriteria lulus | Penguji | Lulus? |
|---|---|---|---|---|
| UAT-01 | Staf mengunggah rekap penjualan bulan terakhir | Berhasil tanpa bantuan developer | Staf | |
| UAT-02 | Pemilik melihat penjualan mingguan 3 bulan terakhir | Angka cocok dengan catatan pemilik (selisih ≤ 1%) | Pemilik | |
| UAT-03 | Pemilik membandingkan 3 toko | Urutan toko sesuai perkiraan pemilik | Pemilik | |
| UAT-04 | Pemilik melihat proyeksi 30 hari untuk perencanaan stok | Pemilik menilai proyeksi masuk akal dan mudah dibaca | Pemilik | |
| UAT-05 | Staf menambah produk baru | Produk muncul di filter | Staf | |
| UAT-06 | Pemilik membaca halaman Evaluasi Model | Memahami arti MAPE dan status target | Pemilik | |

Tanda tangan: Sponsor (Dini Oktavia) ........  PM (Muh Farkhan Baidlowi) ........  Tanggal ........
Kriteria sukses Charter: 100% kebutuhan prioritas tinggi lulus UAT.
