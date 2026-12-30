// Global state: logged-in user, favorites, compare list, theme and toast messages.
import { createContext, useCallback, useContext, useEffect, useState } from 'react'
import { useLocation, useNavigate } from 'react-router-dom'
import api, { TOKEN_KEY, errorMessage } from '../services/api.js'
import { read, write } from '../services/storage.js'

const AppContext = createContext(null)
export const useApp = () => useContext(AppContext)

export function AppProvider({ children }) {
  const navigate = useNavigate()
  const location = useLocation()
  const [user, setUser] = useState(null)
  const [authReady, setAuthReady] = useState(!localStorage.getItem(TOKEN_KEY))
  const [favoriteIds, setFavoriteIds] = useState(new Set())
  const [compare, setCompare] = useState(() => read('gmh_compare', []))
  const [theme, setTheme] = useState(document.documentElement.dataset.theme)
  const [toasts, setToasts] = useState([])

  const toast = useCallback((message, type = 'success') => {
    const id = Date.now() + Math.random()
    setToasts((list) => [...list, { id, message, type }])
    setTimeout(() => setToasts((list) => list.filter((t) => t.id !== id)), 3500)
  }, [])

  const logout = useCallback(() => {
    localStorage.removeItem(TOKEN_KEY)
    setUser(null)
    setFavoriteIds(new Set())
  }, [])

  // Restore the session after a page refresh
  useEffect(() => {
    if (!localStorage.getItem(TOKEN_KEY)) return
    api.get('/auth/me').then((r) => setUser(r.data)).catch(() => {}).finally(() => setAuthReady(true))
  }, [])

  useEffect(() => {
    window.addEventListener('gmh:logout', logout)
    return () => window.removeEventListener('gmh:logout', logout)
  }, [logout])

  useEffect(() => {
    if (!user) return
    api.get('/favorites').then((r) => setFavoriteIds(new Set(r.data.map((p) => p.id)))).catch(() => {})
  }, [user])

  async function login(email, password) {
    const { data } = await api.post('/auth/login', { email, password })
    localStorage.setItem(TOKEN_KEY, data.access_token)
    setUser(data.user)
    return data.user
  }

  async function toggleFavorite(propertyId) {
    if (!user) {
      toast('Log in to save homes', 'info')
      navigate('/login', { state: { from: location.pathname + location.search } })
      return
    }
    const saved = favoriteIds.has(propertyId)
    try {
      await api[saved ? 'delete' : 'post'](`/favorites/${propertyId}`)
      setFavoriteIds((ids) => {
        const next = new Set(ids)
        if (saved) next.delete(propertyId)
        else next.add(propertyId)
        return next
      })
      toast(saved ? 'Removed from favorites' : 'Saved to favorites')
    } catch (error) {
      toast(errorMessage(error), 'error')
    }
  }

  function saveCompare(list) {
    setCompare(list)
    write('gmh_compare', list)
  }

  function toggleCompare(property) {
    if (compare.some((p) => p.id === property.id)) saveCompare(compare.filter((p) => p.id !== property.id))
    else if (compare.length >= 3) toast('You can compare up to 3 homes', 'info')
    else saveCompare([...compare, property])
  }

  function toggleTheme() {
    const next = theme === 'dark' ? 'light' : 'dark'
    document.documentElement.dataset.theme = next
    localStorage.setItem('gmh_theme', next)
    setTheme(next)
  }

  const value = {
    user, authReady, login, logout, favoriteIds, toggleFavorite,
    compare, toggleCompare, clearCompare: () => saveCompare([]),
    theme, toggleTheme, toast,
  }

  return (
    <AppContext.Provider value={value}>
      {children}
      <div className="toasts" role="status">
        {toasts.map((t) => (
          <div key={t.id} className={`toast toast-${t.type}`}>{t.message}</div>
        ))}
      </div>
    </AppContext.Provider>
  )
}
