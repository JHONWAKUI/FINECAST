# Profil data dan hasil backtest (data nyata CV. Bonalia, 1 Jan 2024 - 7 Des 2026)
Bahan untuk Bab Hasil di Laporan Akhir. Dihasilkan dari 12 PDF Laporan Detail Produk Terjual.

## Profil data
- 418.242 baris item transaksi terbaca, 0 gagal; 159.945 struk, 99,8% struk jumlah item = total struk.
- Diagregasi menjadi 83.735 baris harian (tanggal x toko x produk). Hari terisi per toko: 1.061 sampai 1.064 dari 1.072 hari.
- Cake = Rp 10,93 miliar (89,6% omzet); 24 produk Cake unik (setelah normalisasi nama, mis. "ORIGINAL LKP." = "Original LKP").
- Omzet Cake per toko (Rp juta) 2024 / 2025 / 2026 (sampai 7 Des): Kutisari 1.267 / 1.170 / 932; Dupak 1.235 / 1.144 / 1.007; Kebraon 822 / 807 / 711; Putat 667 / 640 / 529. Tren menurun, terutama Kutisari sejak Agu 2026 (sekitar Rp 71-79 juta/bulan vs 90-97 juta sebelumnya).
- Kolom HPP tidak ada pada laporan detail: proyeksi keuntungan belum bisa dibuat sampai HPP per produk diisi.

## Backtest (periode uji: 8 minggu / 12 minggu / 6 bulan terakhir; MAPE, makin kecil makin baik)
Harian dinilai setelah dijumlahkan per minggu. "Baseline" = mengulang pola minggu lalu (harian) atau tahun lalu (mingguan, bulanan). Bulanan memakai ETS.
| Seri Cake | Harian (agg. mingguan) | Baseline | Mingguan | Baseline | Bulanan | Baseline |
|---|---|---|---|---|---|---|
| Total 4 toko | 9,9% | 4,5% | 10,1% | 11,6% | 12,5% | 10,5% |
| Kutisari | 13,5% | 15,7% | 10,5% | 35,8% | 31,9% | 24,4% |
| Dupak | 8,8% | 16,3% | 14,7% | 5,7% | 5,8% | 8,6% |
| Putat | 12,1% | 9,5% | 11,9% | 14,8% | 4,2% | 11,0% |
| Kebraon | 7,5% | 13,7% | 12,1% | 16,5% | 9,3% | 8,6% |

Catatan jujur: sebagian besar seri memenuhi target MAPE maks. 20%, kecuali bulanan Kutisari (31,9%). Model belum selalu mengalahkan baseline (mis. total harian, Dupak mingguan). Fitur momen (libur, long weekend, Nataru, Lebaran) belum terbukti menurunkan galat pada uji ini (total harian 9,9% dengan momen vs 5,2% tanpa; mingguan 10,1% vs 12,8%), sehingga momen dipakai untuk catatan dan analisis dampak historis di laporan, bukan klaim peningkatan akurasi. Cuti bersama belum terisi (engine/cuti_bersama.csv kosong). Prophet belum diuji. Proyeksi bulanan dari penjumlahan harian jauh lebih buruk (galat menumpuk) sehingga tidak dipakai.
