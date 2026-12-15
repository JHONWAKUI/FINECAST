"""Kalender momen penjualan: libur nasional, cuti bersama, long weekend, Nataru, Ramadan/Lebaran (mudik, balik),
Idul Adha, libur sekolah, gajian. Cuti bersama TIDAK ada di library: isi engine/cuti_bersama.csv (kolom tanggal,nama) dari SKB 3 Menteri."""
import os, numpy as np, pandas as pd, holidays
HOL = holidays.Indonesia(years=range(2023, 2031))
try: CUTI = set(pd.to_datetime(pd.read_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cuti_bersama.csv"))["tanggal"]).dt.date)
except Exception: CUTI = set()
LEB = [d for d, n in HOL.items() if "idul fitri" in n.lower() and "kedua" not in n.lower()]
ADHA = [d for d, n in HOL.items() if "idul adha" in n.lower()]
LABEL = {"longwk": "Long weekend", "nataru": "Libur Natal dan Tahun Baru", "mudik": "Arus mudik (H-7 s/d H-1 Lebaran)", "lebaran": "Hari Raya Idul Fitri (H s/d H+3)",
         "balik": "Arus balik (H+4 s/d H+10)", "ramadan": "Bulan Ramadan", "adha": "Idul Adha (H-3 s/d H+1)", "school": "Libur sekolah", "hol": "Hari libur nasional", "payday": "Periode gajian (tgl 25-2)"}

def _rel(days, dates):
    rel = np.full(len(days), 99)
    for L in dates:
        r = (days - pd.Timestamp(L)).days.values; rel = np.where(np.abs(r) < np.abs(rel), r, rel)
    return rel

def flags(idx):
    days = pd.date_range(idx.min() - pd.Timedelta(days=3), idx.max() + pd.Timedelta(days=3))
    hol = pd.Series([d.date() in HOL for d in days], index=days); cuti = pd.Series([d.date() in CUTI for d in days], index=days)
    wk = pd.Series(days.weekday >= 5, index=days); work_off = hol | cuti; off = work_off | wk
    blk = (off != off.shift()).cumsum(); big = off.groupby(blk).transform("size") >= 3; has = (work_off & ~wk).groupby(blk).transform("max")
    f = pd.DataFrame(index=days); f["hol"] = hol.astype(int); f["cuti"] = cuti.astype(int); f["longwk"] = (off & big & has).astype(int)
    md = days.month * 100 + days.day
    f["nataru"] = ((md >= 1220) | (md <= 102)).astype(int); f["payday"] = ((days.day >= 25) | (days.day <= 2)).astype(int)
    f["school"] = (((md >= 620) & (md <= 714)) | (md >= 1220) | (md <= 105)).astype(int)
    r = _rel(days, LEB); f["ramadan"] = ((r >= -30) & (r <= -1)).astype(int); f["mudik"] = ((r >= -7) & (r <= -1)).astype(int)
    f["lebaran"] = ((r >= 0) & (r <= 3)).astype(int); f["balik"] = ((r >= 4) & (r <= 10)).astype(int)
    a = _rel(days, ADHA); f["adha"] = ((a >= -3) & (a <= 1)).astype(int)
    return f.reindex(idx).fillna(0).astype(int)

def period_flags(idx, grain):
    if grain == "D": return flags(idx)
    f = flags(pd.date_range(idx.min(), idx.max() + pd.Timedelta(days=6)))
    return f.rolling(7).sum().shift(-6).reindex(idx).fillna(0)

def _ranges(ds):
    out, s, p = [], None, None
    for d in ds:
        if s is None: s = p = d
        elif (d - p).days == 1: p = d
        else: out.append((s, p)); s = p = d
    if s is not None: out.append((s, p))
    return "; ".join(a.strftime("%d/%m/%Y") if a == b else f"{a.strftime('%d/%m')}-{b.strftime('%d/%m/%Y')}" for a, b in out[:4])

def momen(fidx, hist=None):
    """Daftar momen dalam rentang proyeksi + dampak historis (omzet hari momen vs median hari-yang-sama di sekitarnya)."""
    step = (fidx[1] - fidx[0]).days if len(fidx) > 1 else 1
    days = pd.date_range(fidx.min(), fidx.max() + pd.Timedelta(days=step - 1)); f = flags(days)
    if hist is not None:
        hf = flags(hist.index)
        base = hist.groupby(hist.index.dayofweek).transform(lambda x: x.rolling(9, center=True, min_periods=5).median())
    rows = []
    for k, lab in LABEL.items():
        ds = days[f[k].values == 1]
        if len(ds) == 0: continue
        up = None
        if hist is not None and (hf[k].values == 1).sum() >= 5:
            m = hf[k].values == 1; up = float(((hist[m] / base[m]).replace([np.inf, -np.inf], np.nan).mean() - 1) * 100)
        rows.append((up, lab, _ranges(ds)))
    rows.sort(key=lambda r: -(r[0] if r[0] is not None else -999))
    return [[l, d, "-" if u is None else f"{u:+.0f}%"] for u, l, d in rows]
