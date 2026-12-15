import { useEffect, useState } from "react";
import { sb, engine, track, LOCAL } from "./lib"; import { Ico } from "./ui";
import Dashboard from "./pages/Dashboard"; import ImportPage from "./pages/ImportPage"; import Master from "./pages/Master"; import Forecast from "./pages/Forecast"; import Evaluation from "./pages/Evaluation";

const NAV: [string, string, string, string, () => JSX.Element][] = [["dashboard", "Dashboard", "dash", "Ringkasan penjualan semua toko", Dashboard], ["import", "Impor Data", "upload", "Tambahkan data penjualan terbaru", ImportPage],
  ["master", "Master Data", "box", "Produk dan penamaannya di tiap toko", Master], ["forecast", "Proyeksi", "trend", "Peramalan harian, mingguan, dan bulanan", Forecast], ["eval", "Evaluasi", "gauge", "Bandingkan proyeksi dengan kenyataan", Evaluation]];

export default function App() {
  const [off, setOff] = useState(false);
  useEffect(() => { const cek = () => engine("/health").then(() => setOff(false)).catch(() => setOff(true)); cek(); const t = setInterval(cek, 300000); return () => clearInterval(t); }, []);
  const [session, setSession] = useState<any>(null); const [ready, setReady] = useState(false); const [email, setEmail] = useState(""); const [pw, setPw] = useState(""); const [err, setErr] = useState("");
  const [page, setPage] = useState(location.hash.slice(1) || "dashboard");
  const [dark, setDark] = useState(() => localStorage.getItem("theme") ? localStorage.getItem("theme") === "dark" : matchMedia("(prefers-color-scheme: dark)").matches);
  useEffect(() => { document.documentElement.dataset.theme = dark ? "dark" : "light"; localStorage.setItem("theme", dark ? "dark" : "light"); }, [dark]);
  useEffect(() => { sb.auth.getSession().then(({ data }) => { setSession(data.session); setReady(true); }); sb.auth.onAuthStateChange((_e, s) => setSession(s));
    const h = () => setPage(location.hash.slice(1) || "dashboard"); addEventListener("hashchange", h); return () => removeEventListener("hashchange", h); }, []);
  useEffect(() => { if (session) { track("page_view", { page }); } }, [page, session]);
  async function login(e: React.FormEvent) { e.preventDefault(); const { error } = await sb.auth.signInWithPassword({ email, password: pw }); setErr(error ? "Email atau kata sandi salah" : ""); if (!error) track("login"); }
  if (!ready) return null;
  if (!session) return (<div className="login"><div className="l"><img src="/logo-gelap.png" alt="FINECAST - Financial & Sales Forecasting System" /><p>Proyeksi penjualan yang terukur untuk keputusan usaha yang lebih tepat.</p></div>
    <div className="r"><form onSubmit={login}><div><h1>Selamat datang</h1><p className="mut">Masuk untuk melihat proyeksi CV. Bonalia</p></div>
      <label className="lbl">Email<input type="email" value={email} autoComplete="username" onChange={e => setEmail(e.target.value)} required /></label>
      <label className="lbl">Kata sandi<input type="password" value={pw} autoComplete="current-password" onChange={e => setPw(e.target.value)} required /></label>
      <button className="btn pri" type="submit" style={{ justifyContent: "center" }}>Masuk</button><p className="bad" role="alert">{err}</p></form></div></div>);
  const cur = NAV.find(n => n[0] === page) || NAV[0]; const Cur = cur[4];
  return (<div className="app"><nav className="side" aria-label="Menu utama"><div className="brand"><img src="/logo-ikon.png" alt="" />FINE<span>CAST</span></div>
    {NAV.map(([k, l, ic]) => <a key={k} href={"#" + k} className={"nav" + (page === k ? " on" : "")} aria-current={page === k ? "page" : undefined}><Ico n={ic} />{l}</a>)}
    <div className="fill" /><div className="me">{session.user.email}</div>{!LOCAL && <a href="#" className="nav" onClick={e => { e.preventDefault(); sb.auth.signOut(); }}><Ico n="out" />Keluar</a>}</nav>
    <div className="main"><header className="top"><span className="sp" />{off && <span className="badge w">Engine tidak terhubung.</span>}
      <button className="btn ic" aria-label={dark ? "Mode terang" : "Mode gelap"} onClick={() => setDark(!dark)}><Ico n={dark ? "sun" : "moon"} /></button></header>
      <main className="page"><div className="ph"><h1>{cur[1]}</h1><p>{cur[3]}</p></div><Cur /></main></div></div>);
}
