"""Laporan proyeksi PDF: ringkasan, KPI, grafik, aktual vs proyeksi, analisis, momen, rekomendasi, tabel."""
import io, os, numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, KeepTogether
DARK, BRAND, GOLD, CREAM, MINT, MUT = "#0F2E21", "#1E5A41", "#C0902E", "#F5EFE2", "#CFE3D8", "#5C7367"
ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
UNIT = {"D": "hari", "W": "minggu", "M": "bulan"}; NAMA = {"D": "Harian", "W": "Mingguan", "M": "Bulanan"}
DAYS = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
BLN = ["", "Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September", "Oktober", "November", "Desember"]
TGT = {"revenue": "Penjualan", "qty": "Jumlah terjual", "profit": "Keuntungan"}
st = lambda n, **k: ParagraphStyle(n, fontName=k.pop("font", "Helvetica"), **k)
H1 = st("h1", font="Helvetica-Bold", fontSize=21, leading=25, textColor=colors.HexColor(DARK))
H2 = st("h2", font="Helvetica-Bold", fontSize=12.5, leading=16, textColor=colors.HexColor(BRAND), spaceBefore=13, spaceAfter=5)
B = st("b", fontSize=9.5, leading=14, textColor=colors.HexColor("#22362B")); SM = st("sm", fontSize=8, leading=11, textColor=colors.HexColor(MUT))
KV = st("kv", font="Helvetica-Bold", fontSize=15, leading=18, textColor=colors.HexColor(DARK)); KL = st("kl", fontSize=7.5, leading=10, textColor=colors.HexColor(MUT))

def _tbl(rows, widths=None, right=()):
    t = Table(rows, colWidths=widths, repeatRows=1)
    s = [("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(DARK)), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white), ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
         ("FONTSIZE", (0, 0), (-1, -1), 8.3), ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor(CREAM)]),
         ("LINEBELOW", (0, 0), (-1, -1), .25, colors.HexColor(MINT)), ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]
    s += [("ALIGN", (c, 0), (c, -1), "RIGHT") for c in right]
    t.setStyle(TableStyle(s)); return t

def _footer(c, d):
    c.saveState(); c.setStrokeColor(colors.HexColor(MINT)); c.line(2 * cm, 1.5 * cm, A4[0] - 2 * cm, 1.5 * cm)
    c.setFont("Helvetica", 7.5); c.setFillColor(colors.HexColor(MUT))
    c.drawString(2 * cm, 1.0 * cm, "FINECAST - Financial & Sales Forecasting System  |  CV. Bonalia"); c.drawRightString(A4[0] - 2 * cm, 1.0 * cm, f"Halaman {d.page}"); c.restoreState()

