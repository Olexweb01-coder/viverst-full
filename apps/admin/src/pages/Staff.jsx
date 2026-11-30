import { useCallback, useEffect, useState } from 'react'
import { supabase } from '../lib/supabase.js'
import { day } from '../lib/format.js'
import { useAuth, useFlash } from '../lib/hooks.js'
import { PageHead, Note, Field, Chip } from '../components/ui.jsx'
import { ROLES } from '../lib/constants.js'


/* Invites go through the invite-staff function, which asks Supabase to email
   the person a link to set their own password. It answers { offline: true }
   when that function isn't live yet, so the page can say so plainly. */
async function inviteService(body) {
  const { data, error } = await supabase.functions.invoke('invite-staff', { body })
  if (!error) return data || { ok: false, error: 'No answer from the invite service.' }
  let msg = ''
  try { msg = (await error.context?.json())?.error || '' } catch { /* keep looking */ }
  if (!msg && (error.name === 'FunctionsFetchError' || error.name === 'FunctionsRelayError' || error.context?.status === 404)) return { ok: false, offline: true }
  return { ok: false, error: msg || error.message }
}
const welcomeUrl = () => `${window.location.origin}/welcome`

export default function Staff() {
  const { staff: me } = useAuth()
  const [rows, setRows] = useState(null)
  const [error, setError] = useState('')
  const [flash, setFlash] = useFlash()
  const [busy, setBusy] = useState(false)
  const [email, setEmail] = useState('')
  const [name, setName] = useState('')
  const [role, setRole] = useState('editor')
  const [status, setStatus] = useState({})        // user_id → { pending, last_sign_in_at }
  const [offline, setOffline] = useState(false)   // invite-staff not live yet
  const [manual, setManual] = useState({ email: '', name: '', role: 'editor' })

  const load = useCallback(async () => {
    const { data, error } = await supabase.from('staff').select('user_id, email, name, role, active, created_at').order('created_at')
    if (error) setError(error.message); else setRows(data)
    const st = await inviteService({ action: 'list' })
    if (st.offline) setOffline(true)
    else if (st.ok) setStatus(Object.fromEntries((st.people || []).map((p) => [p.user_id, p])))
  }, [])

  async function invite(e) {
    e.preventDefault()
    setBusy(true); setError('')
    const r = await inviteService({ action: 'invite', email: email.trim(), name: name.trim(), role, redirect_to: welcomeUrl() })
    setBusy(false)
    if (r.offline) { setOffline(true); setError('Invites aren’t switched on yet: the invite-staff function isn’t live in Supabase. Until it is, use “Add someone who already has an account” below.'); return }
    if (!r.ok) { setError(r.error || 'The invite could not be sent.'); return }
    const who = email.trim()
    setEmail(''); setName(''); setRole('editor')
    setFlash(r.kind === 'existing'
      ? `${who} already had an account. They’re on the staff list now and have been emailed a link to set a new password.`
      : `Invite sent to ${who}. They’ll get an email with a link to set their password.`)
    load()
  }

  async function resend(r) {
    setBusy(true); setError('')
    const res = await inviteService({ action: 'invite', email: r.email, name: r.name, role: r.role, redirect_to: welcomeUrl() })
    setBusy(false)
    if (res.offline) { setOffline(true); setError('Invites aren’t switched on yet: the invite-staff function isn’t live in Supabase.'); return }
    if (!res.ok) { setError(res.error || 'The invite could not be sent.'); return }
    setFlash(`Sent again to ${r.email}.`)
  }
  useEffect(() => { const t = setTimeout(load, 0); return () => clearTimeout(t) }, [load])

  // the old way, kept for when invites are off: links an account that already exists
  async function add(e) {
    e.preventDefault()
    setBusy(true); setError('')
    const { error } = await supabase.rpc('add_staff', { p_email: manual.email.trim(), p_name: manual.name.trim(), p_role: manual.role })
    setBusy(false)
    if (error) { setError(error.message); return }
    setManual({ email: '', name: '', role: 'editor' }); setFlash('Added.'); load()
  }

  async function setRow(user_id, patch, msg) {
    setBusy(true); setError('')
    const { error } = await supabase.from('staff').update(patch).eq('user_id', user_id)
    setBusy(false)
    if (error) setError(error.message); else { setFlash(msg); load() }
  }

  // removed people can be deleted from the list for good; asks once before doing it.
  // Only the staff row goes: their sign-in account stays (it may be a shop account too),
  // and they can be invited again later.
  const [confirmDel, setConfirmDel] = useState(null)
  async function del(r) {
    setBusy(true); setError('')
    const { error } = await supabase.from('staff').delete().eq('user_id', r.user_id).eq('active', false)
    setBusy(false); setConfirmDel(null)
    if (error) setError(error.message); else { setFlash(`${r.email} deleted from staff.`); load() }
  }

  if (me?.role !== 'owner') return <div className="page"><PageHead title="Staff" /><Note kind="info">Only the owner can manage staff.</Note></div>

  return (
    <div className="page">
      <PageHead title="Staff" lede="Who can sign in to the admin and what they can change." />
      <Note kind="error">{error}</Note>
      <Note kind="ok">{flash}</Note>

      <form className="panel" onSubmit={invite}>
        <div className="panel-head"><h2>Invite someone</h2></div>
        <div className="panel-body form">
          <p className="muted small">They get an email with a link. It opens a page where they choose their own password, then they can sign in with what their role allows.</p>
          <div className="form-row">
            <Field label="Email"><input className="input" type="email" required value={email} onChange={(e) => setEmail(e.target.value)} /></Field>
            <Field label="Name"><input className="input" value={name} onChange={(e) => setName(e.target.value)} /></Field>
            <Field label="Role"><select className="select" value={role} onChange={(e) => setRole(e.target.value)}>{ROLES.map(([k, l]) => <option key={k} value={k}>{l}</option>)}</select></Field>
          </div>
          <div className="form-actions"><button className="btn btn-primary" type="submit" disabled={busy}>{busy ? 'Sending…' : 'Send invite'}</button></div>
        </div>
      </form>

      <details className="panel" open={offline || undefined}>
        <summary className="panel-head" style={{ cursor: 'pointer' }}><h2>Add someone who already has an account</h2></summary>
        <form className="panel-body form" onSubmit={add}>
          <p className="muted small">No email is sent. Use this only if they can already sign in, for example an account made under Authentication → Users in Supabase with “Auto confirm” ticked.</p>
          <div className="form-row">
            <Field label="Their account email"><input className="input" type="email" required value={manual.email} onChange={(e) => setManual({ ...manual, email: e.target.value })} /></Field>
            <Field label="Name"><input className="input" value={manual.name} onChange={(e) => setManual({ ...manual, name: e.target.value })} /></Field>
            <Field label="Role"><select className="select" value={manual.role} onChange={(e) => setManual({ ...manual, role: e.target.value })}>{ROLES.map(([k, l]) => <option key={k} value={k}>{l}</option>)}</select></Field>
          </div>
          <div className="form-actions"><button className="btn" type="submit" disabled={busy}>Add to staff</button></div>
        </form>
      </details>

      {rows && (
        <div className="panel"><div className="table-wrap"><table>
          <thead><tr><th>Person</th><th>Role</th><th>Since</th><th></th></tr></thead>
          <tbody>{rows.map((r) => (
            <tr key={r.user_id} data-status={r.active ? undefined : 'inactive'}>
              <td><strong>{r.name}</strong><div className="muted small">{r.email}{r.user_id === me.user_id ? ' · you' : ''}</div>
                {status[r.user_id]?.pending && <Chip kind="warn">Invited · hasn’t set a password yet</Chip>}
                {status[r.user_id]?.last_sign_in_at && <div className="muted small">Last signed in {day(status[r.user_id].last_sign_in_at)}</div>}
              </td>
              <td>
                <select className="select" aria-label={`Role for ${r.email}`} value={r.role} disabled={busy || r.user_id === me.user_id} onChange={(e) => setRow(r.user_id, { role: e.target.value }, 'Role changed.')}>
                  {ROLES.map(([k]) => <option key={k} value={k}>{k}</option>)}
                </select>
              </td>
              <td className="muted small">{day(r.created_at)}</td>
              <td>{status[r.user_id]?.pending && r.active && <button type="button" className="btn btn-sm" disabled={busy} onClick={() => resend(r)} aria-label={`Resend invite to ${r.email}`}>Resend invite</button>}
                {' '}{r.user_id !== me.user_id && (
                r.active
                  ? <button type="button" className="btn btn-sm btn-danger" disabled={busy} onClick={() => setRow(r.user_id, { active: false }, 'Access removed.')}>Remove access</button>
                  : confirmDel === r.user_id
                    ? <>
                        <button type="button" className="btn btn-sm btn-danger" disabled={busy} onClick={() => del(r)} aria-label={`Confirm delete ${r.email}`}>Yes, delete</button>
                        {' '}<button type="button" className="btn btn-sm" disabled={busy} onClick={() => setConfirmDel(null)}>Cancel</button>
                      </>
                    : <>
                        <button type="button" className="btn btn-sm" disabled={busy} onClick={() => setRow(r.user_id, { active: true }, 'Access restored.')}>Restore</button>
                        {' '}<button type="button" className="btn btn-sm btn-danger" disabled={busy} onClick={() => setConfirmDel(r.user_id)} aria-label={`Delete ${r.email}`}>Delete</button>
                      </>)}
              </td>
            </tr>))}</tbody>
        </table></div></div>
      )}
    </div>
  )
}
