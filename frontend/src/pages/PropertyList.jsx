import { useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import FilterBar from '../components/FilterBar.jsx'
import Icon from '../components/Icon.jsx'
import Pagination from '../components/Pagination.jsx'
import PropertyCard from '../components/PropertyCard.jsx'
import { CardSkeletons, Empty, ErrorState } from '../components/States.jsx'
import useFetch from '../services/useFetch.js'

export default function PropertyList() {
  const [params, setParams] = useSearchParams()
  const [view, setView] = useState(localStorage.getItem('gmh_view') || 'grid')
  const [showFilters, setShowFilters] = useState(false)
  const cities = useFetch('/cities').data || []
  const types = useFetch('/property-types').data || []

  const query = new URLSearchParams(params)
  query.set('limit', '9')
  const list = useFetch(`/properties?${query}`)

  /** Merge changes into the URL. Any filter change returns to page 1. */
  function update(changes) {
    const next = new URLSearchParams(params)
    if (!('page' in changes)) next.delete('page')
    for (const [key, value] of Object.entries(changes)) {
      if (value === '' || value == null) next.delete(key)
      else next.set(key, value)
    }
    setParams(next)
  }

  function changeView(next) {
    setView(next)
    localStorage.setItem('gmh_view', next)
  }

  const type = params.get('listing_type')
  const heading = type === 'RENT' ? 'Homes for rent' : type === 'SALE' ? 'Homes for sale' : 'All properties'

  return (
    <div className="container section">
      <div className="section-head">
        <div>
          <h1>{heading}</h1>
          <p className="muted">{list.data ? `${list.data.total} ${list.data.total === 1 ? 'result' : 'results'}` : ' '}</p>
        </div>
        <div className="toolbar">
          <button className="btn btn-ghost btn-small filter-toggle" onClick={() => setShowFilters(!showFilters)}>
            {showFilters ? 'Hide filters' : 'Filters'}
          </button>
          <select value={params.get('sort_by') || 'newest'} onChange={(e) => update({ sort_by: e.target.value })} aria-label="Sort by">
            <option value="newest">Newest first</option>
            <option value="price_asc">Price: low to high</option>
            <option value="price_desc">Price: high to low</option>
          </select>
          <div className="view-toggle">
            <button className={view === 'grid' ? 'active' : ''} onClick={() => changeView('grid')} aria-label="Grid view"><Icon name="grid" /></button>
            <button className={view === 'list' ? 'active' : ''} onClick={() => changeView('list')} aria-label="List view"><Icon name="list" /></button>
          </div>
        </div>
      </div>

      <div className="layout">
        <aside className={showFilters ? 'open' : ''}>
          <FilterBar params={params} cities={cities} types={types} onChange={update} onReset={() => setParams({})} />
        </aside>
        <div>
          {list.loading && <CardSkeletons />}
          {list.error && <ErrorState message={list.error} onRetry={list.reload} />}
          {list.data?.items.length === 0 && (
            <Empty title="No homes match your search" text="Try removing a filter or widening the price range.">
              <button className="btn btn-primary" onClick={() => setParams({})}>Clear filters</button>
            </Empty>
          )}
          {list.data && (
            <div className={view === 'list' ? 'grid list-view' : 'grid'}>
              {list.data.items.map((p) => <PropertyCard key={p.id} property={p} />)}
            </div>
          )}
          {list.data && <Pagination page={list.data.page} pages={list.data.pages} onPage={(page) => { update({ page }); window.scrollTo(0, 0) }} />}
        </div>
      </div>
    </div>
  )
}
