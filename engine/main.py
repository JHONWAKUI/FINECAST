"""FINECAST Engine: impor data, data prep, LightGBM + Prophet, evaluasi."""
import inspect, os, numpy as np, pandas as pd, holidays, httpx, lightgbm as lgb
from fastapi import FastAPI, UploadFile, File, Form, Depends, HTTPException, Header
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy import create_engine, text

HERE = os.path.dirname(os.path.abspath(__file__))
URL = os.getenv("DATABASE_URL") or "sqlite:///" + os.path.join(HERE, "finecast.db").replace("\\", "/")
LOCAL = URL.startswith("sqlite")          # mode lokal: database satu file, tanpa Supabase dan tanpa login
DB = create_engine(URL, pool_pre_ping=True, **({"connect_args": {"check_same_thread": False, "timeout": 60}} if LOCAL else {"pool_size": 2, "max_overflow": 3, "pool_recycle": 300}))
if LOCAL:
    ddl = open(os.path.join(HERE, "schema_sqlite.sql")).read()
    raw = DB.raw_connection(); raw.executescript(ddl); raw.commit(); raw.close()
if os.getenv("SENTRY_DSN"):   # pemantauan error (opsional)
    import sentry_sdk
    sentry_sdk.init(dsn=os.environ["SENTRY_DSN"], traces_sample_rate=0.1, send_default_pii=False)
app = FastAPI(title="FINECAST Engine")
ORIGINS = [o.strip().rstrip("/") for o in os.getenv("ALLOWED_ORIGINS", "http://localhost:5173" if LOCAL else "*").split(",") if o.strip()]
# web HTTPS (Vercel) boleh memanggil engine di laptop
PNA = {"allow_private_network": True} if "allow_private_network" in inspect.signature(CORSMiddleware).parameters else {}
app.add_middleware(CORSMiddleware, allow_origins=ORIGINS, **PNA,
                   allow_methods=["*"], allow_headers=["*"])
from events import HOL, period_flags, momen

def auth(authorization: str = Header(None)):
    """Validasi token login lewat Supabase Auth (aman untuk semua tipe signing key)."""
    if LOCAL and not os.getenv("SUPABASE_URL"): return
    try:
        r = httpx.get(os.environ["SUPABASE_URL"] + "/auth/v1/user", timeout=10,
                      headers={"Authorization": authorization, "apikey": os.environ["SUPABASE_ANON_KEY"]})
        assert r.status_code == 200
    except Exception:
        raise HTTPException(401, "Sesi tidak valid, silakan login ulang")

@app.get("/health")
def health(): return {"status": "ok"}

# ---------- IMPOR: PDF "Laporan Detail Produk Terjual" atau CSV/Excel harian (hasil scripts/ingest_pdfs.py) ----------
import io, subprocess, tempfile
from ingest import parse_text, to_daily, DAILY_COLS, parse_laporan_xlsx, is_laporan_xlsx
STORES = {"KUTISARI": "Kutisari", "DUPAK": "Dupak", "PUTAT": "Putat", "KEBRAON": "Kebraon"}

def _save_daily(df: pd.DataFrame, fname: str) -> int:
    df = df.copy(); df["tanggal"] = pd.to_datetime(df["tanggal"]).dt.date; df["kode_cabang"] = df["kode_cabang"].astype(str).str.upper()
    bad = ~df.kode_cabang.isin(STORES)
    if bad.any(): raise HTTPException(422, "Toko di luar lingkup: " + ", ".join(sorted(df.kode_cabang[bad].unique())))
    with DB.begin() as c:
        iid = c.execute(text("insert into import_history(filename,rows_total,rows_ok,rows_failed,status) values(:f,:n,:n,0,'success') returning id"), dict(f=fname, n=len(df))).scalar()
        for k, n in STORES.items(): c.execute(text("insert into branches(code,name) values(:c,:n) on conflict(code) do nothing"), dict(c=k, n=n))
        for r in df.drop_duplicates("kode_produk").itertuples():
            c.execute(text("insert into products(code,name,category) values(:c,:n,:k) on conflict(code) do update set name=excluded.name, category=excluded.category"), dict(c=r.kode_produk, n=r.produk, k=r.kategori))
        df[["tanggal", "kode_cabang", "kode_produk", "qty", "revenue"]].to_sql("_stg_sales", c, if_exists="replace", index=False, method="multi", chunksize=2000)
        c.execute(text("""insert into sales_daily(sale_date,branch_id,product_id,qty,revenue,import_id)
            select s.tanggal, b.id, p.id, s.qty, s.revenue, :i from _stg_sales s join branches b on b.code=s.kode_cabang join products p on p.code=s.kode_produk where true
            on conflict(sale_date,branch_id,product_id) do update set qty=excluded.qty, revenue=excluded.revenue, import_id=excluded.import_id"""), {"i": iid})
        c.execute(text("drop table _stg_sales"))
        if "nama_toko" in df.columns:
            al = df.drop_duplicates(["kode_cabang", "kode_produk"])[["kode_cabang", "kode_produk", "nama_toko", "sku"]].fillna("")
            al.to_sql("_stg_alias", c, if_exists="replace", index=False, method="multi", chunksize=2000)
            c.execute(text("""insert into product_aliases(branch_id,product_id,alias,sku) select b.id,p.id,a.nama_toko,a.sku from _stg_alias a
                join branches b on b.code=a.kode_cabang join products p on p.code=a.kode_produk where true
                on conflict(branch_id,product_id) do update set alias=excluded.alias, sku=excluded.sku"""))
            c.execute(text("drop table _stg_alias"))
    return len(df)

