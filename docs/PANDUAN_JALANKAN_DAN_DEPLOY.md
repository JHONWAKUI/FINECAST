# FINECAST: Panduan Lengkap sampai Online

Alur sistem: **Web (Vercel) → Engine (Vercel) → Database dan login (Supabase)**.

Kerjakan Tahap 1 sampai 8 berurutan. Lanjut ke tahap berikutnya hanya jika tanda ✅ sudah terpenuhi.

---

## Tahap 1. Siapkan perangkat dan akun
1. Akun: github.com, vercel.com (daftar dengan GitHub), supabase.com.
2. Buka **CMD**, pasang Git dan Python 3.11:
```
winget install -e --id Git.Git
winget install -e --id Python.Python.3.11
```
3. Tutup CMD, buka lagi, lalu cek:
```
git --version
py -0
```
✅ Git menampilkan versi, dan daftar Python memuat 3.11.

## Tahap 2. Siapkan folder proyek
1. Klik kanan `FINECAST_LENGKAP.zip` > **Extract All** ke `D:\`.
2. Folder proyek menjadi `D:\FINECAST_LENGKAP\FINECAST` (sesuaikan jika berbeda).

✅ Di dalamnya ada folder `engine`, `web-source`, `supabase`, dan file `README.md`.

## Tahap 3. Kirim kode ke GitHub
Buka folder `FINECAST`, klik address bar, ketik `cmd`, tekan Enter. Jalankan satu per satu:
```
git config --global user.name "Ken"
git config --global user.email "EMAIL_AKUN_GITHUB"
git init -b main
git remote add origin https://github.com/JHONWAKUI/FINECAST.git
git fetch origin
git reset origin/main
git add -A
git commit -m "FINECAST engine di Vercel"
git push -u origin main
```
Jika browser meminta login GitHub, setujui.

✅ Di GitHub, folder `engine` berisi `Dockerfile.vercel`.

## Tahap 4. Siapkan Supabase
Buka proyek Supabase Anda.

**4.1 Kata sandi database**
**Project Settings > Database > Reset database password.** Pakai huruf dan angka saja, lalu simpan.

**4.2 Alamat database (`DATABASE_URL`)**
Klik **Connect** > pilih **Transaction pooler** > salin. Bentuk akhirnya:
```
postgresql+psycopg2://postgres.xxxx:SANDI@aws-0-xxxx.pooler.supabase.com:6543/postgres
```
Yang diubah: awalan `postgresql://` menjadi `postgresql+psycopg2://`, dan `[YOUR-PASSWORD]` menjadi sandi Anda.

**4.3 Dua kunci**
Salin **Project URL** dan **publishable key** (atau anon key) dari **Project Settings > API Keys** atau tombol **Connect**.

**4.4 Akun login**
**Authentication > Users**: pastikan ada akun admin. Jika belum, **Add user**. Matikan **Allow new users to sign up**.

**4.5 Data penjualan**
Buka **Table Editor > sales_daily**.
- Sudah berisi data: lanjut ke Tahap 5.
- Belum ada tabel atau masih kosong: klik dua kali `PINDAH_KE_SUPABASE.bat`, tempel `DATABASE_URL` saat diminta.

✅ Tabel `sales_daily` berisi sekitar 83.000 baris atau lebih.

## Tahap 5. Deploy engine di Vercel
1. Vercel > **Add New > Project**.
2. **Import** repo `FINECAST`.
3. **Project Name**: `finecast-engine`.
4. **Root Directory**: klik **Edit**, pilih `engine`.
5. Buka **Environment Variables**, tambahkan empat baris:

| Name | Value |
|---|---|
| `DATABASE_URL` | hasil Tahap 4.2 |
| `SUPABASE_URL` | Project URL |
| `SUPABASE_ANON_KEY` | publishable / anon key |
| `ALLOWED_ORIGINS` | `https://finecast-web-source.vercel.app` |

