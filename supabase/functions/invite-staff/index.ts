// VIVERST · invite-staff
// Lets the owner bring someone into the admin with just their email.
//   { action: "invite", email, name, role, redirect_to }
//       New email      → Supabase sends an invite; the link opens the admin's
//                        "Set your password" screen.
//       Existing email → they are added straight away and sent a link to set
//                        a new password (same screen).
//       Either way they are put on the staff list with the chosen role.
//   { action: "list" } → sign-in status for each staff member (invited, active).
// Only an active owner can call it. The emails themselves are sent by Supabase
// Auth, through the custom SMTP set under Authentication → Emails.
//
// This file is self-contained on purpose: it can be pasted straight into
// Supabase → Edge Functions → Deploy a new function → Via editor.

import { createClient } from "jsr:@supabase/supabase-js@2";

const CORS = {
  "access-control-allow-origin": "*",
  "access-control-allow-headers": "authorization, x-client-info, apikey, content-type",
  "access-control-allow-methods": "POST, OPTIONS",
};
const json = (status: number, body: unknown) =>
  new Response(JSON.stringify(body), { status, headers: { ...CORS, "content-type": "application/json" } });

const ROLES = ["owner", "manager", "editor", "writer"];
const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

type AuthUser = { id: string; email?: string; last_sign_in_at?: string | null; invited_at?: string | null; email_confirmed_at?: string | null };
// deno-lint-ignore no-explicit-any
type Admin = any;

/** The link must land on a /welcome page over https (or localhost while testing). */
export function safeRedirect(v: unknown): string | null {
  try {
    const u = new URL(String(v));
    const local = u.protocol === "http:" && (u.hostname === "localhost" || u.hostname === "127.0.0.1");
    if ((u.protocol !== "https:" && !local) || u.pathname !== "/welcome") return null;
    return `${u.origin}/welcome`;
  } catch { return null; }
}

/** Every auth user, a page at a time (staff lists are small). */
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

/** The caller must be signed in and an active owner. */
export async function requireOwner(admin: Admin, authHeader: string | null) {
  const jwt = (authHeader ?? "").replace(/^Bearer\s+/i, "");
  if (!jwt) return { ok: false as const, res: json(401, { error: "Please sign in again." }) };
  const { data, error } = await admin.auth.getUser(jwt);
  const id = data?.user?.id;
  if (error || !id) return { ok: false as const, res: json(401, { error: "Please sign in again." }) };
  const { data: me } = await admin.from("staff").select("role, active").eq("user_id", id).maybeSingle();
  if (!me?.active || me.role !== "owner") return { ok: false as const, res: json(403, { error: "Only the owner can invite staff." }) };
  return { ok: true as const, id };
}

export async function invite(admin: Admin, body: Record<string, unknown>) {
  const email = String(body.email ?? "").trim().toLowerCase();
  const name = String(body.name ?? "").trim();
  const role = String(body.role ?? "");
  const redirectTo = safeRedirect(body.redirect_to);
  if (!EMAIL_RE.test(email)) return { status: 400, body: { ok: false, error: "Enter a valid email address." } };
  if (!ROLES.includes(role)) return { status: 400, body: { ok: false, error: "Choose a role." } };
  if (!redirectTo) return { status: 400, body: { ok: false, error: "The invite link has no valid page to open." } };

  let user = await findByEmail(admin, email);
  let kind: "invited" | "reinvited" | "existing";
  const neverSignedIn = (u: AuthUser) => !u.last_sign_in_at && !u.email_confirmed_at;

  if (!user || neverSignedIn(user)) {
    // new, or invited before and never accepted: (re)send the invite email
    const { data, error } = await admin.auth.admin.inviteUserByEmail(email, { redirectTo, data: { name } });
    if (error && !user) return { status: 502, body: { ok: false, error: `The invite email could not be sent: ${error.message}` } };
    if (error) {
      // an account that exists but was never confirmed: a password link works instead
      const { error: e2 } = await admin.auth.resetPasswordForEmail(email, { redirectTo });
      if (e2) return { status: 502, body: { ok: false, error: `The email could not be sent: ${e2.message}` } };
      kind = "existing";
    } else {
      kind = user ? "reinvited" : "invited";
      user = (data?.user ?? user) as AuthUser;
    }
  } else {
    // already has an account: send a "set a new password" link instead
    const { error } = await admin.auth.resetPasswordForEmail(email, { redirectTo });
    if (error) return { status: 502, body: { ok: false, error: `The email could not be sent: ${error.message}` } };
    kind = "existing";
  }
  if (!user?.id) return { status: 500, body: { ok: false, error: "The account was not created. Try again." } };

  const { data: current } = await admin.from("staff").select("name, role").eq("user_id", user.id).maybeSingle();
  const row = {
    user_id: user.id, email, active: true,
    name: name || current?.name || email.split("@")[0],
    role,   // the Staff page sends the person's current role when resending
  };
  const { error: staffErr } = await admin.from("staff").upsert(row, { onConflict: "user_id" });
  if (staffErr) return { status: 400, body: { ok: false, error: staffErr.message } };
  return { status: 200, body: { ok: true, kind, email } };
}

export async function list(admin: Admin) {
  const [users, { data: staff }] = await Promise.all([allUsers(admin), admin.from("staff").select("user_id")]);
  const ids = new Set(((staff ?? []) as { user_id: string }[]).map((s) => s.user_id));
  const people = users.filter((u) => ids.has(u.id)).map((u) => ({
    user_id: u.id,
    last_sign_in_at: u.last_sign_in_at ?? null,
    invited_at: u.invited_at ?? null,
    pending: !u.last_sign_in_at,
  }));
  return { status: 200, body: { ok: true, people } };
}

export async function handle(req: Request, admin: Admin) {
  if (req.method === "OPTIONS") return new Response("ok", { headers: CORS });
  if (req.method !== "POST") return json(405, { error: "POST only" });
  const who = await requireOwner(admin, req.headers.get("authorization"));
  if (!who.ok) return who.res;
  const body = await req.json().catch(() => ({}));
  const r = body.action === "list" ? await list(admin) : body.action === "invite" ? await invite(admin, body) : { status: 400, body: { error: "unknown action" } };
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
