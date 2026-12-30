import { useState } from 'react'
import { Link } from 'react-router-dom'
import ConfirmDialog from '../components/ConfirmDialog.jsx'
import Icon from '../components/Icon.jsx'
import Pagination from '../components/Pagination.jsx'
import PropertyCard from '../components/PropertyCard.jsx'
import { CardSkeletons, Empty, ErrorState } from '../components/States.jsx'
import { useApp } from '../context/AppContext.jsx'
import api, { errorMessage } from '../services/api.js'
import useFetch from '../services/useFetch.js'

export default function MyListings() {
  const { toast } = useApp()
  const [page, setPage] = useState(1)
  const [doomed, setDoomed] = useState(null) // listing waiting for delete confirmation
  const list = useFetch(`/users/me/properties?page=${page}&limit=9`)

  async function toggleAvailable(p) {
    try {
      await api.patch(`/properties/${p.id}`, { is_available: !p.is_available })
      toast(p.is_available ? 'Marked as unavailable' : 'Marked as available')
      list.reload()
    } catch (e) {
      toast(errorMessage(e), 'error')
    }
  }

  async function remove() {
    try {
      await api.delete(`/properties/${doomed.id}`)
      toast('Listing deleted')
      // step back if this was the only item on the page
      if (list.data.items.length === 1 && page > 1) setPage(page - 1)
      else list.reload()
    } catch (e) {
      toast(errorMessage(e), 'error')
    }
    setDoomed(null)
  }

  return (
    <div className="container section">
      <div className="section-head">
        <h1>My listings</h1>
        <Link to="/properties/new" className="btn btn-primary"><Icon name="plus" /> Add property</Link>
      </div>
      {list.loading && <CardSkeletons count={3} />}
      {list.error && <ErrorState message={list.error} onRetry={list.reload} />}
      {list.data?.total === 0 && (
        <Empty title="You have no listings yet" text="Add your first property to reach renters and buyers.">
          <Link to="/properties/new" className="btn btn-primary">List a property</Link>
        </Empty>
      )}
      {list.data && (
        <div className="grid">
          {list.data.items.map((p) => (
            <PropertyCard key={p.id} property={p}>
              <div className="owner-actions">
                <Link className="btn btn-ghost btn-small" to={`/properties/${p.id}/edit`}><Icon name="edit" size={15} /> Edit</Link>
                <button className="btn btn-ghost btn-small" onClick={() => toggleAvailable(p)}>
                  {p.is_available ? 'Mark unavailable' : 'Mark available'}
                </button>
                <button className="btn btn-ghost btn-small danger-text" onClick={() => setDoomed(p)} aria-label={`Delete ${p.title}`}>
                  <Icon name="trash" size={15} />
                </button>
              </div>
            </PropertyCard>
          ))}
        </div>
      )}
      {list.data && <Pagination page={list.data.page} pages={list.data.pages} onPage={setPage} />}
      {doomed && (
        <ConfirmDialog title="Delete this listing?" text={`"${doomed.title}" will be removed permanently.`}
          onConfirm={remove} onCancel={() => setDoomed(null)} />
      )}
    </div>
  )
}
