
import os, sys, pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "engine"))
import main
df = pd.read_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "processed", "penjualan_harian.csv"))
print("memuat", len(df), "baris ..."); print("selesai:", main._save_daily(df, "seed:penjualan_harian.csv"), "baris")