@app.post("/import", dependencies=[Depends(auth)])
async def import_files(files: list[UploadFile] = File(...)):
    out = []
    for f in files:
        name, low = f.filename or "", (f.filename or "").lower()
        try:
            data = await f.read()
            if len(data) > 80_000_000: raise HTTPException(413, "File maksimal 80 MB")
            if low.endswith(".pdf"):
                with tempfile.NamedTemporaryFile(suffix=".pdf") as tmp:
                    tmp.write(data); tmp.flush()
                    txt = subprocess.run(["pdftotext", "-layout", tmp.name, "-"], capture_output=True).stdout.decode("utf-8", "ignore")
                rows, bad = parse_text(txt)
                if not rows: raise HTTPException(422, "Tidak ada baris transaksi terbaca. Format harus 'Laporan Detail Produk Terjual'")
                df = to_daily(rows)
            elif low.endswith((".csv", ".xlsx")):
                if low.endswith(".xlsx"):
                    try: lap = parse_laporan_xlsx(data)          # format "Laporan Produk Terjual" per toko per hari
                    except ValueError as e: raise HTTPException(422, str(e))
                    if lap:
                        out.append(dict(file=name, ok=True, rows=sum(_save_daily(d, name) for d in lap), toko=", ".join(sorted({d.kode_cabang.iloc[0] for d in lap})), tanggal=", ".join(sorted({str(d.tanggal.iloc[0]) for d in lap}))))
                        continue
                df = pd.read_csv(io.BytesIO(data)) if low.endswith(".csv") else pd.read_excel(io.BytesIO(data))
                miss = [c for c in DAILY_COLS if c not in df.columns]
                if miss: raise HTTPException(422, f"Kolom wajib tidak ada: {miss}")
            else: raise HTTPException(400, "Hanya .pdf, .csv, atau .xlsx")
            out.append(dict(file=name, ok=True, rows=_save_daily(df, name)))
        except HTTPException as e: out.append(dict(file=name, ok=False, error=e.detail))
        except Exception as e: out.append(dict(file=name, ok=False, error="File tidak dapat dibaca: " + str(e)[:120]))
    return dict(results=out, ok=sum(r["ok"] for r in out), failed=sum(not r["ok"] for r in out))

# ---------- DATA: deret waktu multi-resolusi (harian / mingguan / bulanan) ----------
OFF = {"D": "D", "W": "W-MON", "M": "MS"}                 # W diberi label hari Senin, M tanggal 1
COL = {"revenue": "revenue", "qty": "qty", "profit": "case when cogs is not null then revenue-cogs end"}
TEST = {"D": 56, "W": 12, "M": 6}; MINLEN = {"D": 120, "W": 40, "M": 18}; STEP = {"D": 1, "W": 7, "M": 30}
DEF_H = {"D": 90, "W": 12, "M": 6}; NAMA = {"D": "harian", "W": "mingguan", "M": "bulanan"}; UNIT = {"D": "hari", "W": "minggu", "M": "bulan"}
LW = {"D": 28, "W": 8}; LAGS = {"D": (1, 7, 14, 28), "W": (1, 2, 3, 4, 8)}; ROLL = {"D": (7, 28), "W": (4, 8)}

def _grain(d0, d1):
    if d0 == d1: return "D"
    if d0.weekday() == 0 and (d1 - d0).days == 6: return "W"
    if d0.day == 1 and d1 == (pd.Timestamp(d0) + pd.offsets.MonthEnd(0)).date(): return "M"
    return None

