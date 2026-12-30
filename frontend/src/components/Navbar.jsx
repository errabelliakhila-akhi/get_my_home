import { useEffect, useState } from 'react'
import { Link, NavLink, useLocation, useNavigate } from 'react-router-dom'
import { useApp } from '../context/AppContext.jsx'
import Icon from './Icon.jsx'

export default function Navbar() {
  const { user, logout, theme, toggleTheme, favoriteIds, toast } = useApp()
  const [open, setOpen] = useState(false)
  const location = useLocation()
  const navigate = useNavigate()
  const type = new URLSearchParams(location.search).get('listing_type')

  useEffect(() => setOpen(false), [location])

  const browse = (value, label) => (
    <Link to={`/properties?listing_type=${value}`}
      className={location.pathname === '/properties' && type === value ? 'active' : ''}>
      {label}
    </Link>
  )

  return (
    <header className="navbar">
      <div className="container nav-inner">
        <Link to="/" className="brand">
          <span className="brand-mark"><Icon name="home" /></span>
          Get My Home
        </Link>

        <nav className={`nav-links ${open ? 'open' : ''}`}>
          {browse('SALE', 'Buy')}
          {browse('RENT', 'Rent')}
          {user && <NavLink to="/my-listings">My listings</NavLink>}
          {user && (
            <NavLink to="/favorites">
              Favorites{favoriteIds.size > 0 && <span className="count">{favoriteIds.size}</span>}
            </NavLink>
          )}
          {!user && <NavLink to="/login">Log in</NavLink>}
          {!user && <NavLink to="/register">Sign up</NavLink>}
          {user && (
            <button className="link-button" onClick={() => { logout(); toast('Logged out'); navigate('/') }}>
              Log out
            </button>
          )}
        </nav>

        <div className="nav-actions">
          <button className="icon-button" onClick={toggleTheme} aria-label="Switch light or dark theme">
            <Icon name={theme === 'dark' ? 'sun' : 'moon'} />
          </button>
          <Link to="/properties/new" className="btn btn-primary btn-small">
            <Icon name="plus" size={16} /> <span className="hide-mobile">List property</span>
          </Link>
          {user && <span className="avatar hide-mobile" title={user.full_name}>{user.full_name[0]}</span>}
          <button className="icon-button menu-button" onClick={() => setOpen(!open)} aria-label="Menu" aria-expanded={open}>
            <Icon name={open ? 'close' : 'menu'} />
          </button>
        </div>
      </div>
    </header>
  )
}
