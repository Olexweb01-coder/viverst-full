import { handle, safeRedirect } from "./index.ts";

// a stand-in for the service-role client: auth users, the staff table, and a log of emails
type U = { id: string; email: string; last_sign_in_at?: string | null; email_confirmed_at?: string | null; invited_at?: string | null };
const users: U[] = [
  { id: "owner-1", email: "owner@viverst.com", last_sign_in_at: "2026-11-01", email_confirmed_at: "2026-10-01" },
  { id: "ed-1", email: "editor@viverst.com", last_sign_in_at: "2026-11-02", email_confirmed_at: "2026-10-01" },
  { id: "cust-1", email: "customer@x.com", last_sign_in_at: "2026-11-03", email_confirmed_at: "2026-10-02" },
  { id: "unconf-1", email: "unconfirmed@x.com", last_sign_in_at: null, email_confirmed_at: null },
];
const staff: Record<string, unknown>[] = [
  { user_id: "owner-1", email: "owner@viverst.com", name: "Owner", role: "owner", active: true },
  { user_id: "ed-1", email: "editor@viverst.com", name: "Ed", role: "editor", active: true },
];
const sent: { type: string; email: string; redirectTo: string }[] = [];
const tokens: Record<string, string> = { "tok-owner": "owner-1", "tok-editor": "ed-1", "tok-customer": "cust-1" };

const admin = {
  auth: {
    getUser: async (jwt: string) => tokens[jwt] ? { data: { user: { id: tokens[jwt] } }, error: null } : { data: { user: null }, error: { message: "bad jwt" } },
    resetPasswordForEmail: async (email: string, o: { redirectTo: string }) => { sent.push({ type: "recovery", email, redirectTo: o.redirectTo }); return { error: null }; },
    admin: {
      listUsers: async () => ({ data: { users }, error: null }),
      inviteUserByEmail: async (email: string, o: { redirectTo: string }) => {
        const u = users.find((x) => x.email === email);
        if (u && u.email_confirmed_at) return { data: null, error: { message: "already registered" } };
        if (u?.id === "unconf-1") return { data: null, error: { message: "already registered" } };
        sent.push({ type: "invite", email, redirectTo: o.redirectTo });
        const nu = u ?? { id: `new-${users.length}`, email, last_sign_in_at: null, email_confirmed_at: null, invited_at: "2026-11-30" };
        if (!u) users.push(nu);
        return { data: { user: nu }, error: null };
      },
    },
  },
  from: (t: string) => {
    const f: [string, unknown][] = [];
    const rows = () => (t === "staff" ? staff : []).filter((r) => f.every(([c, v]) => r[c] === v));
    const q = {
      select: () => q,
      eq: (c: string, v: unknown) => { f.push([c, v]); return q; },
      maybeSingle: async () => ({ data: rows()[0] ?? null, error: null }),
      upsert: async (row: Record<string, unknown>) => {
        const i = staff.findIndex((s) => s.user_id === row.user_id);
        if (i >= 0) staff[i] = { ...staff[i], ...row }; else staff.push(row);
        return { error: null };
      },
      then: (res: (v: unknown) => void) => res({ data: rows(), error: null }),
    };
    return q;
  },
};

let pass = 0, fail = 0;
const check = (n: string, ok: boolean, i = "") => { console.log(`  ${ok ? "✓" : "✗"} ${n}${i ? " — " + i : ""}`); ok ? pass++ : fail++; };
const call = async (token: string | null, body: unknown) => {
  const res = await handle(new Request("http://x/invite-staff", { method: "POST", headers: token ? { authorization: `Bearer ${token}` } : {}, body: JSON.stringify(body) }), admin);
  return { status: res.status, body: await res.json() };
};
const W = "https://admin.viverst.com/welcome";

console.log("who may call");
check("no sign-in → 401", (await call(null, { action: "list" })).status === 401);
check("an editor → 403", (await call("tok-editor", { action: "invite", email: "a@b.co", role: "editor", redirect_to: W })).status === 403);
check("a shop customer → 403", (await call("tok-customer", { action: "list" })).status === 403);
check("nothing was emailed by refused calls", sent.length === 0);

console.log("new person");
const a = await call("tok-owner", { action: "invite", email: " New.Person@Viverst.com ", name: "Nkem", role: "manager", redirect_to: W });
const added = staff.find((s) => s.email === "new.person@viverst.com");
check("invite email sent to the lower-cased address, opening /welcome", a.status === 200 && a.body.kind === "invited" && sent.at(-1)?.type === "invite" && sent.at(-1)?.email === "new.person@viverst.com" && sent.at(-1)?.redirectTo === W, JSON.stringify(a.body));
check("on the staff list as manager, active", added?.role === "manager" && added?.active === true && added?.name === "Nkem");

console.log("resend to someone who has not accepted yet");
const r = await call("tok-owner", { action: "invite", email: "new.person@viverst.com", role: "manager", redirect_to: W });
check("invite sent again, still one staff row", r.body.kind === "reinvited" && staff.filter((s) => s.email === "new.person@viverst.com").length === 1);

console.log("someone who already has an account");
const e = await call("tok-owner", { action: "invite", email: "customer@x.com", name: "", role: "writer", redirect_to: W });
check("gets a set-password link, not an invite", e.body.kind === "existing" && sent.at(-1)?.type === "recovery" && sent.at(-1)?.email === "customer@x.com");
check("added as writer with a name from the email", staff.find((s) => s.user_id === "cust-1")?.role === "writer" && staff.find((s) => s.user_id === "cust-1")?.name === "customer");
const u = await call("tok-owner", { action: "invite", email: "unconfirmed@x.com", role: "editor", redirect_to: W });
check("an unconfirmed account falls back to a set-password link", u.status === 200 && u.body.kind === "existing" && sent.at(-1)?.email === "unconfirmed@x.com");

console.log("bad input");
const n = sent.length;
check("bad email refused", (await call("tok-owner", { action: "invite", email: "nope", role: "editor", redirect_to: W })).status === 400);
check("unknown role refused", (await call("tok-owner", { action: "invite", email: "z@z.co", role: "admin", redirect_to: W })).status === 400);
check("link to another page refused", (await call("tok-owner", { action: "invite", email: "z@z.co", role: "editor", redirect_to: "https://evil.example/steal" })).status === 400);
check("nothing emailed for bad input", sent.length === n);
check("safeRedirect keeps only origin + /welcome", safeRedirect("https://admin.viverst.com/welcome?x=1#y") === W && safeRedirect("http://localhost:5176/welcome") === "http://localhost:5176/welcome" && safeRedirect("http://admin.viverst.com/welcome") === null && safeRedirect("javascript:alert(1)") === null);

console.log("list");
const l = await call("tok-owner", { action: "list" });
const p = l.body.people as { user_id: string; pending: boolean }[];
check("status for staff only, pending flagged", l.status === 200 && !p.some((x) => x.user_id === "nobody") && p.find((x) => x.user_id === "ed-1")?.pending === false && p.find((x) => x.user_id === added?.user_id)?.pending === true);

console.log(`\n${pass} passed, ${fail} failed`); if (fail) Deno.exit(1);