def load_series(target, grain="D", b=None, p=None, cutoff=None, clean=True, cat=None) -> pd.Series:
    """Gabungkan data harian dan data mingguan/bulanan. Bucket yang dilaporkan langsung (sales_agg)
    dipakai apa adanya; bila tidak ada, bucket dijumlahkan dari data harian HANYA jika semua harinya lengkap."""
    col, prm = COL[target], dict(b=b, p=p, c=cat)
    flt = "(:b is null or branch_id=:b) and (:p is null or product_id=:p) and (:c is null or product_id in (select id from products where category=:c))"
    d = pd.read_sql(text(f"select sale_date ds, sum({col}) y from sales_daily where {flt} group by 1"), DB, params=prm, parse_dates=["ds"])
    a = pd.read_sql(text(f"select sale_date ds, sum({col}) y from sales_agg where grain=:g and {flt} group by 1"), DB, params={**prm, "g": grain}, parse_dates=["ds"]) if grain != "D" else None
    if d.empty or d["y"].isna().all(): raise HTTPException(400, "Data untuk target ini belum tersedia (keuntungan butuh data HPP)")
    ds_ = d.set_index("ds")["y"].astype(float)
    if grain == "D": s = ds_
    else:
        key = ds_.index.to_period("W-SUN" if grain == "W" else "M").start_time
        g = ds_.groupby(key).agg(["sum", "count"])
        need = pd.Series([7 if grain == "W" else x.days_in_month for x in g.index], index=g.index)
        full = g["sum"][g["count"] >= need]
        co = a.set_index("ds")["y"].astype(float)
        s = co.combine_first(full)
    s = s.dropna().sort_index()
    if cutoff: s = s[:cutoff]
    if s.empty: raise HTTPException(400, f"Belum ada data {NAMA[grain]}. Impor laporan dulu (boleh harian, mingguan, atau bulanan).")
    s = s.reindex(pd.date_range(s.index.min(), s.index.max(), freq=OFF[grain])).interpolate(limit_area="inside").fillna(0.0)
    if clean and grain != "M":
        w = {"D": 28, "W": 8}[grain]
        med = s.rolling(w, center=True, min_periods=3).median()
        mad = (s - med).abs().rolling(w, center=True, min_periods=3).median() + 1e-9
        s = s.clip(upper=med + 6 * 1.4826 * mad)           # pencilan di-clip, bukan dibuang
    return s

def feats(s: pd.Series, grain="D") -> pd.DataFrame:
    i = s.index; f = pd.DataFrame(index=i)
    f["month"] = i.month; f["woy"] = i.isocalendar().week.astype(int).values
    if grain == "D":
        f["dow"] = i.dayofweek; f["weekend"] = (i.dayofweek >= 5).astype(int); f["day"] = i.day
        f["hol"] = [int(d.date() in HOL) for d in i]
    else:
        f["hol"] = [sum((d + pd.Timedelta(days=k)).date() in HOL for k in range(7)) for d in i]
    ev = period_flags(i, grain)
    for c in ev.columns: f[c] = ev[c].values                     # momen: libur, long weekend, Nataru, Lebaran, dst
    lv = s.shift(1).rolling(LW[grain]).mean()      # level terkini; fitur berupa RASIO ke level agar tahan pergeseran level/tren turun
    for l in LAGS[grain]: f[f"lag{l}"] = s.shift(l) / lv
    for w in ROLL[grain]: f[f"r{w}"] = s.shift(1).rolling(w).mean() / lv
    return f

# ---------- MODEL ----------
def fc_lgb(s, h, grain="D"):
    lv = s.shift(1).rolling(LW[grain]).mean()
    d = pd.concat([feats(s, grain), (s / lv).rename("y")], axis=1).replace([np.inf, -np.inf], np.nan).dropna()   # target = rasio ke level
    small = grain != "D"
    m = lgb.LGBMRegressor(n_estimators=400, learning_rate=0.03, num_leaves=15 if small else 31, min_child_samples=5 if small else 10,
                          subsample=0.8, subsample_freq=1, colsample_bytree=0.8, random_state=42, verbose=-1)
    m.fit(d.drop(columns="y"), d["y"]); cols = list(d.drop(columns="y").columns)
    hist, out, off = s.copy(), [], pd.tseries.frequencies.to_offset(OFF[grain])
    for day in pd.date_range(s.index[-1] + off, periods=h, freq=off):
        hist.loc[day] = np.nan
        lvd = hist.shift(1).rolling(LW[grain]).mean().loc[day]
        y = max(0.0, float(m.predict(feats(hist, grain).loc[[day], cols])[0]) * lvd)
        hist.loc[day] = y; out.append((day, y, y, y))
    return pd.DataFrame(out, columns=["ds", "yhat", "lo", "hi"])

def fc_prophet(s, h, grain="D"):
    from prophet import Prophet
    hol = pd.DataFrame({"ds": pd.to_datetime(list(HOL.keys())), "holiday": list(HOL.values())})
    m = Prophet(weekly_seasonality=(grain == "D"), yearly_seasonality=len(s) > (365 if grain == "D" else 100),
                daily_seasonality=False, holidays=hol)
    m.fit(pd.DataFrame({"ds": s.index, "y": s.values}))
    f = m.predict(m.make_future_dataframe(periods=h, freq=OFF[grain])); f = f[f.ds > s.index[-1]]
    return pd.DataFrame({"ds": f.ds, "yhat": f.yhat.clip(lower=0), "lo": f.yhat_lower.clip(lower=0), "hi": f.yhat_upper.clip(lower=0)})

