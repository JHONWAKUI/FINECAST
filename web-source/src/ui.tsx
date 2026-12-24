import { ReactNode, useEffect, useState } from "react";
import { sb, engine } from "./lib";
export const rp = (v: number) => "Rp " + Math.round(v).toLocaleString("id-ID");
export const short = (v: number) => Math.abs(v) >= 1e9 ? (v / 1e9).toFixed(2).replace(".", ",") + " M" : Math.abs(v) >= 1e6 ? (v / 1e6).toFixed(1).replace(".", ",") + " jt" : Math.round(v).toLocaleString("id-ID");
export const iso = (d: Date) => d.toISOString().slice(0, 10);
export const addDays = (s: string, n: number) => { const d = new Date(s + "T00:00:00Z"); d.setUTCDate(d.getUTCDate() + n); return iso(d); };
export const dmy = (s: string) => s.split("-").reverse().join("/");
const pad = (n: number) => String(n).padStart(2, "0");
export const startOf = (g: string, s: string) => g === "M" ? s.slice(0, 8) + "01" : g === "W" ? addDays(s, -((new Date(s + "T00:00:00Z").getUTCDay() + 6) % 7)) : s;
export const endOf = (g: string, s: string) => g === "M" ? iso(new Date(Date.UTC(+s.slice(0, 4), +s.slice(5, 7), 0))) : g === "W" ? addDays(startOf("W", s), 6) : s;
const toWeek = (s: string) => { const th = addDays(startOf("W", s), 3); const y = +th.slice(0, 4); return `${y}-W${pad(Math.floor((Date.parse(th) - Date.UTC(y, 0, 1)) / 6048e5) + 1)}`; };
const fromWeek = (v: string) => { const [y, w] = v.split("-W").map(Number); return addDays(startOf("W", `${y}-01-04`), (w - 1) * 7); };
// Pilihan periode mengikuti skala: tanggal, minggu, atau bulan. Nilai selalu tanggal awal dan akhir periode.
export function Period({ g, from, to, min, max, set }: { g: string; from: string; to: string; min?: string; max?: string; set: (f: string, t: string) => void }) {
  const type = g === "M" ? "month" : g === "W" ? "week" : "date";
  const show = (s?: string) => !s ? "" : g === "M" ? s.slice(0, 7) : g === "W" ? toWeek(s) : s;
  const read = (v: string) => g === "M" ? v + "-01" : g === "W" ? fromWeek(v) : v;
  const name = g === "M" ? "bulan" : g === "W" ? "minggu" : "tanggal";
  return <>
    <label className="lbl">Dari {name}<input type={type} onClick={kalender} value={show(from)} min={show(min)} max={show(max)} onChange={e => { if (e.target.value) { const f = read(e.target.value); set(f, to && to >= f ? to : endOf(g, f)); } }} /></label>
    <label className="lbl">Sampai {name}<input type={type} onClick={kalender} value={show(to)} min={show(from)} max={show(max)} onChange={e => { if (e.target.value) set(from, endOf(g, read(e.target.value))); }} /></label>
  </>;
}
// Dialog konfirmasi bawaan aplikasi (pengganti confirm() peramban, tampil seragam di semua perangkat)
export function tanya(judul: string, isi: string, ok = "Hapus", bahaya = false): Promise<boolean> {
  return new Promise(selesai => {
    const d = document.createElement("dialog"); d.className = "modal";
    const h = document.createElement("h2"); h.textContent = judul; const p = document.createElement("p"); p.textContent = isi;
    const aksi = document.createElement("form"); aksi.method = "dialog"; aksi.className = "aksi";
    ([["", "Batal", "btn"], ["ya", ok, "btn " + (bahaya ? "bahaya" : "pri")]] as const).forEach(([v, t, c]) => { const b = document.createElement("button"); b.value = v; b.textContent = t; b.className = c; aksi.append(b); });
    d.append(h, p, aksi); d.addEventListener("close", () => { d.remove(); selesai(d.returnValue === "ya"); });
    d.addEventListener("click", e => { if (e.target === d) d.close(); });
    document.body.append(d); d.showModal();
  });
}
const kalender = (e: React.MouseEvent<HTMLInputElement>) => { try { e.currentTarget.showPicker(); } catch { /* peramban lama */ } };
export const lastOf = (a: any[]) => a[a.length - 1];
const P: Record<string, ReactNode> = {
  dash: <><rect width="7" height="9" x="3" y="3" rx="1" /><rect width="7" height="5" x="14" y="3" rx="1" /><rect width="7" height="9" x="14" y="12" rx="1" /><rect width="7" height="5" x="3" y="16" rx="1" /></>,
  upload: <><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" /><polyline points="17 8 12 3 7 8" /><line x1="12" x2="12" y1="3" y2="15" /></>,
  box: <><path d="m7.5 4.27 9 5.15" /><path d="M21 8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16Z" /><path d="m3.3 7 8.7 5 8.7-5" /><path d="M12 22V12" /></>,
  trend: <><polyline points="22 7 13.5 15.5 8.5 10.5 2 17" /><polyline points="16 7 22 7 22 13" /></>, gauge: <><path d="m12 14 4-4" /><path d="M3.34 19a10 10 0 1 1 17.32 0" /></>,
  sun: <><circle cx="12" cy="12" r="4" /><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M4.93 19.07l1.41-1.41M17.66 6.34l1.41-1.41" /></>, moon: <path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z" />,
  menu: <path d="M4 6h16M4 12h16M4 18h16" />, coin: <><circle cx="12" cy="12" r="9" /><path d="M12 7v10M9.5 9.5h4a1.5 1.5 0 0 1 0 3h-3a1.5 1.5 0 0 0 0 3h4" /></>,
  star: <path d="m12 3 2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.4 2.9 1-6.1-4.4-4.3 6.1-.9Z" />, store: <path d="M3 10 5 4h14l2 6M3 10h18M5 10v10h14V10M10 20v-6h4v6" />,
  out: <><path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4" /><polyline points="16 17 21 12 16 7" /><line x1="21" x2="9" y1="12" y2="12" /></>,
  file: <><path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z" /><path d="M14 2v4a2 2 0 0 0 2 2h4" /><path d="M12 18v-6M9 15l3 3 3-3" /></>, x: <path d="M18 6 6 18M6 6l12 12" />,
  play: <polygon points="6 3 20 12 6 21 6 3" />, cal: <><rect width="18" height="18" x="3" y="4" rx="2" /><path d="M16 2v4M8 2v4M3 10h18" /></>,
};
export const Ico = ({ n, s = 18 }: { n: string; s?: number }) => <svg width={s} height={s} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">{P[n]}</svg>;
export function Seg({ v, set, opts }: { v: string; set: (s: string) => void; opts: [string, string][] }) {
  return <div className="seg" role="group">{opts.map(([k, l]) => <button key={k} className={v === k ? "on" : ""} aria-pressed={v === k} onClick={() => set(k)}>{l}</button>)}</div>;
}
export async function fetchAll(table: string, select = "*"): Promise<any[]> {          // Supabase membatasi 1000 baris per permintaan
  const out: any[] = [];
  for (let f = 0; ; f += 1000) {
    const { data } = await sb.from(table).select(select).order("id").range(f, f + 999);
    if (!data) break; out.push(...data); if (data.length < 1000) break;
  }
  return out;
}
export function useMaster() {
  const [b, setB] = useState<any[]>([]); const [p, setP] = useState<any[]>([]); const [al, setAl] = useState<any[]>([]);
  const reload = async () => { setB(await fetchAll("branches")); setP(await fetchAll("products")); setAl(await fetchAll("product_aliases", "id,branch_id,product_id,alias,sku")); };
  useEffect(() => { reload(); }, []);
  return { b, p, al, reload };
}
export const series = async (s: string, e: string, br: string, pr: string, g: string, cat = "") => {
  const q = new URLSearchParams({ start: s || "2000-01-01", end: e || "2099-12-31", grain: g });
  if (cat && !pr) q.set("category", cat); if (br) q.set("branch_id", br); if (pr) q.set("product_id", pr);
  return (await engine("/series?" + q)) as any[];
};
