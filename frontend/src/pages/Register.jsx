import { useState } from 'react'
import { Link, Navigate, useLocation } from 'react-router-dom'
import { useApp } from '../context/AppContext.jsx'
import api, { errorMessage, fieldErrors } from '../services/api.js'
import AuthLayout from './AuthLayout.jsx'

export default function Register() {
  const { user, login, toast } = useApp()
  const location = useLocation()
  const [form, setForm] = useState({ full_name: '', email: '', phone: '', password: '' })
  const [errors, setErrors] = useState({})
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  if (user) return <Navigate to={location.state?.from || '/'} replace />

  async function submit(event) {
    event.preventDefault()
    setBusy(true)
    setError('')
    setErrors({})
    try {
      await api.post('/auth/register', form)
      await login(form.email, form.password)
      toast('Account created. Welcome!')
    } catch (e) {
      setError(errorMessage(e))
      setErrors(fieldErrors(e))
      setBusy(false)
    }
  }

  const field = (key, label, props) => (
    <label>{label}
      <input required value={form[key]} onChange={(e) => setForm({ ...form, [key]: e.target.value })} {...props} />
      {errors[key] && <span className="field-error">{errors[key]}</span>}
    </label>
  )

  return (
    <AuthLayout title="Create your account" subtitle="It takes less than a minute">
      <form onSubmit={submit} className="form">
        {error && <div className="alert" role="alert">{error}</div>}
        {field('full_name', 'Full name', { minLength: 2, maxLength: 100, autoComplete: 'name' })}
        {field('email', 'Email', { type: 'email', autoComplete: 'email' })}
        {field('phone', 'Mobile number', { type: 'tel', pattern: '[6-9][0-9]{9}', maxLength: 10, title: '10 digits starting with 6-9', autoComplete: 'tel-national' })}
        {field('password', 'Password (8 characters or more)', { type: 'password', minLength: 8, maxLength: 72, autoComplete: 'new-password' })}
        <button className="btn btn-primary block" disabled={busy}>{busy ? 'Creating…' : 'Sign up'}</button>
        <p className="muted">Already registered? <Link to="/login" state={location.state}>Log in</Link></p>
      </form>
    </AuthLayout>
  )
}
