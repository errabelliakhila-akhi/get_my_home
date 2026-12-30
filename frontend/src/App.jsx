import { useEffect } from 'react'
import { Link, Navigate, Route, Routes, useLocation } from 'react-router-dom'
import CompareBar from './components/CompareBar.jsx'
import Navbar from './components/Navbar.jsx'
import { Empty, Spinner } from './components/States.jsx'
import { useApp } from './context/AppContext.jsx'
import AddEditProperty from './pages/AddEditProperty.jsx'
import Compare from './pages/Compare.jsx'
import Favorites from './pages/Favorites.jsx'
import Home from './pages/Home.jsx'
import Login from './pages/Login.jsx'
import MyListings from './pages/MyListings.jsx'
import PropertyDetail from './pages/PropertyDetail.jsx'
import PropertyList from './pages/PropertyList.jsx'
import Register from './pages/Register.jsx'

/** Send visitors to the login page, then bring them back. */
function Protected({ children }) {
  const { user, authReady } = useApp()
  const location = useLocation()
  if (!authReady) return <Spinner />
  return user ? children : <Navigate to="/login" replace state={{ from: location.pathname }} />
}

export default function App() {
  const { pathname } = useLocation()
  useEffect(() => { window.scrollTo(0, 0) }, [pathname])

  return (
    <>
      <Navbar />
      <main>
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/properties" element={<PropertyList />} />
          <Route path="/properties/new" element={<Protected><AddEditProperty /></Protected>} />
          <Route path="/properties/:id" element={<PropertyDetail />} />
          <Route path="/properties/:id/edit" element={<Protected><AddEditProperty /></Protected>} />
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
          <Route path="/my-listings" element={<Protected><MyListings /></Protected>} />
          <Route path="/favorites" element={<Protected><Favorites /></Protected>} />
          <Route path="/compare" element={<Compare />} />
          <Route path="*" element={
            <div className="container section">
              <Empty title="Page not found"><Link className="btn btn-primary" to="/">Go home</Link></Empty>
            </div>
          } />
        </Routes>
      </main>
      <CompareBar />
      <footer className="footer">
        <div className="container">
          <strong>Get My Home</strong>
          <span className="muted">Find a home to rent or buy. Photos from Unsplash.</span>
        </div>
      </footer>
    </>
  )
}
