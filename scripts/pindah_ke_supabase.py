
import argparse, os, sqlite3, sys, time
from decimal import Decimal

try:
    import psycopg2
    from psycopg2.extras import execute_values
except ImportError:
    sys.exit("psycopg2 belum terpasang. Jalankan:  pip install psycopg2-binary   (atau pakai PINDAH_KE_SUPABASE.bat)")

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

TABLES = [
    ("branches",         ["id", "code", "name"]),
    ("products",         ["id", "code", "name", "category", "unit_cogs"]),
    ("import_history",   ["id", "filename", "imported_at", "rows_total", "rows_ok", "rows_failed", "status", "error_report"]),
    ("product_aliases",  ["id", "branch_id", "product_id", "alias", "sku"]),
    ("sales_daily",      ["id", "sale_date", "branch_id", "product_id", "qty", "revenue", "cogs", "import_id"]),
    ("sales_agg",        ["id", "grain", "sale_date", "branch_id", "product_id", "qty", "revenue", "cogs", "import_id"]),
    ("forecast_runs",    ["id", "created_at", "target", "model", "horizon_days", "train_end", "mape", "rmse", "mae",
                          "branch_id", "product_id", "grain", "window_days", "category"]),
    ("forecast_results", ["id", "run_id", "ds", "yhat", "yhat_lower", "yhat_upper"]),
]
ALL_PG_TABLES = [t for t, _ in TABLES] + ["forecast_jobs"]

CHECKSUMS = {
    "sales_daily": ["qty", "revenue"], "sales_agg": ["qty", "revenue"],
    "forecast_results": ["yhat"], "forecast_runs": ["horizon_days"], "products": ["unit_cogs"],
}


def log(msg=""): print(msg, flush=True)
def die(msg): sys.exit("\nGAGAL: " + msg)


def clean_url(u):
    u = (u or "").strip().strip('"').strip("'")
    if not u: return ""
    return u.replace("postgresql+psycopg2://", "postgresql://", 1).replace("postgres+psycopg2://", "postgresql://", 1)


def num(v):
    """Angka dari SQLite -> Decimal agar tidak ada selisih pembulatan float."""
    if v is None: return None
    if isinstance(v, int): return v
    if isinstance(v, float): return Decimal(repr(v))
    return Decimal(str(v))


