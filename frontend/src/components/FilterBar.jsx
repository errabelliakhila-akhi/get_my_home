import { useEffect, useState } from 'react'
import Icon from './Icon.jsx'

/** Filters live in the URL, so a search can be bookmarked and shared. */
export default function FilterBar({ params, cities, types, onChange, onReset }) {
  const value = (key) => params.get(key) || ''
  const [text, setText] = useState({ q: '', min_price: '', max_price: '' })

  useEffect(() => {
    setText({ q: value('q'), min_price: value('min_price'), max_price: value('max_price') })
  }, [params])

  const typing = (key) => ({
    value: text[key],
    onChange: (e) => setText({ ...text, [key]: e.target.value }),
  })

  return (
    <form className="filters card" onSubmit={(e) => { e.preventDefault(); onChange(text) }}>
      <div className="segmented" role="group" aria-label="Listing type">
        {[['', 'All'], ['SALE', 'Buy'], ['RENT', 'Rent']].map(([key, label]) => (
          <button type="button" key={label} className={value('listing_type') === key ? 'active' : ''}
            onClick={() => onChange({ ...text, listing_type: key })}>{label}</button>
        ))}
      </div>

      <label>Title or locality
        <input type="search" placeholder="e.g. Indiranagar" maxLength={100} {...typing('q')} />
      </label>
      <label>City
        <select value={value('city_id')} onChange={(e) => onChange({ ...text, city_id: e.target.value })}>
          <option value="">All cities</option>
          {cities.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
        </select>
      </label>
      <label>Property type
        <select value={value('property_type_id')} onChange={(e) => onChange({ ...text, property_type_id: e.target.value })}>
          <option value="">All types</option>
          {types.map((t) => <option key={t.id} value={t.id}>{t.name}</option>)}
        </select>
      </label>
      <label>Bedrooms
        <select value={value('bedrooms')} onChange={(e) => onChange({ ...text, bedrooms: e.target.value })}>
          <option value="">Any</option>
          {[1, 2, 3, 4, 5].map((n) => <option key={n} value={n}>{n} BHK</option>)}
        </select>
      </label>
      <div className="row">
        <label>Min price (₹)<input type="number" min="0" placeholder="0" {...typing('min_price')} /></label>
        <label>Max price (₹)<input type="number" min="0" placeholder="Any" {...typing('max_price')} /></label>
      </div>

      <button className="btn btn-primary" type="submit"><Icon name="search" size={16} /> Search</button>
      <button className="btn btn-ghost" type="button" onClick={onReset}>Clear filters</button>
    </form>
  )
}
