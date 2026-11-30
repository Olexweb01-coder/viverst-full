// VIVERST · invite-staff
// The owner types an email on the Staff page; this sends the person a link to
// set their own password and puts them on the staff list with the chosen role.
//
//   { action: "invite", email, name, role, redirect_to }   owner only
//   { action: "list" }                                     owner only: who has accepted
//   { action: "forgot", email, redirect_to }               anyone: emails a staff member
//                                                          a "set a new password" link
//
// The email goes out through Resend with the same key and From address the admin
// already uses for notifications (Settings → Notifications), so Supabase's own
// mailer, SMTP settings and redirect list are not involved. Supabase still makes
// the one-time code; the link carries it to the admin's /welcome page, which
// exchanges it for a session.
//
// Self-contained so it can be pasted into Supabase → Edge Functions → Via editor.

import { createClient } from "jsr:@supabase/supabase-js@2";

const CORS = {
  "access-control-allow-origin": "*",
  "access-control-allow-headers": "authorization, x-client-info, apikey, content-type",
  "access-control-allow-methods": "POST, OPTIONS",
};
const json = (status: number, body: unknown) =>
  new Response(JSON.stringify(body), { status, headers: { ...CORS, "content-type": "application/json" } });

const ROLES: Record<string, string> = {
  owner: "Owner", manager: "Manager", editor: "Editor", writer: "Writer",
};
const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
const esc = (s: string) => s.replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]!));

type AuthUser = { id: string; email?: string; last_sign_in_at?: string | null; invited_at?: string | null; email_confirmed_at?: string | null };
// deno-lint-ignore no-explicit-any
type Admin = any;
type Fetch = typeof fetch;
type R = { status: number; body: Record<string, unknown> };

/** The link must open a /welcome page over https (or localhost while testing). */
export function safeRedirect(v: unknown): string | null {
  try {
    const u = new URL(String(v));
    const local = u.protocol === "http:" && (u.hostname === "localhost" || u.hostname === "127.0.0.1");
    if ((u.protocol !== "https:" && !local) || u.pathname !== "/welcome") return null;
    return `${u.origin}/welcome`;
  } catch { return null; }
}

async function allUsers(admin: Admin): Promise<AuthUser[]> {
  const out: AuthUser[] = [];
  for (let page = 1; page <= 20; page++) {
    const { data, error } = await admin.auth.admin.listUsers({ page, perPage: 1000 });
    if (error) throw new Error(error.message);
    const users = (data?.users ?? []) as AuthUser[];
    out.push(...users);
    if (users.length < 1000) break;
  }
  return out;
}
const findByEmail = async (admin: Admin, email: string) =>
  (await allUsers(admin)).find((u) => (u.email ?? "").toLowerCase() === email) ?? null;

export async function requireOwner(admin: Admin, authHeader: string | null) {
  const jwt = (authHeader ?? "").replace(/^Bearer\s+/i, "");
  const { data, error } = jwt ? await admin.auth.getUser(jwt) : { data: null, error: true };
  const id = data?.user?.id;
  if (error || !id) return { ok: false as const, res: json(401, { error: "Please sign in again." }) };
  const { data: me } = await admin.from("staff").select("name, role, active").eq("user_id", id).maybeSingle();
  if (!me?.active || me.role !== "owner") return { ok: false as const, res: json(403, { error: "Only the owner can invite staff." }) };
  return { ok: true as const, id, name: (me.name as string) || "The owner" };
}

/** Supabase makes a one-time code; we build the link to /welcome ourselves. */
async function makeLink(admin: Admin, type: "invite" | "recovery", email: string, redirectTo: string, name?: string) {
  const { data, error } = await admin.auth.admin.generateLink({ type, email, options: { redirectTo, ...(name ? { data: { name } } : {}) } });
  if (error) return { error: error.message as string };
  const hash = data?.properties?.hashed_token as string | undefined;
  if (!hash) return { error: "Supabase did not return a sign-in code." };
  return { user: data.user as AuthUser, link: `${redirectTo}?token_hash=${encodeURIComponent(hash)}&type=${type}` };
}

/** Sends through Resend with the admin's saved key and From address. */
async function sendEmail(admin: Admin, fetchImpl: Fetch, to: string, subject: string, intro: string, link: string, button: string) {
  const [{ data: secret }, { data: setting }] = await Promise.all([
    admin.from("secrets").select("value").eq("key", "resend_api_key").maybeSingle(),
    admin.from("settings").select("value").eq("key", "notifications").maybeSingle(),
  ]);
  const key = secret?.value as string | undefined;
  if (!key) return "No Resend key is saved. Add it in the admin under Settings → Notifications (the same key that sends order emails).";
  const from = ((setting?.value ?? {}) as { from?: string }).from || "Viverst Admin <admin@viverst.com>";
  const html = `<div style="font-family:Arial,sans-serif;max-width:520px;margin:0 auto;color:#06065d">
<h2 style="margin:0 0 12px">Viverst admin</h2>
<p style="margin:0 0 18px;line-height:1.5">${intro}</p>
<p style="margin:0 0 22px"><a href="${esc(link)}" style="display:inline-block;background:#0464de;color:#fff;text-decoration:none;padding:12px 20px;border-radius:999px;font-weight:bold">${esc(button)}</a></p>
<p style="margin:0;font-size:13px;color:#5b6b86;line-height:1.5">The button works once and expires after about an hour. If it has expired, ask the owner to resend it, or use “Forgot password?” on the admin sign-in page.</p>
<p style="margin:14px 0 0;font-size:12px;color:#8593aa">Didn’t expect this? You can ignore it; nothing happens unless the button is used.</p></div>`;
  const r = await fetchImpl("https://api.resend.com/emails", {
    method: "POST",
    headers: { authorization: `Bearer ${key}`, "content-type": "application/json" },
    body: JSON.stringify({ from, to: [to], subject, html }),
    signal: AbortSignal.timeout(20_000),
  });
  if (!r.ok) return `Resend refused the email (${r.status}): ${(await r.text()).slice(0, 200)}`;
  return null;
}