def fc_ets(s, h, grain="M"):
    """Bulanan: data hanya puluhan titik, jadi dipakai Holt-Winters (ETS) teredam, bukan boosting."""
    from statsmodels.tsa.holtwinters import ExponentialSmoothing
    sp = 12 if len(s) >= 24 else None
    m = ExponentialSmoothing(np.asarray(s.values, float), trend="add", damped_trend=True,
                             seasonal="add" if sp else None, seasonal_periods=sp).fit()
    y, sd = np.maximum(m.forecast(h), 0), float(np.std(m.resid))
    off = pd.tseries.frequencies.to_offset(OFF[grain])
    return pd.DataFrame({"ds": pd.date_range(s.index[-1] + off, periods=h, freq=off), "yhat": y,
                         "lo": np.maximum(y - 1.28 * sd, 0), "hi": y + 1.28 * sd})

def fc_ensemble(s, h, grain="D"):
    """Rata-rata LightGBM + Prophet + Holt-Winters: paling stabil pada uji mundur data Bonalia."""
    if grain == "D":
        m = ExponentialSmoothing_()(np.asarray(s.values[-365:], float), trend="add", damped_trend=True, seasonal="add", seasonal_periods=7).fit()
        ets = np.maximum(m.forecast(h), 0)
    else: ets = fc_ets(s, h, grain).yhat.values
    a, b = fc_lgb(s, h, grain), fc_prophet(s, h, grain)
    y = (a.yhat.values + b.yhat.values + ets) / 3
    half = (b.hi.values - b.lo.values) / 2
    return pd.DataFrame({"ds": a.ds.values, "yhat": y, "lo": np.maximum(y - half, 0), "hi": y + half})

def ExponentialSmoothing_():
    from statsmodels.tsa.holtwinters import ExponentialSmoothing
    return ExponentialSmoothing

def baseline(s, k, grain):
    if grain == "D": return pd.Series(np.resize(s.iloc[:-k].values[-7:], k), index=s.index[-k:])   # minggu lalu diulang
    return s.shift({"W": 52, "M": 12}[grain]).iloc[-k:]                                           # nilai setahun lalu

def mape(a, p):
    a, p = np.asarray(a, float), np.asarray(p, float); m = (a != 0) & ~np.isnan(p)
    return float(np.mean(np.abs((a[m] - p[m]) / a[m])) * 100) if m.any() else float("nan")

ok = lambda v: None if v is None or not np.isfinite(v) else float(v)

class Req(BaseModel):
    target: str = "revenue"            # revenue | qty | profit
    model: str = "ensemble"            # ensemble | lightgbm | prophet (bulanan otomatis ETS)
    grain: str = "D"                   # D | W | M
    category: str = "cake"             # cake = semua produk Cake; kategori lain diramal per kategori
    horizon: int | None = None         # jumlah periode ke depan (hari/minggu/bulan)
    horizon_days: int | None = None    # kompatibilitas lama
    window_days: int | None = None     # pakai hanya N hari data terakhir untuk belajar
    start: str | None = None           # kalender: tanggal mulai proyeksi (data latih = sebelum tanggal ini)
    end: str | None = None             # kalender: tanggal akhir proyeksi
    batch: bool = False                # True = semua produk Cake + semua kategori sekaligus
    cutoff: str | None = None          # anggap data berakhir pada tanggal ini
    branch_id: int | None = None
    product_id: int | None = None

