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
