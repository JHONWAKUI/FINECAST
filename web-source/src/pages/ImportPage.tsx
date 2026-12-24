import { useEffect, useRef, useState } from "react";
import { engine, track } from "../lib"; import { Ico, dmy, tanya } from "../ui";

export default function ImportPage() {
  const [files, setFiles] = useState<File[]>([]); const [drag, setDrag] = useState(false); const inp = useRef<HTMLInputElement>(null);
  const [st, setSt] = useState<any>(null); const [ev, setEv] = useState(0); const [hist, setHist] = useState<any[]>([]); const [res, setRes] = useState<any>(null); const [msg, setMsg] = useState(""); const [busy, setBusy] = useState(false);
  const load = () => engine("/imports").then(setHist).catch(() => setHist([]));
  async function del(h: any) {
    if (!(await tanya("Hapus impor?", `"${h.filename}" akan dihapus.`, "Hapus", true))) return; setMsg("");
    try { await engine("/imports/" + h.id, { method: "DELETE" }); }
    catch (x: any) { if (!(await tanya("Lanjutkan?", x.message, "Lanjutkan", true))) return;
      try { await engine(`/imports/${h.id}?force=true`, { method: "DELETE" }); } catch (y: any) { return setMsg(y.message); } }
    load(); engine("/status").then(setSt).catch(() => {});
  }
  useEffect(() => { load(); engine("/status").then(setSt).catch(() => {}); }, []);
  const add = (fl: File[]) => setFiles(f => [...f, ...fl.filter(x => /\.(pdf|csv|xlsx)$/i.test(x.name) && !f.some(y => y.name === x.name && y.size === x.size))]);
  async function upload() {          // unggah HANYA saat tombol ini ditekan, bukan saat file dipilih/diseret
    if (!files.length) return; setBusy(true); setMsg(`Mengunggah ${files.length} file… (file besar bisa beberapa menit)`); setRes(null);
    try { const r: any = { ok: 0, failed: 0, results: [] };
      for (const [n, f] of files.entries()) {          // satu file per permintaan agar tidak melewati batas ukuran server
        setMsg(`Mengunggah ${n + 1} dari ${files.length} file…`);
        const fd = new FormData(); fd.append("files", f);
        try { const x = await engine("/import", { method: "POST", body: fd }); r.ok += x.ok; r.failed += x.failed; r.results.push(...x.results); }
        catch (e: any) { r.failed++; r.results.push({ file: f.name, ok: false, error: e.message }); }
      }
      setRes(r); setMsg(""); setFiles([]); track("import", { ok: r.ok, failed: r.failed }); load(); engine("/status").then(setSt).catch(() => {}); engine("/accuracy?limit=60").then((a: any[]) => setEv(a.filter(x => x.n_actual > 0).length)).catch(() => {});
    } catch (x: any) { setMsg(x.message); } setBusy(false);
  }
  return (<>
    <div className="card"><header><h2>Data saat ini</h2></header>{st === null ? <div className="skel" /> : st.rows ? <><p><b>{st.rows.toLocaleString("id-ID")}</b> baris, {dmy(st.min)} sampai {dmy(st.max)}</p>
      <div className="tw"><table><thead><tr><th>Toko</th><th>Data terakhir</th><th>Status</th></tr></thead><tbody>{(st.stores || []).map((t: any) => { const gap = t.max ? Math.round((Date.parse(st.max) - Date.parse(t.max)) / 864e5) : null;
        return <tr key={t.name}><td>{t.name}</td><td>{t.max ? dmy(t.max) : "-"}</td><td><span className={"badge" + (gap === 0 ? "" : " w")}>{gap === 0 ? "Terbaru" : gap == null ? "Belum ada data" : `Tertinggal ${gap} hari`}</span></td></tr>; })}</tbody></table></div></> : <p className="mut">Data sedang disiapkan.</p>}</div>
    <div className="card"><header><h2>1. Pilih file</h2></header>
      <div className={"dz" + (drag ? " drag" : "")} role="button" tabIndex={0} onClick={() => inp.current?.click()} onKeyDown={e => (e.key === "Enter" || e.key === " ") && inp.current?.click()}
        onDragOver={e => { e.preventDefault(); setDrag(true); }} onDragLeave={() => setDrag(false)} onDrop={e => { e.preventDefault(); setDrag(false); add(Array.from(e.dataTransfer.files)); }}>
        <Ico n="upload" s={30} /><p><b>Seret file ke sini</b> atau klik untuk memilih</p><p className="mut">PDF, CSV, atau Excel</p></div>
      <input ref={inp} type="file" multiple hidden accept=".pdf,.csv,.xlsx" onChange={e => { const picked = Array.from(e.target.files || []); e.target.value = ""; add(picked); }} />
      {files.length > 0 && <ul className="files">{files.map(f => <li key={f.name + f.size}><Ico n="file" /><span>{f.name}</span><span className="mut" style={{ flex: "none" }}>{(f.size / 1e6).toFixed(1)} MB</span>
        <button className="btn ic" aria-label={"Hapus " + f.name} disabled={busy} onClick={() => setFiles(x => x.filter(y => y !== f))}><Ico n="x" s={14} /></button></li>)}</ul>}</div>
    <div className="card"><header><h2>2. Unggah</h2><span className="sp" /><button className="btn" disabled={busy || !files.length} onClick={() => setFiles([])}>Kosongkan</button>
      <button className="btn pri" disabled={busy || !files.length} onClick={upload}><Ico n="upload" />Unggah {files.length || ""} file</button></header>
      {msg && <p role="status" className={msg.includes("…") ? "" : "bad"}>{msg}</p>}
      {res && ev > 0 && <p className="note">Terdapat <b>{ev}</b> proyeksi tersimpan yang kini memiliki data aktual. Lihat galat dan selisihnya di menu <a href="#eval">Evaluasi</a>.</p>}
      {res && <><p className="ok"><b>{res.ok} file berhasil, {res.failed} gagal.</b></p><ul>{res.results.map((r: any) => <li key={r.file} className={r.ok ? "ok" : "bad"}>{r.file}: {r.ok ? r.rows + " baris harian" + (r.toko ? ` (toko ${r.toko}, tanggal ${r.tanggal})` : "") : r.error}</li>)}</ul></>}</div>
    <div className="card"><header><h2>Riwayat impor</h2></header>{hist.length === 0 ? <p className="mut">Belum ada impor.</p> :
      <div className="tw tumpuk"><table><thead><tr><th>Waktu</th><th>File</th><th>Toko</th><th>Periode</th><th className="r">Baris</th><th></th></tr></thead><tbody>{hist.map(h => <tr key={h.id}><td>{new Date(h.imported_at).toLocaleString("id-ID", { timeZone: "Asia/Jakarta", dateStyle: "medium", timeStyle: "short" })}</td><td data-l="File">{h.filename}</td><td data-l="Toko">{h.stores}</td><td data-l="Periode">{h.d0 ? (h.d0 === h.d1 ? dmy(h.d0) : `${dmy(h.d0)} - ${dmy(h.d1)}`) : "-"}</td><td data-l="Baris" className="r">{h.rows.toLocaleString("id-ID")}</td><td><button className="btn del" onClick={() => del(h)}>Hapus</button></td></tr>)}</tbody></table></div>}</div>
  </>);
}
