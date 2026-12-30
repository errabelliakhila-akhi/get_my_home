import { Link } from 'react-router-dom'
import PropertyCard from '../components/PropertyCard.jsx'
import { CardSkeletons, Empty, ErrorState } from '../components/States.jsx'
import { useApp } from '../context/AppContext.jsx'
import useFetch from '../services/useFetch.js'

export default function Favorites() {
  const { favoriteIds } = useApp()
  const list = useFetch('/favorites')
  // hide cards as soon as they are un-saved
  const items = list.data?.filter((p) => favoriteIds.has(p.id)) || []

  return (
    <div className="container section">
      <h1>Favorites</h1>
      <p className="muted">Homes you have saved.</p>
      {list.loading && <CardSkeletons count={3} />}
      {list.error && <ErrorState message={list.error} onRetry={list.reload} />}
      {list.data && items.length === 0 && (
        <Empty title="Nothing saved yet" text="Tap the heart on any home to keep it here.">
          <Link to="/properties" className="btn btn-primary">Browse homes</Link>
        </Empty>
      )}
      <div className="grid">{items.map((p) => <PropertyCard key={p.id} property={p} />)}</div>
    </div>
  )
}
