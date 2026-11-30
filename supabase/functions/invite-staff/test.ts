import { handle, safeRedirect } from "./index.ts";

// stand-ins: auth users, the staff/secrets/settings tables, Resend, and a log of what was emailed
type U = { id: string; email: string; last_sign_in_at?: string | null; email_confirmed_at?: string | null; invited_at?: string | null };
const users: U[] = [
  { id: "owner-1", email: "owner@viverst.com", last_sign_in_at: "2026-11-01", email_confirmed_at: "2026-10-01" },
  { id: "ed-1", email: "editor@viverst.com", last_sign_in_at: "2026-11-02", email_confirmed_at: "2026-10-01" },
  { id: "cust-1", email: "customer@x.com", last_sign_in_at: "2026-11-03", email_confirmed_at: "2026-10-02" },
  { id: "unconf-1", email: "unconfirmed@x.com", last_sign_in_at: null, email_confirmed_at: null },
];
const staff: Record<string, unknown>[] = [
  { user_id: "owner-1", email: "owner@viverst.com", name: "Olaitan", role: "owner", active: true },
  { user_id: "ed-1", email: "Editor@Viverst.com", name: "Ed", role: "editor", active: true },
  { user_id: "gone-1", email: "former@x.com", name: "Former", role: "editor", active: false },
];
const tables: Record<string, Record<string, unknown>[]> = {
  staff,
  secrets: [{ key: "resend_api_key", value: "re_test" }],
  settings: [{ key: "notifications", value: { from: "Viverst Admin <admin@viverst.com>" } }],
};
const links: { type: string; email: string }[] = [];
const mails: { to: string; subject: string; html: string; from: string }[] = [];
const tokens: Record<string, string> = { "tok-owner": "owner-1", "tok-editor": "ed-1", "tok-customer": "cust-1" };
let resendStatus = 200;