export async function invite(admin: Admin, fetchImpl: Fetch, body: Record<string, unknown>, inviter: string): Promise<R> {
  const email = String(body.email ?? "").trim().toLowerCase();
  const name = String(body.name ?? "").trim();
  const role = String(body.role ?? "");
  const redirectTo = safeRedirect(body.redirect_to);
  if (!EMAIL_RE.test(email)) return { status: 400, body: { ok: false, error: "Enter a valid email address." } };
  if (!ROLES[role]) return { status: 400, body: { ok: false, error: "Choose a role." } };
  if (!redirectTo) return { status: 400, body: { ok: false, error: "The invite link has no valid page to open." } };

  const existing = await findByEmail(admin, email);
  // a brand-new email gets an invite; anyone who already has an account
  // (even one never confirmed) gets a "set a new password" link instead
  const type = existing ? "recovery" : "invite";
  const made = await makeLink(admin, type, email, redirectTo, name);
  if ("error" in made) return { status: 502, body: { ok: false, error: `Could not make the invite link: ${made.error}` } };
  const user = made.user?.id ? made.user : existing;
  if (!user?.id) return { status: 500, body: { ok: false, error: "The account was not created. Try again." } };

  const { data: current } = await admin.from("staff").select("name").eq("user_id", user.id).maybeSingle();
  const { error: staffErr } = await admin.from("staff").upsert({
    user_id: user.id, email, active: true, role,   // the Staff page sends the current role when resending
    name: name || current?.name || email.split("@")[0],
  }, { onConflict: "user_id" });
  if (staffErr) return { status: 400, body: { ok: false, error: staffErr.message } };

  const who = esc(name || current?.name || "there");
  const failed = await sendEmail(admin, fetchImpl, email,
    "You’ve been invited to the Viverst admin",
    `Hi ${who}, ${esc(inviter)} has added you to the Viverst admin as <strong>${ROLES[role]}</strong>. Choose your password to get started.`,
    made.link, "Set your password");
  if (failed) return { status: 502, body: { ok: false, error: `${email} is on the staff list, but the email didn’t go out. ${failed}` } };
  const kind = !existing ? "invited" : (existing.last_sign_in_at ? "existing" : "reinvited");
  return { status: 200, body: { ok: true, kind, email } };
}

/** Same answer whatever the email, so it reveals nothing; only active staff get mail. */
export async function forgot(admin: Admin, fetchImpl: Fetch, body: Record<string, unknown>): Promise<R> {
  const email = String(body.email ?? "").trim().toLowerCase();
  const redirectTo = safeRedirect(body.redirect_to);
  const done: R = { status: 200, body: { ok: true } };
  if (!EMAIL_RE.test(email) || !redirectTo) return done;
  // compared in lower case, since older staff rows may keep the case they were typed in
  const { data: rows } = await admin.from("staff").select("name, email, active");
  const member = ((rows ?? []) as { name?: string; email?: string; active?: boolean }[]).find((r) => (r.email ?? "").toLowerCase() === email);
  if (!member?.active) return done;
  const made = await makeLink(admin, "recovery", email, redirectTo);
  if ("error" in made) return done;
  await sendEmail(admin, fetchImpl, email, "Set a new password for the Viverst admin",
    `Hi ${esc(member.name || "there")}, someone asked to set a new password for your Viverst admin sign-in. If that was you, use the button below.`,
    made.link, "Set a new password");
  return done;
}

export async function list(admin: Admin): Promise<R> {
  const [users, { data: staff }] = await Promise.all([allUsers(admin), admin.from("staff").select("user_id")]);
  const ids = new Set(((staff ?? []) as { user_id: string }[]).map((s) => s.user_id));
  const people = users.filter((u) => ids.has(u.id)).map((u) => ({
    user_id: u.id, last_sign_in_at: u.last_sign_in_at ?? null, invited_at: u.invited_at ?? null, pending: !u.last_sign_in_at,
  }));
  return { status: 200, body: { ok: true, people } };
}

export async function handle(req: Request, admin: Admin, fetchImpl: Fetch = fetch) {
  if (req.method === "OPTIONS") return new Response("ok", { headers: CORS });
  if (req.method !== "POST") return json(405, { error: "POST only" });
  const body = await req.json().catch(() => ({}));
  if (body.action === "forgot") { const r = await forgot(admin, fetchImpl, body); return json(r.status, r.body); }
  const who = await requireOwner(admin, req.headers.get("authorization"));
  if (!who.ok) return who.res;
  const r = body.action === "list" ? await list(admin)
    : body.action === "invite" ? await invite(admin, fetchImpl, body, who.name)
    : { status: 400, body: { error: "unknown action" } };
  return json(r.status, r.body);
}

if (import.meta.main) {
  Deno.serve(async (req) => {
    try {
      const admin = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!, { auth: { persistSession: false, autoRefreshToken: false } });
      return await handle(req, admin);
    } catch (e) { return json(500, { error: (e as Error).message }); }
  });
}
