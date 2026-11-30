import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { supabase } from '../lib/supabase.js'
import { useAuth } from '../lib/hooks.js'
import logo from '@brand-assets/main/logo.webp'
import { Field, Note } from '../components/ui.jsx'

/* Where invite and "forgot password" emails land. The link carries a one-time
   code (?token_hash=…&type=invite|recovery) that is swapped here for a
   session; then they choose their own password and go into the admin with
   whatever role the owner gave them. Links made by Supabase's own mailer
   (#access_token=…) still work too. */

// read before Supabase tidies the address bar: an expired or used link
// arrives as #error_description=...
const AT_LOAD = typeof window === 'undefined' ? '' : window.location.hash + '&' + window.location.search.slice(1)
// the code works once: remember it was used so a second render can't spend it again
let spent = ''
const linkCode = () => {
  const q = new URLSearchParams(window.location.search)
  const token_hash = q.get('token_hash'), type = q.get('type')
  return token_hash && (type === 'invite' || type === 'recovery') ? { token_hash, type } : null
}
const linkError = (raw) => {
  const p = new URLSearchParams(raw.replace(/^#/, ''))
  return p.get('error_description') || p.get('error') || ''
}

export default function Welcome() {
  const { session } = useAuth()
  const nav = useNavigate()
  const [badLink] = useState(() => linkError(AT_LOAD) || linkError(window.location.hash + '&' + window.location.search.slice(1)))
  const [password, setPassword] = useState('')
  const [again, setAgain] = useState('')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const [checking, setChecking] = useState(() => !!linkCode())
  const [codeError, setCodeError] = useState('')

  useEffect(() => {
    const code = linkCode()
    if (!code || spent === code.token_hash) return
    spent = code.token_hash
    supabase.auth.verifyOtp(code).then(({ error }) => {
      // keep the code out of the address bar and browser history
      window.history.replaceState({}, '', '/welcome')
      if (error) setCodeError(error.message || 'expired')
      setChecking(false)
    })
  }, [])

  async function submit(e) {
    e.preventDefault()
    setError('')
    if (password.length < 8) { setError('Use at least 8 characters.'); return }
    if (password !== again) { setError('The two passwords don’t match.'); return }
    setBusy(true)
    const { error } = await supabase.auth.updateUser({ password })
    setBusy(false)
    if (error) { setError(error.message); return }
    nav('/', { replace: true })
  }

  let body
  const expired = badLink || codeError
  if (session === null || checking) body = <p className="muted">One moment…</p>
  else if (!session || codeError) body = (
    <>
      <h1>{expired ? 'This link has expired' : 'Set your password'}</h1>
      <p className="muted" style={{ marginTop: 8 }}>
        {expired
          ? 'Links in these emails work once and only for a short time. Ask the owner to resend your invite, or use “Forgot password” on the sign-in page.'
          : 'Open the link in your invite or password email to set your password here.'}
      </p>
      <div className="form-actions" style={{ marginTop: 16 }}><Link className="btn" to="/">Go to sign in</Link></div>
    </>
  )
  else body = (
    <form className="form" onSubmit={submit}>
      <h1>Set your password</h1>
      <p className="muted">For <strong>{session.user?.email}</strong>. You’ll use it with this email to sign in from now on.</p>
      <Field label="New password" hint="At least 8 characters."><input className="input" type="password" autoComplete="new-password" required minLength={8} value={password} onChange={(e) => setPassword(e.target.value)} /></Field>
      <Field label="Type it again"><input className="input" type="password" autoComplete="new-password" required minLength={8} value={again} onChange={(e) => setAgain(e.target.value)} /></Field>
      <Note kind="error">{error}</Note>
      <div className="form-actions"><button className="btn btn-primary" type="submit" disabled={busy}>{busy ? 'Saving…' : 'Save and continue'}</button></div>
    </form>
  )

  return (
    <div className="login">
      <div className="panel panel-body">
        <div className="login-brand"><img src={logo} alt="Viverst" /></div>
        {body}
      </div>
    </div>
  )
}
