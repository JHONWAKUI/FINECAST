
import sys, argparse, subprocess, pandas as pd
from multiprocessing import Pool
sys.path.insert(0, __file__.rsplit("/", 2)[0] + "/engine")
from ingest import parse_text, to_daily, COLS

def parse(path):
    r, bad = parse_text(subprocess.run(["pdftotext", "-layout", path, "-"], capture_output=True, text=True).stdout); return path, r, bad

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("pdfs", nargs="+"); ap.add_argument("-o", default="data/processed"); a = ap.parse_args()
    with Pool(4) as p: res = p.map(parse, a.pdfs)
    rows = []
    for path, r, bad in res: print(f"{path.split('/')[-1]}: {len(r)} baris, {bad} gagal"); rows += r
    to_daily(rows).sort_values(["tanggal", "kode_cabang"]).to_csv(f"{a.o}/penjualan_harian.csv", index=False)
    df = pd.DataFrame(rows, columns=COLS); k = df.store + df.date + df.time + df.total.astype(str)
    df["rid"] = (k != k.shift()).cumsum()
    df.groupby("rid").agg(store=("store", "first"), date=("date", "first"), total=("total", "first")).groupby(["date", "store"]).agg(transaksi=("total", "size"), omzet=("total", "sum")).reset_index().rename(columns={"date": "tanggal", "store": "kode_cabang"}).to_csv(f"{a.o}/transaksi_harian.csv", index=False)
    print("OK")
