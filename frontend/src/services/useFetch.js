import { useCallback, useEffect, useState } from 'react'
import api, { errorMessage } from './api.js'

/** GET a URL and track loading and error states. Pass null to skip. */
export default function useFetch(url) {
  const [state, setState] = useState({ url: null, data: null, error: '', status: 0 })
  const [attempt, setAttempt] = useState(0)

  useEffect(() => {
    if (!url) return
    let active = true // ignore answers that arrive after the URL changed
    setState((s) => ({ ...s, error: '' }))
    api.get(url)
      .then((r) => active && setState({ url, data: r.data, error: '', status: 200 }))
      .catch((e) => active && setState({ url, data: null, error: errorMessage(e), status: e.response?.status || 0 }))
    return () => { active = false }
  }, [url, attempt])

  const reload = useCallback(() => setAttempt((n) => n + 1), [])
  const loading = Boolean(url) && state.url !== url
  return {
    data: loading ? null : state.data,
    error: loading ? '' : state.error,
    status: state.status,
    loading,
    reload,
  }
}