def compute(r: Req):
    g = r.grain if r.grain in OFF else "D"; k = TEST[g]
    cat = (r.category or "cake").lower()
    if r.product_id:
        with DB.connect() as c: pc = c.execute(text("select category from products where id=:i"), {"i": r.product_id}).scalar()
        if (pc or "").lower() != "cake": raise HTTPException(400, "Produk non-Cake diramal per kategori, bukan per produk")
        cat = None
    cut = (pd.Timestamp(r.start) - pd.Timedelta(days=1)).strftime("%Y-%m-%d") if r.start else r.cutoff
    if not r.branch_id:          # hari yang belum lengkap 4 toko tidak dipakai untuk melatih total
        lim = full_days().max().strftime("%Y-%m-%d"); cut = min(cut or lim, lim)
    s = load_series(r.target, g, r.branch_id, r.product_id, cut, cat=cat)
    if r.window_days: s = s.iloc[-max(1, r.window_days // STEP[g]):]
    if len(s) < MINLEN[g]:
        raise HTTPException(400, f"Data {NAMA[g]} hanya {len(s)} titik; minimal {MINLEN[g]}. Tambah data atau perbesar jendela data latihan.")
    fn = fc_ets if g == "M" else {"lightgbm": fc_lgb, "prophet": fc_prophet}.get(r.model, fc_ensemble)
    st_ = pd.Timestamp(r.start) if r.start else None
    if st_ is not None:
        en_ = pd.Timestamp(r.end or r.start)
        if en_ < st_: raise HTTPException(400, "Tanggal akhir sebelum tanggal mulai")
        last = s.index[-1]
        h = max(1, {"D": (en_ - last).days, "W": (en_ - last).days // 7, "M": (en_.year - last.year) * 12 + en_.month - last.month}[g])
        if h > {"D": 400, "W": 60, "M": 24}[g]: raise HTTPException(400, "Rentang proyeksi terlalu panjang untuk skala ini")
    else: h = r.horizon or r.horizon_days or DEF_H[g]
    test = s.iloc[-k:]; bt = fn(s.iloc[:-k], k, g).set_index("ds")["yhat"].reindex(test.index); bs = baseline(s, k, g)
    agg = (lambda x: x.resample("W-SUN").sum()) if g == "D" else (lambda x: x)
    wa, wp, wb = agg(test), agg(bt), agg(bs)
    met = dict(mape=ok(mape(wa, wp)), rmse=ok(np.sqrt(np.mean((wa - wp) ** 2))), mae=ok(np.mean(np.abs(wa - wp))),
               baseline_mape=ok(mape(wa, wb)))
    fc = fn(s, h, g)
    if st_ is not None:
        fc = fc[fc["ds"] + pd.Timedelta(days=STEP[g] - 1) >= st_]
        if fc.empty: raise HTTPException(400, "Tidak ada periode proyeksi pada rentang itu")
    full = load_series(r.target, g, r.branch_id, r.product_id, None, clean=False, cat=cat)
    act = full.reindex(pd.DatetimeIndex(fc["ds"]))                      # aktual (bila sudah ada) untuk uji realisasi
    mm = (act.notna() & (act > 0)).values
    realized = dict(n=int(mm.sum()), mape=ok(mape(act.values[mm], fc["yhat"].values[mm]))) if mm.any() else None
    with DB.begin() as c:
        rid = c.execute(text("insert into forecast_runs(target,model,horizon_days,train_end,mape,rmse,mae,branch_id,product_id,grain,window_days,category)"
                             " values(:t,:m,:h,:te,:a,:b,:c,:bi,:pi,:g,:w,:ct) returning id"),
                        dict(t=r.target, m=r.model, h=h, te=s.index[-1].date(), a=met["mape"], b=met["rmse"], c=met["mae"],
                             bi=r.branch_id, pi=r.product_id, g=g, w=r.window_days, ct=(cat or "cake"))).scalar()
        c.execute(text("insert into forecast_results(run_id,ds,yhat,yhat_lower,yhat_upper) values(:r,:d,:y,:l,:u)"),
                  [dict(r=rid, d=x.ds.date(), y=x.yhat, l=x.lo, u=x.hi) for x in fc.itertuples()])
    return dict(run_id=rid, grain=g, metrics=met, target_met=met["mape"] is not None and met["mape"] <= 20,
                realized=realized, forecast=[dict(ds=x.ds.strftime("%Y-%m-%d"), yhat=round(x.yhat, 2), lo=round(x.lo, 2), hi=round(x.hi, 2), aktual=None if pd.isna(a) else round(float(a), 2)) for x, a in zip(fc.itertuples(), act.values)])

@app.get("/series", dependencies=[Depends(auth)])
def series_api(start: str = "2000-01-01", end: str = "2099-12-31", grain: str = "D", branch_id: int | None = None, product_id: int | None = None, category: str | None = None):
    cols = {}
    for k in COL:          # tiap kolom terpisah: HPP kosong tidak boleh mengosongkan penjualan
        try: cols[k] = load_series(k, grain, branch_id, product_id, clean=False, cat=category)
        except HTTPException: pass
    if "revenue" not in cols: return []
    df = pd.DataFrame(cols).loc[start:end].fillna(0); df.index.name = "ds"
    return df.reset_index().assign(ds=lambda x: x.ds.dt.strftime("%Y-%m-%d")).to_dict("records")

# ---------- RINGKASAN, PROYEKSI MASSAL, LAPORAN PDF ----------
@app.get("/summary", dependencies=[Depends(auth)])
def summary(start: str = "2000-01-01", end: str = "2099-12-31", branch_id: int | None = None, category: str | None = None):
    def q(sel, extra=""):
        return pd.read_sql(text(f"select {sel} from sales_daily s join products p on p.id=s.product_id join branches b on b.id=s.branch_id "
                                f"where s.sale_date between :s and :e and (:b is null or s.branch_id=:b) {extra} group by 1 order by 2 desc"), DB,
                           params=dict(s=start, e=end, b=branch_id, c=category)).to_dict("records")
    cf = "and (:c is null or p.category=:c)"
    return dict(by_category=q("p.category as name, sum(s.revenue) as revenue"), by_store=q("b.name as name, sum(s.revenue) as revenue", cf),
                top=q("p.name as name, sum(s.revenue) as revenue, sum(s.qty) as qty", cf)[:8])

def compute_batch(r: Req):
    """Semua produk Cake (satu per satu) + semua kategori lain (per kategori) untuk toko dan rentang yang dipilih."""
    with DB.connect() as c:
        prods = c.execute(text("select id,name from products where category='cake' order by name")).fetchall()
        cats = [x[0] for x in c.execute(text("select distinct category from products where category is not null and category<>'cake' order by 1")).fetchall()]
    scopes = [("Cake - semua produk", dict(category="cake", product_id=None))] + [(f"Cake - {n}", dict(product_id=i)) for i, n in prods] + [(f"Kategori {k}", dict(category=k, product_id=None)) for k in cats]
    out = []
    for name, kw in scopes:
        try:
            res = compute(r.model_copy(update=dict(batch=False, **kw)))
            out.append(dict(name=name, run_id=res["run_id"], total=round(sum(x["yhat"] for x in res["forecast"]), 0), mape=res["metrics"]["mape"], realized=res["realized"]))
        except HTTPException as e: out.append(dict(name=name, error=str(e.detail)))
        except Exception as e: out.append(dict(name=name, error="gagal: " + str(e)[:60]))
    return dict(batch=out)

@app.get("/report/{run_id}", dependencies=[Depends(auth)])
def report(run_id: int):
    from fastapi.responses import Response
    import pdfreport
    with DB.connect() as c:
        r = c.execute(text("select * from forecast_runs where id=:i"), {"i": run_id}).mappings().first()
        if not r: raise HTTPException(404, "Proyeksi tidak ditemukan")
        r = dict(r)
        store = c.execute(text("select name from branches where id=:i"), {"i": r["branch_id"]}).scalar() if r["branch_id"] else "Semua toko (gabungan)"
        prod = c.execute(text("select name from products where id=:i"), {"i": r["product_id"]}).scalar() if r["product_id"] else None
        top = c.execute(text("select p.name, sum(s.revenue) v from sales_daily s join products p on p.id=s.product_id where s.sale_date > :d"
                             " and (:b is null or s.branch_id=:b) and (:c is null or p.category=:c) group by 1 order by 2 desc limit 6"),
                        {"d": (pd.Timestamp(r["train_end"]) - pd.Timedelta(days=90)).date(), "b": r["branch_id"], "c": None if r["product_id"] else r["category"]}).fetchall()
    g = r["grain"] or "D"; cat = None if r["product_id"] else r["category"]
    fc = pd.read_sql(text("select ds,yhat,yhat_lower lo,yhat_upper hi from forecast_results where run_id=:i order by ds"), DB, params={"i": run_id}, parse_dates=["ds"]).set_index("ds")
    hist = load_series(r["target"], g, r["branch_id"], r["product_id"], str(r["train_end"]), clean=False, cat=cat)
    act = load_series(r["target"], g, r["branch_id"], r["product_id"], None, clean=False, cat=cat).reindex(fc.index)
    mo = momen(fc.index, hist if g == "D" else None)
    pdf = pdfreport.build(r, dict(store=store, product=prod, category=r["category"] or "cake"), hist, fc, act, [(a, float(b)) for a, b in top], mo)
    return Response(pdf, media_type="application/pdf", headers={"Content-Disposition": f"attachment; filename=laporan-proyeksi-{run_id}.pdf"})

# ---------- JOB LATAR BELAKANG ----------
import json
from fastapi import BackgroundTasks

@app.post("/forecast", dependencies=[Depends(auth)])
def forecast(r: Req):
    return compute(r)

def _job(jid: int, r: Req):
    try:
        out, err, st = json.dumps(compute_batch(r) if r.batch else compute(r)), None, "done"
    except HTTPException as e:
        out, err, st = None, str(e.detail), "failed"
    except Exception as e:
        out, err, st = None, "Proyeksi gagal: " + str(e)[:200], "failed"
    with DB.begin() as c:
        c.execute(text("update forecast_jobs set status=:s, result=:o, error=:e where id=:i"),
                  dict(s=st, o=out, e=err, i=jid))

@app.post("/forecast/start", dependencies=[Depends(auth)])
def start(r: Req, bg: BackgroundTasks):
    with DB.begin() as c:
        jid = c.execute(text("insert into forecast_jobs(status) values('running') returning id")).scalar()
    if os.getenv("SYNC_JOBS"): _job(jid, r)     # di Vercel pekerjaan harus selesai sebelum respons dikirim
    else: bg.add_task(_job, jid, r)
    return {"job_id": jid}

@app.get("/forecast/job/{jid}", dependencies=[Depends(auth)])
def job(jid: int):
    with DB.connect() as c:
        row = c.execute(text("select status,result,error from forecast_jobs where id=:i"), {"i": jid}).first()
    if not row: raise HTTPException(404, "Job tidak ditemukan")
    return dict(status=row[0], result=json.loads(row[1]) if isinstance(row[1], str) else row[1], error=row[2])

# ---------- STATUS, EVALUASI REALISASI, DATA AWAL OTOMATIS ----------
import threading
SEED = os.path.join(os.path.dirname(os.path.abspath(__file__)), "seed", "penjualan_harian.csv")

@app.get("/status", dependencies=[Depends(auth)])
def status():
    with DB.connect() as c: r = c.execute(text("select min(sale_date), max(sale_date), count(*) from sales_daily")).first()
    with DB.connect() as c: t = c.execute(text("select b.name, max(s.sale_date) from branches b left join sales_daily s on s.branch_id=b.id group by b.id, b.name order by b.id")).fetchall()
    return dict(min=str(r[0])[:10] if r[0] else None, max=str(r[1])[:10] if r[1] else None, rows=int(r[2]),
                stores=[dict(name=n, max=str(d)[:10] if d else None) for n, d in t])

def full_days():
    d = pd.read_sql(text("select sale_date ds, count(distinct branch_id) n from sales_daily group by 1"), DB, parse_dates=["ds"])
    last_seed = pd.Timestamp("2026-12-07")
    return d.ds[(d.ds <= last_seed) | (d.n >= 4)]

@app.get("/table/{name}", dependencies=[Depends(auth)])
def table(name: str):
    if name not in ("branches", "products", "product_aliases", "import_history"): raise HTTPException(404, "Tabel tidak ada")
    return pd.read_sql(text(f"select * from {name} order by id"), DB).astype(object).where(lambda x: x.notna(), None).to_dict("records")

class Patch(BaseModel):
    name: str | None = None
    unit_cogs: float | None = None

@app.patch("/products/{pid}", dependencies=[Depends(auth)])
def patch_product(pid: int, p: Patch):
    d = p.model_dump(exclude_unset=True)
    if d:
        with DB.begin() as c: c.execute(text(f"update products set {', '.join(k + '=:' + k for k in d)} where id=:id"), {**d, "id": pid})
    return {"ok": True}

@app.delete("/runs/{rid}", dependencies=[Depends(auth)])
def delete_run(rid: int):
    with DB.begin() as c:
        c.execute(text("delete from forecast_results where run_id=:i"), {"i": rid})
        c.execute(text("delete from forecast_runs where id=:i"), {"i": rid})
    return {"ok": True}

@app.delete("/products/{pid}", dependencies=[Depends(auth)])
def delete_product(pid: int, force: bool = False):
    with DB.begin() as c:
        n = c.execute(text("select count(*) from sales_daily where product_id=:i"), {"i": pid}).scalar()
        if n and not force: raise HTTPException(409, f"Produk ini memiliki {n} baris penjualan yang akan ikut terhapus permanen.")
        c.execute(text("delete from forecast_results where run_id in (select id from forecast_runs where product_id=:i)"), {"i": pid})
        for t in ("forecast_runs", "sales_daily", "sales_agg", "product_aliases"): c.execute(text(f"delete from {t} where product_id=:i"), {"i": pid})
        c.execute(text("delete from products where id=:i"), {"i": pid})
    return {"ok": True}

def _iso_utc(v):
    t = pd.Timestamp(v)
    return (t.tz_localize("UTC") if t.tzinfo is None else t.tz_convert("UTC")).isoformat()

@app.get("/imports", dependencies=[Depends(auth)])
def list_imports():
    h = pd.read_sql(text("select id, filename, imported_at, status from import_history order by id desc limit 50"), DB)
    d = pd.read_sql(text("select s.import_id, b.name toko, count(*) n, min(sale_date) d0, max(sale_date) d1 from sales_daily s join branches b on b.id=s.branch_id where s.import_id is not null group by 1, 2"), DB)
    out = []
    for r in h.itertuples():
        x = d[d.import_id == r.id]
        out.append(dict(id=int(r.id), filename=r.filename, imported_at=_iso_utc(r.imported_at), status=r.status, rows=int(x.n.sum()),
                        stores=", ".join(x.toko) if len(x) else "-", d0=str(x.d0.min())[:10] if len(x) else None, d1=str(x.d1.max())[:10] if len(x) else None))
    return out

@app.delete("/imports/{iid}", dependencies=[Depends(auth)])
def delete_import(iid: int, force: bool = False):
    with DB.begin() as c:
        n, d0, d1 = c.execute(text("select count(*), min(sale_date), max(sale_date) from sales_daily where import_id=:i"), {"i": iid}).first()
        if n and not force:
            raise HTTPException(409, f"{n} baris penjualan ({str(d0)[:10]} sampai {str(d1)[:10]}) dari impor ini akan dihapus. Jika impor ini pernah menimpa data lama, data lama tidak kembali.")
        pids = [r[0] for r in c.execute(text("select distinct product_id from sales_daily where import_id=:i union select distinct product_id from sales_agg where import_id=:i"), {"i": iid})]
        for t in ("sales_daily", "sales_agg"): c.execute(text(f"delete from {t} where import_id=:i"), {"i": iid})
        c.execute(text("delete from import_history where id=:i"), {"i": iid})
        for p in pids:      # produk yang tidak punya penjualan lagi ikut dibersihkan
            if not c.execute(text("select 1 from sales_daily where product_id=:p union all select 1 from sales_agg where product_id=:p"), {"p": p}).first():
                c.execute(text("delete from forecast_results where run_id in (select id from forecast_runs where product_id=:p)"), {"p": p})
                for t in ("forecast_runs", "product_aliases"): c.execute(text(f"delete from {t} where product_id=:p"), {"p": p})
                c.execute(text("delete from products where id=:p"), {"p": p})
    return {"ok": True, "rows": int(n)}

@app.get("/accuracy", dependencies=[Depends(auth)])
def accuracy(run_id: int | None = None, limit: int = 40):
    """Bandingkan proyeksi tersimpan dengan data aktual TERBARU. Setelah data baru diimpor, galat dan selisih terisi otomatis."""
    with DB.connect() as c:
        q = "select * from forecast_runs" + (" where id=:i" if run_id else "") + " order by id desc limit :l"
        runs = [dict(x) for x in c.execute(text(q), dict(i=run_id, l=limit)).mappings()]
    cache, out = {}, []
    for r in runs:
        fc = pd.read_sql(text("select ds,yhat from forecast_results where run_id=:i order by ds"), DB, params={"i": r["id"]}, parse_dates=["ds"]).set_index("ds")["yhat"].astype(float)
        if fc.empty: continue
        g = r["grain"] or "D"; cat = None if r["product_id"] else r["category"]; key = (r["target"], g, r["branch_id"], r["product_id"], cat)
        if key not in cache:
            try: cache[key] = load_series(r["target"], g, r["branch_id"], r["product_id"], None, clean=False, cat=cat)
            except HTTPException: cache[key] = pd.Series(dtype=float)
        act = cache[key].reindex(fc.index)
        if not r["branch_id"] and g == "D": act = act.where(act.index.isin(full_days()))
        m = (act.notna() & (act > 0)).values
        it = dict(run_id=r["id"], created=str(r["created_at"])[:16], model=r["model"], grain=g, target=r["target"], category=r["category"], branch_id=r["branch_id"], product_id=r["product_id"],
                  start=fc.index[0].strftime("%Y-%m-%d"), end=fc.index[-1].strftime("%Y-%m-%d"), n=len(fc), n_actual=int(m.sum()),
                  mape=ok(mape(act.values[m], fc.values[m])) if m.any() else None, diff_pct=ok((fc.values[m].sum() / act.values[m].sum() - 1) * 100) if m.any() else None)
        if run_id: it["rows"] = [dict(ds=d.strftime("%Y-%m-%d"), yhat=round(float(f), 2), aktual=None if pd.isna(a) else round(float(a), 2)) for d, f, a in zip(fc.index, fc.values, act.values)]
        out.append(it)
    return out

def seed_if_empty():
    """Pertama kali menyala dengan database kosong: data 1 Jan 2024 - 7 Des 2026 dimuat otomatis dari engine/seed."""
    try:
        with DB.connect() as c:
            if c.execute(text("select count(*) from sales_daily")).scalar(): return
        if os.getenv("AUTO_SEED", "1") == "1" and os.path.exists(SEED): print("seed:", _save_daily(pd.read_csv(SEED), "seed:penjualan_harian.csv"), "baris")
    except Exception as e: print("seed dilewati:", str(e)[:200])

@app.on_event("startup")
def _startup(): threading.Thread(target=seed_if_empty, daemon=True).start()

WEB = os.path.join(HERE, "web")          # tampilan hasil build, dilayani dari alamat yang sama
if os.path.isdir(WEB):
    from fastapi.staticfiles import StaticFiles
    app.mount("/", StaticFiles(directory=WEB, html=True), name="web")
