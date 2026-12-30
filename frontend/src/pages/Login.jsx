import { useState } from 'react'
import { Link, Navigate, useLocation } from 'react-router-dom'
import { useApp } from '../context/AppContext.jsx'
import { errorMessage } from '../services/api.js'
import AuthLayout from './AuthLayout.jsx'

export default function Login() {
  const { user, login, toast } = useApp()
  const location = useLocation()
  const [form, setForm] = useState({ email: '', password: '' })
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  // Already logged in, or just logged in: go back to where the user came from
  if (user) return <Navigate to={location.state?.from || '/'} replace />

  async function submit(event) {
    event.preventDefault()
    setBusy(true)
    setError('')
    try {
      const me = await login(form.email, form.password)
      toast(`Welcome back, ${me.full_name.split(' ')[0]}`)
    } catch (e) {
      setError(errorMessage(e))
      setBusy(false)
    }
  }

  const input = (key) => ({
    value: form[key], required: true,
    onChange: (e) => setForm({ ...form, [key]: e.target.value }),
  })

  return (
    <AuthLayout title="Welcome back" subtitle="Log in to continue">
      <form onSubmit={submit} className="form">
        {error && <div className="alert" role="alert">{error}</div>}
        <label>Email<input type="email" autoComplete="email" {...input('email')} /></label>
        <label>Password<input type="password" autoComplete="current-password" {...input('password')} /></label>
        <button className="btn btn-primary block" disabled={busy}>{busy ? 'Logging in…' : 'Log in'}</button>
        <p className="muted">New here? <Link to="/register" state={location.state}>Create an account</Link></p>
      </form>
    </AuthLayout>
  )
}
