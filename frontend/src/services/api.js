// Axios instance used by every page. It adds the JWT to each request.
import axios from 'axios'

export const TOKEN_KEY = 'gmh_token'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1',
  timeout: 15000,
})

api.interceptors.request.use((config) => {
  const token = localStorage.getItem(TOKEN_KEY)
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

api.interceptors.response.use(
  (response) => response,
  (error) => {
    // An expired token on a protected call logs the user out
    if (error.response?.status === 401 && !error.config.url.startsWith('/auth/login')) {
      window.dispatchEvent(new Event('gmh:logout'))
    }
    return Promise.reject(error)
  },
)

/** A readable message from the API's error format. */
export function errorMessage(error) {
  return error.response?.data?.error?.message || 'Cannot reach the server. Is the backend running?'
}

/** { fieldName: message } for showing errors under form inputs. */
export function fieldErrors(error) {
  const details = error.response?.data?.error?.details || []
  return Object.fromEntries(details.map((d) => [d.field, d.message]))
}

export default api
