import { Area, AreaChart, Bar, BarChart, Brush, CartesianGrid, Cell, ComposedChart, Line, Pie, PieChart, ReferenceLine, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { rp, short, dmy } from "../ui";
const PAL = ["#1E5A41", "#BE8F2E", "#5FB38A", "#E3B857", "#7FA894", "#8C6A1F", "#A9D1BC", "#355C4A"];
const ax = { tick: { fontSize: 11, fill: "var(--muted)" }, axisLine: false, tickLine: false } as const;
const Tip = ({ active, payload, label, f = rp }: any) => active && payload?.length ? (<div className="tip"><b>{dmy(String(label).slice(0, 10))}</b>
  {payload.filter((p: any) => p.value != null && !Array.isArray(p.value)).map((p: any) => <div key={p.name}><i style={{ background: p.color || p.stroke }} />{p.name}: {f(p.value)}</div>)}</div>) : null;
const Grad = ({ id, c }: { id: string; c: string }) => <linearGradient id={id} x1="0" y1="0" x2="0" y2="1"><stop offset="0%" style={{ stopColor: c, stopOpacity: .38 }} /><stop offset="100%" style={{ stopColor: c, stopOpacity: 0 }} /></linearGradient>;
const xt = (v: string) => dmy(v).slice(0, 5);

export function TrendArea({ data, k, name, f = rp }: { data: any[]; k: string; name: string; f?: (v: number) => string }) {
  return (<ResponsiveContainer width="100%" height={320}><AreaChart data={data} margin={{ top: 8, right: 8, left: 0, bottom: 0 }}><defs><Grad id="gT" c="var(--brand)" /></defs>
    <CartesianGrid vertical={false} stroke="var(--line)" strokeDasharray="3 5" /><XAxis dataKey="ds" {...ax} minTickGap={48} tickFormatter={xt} /><YAxis {...ax} width={54} tickFormatter={short} />
    <Tooltip content={<Tip f={f} />} cursor={{ stroke: "var(--gold)", strokeDasharray: "4 4" }} />
    <Area type="monotone" dataKey={k} name={name} stroke="var(--brand)" strokeWidth={2.6} fill="url(#gT)" dot={false} activeDot={{ r: 5, strokeWidth: 2, stroke: "var(--surface)" }} animationDuration={700} /></AreaChart></ResponsiveContainer>);
}
export function ForecastChart({ data, start, f = rp }: { data: any[]; start?: string; f?: (v: number) => string }) {
  return (<ResponsiveContainer width="100%" height={380}><ComposedChart data={data} margin={{ top: 8, right: 8, left: 0, bottom: 0 }}><defs><Grad id="gF" c="var(--brand)" /></defs>
    <CartesianGrid vertical={false} stroke="var(--line)" strokeDasharray="3 5" /><XAxis dataKey="ds" {...ax} minTickGap={44} tickFormatter={xt} /><YAxis {...ax} width={54} tickFormatter={short} />
    <Tooltip content={<Tip f={f} />} cursor={{ stroke: "var(--gold)", strokeDasharray: "4 4" }} />
    <Area dataKey="band" name="Rentang" stroke="none" fill="var(--gold)" fillOpacity={.18} connectNulls isAnimationActive={false} />
    <Area type="monotone" dataKey="aktual" name="Aktual" stroke="var(--brand)" strokeWidth={2.4} fill="url(#gF)" dot={false} connectNulls animationDuration={600} />
    <Line type="monotone" dataKey="proyeksi" name="Proyeksi" stroke="var(--gold)" strokeWidth={2.8} strokeDasharray="7 5" dot={false} connectNulls animationDuration={800} />
    {start && <ReferenceLine x={start} stroke="var(--muted)" strokeDasharray="3 3" label={{ value: "Awal proyeksi", fill: "var(--muted)", fontSize: 11, position: "insideTopLeft" }} />}
    <Brush dataKey="ds" height={22} stroke="var(--brand)" fill="var(--surface)" travellerWidth={8} tickFormatter={xt} /></ComposedChart></ResponsiveContainer>);
}
export function Donut({ data }: { data: any[] }) {
  const tot = data.reduce((a, d) => a + Number(d.revenue), 0) || 1; const top = data.slice(0, 6);
  return (<div><ResponsiveContainer width="100%" height={190}><PieChart><Pie data={top} dataKey="revenue" nameKey="name" innerRadius={58} outerRadius={86} paddingAngle={3} cornerRadius={6} stroke="none">{top.map((_, i) => <Cell key={i} fill={PAL[i % PAL.length]} />)}</Pie>
    <Tooltip formatter={(v: number) => rp(v)} contentStyle={{ borderRadius: 12, border: "1px solid var(--line)", background: "var(--surface)" }} /></PieChart></ResponsiveContainer>
    <div className="legend">{top.map((d, i) => <span key={d.name}><i style={{ background: PAL[i % PAL.length] }} />{d.name} {(Number(d.revenue) / tot * 100).toFixed(1)}%</span>)}</div></div>);
}
export function StoreBars({ data }: { data: any[] }) {
  return (<ResponsiveContainer width="100%" height={230}><BarChart data={data} margin={{ top: 8, right: 4, left: 0, bottom: 0 }}><defs><linearGradient id="gB" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" style={{ stopColor: "var(--gold)" }} /><stop offset="100%" style={{ stopColor: "var(--brand)" }} /></linearGradient></defs>
    <CartesianGrid vertical={false} stroke="var(--line)" strokeDasharray="3 5" /><XAxis dataKey="name" {...ax} /><YAxis {...ax} width={54} tickFormatter={short} />
    <Tooltip formatter={(v: number) => rp(v)} cursor={{ fill: "var(--mint)", opacity: .5 }} contentStyle={{ borderRadius: 12, border: "1px solid var(--line)", background: "var(--surface)" }} />
    <Bar dataKey="revenue" name="Penjualan" fill="url(#gB)" radius={[10, 10, 0, 0]} maxBarSize={56} animationDuration={700} /></BarChart></ResponsiveContainer>);
}
export function TopList({ data }: { data: any[] }) {
  const mx = Number(data[0]?.revenue) || 1;
  return <div className="tl">{data.map(d => <div key={d.name}><div className="row" style={{ justifyContent: "space-between", gap: 8 }}><span>{d.name}</span><b>{short(Number(d.revenue))}</b></div><div className="bar"><i style={{ width: Number(d.revenue) / mx * 100 + "%" }} /></div></div>)}</div>;
}
