import { useEffect, useState } from "react";
import { engine, download } from "../lib"; import { dmy, short, useMaster, Ico, Seg, tanya } from "../ui"; import { ForecastChart } from "../components/Charts";
const GN: any = { D: "Harian", W: "Mingguan", M: "Bulanan" };

export default function Evaluation() {
  const { b, p } = useMaster(); const [runs, setRuns] = useState<any[] | null>(null); const [sel, setSel] = useState<any>(null); const [flt, setFlt] = useState("all"); const [msg, setMsg] = useState(""); const [busy, setBusy] = useState(false);
  const load = () => engine("/accuracy?limit=60").then(setRuns).catch(e => setMsg(e.message));
  useEffect(() => { load(); }, []);
  const open = async (id: number) => { setSel(null); const r = await engine("/accuracy?run_id=" + id); setSel(r[0]); window.scrollTo({ top: 0, behavior: "smooth" }); };
  const scope = (r: any) => r.product_id ? p.find((x: any) => x.id === r.product_id)?.name || "Produk" : r.category === "cake" ? "Cake (semua produk)" : "Kategori " + r.category;
  const store = (r: any) => r.branch_id ? b.find((x: any) => x.id === r.branch_id)?.name || "-" : "Semua toko";
  const pct = (v: number | null) => v == null ? "-" : v.toFixed(1).replace(".", ",") + "%";
  async function both() { setBusy(true); try { for (const m of ["ensemble", "lightgbm", "prophet"]) { setMsg(`Menjalankan ${m}…`); await engine("/forecast", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ target: "revenue", model: m, grain: "W", horizon: 4, category: "cake" }) }); } setMsg(""); load(); } catch (x: any) { setMsg(x.message); } setBusy(false); }
  async function del(id: number) { if (!(await tanya("Hapus proyeksi ini?", `Proyeksi #${id} akan dihapus permanen.`, "Hapus", true))) return; try { await engine("/runs/" + id, { method: "DELETE" }); if (sel?.run_id === id) setSel(null); load(); } catch (x: any) { setMsg(x.message); } }
  const list = (runs || []).filter(r => flt === "all" || (flt === "done" ? r.n_actual > 0 : r.n_actual === 0)); const f = (v: number) => short(v);
  return (<>
    {sel && <div className="card"><header><h2>Proyeksi #{sel.run_id}: {scope(sel)}, {store(sel)}</h2><span className="badge">{GN[sel.grain]}</span><span className="sp" />
      <button className="btn gold" onClick={() => download("/report/" + sel.run_id, `laporan-proyeksi-${sel.run_id}.pdf`).catch(e => setMsg(e.message))}><Ico n="file" />Unduh PDF</button><button className="btn" onClick={() => setSel(null)}>Tutup</button></header>
      <div className="kpis" style={{ marginBottom: 14 }}><div className="kpi"><span>Periode terealisasi</span><b>{sel.n_actual} dari {sel.n}</b></div><div className="kpi"><span>Galat rata-rata (MAPE)</span><b className={sel.mape != null && sel.mape <= 20 ? "ok" : sel.mape != null ? "bad" : ""}>{pct(sel.mape)}</b></div>
        <div className="kpi"><span>Selisih total proyeksi vs aktual</span><b>{sel.diff_pct == null ? "-" : (sel.diff_pct > 0 ? "+" : "") + pct(sel.diff_pct)}</b></div><div className="kpi"><span>Periode proyeksi</span><b style={{ fontSize: 15 }}>{dmy(sel.start)} s.d. {dmy(sel.end)}</b></div></div>
      <ForecastChart data={sel.rows.map((x: any) => ({ ds: x.ds, proyeksi: x.yhat, aktual: x.aktual ?? undefined }))} start={sel.rows[0].ds} f={f} />
      <div className="tw tumpuk" style={{ marginTop: 14 }}><table><thead><tr><th>Periode</th><th className="r">Proyeksi</th><th className="r">Aktual</th><th className="r">Selisih</th><th className="r">Galat</th></tr></thead><tbody>
        {sel.rows.map((x: any) => { const d = x.aktual ? x.yhat - x.aktual : null; const e = x.aktual ? d! / x.aktual * 100 : null; return <tr key={x.ds}><td>{dmy(x.ds)}</td><td data-l="Proyeksi" className="r">{short(x.yhat)}</td><td data-l="Aktual" className="r">{x.aktual != null ? short(x.aktual) : <span className="mut">menunggu data</span>}</td>
          <td data-l="Selisih" className="r">{d == null ? "-" : (d > 0 ? "+" : "") + short(d)}</td><td data-l="Galat" className={"r " + (e == null ? "" : Math.abs(e) <= 20 ? "ok" : "bad")}>{e == null ? "-" : (e > 0 ? "+" : "") + e.toFixed(1).replace(".", ",") + "%"}</td></tr>; })}</tbody></table></div></div>}
    <div className="card"><header><h2>Proyeksi tersimpan</h2><span className="sp" /><Seg v={flt} set={setFlt} opts={[["all", "Semua"], ["done", "Sudah terealisasi"], ["wait", "Menunggu data"]]} />
      <button className="btn" disabled={busy} onClick={both}><Ico n="gauge" />Bandingkan semua model</button></header>
      {msg && <p role="status" className={msg.includes("…") ? "" : "bad"}>{msg}</p>}
      {runs === null ? <div className="tl"><div className="skel" /><div className="skel" /><div className="skel" /></div> : list.length === 0 ? <p className="mut">Belum ada proyeksi. Buat di menu Proyeksi.</p> :
      <div className="tw tumpuk"><table><thead><tr><th>Cakupan</th><th>Toko</th><th>Model</th><th>Skala</th><th>Periode</th><th className="r">Terealisasi</th><th className="r">MAPE</th><th className="r">Selisih total</th><th></th></tr></thead><tbody>
        {list.map(r => <tr key={r.run_id} title={"Dibuat " + r.created}><td>{scope(r)}</td><td data-l="Toko">{store(r)}</td><td data-l="Model">{r.model === "ensemble" ? "Gabungan" : r.model}</td><td data-l="Skala">{GN[r.grain]}</td><td data-l="Periode">{dmy(r.start)} - {dmy(r.end)}</td><td data-l="Terealisasi" className="r">{r.n_actual}/{r.n}</td>
          <td data-l="MAPE" className="r">{r.n_actual ? <span className={"badge " + (r.mape <= 20 ? "" : "w")}>{pct(r.mape)}</span> : <span className="badge w">menunggu data</span>}</td><td data-l="Selisih total" className="r">{r.diff_pct == null ? "-" : (r.diff_pct > 0 ? "+" : "") + pct(r.diff_pct)}</td>
          <td className="r"><button className="btn" onClick={() => open(r.run_id)}>Lihat</button> <button className="btn del" onClick={() => del(r.run_id)}>Hapus</button></td></tr>)}</tbody></table></div>}</div>
  </>);
}
