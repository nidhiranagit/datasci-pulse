import { useState, useEffect, useRef } from 'react'
import api from '../lib/api'

export function useSearch(debounceMs = 300) {
  const [query, setQuery] = useState('')
  const [results, setResults] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const timeoutRef = useRef(null)

  useEffect(() => {
    if (timeoutRef.current) clearTimeout(timeoutRef.current)

    if (!query || query.length < 2) {
      setResults(null)
      setLoading(false)
      return
    }

    setLoading(true)
    timeoutRef.current = setTimeout(async () => {
      try {
        const resp = await api.get('/api/search', { params: { q: query, limit: 30 } })
        setResults(resp.data)
        setError(null)
      } catch (err) {
        setError(err.message)
      } finally {
        setLoading(false)
      }
    }, debounceMs)

    return () => {
      if (timeoutRef.current) clearTimeout(timeoutRef.current)
    }
  }, [query, debounceMs])

  return { query, setQuery, results, loading, error }
}
