import { createClient } from "@supabase/supabase-js";
import posthog from "posthog-js";
export const LOCAL = !import.meta.env.VITE_SUPABASE_URL;
const BASE: string = import.meta.env.VITE_ENGINE_URL || "";
// Mode lokal: pengganti klien Supabase, membaca dan menulis lewat engine
function localClient(): any {
  const session = { user: { email: "Mode lokal" }, access_token: "local" };
  const get = async (p: string, init?: RequestInit) => { const r = await fetch(BASE + p, init); if (!r.ok) throw new Error("Gagal memuat data"); return r.json(); };
  return {
    auth: { getSession: async () => ({ data: { session } }), onAuthStateChange: () => {}, signOut: async () => {}, signInWithPassword: async () => ({ error: null }) },
    from: (t: string) => {
      let from = 0, to = 1e9, desc = false;
      const q: any = {
        select: () => q, order: (_c: string, o?: { ascending: boolean }) => (desc = o?.ascending === false, q),
        range: (a: number, b: number) => (from = a, to = b, q), limit: (n: number) => (to = n - 1, q),
        update: (patch: object) => ({ eq: (_c: string, id: number) => get(`/products/${id}`, { method: "PATCH", headers: { "Content-Type": "application/json" }, body: JSON.stringify(patch) }).then(() => ({ error: null }), error => ({ error })) }),
        then: (ok: any, no: any) => get("/table/" + t).then(d => { if (desc) d.reverse(); return { data: d.slice(from, to + 1) }; }).then(ok, no),
      };
      return q;
    },
  };
}
export const sb = (LOCAL ? localClient() : createClient(import.meta.env.VITE_SUPABASE_URL, import.meta.env.VITE_SUPABASE_ANON_KEY)) as import("@supabase/supabase-js").SupabaseClient;
if (import.meta.env.VITE_POSTHOG_KEY)
  posthog.init(import.meta.env.VITE_POSTHOG_KEY, { api_host: import.meta.env.VITE_POSTHOG_HOST, person_profiles: "identified_only" });
export const track = (e: string, p?: Record<string, unknown>) => posthog.capture?.(e, p);
async function call(path: string, init: RequestInit = {}) {
  const { data } = await sb.auth.getSession();
  const r = await fetch(BASE + path, {
    ...init, headers: { ...(init.headers || {}), Authorization: `Bearer ${data.session?.access_token}`, "ngrok-skip-browser-warning": "1" } });
  const j = await r.json();
  if (!r.ok) throw new Error(j.detail || "Terjadi kesalahan");
  return j;
}

// POST /forecast otomatis dijalankan sebagai job latar belakang lalu di-poll tiap 2 detik (maks 10 menit)
export async function engine(path: string, init: RequestInit = {}) {
  if (path !== "/forecast" || init.method !== "POST") return call(path, init);
  const { job_id } = await call("/forecast/start", init);
  for (let i = 0; i < 300; i++) {
    await new Promise(r => setTimeout(r, 2000));
    const j = await call(`/forecast/job/${job_id}`);
    if (j.status === "done") return j.result;
    if (j.status === "failed") throw new Error(j.error || "Proyeksi gagal");
  }
  throw new Error("Proyeksi terlalu lama. Coba lagi atau pakai model LightGBM.");
}

export async function download(path: string, name: string) {
  const { data } = await sb.auth.getSession();
  const r = await fetch(BASE + path, { headers: { Authorization: `Bearer ${data.session?.access_token}`, "ngrok-skip-browser-warning": "1" } });
  if (!r.ok) throw new Error("Gagal membuat laporan PDF");
  const url = URL.createObjectURL(await r.blob()); const a = document.createElement("a");
  a.href = url; a.download = name; a.click(); URL.revokeObjectURL(url);
}
