import { useState, useEffect, useCallback, useRef } from 'react'
import api from '../lib/api'

export function useApi(endpoint, params = {}, refreshInterval = null) {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const abortRef = useRef(null)

  const fetchData = useCallback(async () => {
    if (abortRef.current) abortRef.current.abort()
    const controller = new AbortController()
    abortRef.current = controller

    try {
      setLoading(true)
      setError(null)
      const resp = await api.get(endpoint, {
        params,
        signal: controller.signal,
      })
      setData(resp.data)
    } catch (err) {
      if (err.name !== 'CanceledError') {
        setError(err.message || 'Failed to fetch data')
      }
    } finally {
      setLoading(false)
    }
  }, [endpoint, JSON.stringify(params)])

  useEffect(() => {
    fetchData()
    let interval
    if (refreshInterval) {
      interval = setInterval(fetchData, refreshInterval)
    }
    return () => {
      if (abortRef.current) abortRef.current.abort()
      if (interval) clearInterval(interval)
    }
  }, [fetchData, refreshInterval])

  return { data, loading, error, refetch: fetchData }
}
