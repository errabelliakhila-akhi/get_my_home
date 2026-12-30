import { useEffect, useState } from 'react'
import { Link, useLocation, useNavigate, useParams } from 'react-router-dom'
import ConfirmDialog from '../components/ConfirmDialog.jsx'
import EmiCalculator from '../components/EmiCalculator.jsx'
import Icon from '../components/Icon.jsx'
import Photo from '../components/Photo.jsx'
import PropertyCard from '../components/PropertyCard.jsx'
import { ErrorState, Spinner } from '../components/States.jsx'
import { useApp } from '../context/AppContext.jsx'
import api, { errorMessage } from '../services/api.js'
import { bedLabel, priceLabel, rupees, shortDate, titleCase } from '../services/format.js'
import { read, write } from '../services/storage.js'
import useFetch from '../services/useFetch.js'

export default function PropertyDetail() {
  const { id } = useParams()
  const { user, authReady, favoriteIds, toggleFavorite, compare, toggleCompare, toast } = useApp()
  const navigate = useNavigate()
  const location = useLocation()
  const [confirming, setConfirming] = useState(false)

  // Wait for the session check so the phone number is included for logged-in users
  const detail = useFetch(authReady ? `/properties/${id}` : null)
  const { reload } = detail
  const property = String(detail.data?.id) === id ? detail.data : null
  const similar = useFetch(property
    ? `/properties?city_id=${property.city.id}&listing_type=${property.listing_type}&limit=4` : null)

  useEffect(() => { reload() }, [user?.id, reload])

  useEffect(() => {
    if (!property) return
    const { owner, description, ...summary } = property // never keep contact details
    write('gmh_recent', [summary, ...read('gmh_recent', []).filter((p) => p.id !== property.id)].slice(0, 4))
  }, [property])

  if (detail.error) {
    return (
      <div className="container section">
        <ErrorState message={detail.error} onRetry={detail.status === 404 ? null : reload} />
      </div>
    )
  }
  if (!property) return <Spinner />

  const saved = favoriteIds.has(property.id)
  const canEdit = user && (user.id === property.owner_id || user.role === 'ADMIN')
  const others = similar.data?.items.filter((p) => p.id !== property.id).slice(0, 3) || []

  async function share() {
    try {
      await navigator.clipboard.writeText(window.location.href)
      toast('Link copied')
    } catch {
      toast('Could not copy the link', 'error')
    }
  }

  async function remove() {
    try {
      await api.delete(`/properties/${property.id}`)
      toast('Listing deleted')
      navigate('/properties')
    } catch (error) {
      toast(errorMessage(error), 'error')
      setConfirming(false)
    }
  }

  const facts = [
    ['bed', 'Bedrooms', bedLabel(property.bedrooms)],
    ['area', 'Area', `${property.area_sqft.toLocaleString('en-IN')} sqft`],
    ['sofa', 'Furnishing', titleCase(property.furnishing)],
    ['home', 'Type', property.property_type.name],
  ]

  return (
    <div className="container section">
      <Link to="/properties" className="muted">← All properties</Link>

      <div className="detail-hero">
        <Photo src={property.image_url} alt={property.title} loading="eager" />
        <div className="badges">
          <span className={`badge badge-${property.listing_type.toLowerCase()}`}>
            {property.listing_type === 'RENT' ? 'For rent' : 'For sale'}
          </span>
          {!property.is_available && <span className="badge badge-off">Unavailable</span>}
        </div>
      </div>

      <div className="detail-head">
        <div>
          <h1>{property.title}</h1>
          <p className="muted location"><Icon name="pin" /> {property.locality}, {property.city.name}, {property.city.state}</p>
        </div>
        <div className="detail-price">
          <strong>{priceLabel(property)}</strong>
          <span className="muted">{rupees(property.price / property.area_sqft)} per sqft{property.listing_type === 'RENT' && ' / month'}</span>
        </div>
      </div>

      <div className="actions">
        <button className={`btn ${saved ? 'btn-saved' : 'btn-primary'}`} onClick={() => toggleFavorite(property.id)}>
          <Icon name="heart" filled={saved} /> {saved ? 'Saved' : 'Save'}
        </button>
        <button className="btn btn-ghost" onClick={() => toggleCompare(property)}>
          <Icon name="compare" /> {compare.some((p) => p.id === property.id) ? 'Added to compare' : 'Compare'}
        </button>
        <button className="btn btn-ghost" onClick={share}><Icon name="share" /> Share</button>
        {canEdit && <Link className="btn btn-ghost" to={`/properties/${property.id}/edit`}><Icon name="edit" /> Edit</Link>}
        {canEdit && <button className="btn btn-ghost danger-text" onClick={() => setConfirming(true)}><Icon name="trash" /> Delete</button>}
      </div>

      <div className="detail-layout">
        <div>
          <div className="fact-grid">
            {facts.map(([icon, label, value]) => (
              <div className="card fact" key={label}>
                <Icon name={icon} size={22} />
                <span className="muted">{label}</span>
                <strong>{value}</strong>
              </div>
            ))}
          </div>
          <section className="card panel">
            <h2>About this property</h2>
            <p className="description">{property.description || 'The owner has not added a description.'}</p>
            <p className="muted small">Listed on {shortDate(property.created_at)}</p>
          </section>
        </div>

        <div>
          <section className="card panel">
            <h2>Owner</h2>
            <div className="owner">
              <span className="avatar large">{property.owner.full_name[0]}</span>
              <strong>{property.owner.full_name}</strong>
            </div>
            {property.owner.phone ? (
              <a className="btn btn-primary block" href={`tel:${property.owner.phone}`}>
                <Icon name="phone" /> {property.owner.phone}
              </a>
            ) : (
              <Link className="btn btn-ghost block" to="/login" state={{ from: location.pathname }}>
                <Icon name="lock" /> Log in to see the phone number
              </Link>
            )}
          </section>
          {property.listing_type === 'SALE' && <EmiCalculator key={property.id} price={property.price} />}
        </div>
      </div>

      {others.length > 0 && (
        <section className="similar">
          <h2>Similar homes in {property.city.name}</h2>
          <div className="grid">{others.map((p) => <PropertyCard key={p.id} property={p} />)}</div>
        </section>
      )}

      {confirming && (
        <ConfirmDialog title="Delete this listing?" text="This cannot be undone."
          onConfirm={remove} onCancel={() => setConfirming(false)} />
      )}
    </div>
  )
}