def build(run, scope, hist, fc, act, top, mo):
    g = run["grain"] or "D"; u = UNIT[g]; money = run["target"] != "qty"
    F = lambda v: ("Rp " if money else "") + f"{v:,.0f}".replace(",", ".") + ("" if money else " pcs")
    k = len(fc); tot = float(fc.yhat.sum()); last = hist.iloc[-k:]; chg = (tot / last.sum() - 1) * 100 if last.sum() else 0.0
    tr = (hist.iloc[-4:].mean() / hist.iloc[-8:-4].mean() - 1) * 100 if len(hist) >= 8 and hist.iloc[-8:-4].mean() else 0.0
    mp = run["mape"]; mp = None if mp is None or pd.isna(mp) else float(mp)
    mm = (act.notna() & (act > 0)).values; real = float(np.mean(np.abs((act.values[mm] - fc.yhat.values[mm]) / act.values[mm])) * 100) if mm.any() else None
    cap = scope["product"] or ("Cake (semua produk)" if scope["category"] == "cake" else f"Kategori {scope['category']}")
    per = lambda d: (f"{BLN[d.month]} {d.year}" if g == "M" else d.strftime("%d/%m/%Y") + (" " + DAYS[d.weekday()][:3] if g == "D" else ""))
    rec = []
    if chg > 5: rec.append(f"Proyeksi naik {chg:.0f}% dibanding {k} {u} terakhir: siapkan produksi dan bahan baku sekitar {chg:.0f}% lebih banyak, mulai dari produk terlaris.")
    elif chg < -5: rec.append(f"Proyeksi turun {abs(chg):.0f}% dibanding {k} {u} terakhir: kurangi produksi bertahap agar tidak ada sisa, dan pertimbangkan promo atau paket pada periode sepi.")
    else: rec.append("Proyeksi relatif stabil: pertahankan pola produksi saat ini dan pantau tiap minggu.")
    if tr < -5: rec.append(f"Tren 4 periode terakhir menurun ({tr:+.1f}%): selidiki penyebabnya (stok kosong, pesaing, kualitas) sebelum menaikkan target.")
    if g == "D" and len(hist) > 60:
        dw = hist.groupby(hist.index.dayofweek).mean(); rec.append(f"Hari paling ramai {DAYS[int(dw.idxmax())]} (rata-rata {F(dw.max())}), paling sepi {DAYS[int(dw.idxmin())]} ({F(dw.min())}). Tambah produksi H-1 hari ramai, kurangi pada hari sepi.")
    tm = [m for m in mo if m[2].startswith("+")]
    if tm: rec.append(f"Momen berdampak terbesar dalam rentang ini: {tm[0][0]} ({tm[0][1]}), rata-rata {tm[0][2]} dibanding hari biasa. Naikkan produksi dan kemasan sebelum tanggal tersebut.")
    if mp is not None: rec.append(f"Beri buffer stok sekitar {max(5, round(mp))}% di atas proyeksi sesuai galat model (MAPE uji {mp:.1f}%).")
    if mp is None or mp > 20: rec.append("Akurasi di atas target 20%: gunakan proyeksi sebagai arah, bukan angka pasti, dan tambah data lalu evaluasi ulang.")
    fig, ax = plt.subplots(figsize=(8.2, 3.3)); hh = hist.iloc[-max(3 * k, 30):]
    ax.fill_between(hh.index, hh.values, color=BRAND, alpha=.10); ax.plot(hh.index, hh.values, color=BRAND, lw=1.8, label="Aktual (data latih)")
    if (fc.hi - fc.lo).abs().sum() > 0: ax.fill_between(fc.index, fc.lo, fc.hi, color=GOLD, alpha=.18)
    ax.plot(fc.index, fc.yhat, color=GOLD, lw=2.2, ls=(0, (4, 2)), label="Proyeksi")
    if mm.any(): ax.plot(act.index[mm], act.values[mm], "o", color=DARK, ms=3.5, label="Aktual (realisasi)")
    ax.axvline(fc.index[0], color=MUT, lw=.8, ls=":"); ax.legend(frameon=False, fontsize=8, loc="lower left", bbox_to_anchor=(0, 1.0), ncol=3); ax.grid(axis="y", alpha=.25)
    for sp in ("top", "right", "left"): ax.spines[sp].set_visible(False)
    ax.tick_params(labelsize=7.5, length=0); ax.yaxis.set_major_formatter(lambda v, _: f"{v / 1e6:.1f}jt" if money else f"{v:.0f}"); fig.autofmt_xdate()
    png = io.BytesIO(); fig.savefig(png, format="png", dpi=200, bbox_inches="tight"); png.seek(0); plt.close(fig)
    el = []
    lg = os.path.join(ASSETS, "logo-terang.png")
    if os.path.exists(lg): el.append(Image(lg, width=7.2 * cm, height=7.2 * cm * 906 / 2576, hAlign="LEFT"))
    el += [Spacer(1, 6), Paragraph("Laporan Peramalan Penjualan", H1), Paragraph(f"CV. Bonalia  |  {cap}  |  {scope['store']}", B), Spacer(1, 4),
           Paragraph(f"Target: {TGT[run['target']]}  |  Skala: {NAMA[g]}  |  Model: {'ETS (Holt-Winters)' if g == 'M' else run['model']}  |  Data latih s.d. {run['train_end']}  |  Proyeksi {per(fc.index[0])} s.d. {per(fc.index[-1])}", SM), Spacer(1, 10)]
    box = lambda v, l: [Paragraph(v, KV), Paragraph(l, KL)]
    kp = Table([[box(F(tot), f"Total proyeksi ({k} {u})"), box(f"{chg:+.1f}%", f"vs {k} {u} terakhir"), box(f"{mp:.1f}%" if mp is not None else "-", "MAPE uji (maks. 20%)"),
                 box(f"{real:.1f}%" if real is not None else "-", f"Galat realisasi ({int(mm.sum())} periode)" if real is not None else "Realisasi belum ada")]], colWidths=[4.4 * cm] * 4)
    kp.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), .6, colors.HexColor(MINT)), ("INNERGRID", (0, 0), (-1, -1), .6, colors.HexColor(MINT)), ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor(CREAM)),
                            ("TOPPADDING", (0, 0), (-1, -1), 8), ("BOTTOMPADDING", (0, 0), (-1, -1), 8), ("LEFTPADDING", (0, 0), (-1, -1), 9)]))
    el += [kp, Spacer(1, 8), Image(png, width=17 * cm, height=17 * cm * 3.3 / 8.2 * .93), Paragraph("1. Ringkasan", H2),
           Paragraph(f"Total proyeksi {NAMA[g].lower()} untuk {cap} ({scope['store']}) adalah <b>{F(tot)}</b>, {'naik' if chg >= 0 else 'turun'} {abs(chg):.1f}% dibanding {k} {u} terakhir ({F(last.sum())}). "
                     f"Galat model pada data uji (MAPE) {f'{mp:.1f}%' if mp is not None else 'tidak tersedia'}, {'memenuhi' if mp is not None and mp <= 20 else 'di atas'} target maksimal 20%."
                     + (f" Pada {int(mm.sum())} periode yang realisasinya sudah ada, galat rata-rata {real:.1f}%." if real is not None else ""), B)]
    if mm.any():
        rows = [["Periode", "Proyeksi", "Aktual", "Selisih"]] + [[per(d), F(fc.yhat[d]), F(act[d]), f"{(fc.yhat[d] / act[d] - 1) * 100:+.1f}%"] for d in fc.index[mm][:30]]
        el += [Paragraph("2. Aktual vs proyeksi (periode yang sudah terjadi)", H2), _tbl(rows, [5.5 * cm, 4 * cm, 4 * cm, 3 * cm], (1, 2, 3))]
    el += [Paragraph("3. Analisis data", H2), Paragraph(f"Rata-rata historis per {u}: {F(hist.mean())}; tertinggi {F(hist.max())} ({hist.idxmax().strftime('%d/%m/%Y')}); terendah {F(hist.min())}. Jumlah titik data latih: {len(hist)}.", B)]
    if top: el += [Spacer(1, 5), KeepTogether([Paragraph("Produk teratas (90 hari terakhir data latih):", SM), _tbl([["Produk", "Penjualan"]] + [[a, F(b)] for a, b in top], [11 * cm, 5 * cm], (1,))])]
    if mo: el += [Paragraph("4. Momen penting dalam rentang proyeksi", H2), _tbl([["Momen", "Tanggal", "Dampak historis"]] + mo, [6.5 * cm, 6.5 * cm, 3.5 * cm], (2,))]
    el += [Paragraph("5. Rekomendasi langkah", H2)] + [Paragraph(f"<b>{i + 1}.</b> {x}", B) for i, x in enumerate(rec)]
    rows = [["Periode", "Proyeksi"] + (["Aktual"] if mm.any() else [])] + [[per(d), F(v)] + ([F(act[d]) if mm[i] else "-"] if mm.any() else []) for i, (d, v) in enumerate(fc.yhat.head(45).items())]
    el += [Paragraph("6. Tabel proyeksi", H2), _tbl(rows, None, (1, 2))]
    buf = io.BytesIO(); SimpleDocTemplate(buf, pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm, topMargin=1.6 * cm, bottomMargin=2 * cm, title="Laporan Peramalan FINECAST").build(el, onFirstPage=_footer, onLaterPages=_footer)
    return buf.getvalue()
