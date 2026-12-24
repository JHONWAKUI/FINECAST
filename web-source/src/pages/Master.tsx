import { useMemo, useState } from "react";
import { sb, engine } from "../lib"; import { useMaster, Seg, tanya } from "../ui";

export default function Master() {
  const { b, p, al, reload } = useMaster(); const [cat, setCat] = useState("cake"); const [q, setQ] = useState(""); const [lim, setLim] = useState(100); const [msg, setMsg] = useState("");
  const cats = useMemo(() => Array.from(new Set(p.map((x: any) => x.category).filter(Boolean))).sort() as string[], [p]);
  const am = useMemo(() => { const m: Record<string, string> = {}; al.forEach((a: any) => { m[a.product_id + "-" + a.branch_id] = a.alias; }); return m; }, [al]);
  const rows = p.filter((x: any) => (!cat || x.category === cat) && x.name.toLowerCase().includes(q.toLowerCase()));
  const upd = async (id: number, patch: any) => { const { error } = await sb.from("products").update(patch).eq("id", id); setMsg(error ? "Gagal menyimpan: " + error.message : ""); reload(); };
  async function del(r: any) {
    if (!(await tanya("Hapus produk?", `"${r.name}" akan dihapus.`, "Hapus", true))) return; setMsg("");
    try { await engine("/products/" + r.id, { method: "DELETE" }); }
    catch (x: any) { if (!(await tanya("Lanjutkan?", x.message, "Lanjutkan", true))) return;
      try { await engine(`/products/${r.id}?force=true`, { method: "DELETE" }); } catch (y: any) { return setMsg(y.message); } }
    reload();
  }
  return (<div className="card"><header><h2>Master produk</h2><span className="badge">{rows.length} produk</span><span className="sp" />
      <input type="search" placeholder="Cari produk…" aria-label="Cari produk" value={q} onChange={e => { setQ(e.target.value); setLim(100); }} /></header>
    <div className="row" style={{ marginBottom: 14 }}><Seg v={cat} set={x => { setCat(x); setLim(100); }} opts={[["", "Semua"], ...cats.map(c => [c, c === "cake" ? "Cake" : c] as [string, string])]} /></div>
    {msg && <p className="bad" role="status">{msg}</p>}
    {p.length === 0 ? <p className="mut">Belum ada produk. Unggah data di menu Impor Data.</p> :
      <div className="tw tumpuk"><table><thead><tr><th>Nama baku</th><th>Kategori</th>{b.map((x: any) => <th key={x.id}>{x.name}</th>)}<th>HPP satuan</th><th></th></tr></thead><tbody>
        {rows.slice(0, lim).map((r: any) => <tr key={r.id + r.name}><td><input defaultValue={r.name} aria-label={"Nama " + r.name} onBlur={e => e.target.value !== r.name && upd(r.id, { name: e.target.value })} /></td><td data-l="Kategori"><span className="badge">{r.category}</span></td>
          {b.map((x: any) => { const a = am[r.id + "-" + x.id]; return <td key={x.id} data-l={x.name} className={!a ? "mut" : a !== r.name ? "" : ""}>{a ? (a.trim().toLowerCase() !== r.name.toLowerCase() ? <span className="badge w">{a}</span> : a) : <span className="mut">{r.name}</span>}</td>; })}
          <td data-l="HPP satuan"><input type="number" defaultValue={r.unit_cogs ?? ""} aria-label={"HPP " + r.name} onBlur={e => upd(r.id, { unit_cogs: e.target.value === "" ? null : Number(e.target.value) })} /></td><td><button className="btn del" onClick={() => del(r)}>Hapus</button></td></tr>)}</tbody></table></div>}
    {rows.length > lim && <p><button className="btn" onClick={() => setLim(l => l + 200)}>Tampilkan lebih banyak ({rows.length - lim} lagi)</button></p>}
    <h3 style={{ margin: "22px 0 8px" }}>Toko</h3><div className="row">{b.map((x: any) => <span key={x.id} className="badge">{x.code} - {x.name}</span>)}</div></div>);
}
