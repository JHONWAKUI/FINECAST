import { useEffect, useState } from "react";
import { engine } from "../lib"; import { rp, short, series, useMaster, Seg, Ico, Period, startOf, endOf, addDays } from "../ui";
import { TrendArea, Donut, StoreBars, TopList } from "../components/Charts";

type F = { br: string; cat: string; g: string; s: string; e: string };
const clip = (g: string, s: string, e: string, last: string) => ({ s: startOf(g, s), e: endOf(g, e) > last ? last : endOf(g, e) });

export default function Dashboard() {
  const { b } = useMaster(); const [last, setLast] = useState(""); const [first, setFirst] = useState(""); const [cats, setCats] = useState<string[]>([]);
  const [d, setD] = useState<F>({ br: "", cat: "", g: "D", s: "", e: "" }); const [f, setF] = useState<F | null>(null);
  const [rows, setRows] = useState<any[]>([]); const [sum, setSum] = useState<any>({ by_category: [], by_store: [], top: [] }); const [busy, setBusy] = useState(true);
  useEffect(() => { engine("/status").then((st: any) => { if (!st.max) return setBusy(false); setLast(st.max); setFirst(st.min); const x = { br: "", cat: "", g: "D", s: addDays(st.max, -29), e: st.max }; setD(x); setF(x); });
    engine("/summary").then((r: any) => setCats(r.by_category.map((c: any) => c.name))).catch(() => {}); }, []);
  useEffect(() => { if (!f) return; setBusy(true); const r = clip(f.g, f.s, f.e, last);
    const q = new URLSearchParams({ start: r.s, end: r.e }); if (f.br) q.set("branch_id", f.br); if (f.cat) q.set("category", f.cat);
    Promise.all([series(r.s, r.e, f.br, "", "D", f.cat), engine("/summary?" + q)]).then(([days, s]) => {
      const m = new Map<string, any>();
      days.forEach((x: any) => { const k = startOf(f.g, x.ds); const o = m.get(k) || { ds: k, revenue: 0, qty: 0 }; o.revenue += x.revenue; o.qty += x.qty; m.set(k, o); });
      setRows(Array.from(m.values())); setSum(s);
    }).catch(() => setRows([])).finally(() => setBusy(false)); }, [f]);
  const scale = (g: string) => { const s = startOf(g, addDays(last, g === "D" ? -29 : g === "W" ? -83 : -334)); setD({ ...d, g, s, e: endOf(g, last) }); };
  const mulai = (n: number) => !last ? "" : !n ? first : addDays(last, 1 - n) < first ? first : addDays(last, 1 - n);
  const cepat = (n: number) => { const x = { ...d, s: mulai(n), e: last }; setD(x); setF(x); };
  const tot = (k: string) => rows.reduce((a, r) => a + r[k], 0);
  return (<>
    <div className="card filters">
      <Seg v={d.br} set={br => setD({ ...d, br })} opts={[["", "Semua toko"], ...b.map((x: any) => [String(x.id), x.name] as [string, string])]} />
      <Seg v={d.g} set={scale} opts={[["D", "Harian"], ["W", "Mingguan"], ["M", "Bulanan"]]} />
      <div className="fields">
        <label className="lbl">Kategori<select value={d.cat} onChange={x => setD({ ...d, cat: x.target.value })}><option value="">Semua kategori</option>{cats.map(c => <option key={c} value={c}>{c}</option>)}</select></label>
        <Period g={d.g} from={d.s} to={d.e} max={last} set={(s, e) => setD({ ...d, s, e })} />
        <button className="btn pri" disabled={busy || !d.s} onClick={() => setF({ ...d })}>Terapkan</button>
      </div>
      <div className="seg" role="group" aria-label="Rentang cepat">{([[91, "3 bulan"], [183, "6 bulan"], [365, "1 tahun"], [0, "Semua"]] as [number, string][]).map(([n, l]) =>
        <button key={l} disabled={busy || !last} className={d.e === last && d.s === mulai(n) ? "on" : ""} onClick={() => cepat(n)}>{l}</button>)}</div>
    </div>
    <div className="kpis">{([["Total penjualan", rp(tot("revenue")), "coin"], ["Jumlah terjual", tot("qty").toLocaleString("id-ID") + " pcs", "box"],
      ["Produk terlaris", sum.top[0]?.name || "-", "star"], ["Toko teratas", sum.by_store[0]?.name || "-", "store"]] as [string, string, string][]).map(([l, v, ic]) =>
      <div className="kpi" key={l}><i className="ik"><Ico n={ic} /></i><span>{l}</span>{busy ? <div className="skel" aria-label="Memuat" /> : <b>{v}</b>}</div>)}</div>
    <div className="card"><header><h2>Tren penjualan</h2></header>{busy ? <div className="skel" /> : rows.length ? <TrendArea data={rows} k="revenue" name="Penjualan" /> : <p className="mut">Tidak ada data.</p>}</div>
    <div className="grid2"><div className="card"><header><h2>Penjualan per toko</h2></header><StoreBars data={sum.by_store} /></div>
      <div className="card"><header><h2>Komposisi kategori</h2></header><Donut data={sum.by_category} /></div></div>
    <div className="card"><header><h2>Produk terlaris</h2><span className="sp" /><span className="mut">{short(sum.top.reduce((a: number, x: any) => a + Number(x.revenue), 0))}</span></header><TopList data={sum.top} /></div>
  </>);
}
