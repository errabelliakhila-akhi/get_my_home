import { useEffect, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import Photo from '../components/Photo.jsx'
import { ErrorState, Spinner } from '../components/States.jsx'
import { useApp } from '../context/AppContext.jsx'
import api, { errorMessage, fieldErrors } from '../services/api.js'
import { priceLabel } from '../services/format.js'
import useFetch from '../services/useFetch.js'

const EMPTY = {
  title: '', description: '', listing_type: 'RENT', price: '', bedrooms: '2', area_sqft: '',
  furnishing: 'SEMI_FURNISHED', locality: '', image_url: '', is_available: true, city_id: '', property_type_id: '',
}
const NUMBERS = ['price', 'bedrooms', 'area_sqft', 'city_id', 'property_type_id']

export default function AddEditProperty() {
  const { id } = useParams()
  const { user, toast } = useApp()
  const navigate = useNavigate()
  const cities = useFetch('/cities').data || []
  const types = useFetch('/property-types').data || []
  const existing = useFetch(id ? `/properties/${id}` : null)
  const [form, setForm] = useState(EMPTY)
  const [errors, setErrors] = useState({})
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  // Fill the form when editing, and clear it when switching to "new"
  useEffect(() => {
    if (!id) return setForm(EMPTY)
    const p = existing.data
    if (!p) return
    const values = Object.fromEntries(Object.keys(EMPTY).map((key) => [key, p[key] ?? '']))
    setForm({ ...values, city_id: p.city.id, property_type_id: p.property_type.id })
  }, [id, existing.data])

  if (id && existing.error) return <div className="container section"><ErrorState message={existing.error} /></div>
  if (id && existing.loading) return <Spinner />
  if (id && existing.data && existing.data.owner_id !== user.id && user.role !== 'ADMIN') {
    return <div className="container section"><ErrorState message="You can only edit your own listings." /></div>
  }

  const change = (key) => (e) => setForm({ ...form, [key]: e.target.type === 'checkbox' ? e.target.checked : e.target.value })
  const hint = (key) => errors[key] && <span className="field-error">{errors[key]}</span>

  async function submit(event) {
    event.preventDefault()
    setBusy(true)
    setError('')
    setErrors({})
    const body = { ...form, image_url: form.image_url.trim() || null }
    for (const key of NUMBERS) body[key] = Number(body[key])
    try {
      const { data } = await api[id ? 'put' : 'post'](id ? `/properties/${id}` : '/properties', body)
      toast(id ? 'Listing updated' : 'Your property is listed')
      navigate(`/properties/${data.id}`)
    } catch (e) {
      setError(errorMessage(e))
      setErrors(fieldErrors(e))
      setBusy(false)
    }
  }

  return (
    <div className="container section">
      <h1>{id ? 'Edit property' : 'List your property'}</h1>
      <p className="muted">Clear details and a good photo get more calls.</p>

      <div className="editor">
        <form onSubmit={submit} className="form card panel">
          {error && <div className="alert" role="alert">{error}</div>}

          <div className="segmented">
            {[['RENT', 'For rent'], ['SALE', 'For sale']].map(([value, label]) => (
              <button type="button" key={value} className={form.listing_type === value ? 'active' : ''}
                onClick={() => setForm({ ...form, listing_type: value })}>{label}</button>
            ))}
          </div>

          <label>Title
            <input required minLength={5} maxLength={150} value={form.title} onChange={change('title')} placeholder="Sunny 2BHK near the metro" />
            {hint('title')}
          </label>
          <label>Description
            <textarea rows={4} maxLength={5000} value={form.description} onChange={change('description')} />
            {hint('description')}
          </label>

          <div className="row">
            <label>City
              <select required value={form.city_id} onChange={change('city_id')}>
                <option value="">Choose…</option>
                {cities.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
              </select>
              {hint('city_id')}
            </label>
            <label>Locality
              <input required minLength={2} maxLength={150} value={form.locality} onChange={change('locality')} />
              {hint('locality')}
            </label>
          </div>
          <div className="row">
            <label>Property type
              <select required value={form.property_type_id} onChange={change('property_type_id')}>
                <option value="">Choose…</option>
                {types.map((t) => <option key={t.id} value={t.id}>{t.name}</option>)}
              </select>
              {hint('property_type_id')}
            </label>
            <label>Furnishing
              <select value={form.furnishing} onChange={change('furnishing')}>
                <option value="FURNISHED">Furnished</option>
                <option value="SEMI_FURNISHED">Semi furnished</option>
                <option value="UNFURNISHED">Unfurnished</option>
              </select>
            </label>
          </div>
          <div className="row three">
            <label>{form.listing_type === 'RENT' ? 'Monthly rent (₹)' : 'Sale price (₹)'}
              <input type="number" required min="1" step="any" value={form.price} onChange={change('price')} />
              {hint('price')}
            </label>
            <label>Bedrooms
              <input type="number" required min="0" max="50" value={form.bedrooms} onChange={change('bedrooms')} />
              {hint('bedrooms')}
            </label>
            <label>Area (sqft)
              <input type="number" required min="1" step="any" value={form.area_sqft} onChange={change('area_sqft')} />
              {hint('area_sqft')}
            </label>
          </div>
          <label>Photo link (optional)
            <input type="text" maxLength={500} value={form.image_url} onChange={change('image_url')} placeholder="https://…" />
            {hint('image_url')}
          </label>
          <label className="checkbox">
            <input type="checkbox" checked={form.is_available} onChange={change('is_available')} /> Available now
          </label>

          <div className="actions">
            <button type="button" className="btn btn-ghost" onClick={() => navigate(-1)}>Cancel</button>
            <button className="btn btn-primary" disabled={busy}>{busy ? 'Saving…' : id ? 'Save changes' : 'Publish listing'}</button>
          </div>
        </form>

        <aside className="preview">
          <span className="muted small">Live preview</span>
          <div className="card property-card">
            <div className="card-media">
              <Photo key={form.image_url} src={form.image_url} alt="Preview" />
              {form.price > 0 && <span className="price-tag">{priceLabel({ ...form, price: Number(form.price) })}</span>}
            </div>
            <div className="card-body">
              <h3>{form.title || 'Your title appears here'}</h3>
              <p className="muted">{form.locality || 'Locality'}, {cities.find((c) => c.id === Number(form.city_id))?.name || 'City'}</p>
            </div>
          </div>
        </aside>
      </div>
    </div>
  )
}
