# Memindahkan data laptop (finecast.db) ke Supabase

Tujuan: tampilan online **sama persis** dengan http://localhost:8000: produk, nama baku, HPP, nama tiap toko, penjualan, dan proyeksi yang sudah tersimpan.

## Yang dipindahkan
branches, products (termasuk nama baku dan HPP yang pernah Anda ubah), import_history, product_aliases, sales_daily, sales_agg, forecast_runs, forecast_results.
ID asli dipertahankan, sehingga semua relasi tetap utuh. `forecast_jobs` tidak dipindah (hanya catatan sementara).

## Kapan dilakukan
Sesudah Supabase dibuat dan skemanya dijalankan (`supabase/00_ALL_IN_ONE.sql`), dan **sebelum** engine di Render pertama kali menyala. Engine hanya memuat data awal otomatis jika tabel penjualan kosong, jadi data hasil pindahan tidak tertimpa.

## Langkah
1. Siapkan **Session pooler connection string** dari Supabase (Settings > Database > Connection string > Session pooler). Ganti `[YOUR-PASSWORD]` dengan kata sandi database. Awalan `postgresql://` dan `postgresql+psycopg2://` sama-sama diterima.
2. Windows: klik dua kali `PINDAH_KE_SUPABASE.bat`. Mac/Linux: `./pindah_ke_supabase.sh`.
3. Tempel alamat tadi saat diminta, lalu Enter.
4. Tunggu `SELESAI`. Sebelum menyimpan, skrip membandingkan jumlah baris, total qty dan revenue, rentang tanggal, serta revenue per toko. Bila ada yang tidak cocok, semuanya dibatalkan dan Supabase tidak berubah.
5. Lanjut ke deploy Render dan Vercel.

## Pengaman
- `finecast.db` hanya dibaca, file aslinya tidak berubah.
- Seluruh pemindahan satu transaksi: gagal di tengah jalan berarti dibatalkan semua.
- Bila Supabase sudah berisi data, skrip berhenti dan tidak menimpa apa pun.

## Opsi
| Opsi | Fungsi |
|---|---|
| `--cek-saja` | Menguji koneksi dan memeriksa data lokal, tanpa menulis |
| `--buat-skema` | Membuat tabel bila belum ada (sudah dipakai otomatis oleh `.bat` dan `.sh`) |
| `--hapus` | Mengosongkan Supabase lalu mengisi ulang dari laptop (diminta mengetik YA). Hanya pakai bila data online memang boleh diganti |
| `--yes` | Lewati pertanyaan konfirmasi |
| `--sqlite PATH` | Lokasi `finecast.db` bila bukan `engine/finecast.db` |

Contoh: `PINDAH_KE_SUPABASE.bat --cek-saja`

## Peringatan
Setelah aplikasi online dipakai (mis. impor data 8 Des dan seterusnya), **jangan** menjalankan `--hapus`: data online akan diganti data laptop.

## Masalah umum
| Gejala | Solusi |
|---|---|
| `Tidak bisa tersambung ke Supabase` | Periksa alamat dan kata sandi; pakai Session pooler, bukan Direct connection |
| `Ganti [YOUR-PASSWORD]` | Isi kata sandi database pada alamat |
| `Tabel belum ada` | Jalankan `supabase/00_ALL_IN_ONE.sql` di SQL Editor (atau biarkan `--buat-skema` yang membuatnya) |
| `Supabase sudah berisi data` | Itu pengaman. Pakai `--hapus` hanya bila data online boleh diganti |
| `No module named psycopg2` | Pakai `.bat`/`.sh` (memasang otomatis), atau `pip install psycopg2-binary` |
