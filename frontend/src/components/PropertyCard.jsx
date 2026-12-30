import { Link } from 'react-router-dom'
import { useApp } from '../context/AppContext.jsx'
import { bedLabel, priceLabel, titleCase } from '../services/format.js'
import Icon from './Icon.jsx'
import Photo from './Photo.jsx'

export default function PropertyCard({ property: p, children }) {
  const { favoriteIds, toggleFavorite, compare, toggleCompare } = useApp()
  const saved = favoriteIds.has(p.id)
  const comparing = compare.some((c) => c.id === p.id)

  return (
    <article className="card property-card">
      <div className="card-media">
        <Link to={`/properties/${p.id}`} tabIndex={-1}>
          <Photo src={p.image_url} alt={p.title} />
        </Link>
        <div className="badges">
          <span className={`badge badge-${p.listing_type.toLowerCase()}`}>
            {p.listing_type === 'RENT' ? 'For rent' : 'For sale'}
          </span>
          {!p.is_available && <span className="badge badge-off">Unavailable</span>}
        </div>
        <button className={`fav-button ${saved ? 'on' : ''}`} onClick={() => toggleFavorite(p.id)}
          aria-pressed={saved} aria-label={saved ? 'Remove from favorites' : 'Save to favorites'}>
          <Icon name="heart" filled={saved} />
        </button>
        <span className="price-tag">{priceLabel(p)}</span>
      </div>

      <div className="card-body">
        <h3><Link to={`/properties/${p.id}`}>{p.title}</Link></h3>
        <p className="muted location"><Icon name="pin" size={15} /> {p.locality}, {p.city.name}</p>
        <ul className="facts">
          <li><Icon name="bed" size={16} /> {bedLabel(p.bedrooms)}</li>
          <li><Icon name="area" size={16} /> {p.area_sqft.toLocaleString('en-IN')} sqft</li>
          <li><Icon name="sofa" size={16} /> {titleCase(p.furnishing)}</li>
        </ul>
        <div className="card-footer">
          <span className="chip">{p.property_type.name}</span>
          <button className={`link-button compare-link ${comparing ? 'on' : ''}`} onClick={() => toggleCompare(p)}>
            <Icon name="compare" size={15} /> {comparing ? 'Added' : 'Compare'}
          </button>
        </div>
        {children}
      </div>
    </article>
  )
}
