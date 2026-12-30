import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import Icon from '../components/Icon.jsx'
import Photo from '../components/Photo.jsx'
import PropertyCard from '../components/PropertyCard.jsx'
import { CardSkeletons, Empty, ErrorState } from '../components/States.jsx'
import { priceLabel } from '../services/format.js'
import { read } from '../services/storage.js'
import useFetch from '../services/useFetch.js'

export default function Home() {
  const navigate = useNavigate()
  const [mode, setMode] = useState('SALE')
  const [cityId, setCityId] = useState('')
  const [q, setQ] = useState('')
  const latest = useFetch('/properties?limit=6&sort_by=newest')
  const cities = useFetch('/cities').data || []
  const types = useFetch('/property-types').data || []
  const recent = read('gmh_recent', [])

  function search(event) {
    event.preventDefault()
    const params = new URLSearchParams({ listing_type: mode })
    if (cityId) params.set('city_id', cityId)
    if (q.trim()) params.set('q', q.trim())
    navigate(`/properties?${params}`)
  }

  return (
    <>
      <section className="hero">
        <div className="container hero-content">
          <span className="eyebrow">Rent · Buy · List</span>
          <h1>Find a place you'll<br />love to call <em>home</em></h1>
          <p>Search homes across India and contact owners directly.</p>

          <form className="search-panel" onSubmit={search}>
            <div className="segmented">
              <button type="button" className={mode === 'SALE' ? 'active' : ''} onClick={() => setMode('SALE')}>Buy</button>
              <button type="button" className={mode === 'RENT' ? 'active' : ''} onClick={() => setMode('RENT')}>Rent</button>
            </div>
            <div className="search-row">
              <select value={cityId} onChange={(e) => setCityId(e.target.value)} aria-label="City">
                <option value="">All cities</option>
                {cities.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
              </select>
              <input type="search" value={q} maxLength={100} onChange={(e) => setQ(e.target.value)}
                placeholder="Search by locality or title" aria-label="Search by locality or title" />
              <button className="btn btn-primary" type="submit"><Icon name="search" /> Search</button>
            </div>
          </form>

          <div className="hero-stats">
            <div><strong>{latest.data?.total ?? '–'}</strong><span>Listings</span></div>
            <div><strong>{cities.length || '–'}</strong><span>Cities</span></div>
            <div><strong>{types.length || '–'}</strong><span>Property types</span></div>
          </div>
        </div>
      </section>

      {cities.length > 0 && (
        <section className="container section">
          <h2>Explore by city</h2>
          <div className="city-row">
            {cities.map((c) => (
              <Link key={c.id} className="city-tile" to={`/properties?city_id=${c.id}`}>
                <span className="city-letter">{c.name[0]}</span>
                <strong>{c.name}</strong>
                <span className="muted">{c.state}</span>
              </Link>
            ))}
          </div>
        </section>
      )}

      <section className="container section">
        <div className="section-head">
          <h2>Latest listings</h2>
          <Link to="/properties" className="more">View all <Icon name="arrow" size={16} /></Link>
        </div>
        {latest.loading && <CardSkeletons />}
        {latest.error && <ErrorState message={latest.error} onRetry={latest.reload} />}
        {latest.data?.total === 0 && <Empty title="No homes yet" text="Be the first to list a property." />}
        {latest.data && <div className="grid">{latest.data.items.map((p) => <PropertyCard key={p.id} property={p} />)}</div>}
      </section>

      {recent.length > 0 && (
        <section className="container section">
          <h2>Recently viewed</h2>
          <div className="recent-row">
            {recent.map((p) => (
              <Link key={p.id} to={`/properties/${p.id}`} className="recent card">
                <Photo src={p.image_url} alt="" />
                <span><strong>{p.title}</strong><span className="muted">{priceLabel(p)}</span></span>
              </Link>
            ))}
          </div>
        </section>
      )}

      <section className="container section">
        <div className="cta">
          <div>
            <h2>Have a property to rent or sell?</h2>
            <p>List it in a couple of minutes. Interested people call you directly.</p>
          </div>
          <Link to="/properties/new" className="btn btn-light">List your property</Link>
        </div>
      </section>
    </>
  )
}