const admin = {
  auth: {
    getUser: async (jwt: string) => tokens[jwt] ? { data: { user: { id: tokens[jwt] } }, error: null } : { data: { user: null }, error: { message: "bad jwt" } },
    admin: {
      listUsers: async () => ({ data: { users }, error: null }),
      generateLink: async ({ type, email }: { type: string; email: string }) => {
        const u = users.find((x) => x.email === email);
        if (type === "invite" && u) return { data: null, error: { message: "already registered" } };
        if (type === "recovery" && !u) return { data: null, error: { message: "user not found" } };
        links.push({ type, email });
        const nu = u ?? { id: `new-${users.length}`, email, last_sign_in_at: null, email_confirmed_at: null, invited_at: "2026-11-30" };
        if (!u) users.push(nu);
        return { data: { user: nu, properties: { hashed_token: `h-${type}-${nu.id}` } }, error: null };
      },
    },
  },
  from: (t: string) => {
    const f: [string, unknown][] = [];
    const rows = () => (tables[t] ?? []).filter((r) => f.every(([c, v]) => r[c] === v));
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
const fakeFetch = (async (url: string, init: RequestInit) => {
  if (url !== "https://api.resend.com/emails") throw new Error("unexpected fetch " + url);
  if ((init.headers as Record<string, string>).authorization !== "Bearer re_test") return new Response("bad key", { status: 401 });
  if (resendStatus !== 200) return new Response('{"message":"domain not verified"}', { status: resendStatus });
  mails.push(JSON.parse(String(init.body)) as never);
  const m = mails.at(-1)!; (m as { to: string }).to = (JSON.parse(String(init.body)).to as string[])[0];
  return new Response('{"id":"1"}', { status: 200 });
}) as unknown as typeof fetch;

let pass = 0, fail = 0;
const check = (n: string, ok: boolean, i = "") => { console.log(`  ${ok ? "✓" : "✗"} ${n}${i ? " — " + i : ""}`); ok ? pass++ : fail++; };
const call = async (token: string | null, body: unknown) => {
  const res = await handle(new Request("http://x/invite-staff", { method: "POST", headers: token ? { authorization: `Bearer ${token}` } : {}, body: JSON.stringify(body) }), admin, fakeFetch);
  return { status: res.status, body: await res.json() };
};
const W = "https://admin.viverst.com/welcome";
const linkIn = (html: string) => (html.match(/href="([^"]+)"/)?.[1] ?? "").replaceAll("&amp;", "&");

console.log("who may call");
check("no sign-in → 401", (await call(null, { action: "list" })).status === 401);
check("an editor → 403", (await call("tok-editor", { action: "invite", email: "a@b.co", role: "editor", redirect_to: W })).status === 403);
check("a shop customer → 403", (await call("tok-customer", { action: "list" })).status === 403);
check("nothing was emailed by refused calls", mails.length === 0 && links.length === 0);

console.log("new person");
const a = await call("tok-owner", { action: "invite", email: " New.Person@Viverst.com ", name: "Nkem", role: "manager", redirect_to: W });
const added = staff.find((s) => s.email === "new.person@viverst.com");
const m1 = mails.at(-1);
check("invite made and emailed through Resend", a.status === 200 && a.body.kind === "invited" && links.at(-1)?.type === "invite" && m1?.to === "new.person@viverst.com", JSON.stringify(a.body));
check("email is from the admin's From address, names the inviter and role", m1?.from === "Viverst Admin <admin@viverst.com>" && m1.html.includes("Olaitan") && m1.html.includes("Manager") && m1.html.includes("Hi Nkem"));
check("button opens /welcome with the one-time code", linkIn(m1!.html) === `${W}?token_hash=h-invite-${added?.user_id}&type=invite`, linkIn(m1!.html));
check("on the staff list as manager, active", added?.role === "manager" && added?.active === true && added?.name === "Nkem");

console.log("resend to someone who has not accepted yet");
const r = await call("tok-owner", { action: "invite", email: "new.person@viverst.com", role: "manager", redirect_to: W });
check("sent again as a set-password link, still one staff row", r.body.kind === "reinvited" && links.at(-1)?.type === "recovery" && staff.filter((s) => s.email === "new.person@viverst.com").length === 1 && linkIn(mails.at(-1)!.html).endsWith("&type=recovery"));

console.log("someone who already has an account");
const e = await call("tok-owner", { action: "invite", email: "customer@x.com", name: "", role: "writer", redirect_to: W });
check("gets a set-password link, not an invite", e.body.kind === "existing" && links.at(-1)?.type === "recovery" && mails.at(-1)?.to === "customer@x.com");
check("added as writer, name from the email", staff.find((s) => s.user_id === "cust-1")?.role === "writer" && staff.find((s) => s.user_id === "cust-1")?.name === "customer");
const u = await call("tok-owner", { action: "invite", email: "unconfirmed@x.com", role: "editor", redirect_to: W });
check("an unconfirmed account gets a set-password link", u.status === 200 && links.at(-1)?.type === "recovery" && mails.at(-1)?.to === "unconfirmed@x.com");

console.log("names can't inject markup into the email");
await call("tok-owner", { action: "invite", email: "html@x.com", name: "<b>x</b>", role: "editor", redirect_to: W });
check("name escaped", mails.at(-1)!.html.includes("&lt;b&gt;x&lt;/b&gt;") && !mails.at(-1)!.html.includes("<b>x</b>"));

console.log("when Resend refuses");
resendStatus = 403;
const rf = await call("tok-owner", { action: "invite", email: "late@x.com", name: "Late", role: "editor", redirect_to: W });
check("owner is told plainly; person is still on the list to resend", rf.status === 502 && String(rf.body.error).includes("didn’t go out") && String(rf.body.error).includes("domain not verified") && !!staff.find((s) => s.email === "late@x.com"), String(rf.body.error));
resendStatus = 200;

console.log("bad input");
const n = mails.length;
check("bad email refused", (await call("tok-owner", { action: "invite", email: "nope", role: "editor", redirect_to: W })).status === 400);
check("unknown role refused", (await call("tok-owner", { action: "invite", email: "z@z.co", role: "admin", redirect_to: W })).status === 400);
check("link to another page refused", (await call("tok-owner", { action: "invite", email: "z@z.co", role: "editor", redirect_to: "https://evil.example/steal" })).status === 400);
check("nothing emailed for bad input", mails.length === n);
check("safeRedirect keeps only origin + /welcome", safeRedirect("https://admin.viverst.com/welcome?x=1#y") === W && safeRedirect("http://localhost:5176/welcome") === "http://localhost:5176/welcome" && safeRedirect("http://admin.viverst.com/welcome") === null && safeRedirect("javascript:alert(1)") === null);

console.log("forgot password (no sign-in needed)");
const before = mails.length;
const f1 = await call(null, { action: "forgot", email: "EDITOR@viverst.com", redirect_to: W });
check("active staff member gets a reset link (case doesn't matter)", f1.status === 200 && mails.length === before + 1 && mails.at(-1)?.to === "editor@viverst.com" && linkIn(mails.at(-1)!.html).endsWith("&type=recovery"));
const same = [await call(null, { action: "forgot", email: "customer-not-staff@x.com", redirect_to: W }), await call(null, { action: "forgot", email: "former@x.com", redirect_to: W }), await call(null, { action: "forgot", email: "editor@viverst.com", redirect_to: "https://evil.example/welcome2" })];
check("non-staff, removed staff and bad links: same answer, nothing sent", same.every((x) => x.status === 200 && x.body.ok === true) && mails.length === before + 1);

console.log("list");
const l = await call("tok-owner", { action: "list" });
const p = l.body.people as { user_id: string; pending: boolean }[];
check("status for staff only, pending flagged", l.status === 200 && p.find((x) => x.user_id === "ed-1")?.pending === false && p.find((x) => x.user_id === added?.user_id)?.pending === true && !p.some((x) => x.user_id === "unknown"));

console.log(`\n${pass} passed, ${fail} failed`); if (fail) Deno.exit(1);
