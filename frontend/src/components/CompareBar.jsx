import { Link, useLocation } from 'react-router-dom'
import { useApp } from '../context/AppContext.jsx'
import Photo from './Photo.jsx'

export default function CompareBar() {
  const { compare, toggleCompare, clearCompare } = useApp()
  const { pathname } = useLocation()
  if (!compare.length || pathname === '/compare') return null

  return (
    <div className="compare-bar">
      {compare.map((p) => (
        <button key={p.id} className="compare-thumb" onClick={() => toggleCompare(p)} title={`Remove ${p.title}`}>
          <Photo src={p.image_url} alt={p.title} /><span>×</span>
        </button>
      ))}
      <Link to="/compare" className="btn btn-primary btn-small">Compare ({compare.length})</Link>
      <button className="link-button" onClick={clearCompare}>Clear</button>
    </div>
  )
}