6. Klik **Deploy** dan tunggu. Build pertama memakan waktu beberapa menit.
7. **Settings > Functions > Function Region**: pilih **Seoul (icn1)**, sama dengan region database. Lalu **Deployments > titik tiga > Redeploy**.
8. Salin alamat di bagian **Domains**, contoh `https://finecast-engine.vercel.app`.

✅ `ALAMAT_ENGINE/health` menampilkan `{"status":"ok"}`.

## Tahap 6. Sambungkan web
Buka proyek **finecast-web-source** di Vercel.

1. **Settings > Git**: pastikan tersambung ke `JHONWAKUI/FINECAST`, branch `main`. Jika belum, klik **Connect Git Repository**.
2. **Settings > Build and Deployment**: **Root Directory** `web-source`, **Framework Preset** `Vite`. Klik **Save**.
3. **Settings > Environment Variables**:

| Name | Value |
|---|---|
| `VITE_SUPABASE_URL` | Project URL |
| `VITE_SUPABASE_ANON_KEY` | publishable / anon key |
| `VITE_ENGINE_URL` | alamat engine dari Tahap 5, tanpa `/` di akhir |

4. **Deployments > titik tiga pada deployment teratas > Redeploy**.
5. Di Supabase: **Authentication > URL Configuration > Site URL** isi `https://finecast-web-source.vercel.app`.

✅ Deployment berstatus **Ready**.

## Tahap 7. Uji web
Buka https://finecast-web-source.vercel.app, tekan `Ctrl+F5`, lalu periksa:

| Menu | Yang harus terjadi |
|---|---|
| Login | Berhasil masuk dengan akun admin |
| Dashboard | Grafik tampil setelah **Terapkan** |
| Impor Data | Tabel data tiap toko tampil |
| Master Data | Daftar produk tampil |
| Proyeksi | Pilih tanggal mulai 8 Desember, **Terapkan**, hasil tampil, PDF terunduh |
| Evaluasi | Proyeksi tadi ada di riwayat |

✅ Semua baris terpenuhi. Laptop boleh dimatikan, web tetap berjalan.

## Tahap 8. Pemakaian rutin
1. **Impor Data**: pilih file, **Unggah**. Data langsung tersimpan di Supabase.
2. **Evaluasi**: lihat galat dan selisih proyeksi.
3. **Proyeksi**: buat proyeksi periode berikutnya.

Format file: PDF "Laporan Detail Produk Terjual", atau CSV/Excel berkolom `tanggal, kode_cabang, kode_produk, produk, kategori, qty, revenue`. Batas satu file sekitar 4,5 MB.

---

## Mengubah kode di kemudian hari
```
git add -A
git commit -m "keterangan perubahan"
git push
```
Kedua proyek Vercel memperbarui diri otomatis.

## Menjalankan di laptop (opsional)
Klik dua kali `JALANKAN_WINDOWS.bat`, buka http://localhost:8000. Database laptop terpisah dari Supabase.

## Masalah umum
| Gejala | Solusi |
|---|---|
| `remote origin already exists` | `git remote set-url origin https://github.com/JHONWAKUI/FINECAST.git` |
| `git push` ditolak | `git pull --rebase origin main`, lalu `git push` |
| Build engine gagal | Proyek engine > **Deployments** > **Build Logs**; periksa Root Directory `engine` |
| `/health` gagal | Proyek engine > **Logs**; periksa `DATABASE_URL` |
| "Engine tidak terhubung" | Periksa `VITE_ENGINE_URL` dan `ALLOWED_ORIGINS`, lalu Redeploy keduanya |
| "Sesi tidak valid" | Periksa `SUPABASE_URL` dan `SUPABASE_ANON_KEY` di engine |
| Halaman login tidak muncul | `VITE_SUPABASE_URL` belum diisi di proyek web; isi lalu Redeploy |
| Proyeksi massal terlalu lama | Pilih model LightGBM |

Paket Hobby Vercel untuk pemakaian non-komersial. Pemakaian operasional toko memerlukan paket Pro.
