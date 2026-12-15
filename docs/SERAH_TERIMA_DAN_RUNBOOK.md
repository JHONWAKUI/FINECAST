# Serah Terima dan Runbook FINECAST (WBS 5.1 sampai 5.4)

## 1. Checklist sebelum serah terima
- [ ] `pytest` hijau, CI GitHub hijau, blackbox dan UAT terisi dan ditandatangani
- [ ] Semua env var terisi di Vercel dan engine; `ALLOWED_ORIGINS` hanya domain produksi
- [ ] Pendaftaran publik Supabase dimatikan; akun klien dibuat; akun uji dihapus
- [ ] Backup mingguan aktif (secret `BACKUP_DB_URL`) dan satu kali uji restore berhasil
- [ ] PostHog dan (opsional) Sentry menerima data; dasbor dibuat
- [ ] Data sintetis DIHAPUS dari database produksi sebelum data klien diimpor (Supabase > SQL: `truncate sales_daily, forecast_results, forecast_runs, forecast_jobs, import_history restart identity cascade;`)
- [ ] Repo dan akun layanan dipindahkan atau diundang ke pemilik (Supabase, Vercel, Render, GitHub, PostHog)

## 2. Cloudflare (opsional)
Tidak wajib. Jika memakai domain sendiri: daftarkan di Cloudflare (gratis), buat CNAME ke `cname.vercel-dns.com` dengan **DNS only**, tambahkan domain di Vercel. Nyalakan proxy (awan oranye) hanya jika perlu, dengan SSL mode **Full (strict)**.

## 3. Pemeliharaan 1 bulan (22 Jan sampai 22 Feb 2027): cakupan
Perbaikan bug dan bantuan penggunaan. Fitur baru = perubahan lingkup.

## 4. Runbook masalah umum
| Gejala | Penyebab umum | Tindakan |
|---|---|---|
| Login berhasil tapi data kosong | SQL 002/003 belum dijalankan, atau data belum diimpor | Jalankan migrasi; impor data |
| "Sesi tidak valid" | Token kedaluwarsa atau SUPABASE_URL/ANON_KEY engine salah | Login ulang; cek env engine |
| Gagal terhubung ke engine / CORS | `ALLOWED_ORIGINS` tidak memuat domain web | Perbarui env engine, deploy ulang |
| Proyeksi lama pertama kali | Engine gratis "tidur" | Tunggu 30-60 detik; pertimbangkan paket berbayar kecil |
| Prophet gagal/kehabisan memori | RAM server kecil | Pakai LightGBM atau naikkan paket |
| "Data kurang dari ~4 bulan" | Riwayat terlalu pendek | Impor data lebih panjang |
| MAPE di atas 20% | Data berisik, promo tak tercatat | Lihat Evaluasi Model; bahas target dengan klien |
| Lupa kata sandi | n/a | Supabase > Authentication > Users > Send password recovery |

## 5. Rutin
Mingguan: cek artifact backup. Bulanan: perbarui dependensi (`pip list --outdated`, `npm outdated`), cek dasbor PostHog, putar ulang (rotate) kunci jika ada anggota tim keluar.
Restore: `BACKUP_DB_URL=... sh scripts/restore.sh backups/<file>.dump`.

## 6. Berita acara serah terima (isi)
Daftar luaran Tabel 1.4 yang diserahkan, tautan aplikasi (bila deployment diminta), akun yang dipindahkan, tanggal mulai dan akhir pemeliharaan, tanda tangan Sponsor dan PM.
