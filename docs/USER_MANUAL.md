# Panduan Pengguna FINECAST (WBS 5.3)
Untuk pemilik dan staf CV. Bonalia. Sisipkan tangkapan layar pada tiap bagian bertanda [gambar].

## 1. Masuk dan keluar
Buka alamat aplikasi, isi email dan kata sandi, klik **Masuk**. Klik **Keluar** di kanan atas setelah selesai. [gambar]

## 2. Menyiapkan file penjualan
Format .xlsx atau .csv, satu baris per penjualan per hari, per toko, per produk, dengan kolom: tanggal (YYYY-MM-DD), kode_cabang, kode_produk, qty, harga_satuan, total_penjualan. Kolom hpp_satuan (modal per unit) opsional tetapi diperlukan untuk proyeksi keuntungan. Ukuran maksimal 15 MB.

## 3. Mengunggah data
Menu **Impor Data** > pilih file. Hasil menampilkan jumlah baris berhasil dan gagal beserta nomor baris yang salah. Perbaiki baris itu di file, lalu unggah ulang; data yang sudah masuk tidak akan ganda. [gambar]

## 4. Membaca Dashboard
Atur periode, toko, produk, dan Harian/Mingguan/Bulanan. Kartu atas menunjukkan total penjualan, keuntungan, dan jumlah terjual. Grafik bawah membandingkan antar toko atau antar produk. [gambar]

## 5. Membuat proyeksi
Menu **Proyeksi** > pilih target, model, lama proyeksi, toko/produk > **Buat proyeksi**. Tunggu hingga selesai (bisa sampai beberapa menit). Garis putus-putus hijau adalah proyeksi; tabel mingguan dan bulanan di bawahnya dapat dipakai untuk menetapkan target dan kebutuhan stok. [gambar]

## 6. Memahami akurasi
MAPE = rata-rata persentase selisih proyeksi dan kenyataan (makin kecil makin baik; target ≤ 20% per minggu). RMSE dan MAE = besar selisih dalam rupiah. Proyeksi adalah perkiraan, bukan kepastian; gunakan bersama pengalaman Anda. Menu **Evaluasi Model** membandingkan LightGBM dan Prophet.

## 7. Master data
Menu **Master Data**: tambah, ubah nama, atau hapus produk dan cabang. Isi HPP produk agar keuntungan dapat dihitung. Data yang sudah dipakai di penjualan tidak bisa dihapus.

## 8. Masalah umum
Lihat tabel Runbook (bagian 4 pada dokumen serah terima) atau hubungi tim pengembang pada masa pemeliharaan.
