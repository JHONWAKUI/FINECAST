# Dasbor PostHog untuk FINECAST
Event yang dikirim aplikasi: `login`, `page_view` (properti `page`), `import` (`rows`), `forecast` (`model`, `target`, `mape`).
Buat satu dashboard "FINECAST Penggunaan" berisi insight berikut (PostHog > Product analytics > New insight):
1. **Pengguna aktif mingguan**: Trends, event `login`, Unique users, interval minggu.
2. **Halaman terpopuler**: Trends, event `page_view`, breakdown `page`.
3. **Alur utama**: Funnel `login` > `import` > `forecast`. Menunjukkan apakah staf benar-benar sampai ke proyeksi.
4. **Model yang dipakai**: Trends `forecast`, breakdown `model`.
5. **Kualitas proyeksi dari waktu ke waktu**: Trends `forecast`, Average of property `mape`, breakdown `model`. Garis referensi 20%.
6. **Volume impor**: Trends `import`, Sum of property `rows`.
Peringatan: Alerts pada insight 5 jika rata-rata `mape` > 20.
Privasi: aplikasi memakai `person_profiles: identified_only` dan tidak mengirim data penjualan ke PostHog.
Alternatif/pelengkap: Vercel Web Analytics (ringan, tanpa konfigurasi) bila hanya perlu jumlah kunjungan.
