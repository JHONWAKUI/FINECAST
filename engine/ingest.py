"""Parser PDF 'Laporan Detail Produk Terjual' (per transaksi) -> agregat harian."""
import re, pandas as pd
MON = {m: i + 1 for i, m in enumerate("january february march april may june july august september october november december".split())}
MON.update(januari=1, februari=2, maret=3, mei=5, juni=6, juli=7, agustus=8, oktober=10, desember=12)
DT = re.compile(r"(\d{2}) ([A-Za-z]+) (\d{4}) (\d{2}):(\d{2})")
COLS = ["store", "date", "time", "name", "sku", "cat", "price", "qty", "total"]
DAILY_COLS = ["tanggal", "kode_cabang", "kode_produk", "produk", "kategori", "qty", "revenue"]
num = lambda x: float(x.replace(".", "").replace(",", "."))

def parse_text(txt):
    m = re.search(r"Bonalia Store\s+(\w+)", txt[:3000], re.I); store = m[1].upper() if m else "?"
    rows, bad = [], 0
    for ln in txt.splitlines():
        d = DT.search(ln)
        if not d: continue
        right = ln[d.end():].split(); parts = re.split(r"\s{2,}", ln[:d.start()].strip())
        try:
            if len(right) != 3 or d[2].lower() not in MON: raise ValueError
            if len(parts) == 3: name, sku, cat = parts
            elif len(parts) == 2: name, _, sku = parts[0].rpartition(" "); cat = parts[1]
            else: raise ValueError
            rows.append((store, f"{d[3]}-{MON[d[2].lower()]:02d}-{d[1]}", f"{d[4]}:{d[5]}", name.strip(), sku, cat.strip(), num(right[0]), num(right[1]), num(right[2])))
        except Exception: bad += 1
    return rows, bad

def to_daily(rows):
    df = pd.DataFrame(rows, columns=COLS); df["rev"] = df.price * df.qty
    df["kode_produk"] = df.name.str.lower().str.replace(r"[^a-z0-9]+", " ", regex=True).str.strip()   # 'ORIGINAL LKP.' = 'Original LKP'
    df["kategori"] = df.cat.str.strip().str.lower()
    top = lambda col: df.groupby("kode_produk")[col].agg(lambda s: s.value_counts().index[0])
    kat, nm = top("kategori"), top("name").str.strip(" .")
    o = df.groupby(["date", "store", "kode_produk"], as_index=False).agg(qty=("qty", "sum"), revenue=("rev", "sum"))
    o["produk"] = o.kode_produk.map(nm); o["kategori"] = o.kode_produk.map(kat)
    al = df.groupby(["store", "kode_produk"]).agg(nama_toko=("name", lambda s: s.value_counts().index[0]), sku=("sku", lambda s: s.value_counts().index[0])).reset_index()
    o = o.merge(al, on=["store", "kode_produk"], how="left")          # nama produk persis seperti di tiap toko
    return o.rename(columns={"date": "tanggal", "store": "kode_cabang"})[DAILY_COLS + ["nama_toko", "sku"]]


# ---------- Excel "Laporan Produk Terjual" ringkas per toko per hari (toko di baris judul, tanggal di baris judul) ----------
import io, datetime as _dt
STORE_CODES = ("KUTISARI", "DUPAK", "PUTAT", "KEBRAON")

def is_laporan_xlsx(raw: pd.DataFrame) -> bool:
    head = " ".join(str(x) for x in raw.iloc[:8, 0].dropna()).lower()
    return "laporan produk terjual" in head and "detail" not in head

def parse_laporan_xlsx(data: bytes):
    """Kembalikan list DataFrame harian (satu per sheet yang berformat laporan), kolom = DAILY_COLS + nama_toko + sku."""
    out = []
    for name, raw in pd.read_excel(io.BytesIO(data), header=None, sheet_name=None).items():
        if raw.empty or not is_laporan_xlsx(raw): continue
        head = " ".join(str(x) for x in raw.iloc[:8, 0].dropna())
        toko = next((t for t in STORE_CODES if t in head.upper()), None)
        if not toko:
            m = re.search(r"Bonalia Store\s+(\w+)", head, re.I); toko = m[1].upper() if m else None
        if not toko: raise ValueError(f"Nama toko tidak terbaca di baris judul sheet '{name}'")
        tgl = None
        for v in raw.iloc[:8, 0].dropna():
            if isinstance(v, (_dt.datetime, _dt.date, pd.Timestamp)): tgl = pd.Timestamp(v).date(); break
            m = re.search(r"(\d{1,2})\s+([A-Za-z]+)\s+(\d{4})", str(v))
            if m and m[2].lower() in MON: tgl = _dt.date(int(m[3]), MON[m[2].lower()], int(m[1])); break
        if not tgl: raise ValueError(f"Tanggal tidak terbaca di baris judul sheet '{name}'")
        hdr = raw.index[raw.iloc[:, 0].astype(str).str.strip().str.lower().eq("produk")]
        if not len(hdr): raise ValueError(f"Baris header 'Produk' tidak ditemukan di sheet '{name}'")
        h = hdr[0]; cols = [str(c).strip().lower() for c in raw.iloc[h]]
        need = {"produk": "produk", "sku": "sku", "kategori": "kategori", "terjual": "qty", "total": "revenue"}
        if any(k not in cols for k in need): raise ValueError(f"Kolom {sorted(set(need) - set(cols))} tidak ada di sheet '{name}'")
        df = raw.iloc[h + 1:].copy(); df.columns = cols
        df = df[[c for c in need]].rename(columns=need)
        df = df[df.produk.notna() & df.produk.astype(str).str.strip().ne("") & df.produk.astype(str).str.strip().str.lower().ne("total")]
        df["qty"] = pd.to_numeric(df.qty, errors="coerce"); df["revenue"] = pd.to_numeric(df.revenue, errors="coerce")
        df = df.dropna(subset=["qty", "revenue"])
        df["kode_produk"] = df.produk.astype(str).str.lower().str.replace(r"[^a-z0-9]+", " ", regex=True).str.strip()
        df["kategori"] = df.kategori.astype(str).str.strip().str.lower(); df["sku"] = df.sku.astype(str).str.strip()
        g = df.groupby("kode_produk", as_index=False).agg(produk=("produk", "first"), kategori=("kategori", "first"), sku=("sku", "first"), qty=("qty", "sum"), revenue=("revenue", "sum"))
        g["produk"] = g.produk.astype(str).str.strip(" ."); g["nama_toko"] = g.produk
        g["tanggal"], g["kode_cabang"] = tgl, toko
        if len(g): out.append(g[DAILY_COLS + ["nama_toko", "sku"]])
    return out