def read_sqlite(path):
    if not os.path.isfile(path): die(f"File {path} tidak ditemukan.")
    con = sqlite3.connect("file:" + path.replace("\\", "/") + "?mode=ro", uri=True)
    have = {r[0] for r in con.execute("select name from sqlite_master where type='table'")}
    data = {}
    for t, cols in TABLES:
        if t not in have: data[t] = []; continue
        info = {r[1] for r in con.execute(f'pragma table_info("{t}")')}
        sel = ", ".join(c if c in info else "NULL" for c in cols)
        data[t] = [tuple(num(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else v for v in row)
                   for row in con.execute(f'select {sel} from "{t}" order by id')]
    con.close()
    return data


def validate_local(data):
    """Pastikan data lokal konsisten sebelum disentuh ke Supabase."""
    ids = {t: {r[0] for r in rows} for t, rows in data.items()}
    problems = []
    def chk(table, col_idx, col, parent, allow_null=True):
        bad = sum(1 for r in data[table] if (r[col_idx] is not None or not allow_null) and r[col_idx] not in ids[parent])
        if bad: problems.append(f"{table}.{col}: {bad} baris menunjuk ke {parent} yang tidak ada")
    chk("product_aliases", 1, "branch_id", "branches"); chk("product_aliases", 2, "product_id", "products")
    for t in ("sales_daily", "sales_agg"):
        i = 2 if t == "sales_daily" else 3
        chk(t, i, "branch_id", "branches"); chk(t, i + 1, "product_id", "products"); chk(t, i + 5, "import_id", "import_history")
    chk("forecast_results", 1, "run_id", "forecast_runs")
    neg = sum(1 for r in data["sales_daily"] if r[4] is None or r[4] < 0)
    if neg: problems.append(f"sales_daily: {neg} baris qty kosong/negatif (ditolak aturan database)")
    for t, key in (("sales_daily", (1, 2, 3)), ("product_aliases", (1, 2))):
        seen, dup = set(), 0
        for r in data[t]:
            k = tuple(r[i] for i in key)
            if k in seen: dup += 1
            seen.add(k)
        if dup: problems.append(f"{t}: {dup} baris kembar")
    if problems:
        die("Data lokal bermasalah, tidak ada yang dipindahkan:\n  - " + "\n  - ".join(problems))


def pg_counts(cur):
    out = {}
    for t in ALL_PG_TABLES:
        cur.execute(f'select count(*) from "{t}"'); out[t] = cur.fetchone()[0]
    return out


def tables_exist(cur):
    cur.execute("select table_name from information_schema.tables where table_schema='public'")
    have = {r[0] for r in cur.fetchall()}
    return [t for t in ALL_PG_TABLES if t not in have]


def aggregates(cur_or_data, from_pg):
    """Hitungan, jumlah angka, dan rentang tanggal per tabel untuk dibandingkan."""
    res = {}
    if from_pg:
        cur = cur_or_data
        for t, cols in TABLES:
            sums = ", ".join(f'coalesce(sum("{c}"),0)' for c in CHECKSUMS.get(t, []))
            cur.execute(f'select count(*){", " + sums if sums else ""} from "{t}"')
            row = cur.fetchone(); res[t] = {"n": row[0], **{c: Decimal(row[1 + i]) for i, c in enumerate(CHECKSUMS.get(t, []))}}
        cur.execute("select min(sale_date), max(sale_date) from sales_daily"); res["_rentang"] = tuple(str(x) for x in cur.fetchone())
        cur.execute("select branch_id, sum(revenue) from sales_daily group by 1 order by 1")
        res["_per_toko"] = {r[0]: Decimal(r[1]) for r in cur.fetchall()}
    else:
        data = cur_or_data
        for t, cols in TABLES:
            names = dict(TABLES)[t]
            res[t] = {"n": len(data[t]), **{c: sum((Decimal(r[names.index(c)]) for r in data[t] if r[names.index(c)] is not None), Decimal(0))
                                            for c in CHECKSUMS.get(t, [])}}
        d = [str(r[1]) for r in data["sales_daily"]]
        res["_rentang"] = (min(d), max(d)) if d else ("None", "None")
        per = {}
        for r in data["sales_daily"]: per[r[2]] = per.get(r[2], Decimal(0)) + Decimal(r[5])
        res["_per_toko"] = dict(sorted(per.items()))
    return res


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--url", default=os.getenv("DATABASE_URL", ""))
    ap.add_argument("--sqlite", default=os.path.join(ROOT, "engine", "finecast.db"))
    ap.add_argument("--cek-saja", action="store_true"); ap.add_argument("--buat-skema", action="store_true")
    ap.add_argument("--hapus", action="store_true"); ap.add_argument("--yes", action="store_true")
    a = ap.parse_args()

    if not a.url.strip() and sys.stdin.isatty():
        log("Tempel alamat database Supabase (Session pooler, Panduan bagian D langkah 4), lalu Enter.")
        a.url = input("DATABASE_URL: ")
    url = clean_url(a.url)
    if not url: die("Alamat database belum diisi. Pakai --url \"postgresql+psycopg2://...\" atau variabel DATABASE_URL (lihat Panduan bagian D).")
    if "[YOUR-PASSWORD]" in url: die("Ganti [YOUR-PASSWORD] pada alamat database dengan kata sandi database Supabase Anda.")

    log("1/5  Membaca dan memeriksa data lokal ...")
    data = read_sqlite(a.sqlite); validate_local(data)
    for t, _ in TABLES: log(f"       {t:<18}{len(data[t]):>9,} baris".replace(",", "."))
    local = aggregates(data, False)

    log("2/5  Menyambung ke Supabase ...")
    try: con = psycopg2.connect(url, connect_timeout=20)
    except Exception as e: die("Tidak bisa tersambung ke Supabase: " + str(e).strip().splitlines()[0] + "\n  Periksa alamat, kata sandi, dan pastikan memakai Session pooler.")
    con.autocommit = False
    cur = con.cursor()
    try:
        cur.execute("set time zone 'UTC'")        # finecast.db menyimpan waktu dalam UTC
        cur.execute("set statement_timeout = 0")
        missing = tables_exist(cur)
        if missing:
            if not a.buat_skema: die("Tabel belum ada di Supabase: " + ", ".join(missing) +
                                     "\n  Jalankan supabase/00_ALL_IN_ONE.sql di SQL Editor (Panduan bagian D langkah 2), atau tambahkan --buat-skema.")
            log("       membuat tabel dari supabase/00_ALL_IN_ONE.sql ...")
            cur.execute(open(os.path.join(ROOT, "supabase", "00_ALL_IN_ONE.sql"), encoding="utf-8").read())
        existing = pg_counts(cur)
        filled = {t: n for t, n in existing.items() if n and not (t == "branches" and n <= 4)}
        log("       isi Supabase sekarang: " + (", ".join(f"{t}={n}" for t, n in filled.items()) if filled else "kosong"))
        if a.cek_saja:
            con.rollback(); log("\nSelesai (--cek-saja): koneksi dan data lokal baik, tidak ada yang ditulis."); return
        if filled and not a.hapus:
            die("Supabase sudah berisi data (di atas). Agar tidak tertimpa tanpa sengaja, skrip berhenti.\n  Jika memang ingin diganti seluruhnya dengan data lokal, ulangi dengan --hapus.")
        if filled and not a.yes:
            if input("\n  PERINGATAN: data di Supabase akan DIHAPUS dan diganti data lokal. Ketik YA untuk lanjut: ").strip() != "YA":
                con.rollback(); die("Dibatalkan, tidak ada yang berubah.")

        log("3/5  Mengosongkan tabel tujuan (dalam transaksi, bisa dibatalkan) ...")
        cur.execute("truncate table " + ", ".join(f'"{t}"' for t in ALL_PG_TABLES) + " restart identity cascade")

        log("4/5  Menyalin data ...")
        t0 = time.time()
        for t, cols in TABLES:
            rows = data[t]
            if rows:
                execute_values(cur, f'insert into "{t}" ({", ".join(chr(34) + c + chr(34) for c in cols)}) values %s', rows, page_size=5000)
            cur.execute("select pg_get_serial_sequence(%s, 'id')", (f'public.{t}',)); seq = cur.fetchone()[0]
            if seq: cur.execute("select setval(%s, greatest(coalesce((select max(id) from \"" + t + "\"), 0), 1), (select count(*) > 0 from \"" + t + "\"))", (seq,))
            log(f"       {t:<18}{len(rows):>9,} baris".replace(",", "."))
        cur.execute("select pg_get_serial_sequence('public.forecast_jobs','id')"); s = cur.fetchone()[0]
        if s: cur.execute("select setval(%s, 1, false)", (s,))
        log(f"       ({time.time() - t0:.1f} detik)")

        log("5/5  Verifikasi: membandingkan data lokal dengan Supabase ...")
        remote = aggregates(cur, True); ok = True
        for t, _ in TABLES:
            for k, v in local[t].items():
                same = remote[t][k] == v; ok &= same
                if k == "n" or not same: log(f"       {t:<18}{k:<13}lokal={v}  supabase={remote[t][k]}  {'OK' if same else 'BEDA!'}")
        for k in ("_rentang", "_per_toko"):
            same = local[k] == remote[k]; ok &= same
            log(f"       {k.strip('_'):<18}{'OK' if same else 'BEDA! lokal=%s supabase=%s' % (local[k], remote[k])}")
        if not ok: con.rollback(); die("Hasil verifikasi tidak cocok. Semua perubahan DIBATALKAN, Supabase tidak berubah.")
        con.commit()
    except SystemExit: raise
    except Exception as e:
        con.rollback(); die(f"{type(e).__name__}: {str(e).strip()}\n  Semua perubahan DIBATALKAN, Supabase tidak berubah.")

    con.autocommit = True
    try: cur.execute("analyze")
    except Exception: pass
    con.close()
    log("\nSELESAI. Semua data lokal sudah ada di Supabase dan cocok.")
    log("Langkah berikut: lanjut deploy Render dan Vercel (Panduan bagian F sampai H). Engine tidak akan memuat ulang data awal karena tabelnya sudah terisi.")


if __name__ == "__main__":
    main()
