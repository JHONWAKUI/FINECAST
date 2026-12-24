import { useEffect, useMemo, useState } from "react";
import { engine, track, download } from "../lib"; import { rp, short, addDays, dmy, lastOf, fetchAll, useMaster, series, Seg, Ico, Period, startOf, endOf } from "../ui";
import { ForecastChart } from "../components/Charts";

const WIN: [string, string][] = [["", "Semua data"], ["90", "3 bulan terakhir"], ["180", "6 bulan terakhir"], ["365", "1 tahun terakhir"], ["730", "2 tahun terakhir"]];
const NM: any = { D: "hari", W: "minggu", M: "bulan" };

export default function Forecast() {
  const { b, p } = useMaster(); const [cats, setCats] = useState<string[]>(["cake"]);
  const [cat, setCat] = useState("cake"); const [pr, setPr] = useState(""); const [br, setBr] = useState("");
  const [g, setG] = useState("D"); const [target, setTarget] = useState("revenue"); const [model, setModel] = useState("ensemble"); const [win, setWin] = useState("");
  const [last, setLast] = useState(""); const [start, setStart] = useState(""); const [end, setEnd] = useState("");
  const [hist, setHist] = useState<any[]>([]); const [res, setRes] = useState<any>(null); const [batch, setBatch] = useState<any[] | null>(null); const [msg, setMsg] = useState(""); const [busy, setBusy] = useState(false);
  useEffect(() => { fetchAll("products", "id,category").then(r => setCats(Array.from(new Set(r.map((x: any) => x.category).filter(Boolean))).sort() as string[])); }, []);
  useEffect(() => { series("", "", br, pr, "D", cat).then(r => { const l = lastOf(r)?.ds; if (l) { setLast(l); } }).catch(() => {}); }, [br, pr, cat]);
  useEffect(() => { series("", "", br, pr, g, cat).then(r => setHist(r.map((x: any) => ({ ds: x.ds, v: Number(x[target]) })))).catch(() => setHist([])); setRes(null); }, [br, pr, cat, g, target]);
  useEffect(() => { if (!last) return; const s = g === "D" ? addDays(last, 1) : startOf(g, addDays(endOf(g, last), 1));
    setStart(s); setEnd(g === "D" ? addDays(s, 6) : g === "W" ? addDays(s, 27) : endOf("M", s)); }, [g, last]);
  async function run(batchMode: boolean) {
    if (!start || !end) return setMsg("Pilih tanggal mulai dan tanggal akhir lewat kalender.");
    setBusy(true); setMsg(batchMode ? "Menghitung semua produk Cake dan semua kategori… (bisa beberapa menit)" : "Menghitung proyeksi…"); batchMode ? setBatch(null) : setRes(null);
    try { const r = await engine("/forecast", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ target, model, grain: g, start, end, window_days: win ? Number(win) : null,
        category: cat, branch_id: br ? Number(br) : null, product_id: cat === "cake" && pr ? Number(pr) : null, batch: batchMode }) });
      batchMode ? setBatch(r.batch) : setRes(r); setMsg(""); track("forecast", { grain: g, batch: batchMode, mape: r.metrics?.mape });
    } catch (x: any) { setMsg(x.message); } setBusy(false);
  }
  const money = target !== "qty"; const f = money ? rp : (v: number) => Math.round(v).toLocaleString("id-ID") + " pcs";
  const chart = useMemo(() => { const fc = res?.forecast || []; if (!res) return hist.slice(-90).map(h => ({ ds: h.ds, aktual: h.v }));
    const endD = lastOf(fc).ds; const pts = hist.filter(h => h.ds <= endD).slice(-(fc.length * 3 + 14)); const m = new Map<string, any>(); pts.forEach(h => m.set(h.ds, { ds: h.ds, aktual: h.v }));
    fc.forEach((x: any) => m.set(x.ds, { ...(m.get(x.ds) || { ds: x.ds }), proyeksi: x.yhat, band: x.hi > x.lo + 1 ? [x.lo, x.hi] : undefined, aktual: x.aktual ?? m.get(x.ds)?.aktual }));
    return Array.from(m.values()).sort((a, c) => a.ds.localeCompare(c.ds)); }, [res, hist]);
  const tot = res ? res.forecast.reduce((a: number, x: any) => a + x.yhat, 0) : 0;
  return (<>
    <div className="card"><header><h2>Pengaturan proyeksi</h2><span className="sp" /><Seg v={g} set={setG} opts={[["D", "Harian"], ["W", "Mingguan"], ["M", "Bulanan"]]} /></header>
      <div className="row" style={{ alignItems: "flex-end" }}>
        <label className="lbl">Cakupan<select value={cat} onChange={e => { setCat(e.target.value); setPr(""); }}>{cats.map(c => <option key={c} value={c}>{c === "cake" ? "Cake (per produk)" : "Kategori " + c}</option>)}</select></label>
        {cat === "cake" && <label className="lbl">Produk Cake<select value={pr} onChange={e => setPr(e.target.value)}><option value="">Semua produk Cake</option>{p.filter((x: any) => x.category === "cake").map((x: any) => <option key={x.id} value={x.id}>{x.name}</option>)}</select></label>}
        <label className="lbl">Toko<select value={br} onChange={e => setBr(e.target.value)}><option value="">Semua toko</option>{b.map((x: any) => <option key={x.id} value={x.id}>{x.name}</option>)}</select></label>
        <label className="lbl">Target<select value={target} onChange={e => setTarget(e.target.value)}><option value="revenue">Penjualan (Rp)</option><option value="qty">Jumlah terjual</option></select></label>
        <label className="lbl">Model<select value={model} disabled={g === "M"} onChange={e => setModel(e.target.value)}><option value="ensemble">Gabungan (disarankan)</option><option value="lightgbm">LightGBM</option><option value="prophet">Prophet</option></select></label>
        <label className="lbl">Data latih<select value={win} onChange={e => setWin(e.target.value)}>{WIN.map(([v, l]) => <option key={v} value={v}>{l}</option>)}</select></label>
        <Period g={g} from={start} to={end} min={last ? addDays(last, 1) : undefined} set={(s, e) => { setStart(s); setEnd(e); }} /></div>
      <div className="row" style={{ marginTop: 6, justifyContent: "flex-end" }}><button className="btn" disabled={busy} onClick={() => run(true)}>Proyeksi semua produk dan kategori</button>
        <button className="btn pri" disabled={busy} onClick={() => run(false)}><Ico n="play" s={15} />Terapkan</button></div></div>
    {msg && <p role="status" className={msg.includes("…") ? "" : "bad"}>{msg}</p>}
    {res && <div className="kpis"><div className="kpi"><span>Total proyeksi ({res.forecast.length} {NM[res.grain]})</span><b>{f(tot)}</b></div><div className="kpi"><span>Rata-rata per {NM[res.grain]}</span><b>{f(tot / res.forecast.length)}</b></div>
      <div className="kpi"><span>MAPE uji</span><b className={res.target_met ? "ok" : "bad"}>{res.metrics.mape == null ? "-" : res.metrics.mape.toFixed(1) + "%"}</b></div>
      <div className="kpi"><span>{res.realized ? `Galat realisasi (${res.realized.n} periode)` : "Realisasi"}</span><b>{res.realized?.mape == null ? "belum ada" : res.realized.mape.toFixed(1) + "%"}</b></div></div>}
    {res && <div className="card"><header><h2>Aktual dan proyeksi</h2><span className="sp" />{res && <button className="btn gold" onClick={() => download("/report/" + res.run_id, `laporan-proyeksi-${res.run_id}.pdf`).catch(x => setMsg(x.message))}><Ico n="file" />Unduh laporan PDF</button>}</header>
      {chart.length ? <ForecastChart data={chart} start={res?.forecast[0].ds} f={f} /> : <p className="mut">Tidak ada data.</p>}</div>}
    {res && <div className="card"><header><h2>Tabel proyeksi</h2></header><div className="tw tumpuk"><table><thead><tr><th>Periode</th><th className="r">Proyeksi</th><th className="r">Aktual</th><th className="r">Selisih</th></tr></thead><tbody>
      {res.forecast.map((x: any) => <tr key={x.ds}><td>{dmy(x.ds)}</td><td data-l="Proyeksi" className="r">{f(x.yhat)}</td><td data-l="Aktual" className="r">{x.aktual != null ? f(x.aktual) : "-"}</td><td data-l="Selisih" className={"r " + (x.aktual ? (Math.abs(x.yhat / x.aktual - 1) <= .2 ? "ok" : "bad") : "mut")}>{x.aktual ? ((x.yhat / x.aktual - 1) * 100).toFixed(1) + "%" : "-"}</td></tr>)}</tbody></table></div></div>}
    {batch && <div className="card"><header><h2>Proyeksi semua cakupan</h2><span className="badge">{batch.length} cakupan</span></header><div className="tw tumpuk"><table><thead><tr><th>Cakupan</th><th className="r">Total proyeksi</th><th className="r">MAPE uji</th><th className="r">Galat realisasi</th><th></th></tr></thead><tbody>
      {[...batch].sort((a, c) => (c.total || 0) - (a.total || 0)).map(x => <tr key={x.name}><td>{x.name}</td>{x.error ? <td colSpan={3} className="mut">{x.error}</td> : <><td data-l="Total proyeksi" className="r">{short(x.total)}</td><td data-l="MAPE uji" className="r">{x.mape == null ? "-" : x.mape.toFixed(1) + "%"}</td><td data-l="Galat realisasi" className="r">{x.realized?.mape == null ? "-" : x.realized.mape.toFixed(1) + "%"}</td></>}
        <td className="r">{x.run_id && <button className="btn ic" aria-label={"Laporan PDF " + x.name} onClick={() => download("/report/" + x.run_id, `laporan-${x.run_id}.pdf`).catch(e => setMsg(e.message))}><Ico n="file" s={15} /></button>}</td></tr>)}</tbody></table></div></div>}
  </>);
}
