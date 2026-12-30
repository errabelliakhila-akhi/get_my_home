import { Link } from 'react-router-dom'
import Photo from '../components/Photo.jsx'
import { Empty } from '../components/States.jsx'
import { useApp } from '../context/AppContext.jsx'
import { bedLabel, priceLabel, rupees, titleCase } from '../services/format.js'

const ROWS = [
  ['Price', priceLabel],
  ['Price per sqft', (p) => rupees(p.price / p.area_sqft)],
  ['Listing', (p) => (p.listing_type === 'RENT' ? 'For rent' : 'For sale')],
  ['Type', (p) => p.property_type.name],
  ['Bedrooms', (p) => bedLabel(p.bedrooms)],
  ['Area', (p) => `${p.area_sqft.toLocaleString('en-IN')} sqft`],
  ['Furnishing', (p) => titleCase(p.furnishing)],
  ['Location', (p) => `${p.locality}, ${p.city.name}`],
]

export default function Compare() {
  const { compare, toggleCompare } = useApp()

  return (
    <div className="container section">
      <h1>Compare homes</h1>
      {compare.length === 0 ? (
        <Empty title="Nothing to compare" text="Use the Compare button on up to 3 homes.">
          <Link to="/properties" className="btn btn-primary">Browse homes</Link>
        </Empty>
      ) : (
        <div className="card table-wrap">
          <table>
            <thead>
              <tr>
                <th />
                {compare.map((p) => (
                  <th key={p.id}>
                    <Photo src={p.image_url} alt="" />
                    <Link to={`/properties/${p.id}`}>{p.title}</Link>
                    <button className="link-button" onClick={() => toggleCompare(p)}>Remove</button>
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {ROWS.map(([label, value]) => (
                <tr key={label}>
                  <th scope="row">{label}</th>
                  {compare.map((p) => <td key={p.id}>{value(p)}</td>)}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}
