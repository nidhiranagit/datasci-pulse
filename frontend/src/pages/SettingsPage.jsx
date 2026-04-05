import { useState, useEffect, useCallback } from 'react'
import { Power, Plus, Trash2, Rss, Globe, RefreshCw } from 'lucide-react'
import api from '../lib/api'

function SourceCard({ source, onToggle, onDelete }) {
  const [toggling, setToggling] = useState(false)

  const handleToggle = async () => {
    setToggling(true)
    await onToggle(source.id, !source.enabled)
    setToggling(false)
  }

  return (
    <div className={`rounded-xl border p-4 transition-all ${
      source.enabled
        ? 'bg-white dark:bg-gray-900 border-gray-200 dark:border-gray-800'
        : 'bg-gray-50 dark:bg-gray-950 border-gray-100 dark:border-gray-900 opacity-60'
    }`}>
      <div className="flex items-start justify-between gap-3">
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 mb-1">
            {source.type === 'rss' ? (
              <Rss size={16} className="text-orange-500 shrink-0" />
            ) : (
              <Globe size={16} className="text-blue-500 shrink-0" />
            )}
            <h3 className="font-semibold text-sm truncate">{source.name}</h3>
            {source.builtin && (
              <span className="text-[10px] px-1.5 py-0.5 rounded bg-indigo-100 dark:bg-indigo-900/30 text-indigo-600 dark:text-indigo-400 shrink-0">
                Built-in
              </span>
            )}
            {!source.builtin && (
              <span className="text-[10px] px-1.5 py-0.5 rounded bg-emerald-100 dark:bg-emerald-900/30 text-emerald-600 dark:text-emerald-400 shrink-0">
                Custom
              </span>
            )}
          </div>
          <p className="text-xs text-gray-500 dark:text-gray-400 mb-2">{source.description}</p>
          <div className="flex items-center gap-1.5 flex-wrap">
            {source.categories?.map((cat) => (
              <span key={cat} className="text-[10px] px-1.5 py-0.5 rounded bg-gray-100 dark:bg-gray-800 text-gray-500 dark:text-gray-400">
                {cat}
              </span>
            ))}
          </div>
          {source.config?.feeds && (
            <div className="mt-2 text-[10px] text-gray-400 dark:text-gray-500 truncate">
              {source.config.feeds.join(', ')}
            </div>
          )}
        </div>
        <div className="flex items-center gap-2 shrink-0">
          {!source.builtin && (
            <button
              onClick={() => onDelete(source.id)}
              className="p-1.5 rounded-lg hover:bg-red-50 dark:hover:bg-red-900/20 text-gray-400 hover:text-red-500 transition-colors"
              title="Remove source"
            >
              <Trash2 size={14} />
            </button>
          )}
          <button
            onClick={handleToggle}
            disabled={toggling}
            className={`relative w-11 h-6 rounded-full transition-colors ${
              source.enabled
                ? 'bg-indigo-600'
                : 'bg-gray-300 dark:bg-gray-700'
            } ${toggling ? 'opacity-50' : ''}`}
            title={source.enabled ? 'Disable' : 'Enable'}
          >
            <span className={`absolute top-0.5 w-5 h-5 rounded-full bg-white shadow transition-transform ${
              source.enabled ? 'left-[22px]' : 'left-0.5'
            }`} />
          </button>
        </div>
      </div>
    </div>
  )
}

function AddSourceForm({ onAdd }) {
  const [name, setName] = useState('')
  const [url, setUrl] = useState('')
  const [adding, setAdding] = useState(false)
  const [error, setError] = useState('')

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!name.trim() || !url.trim()) {
      setError('Name and URL are required')
      return
    }
    if (!url.startsWith('http')) {
      setError('URL must start with http:// or https://')
      return
    }
    setAdding(true)
    setError('')
    try {
      await onAdd(name.trim(), url.trim())
      setName('')
      setUrl('')
    } catch (err) {
      setError(err.message || 'Failed to add source')
    }
    setAdding(false)
  }

  return (
    <form onSubmit={handleSubmit} className="bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-800 p-4">
      <h3 className="text-sm font-semibold mb-3 flex items-center gap-2">
        <Plus size={16} className="text-indigo-500" />
        Add Custom RSS Feed
      </h3>
      <div className="flex gap-3 flex-col sm:flex-row">
        <input
          type="text"
          value={name}
          onChange={(e) => setName(e.target.value)}
          placeholder="Source name (e.g. My Blog)"
          className="flex-1 text-sm px-3 py-2 bg-gray-50 dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-lg outline-none focus:border-indigo-500 transition-colors"
        />
        <input
          type="text"
          value={url}
          onChange={(e) => setUrl(e.target.value)}
          placeholder="RSS feed URL (e.g. https://blog.example.com/feed)"
          className="flex-[2] text-sm px-3 py-2 bg-gray-50 dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-lg outline-none focus:border-indigo-500 transition-colors"
        />
        <button
          type="submit"
          disabled={adding}
          className="px-4 py-2 text-sm bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 transition-colors disabled:opacity-50 whitespace-nowrap"
        >
          {adding ? 'Adding...' : 'Add Feed'}
        </button>
      </div>
      {error && <p className="text-xs text-red-500 mt-2">{error}</p>}
    </form>
  )
}

export default function SettingsPage() {
  const [sources, setSources] = useState([])
  const [loading, setLoading] = useState(true)

  const fetchSources = useCallback(async () => {
    try {
      const resp = await api.get('/api/settings/sources')
      setSources(resp.data.sources || [])
    } catch (err) {
      console.error('Failed to load sources:', err)
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    fetchSources()
  }, [fetchSources])

  const handleToggle = async (sourceId, enabled) => {
    try {
      await api.put(`/api/settings/sources/${sourceId}`, { enabled })
      setSources(prev =>
        prev.map(s => s.id === sourceId ? { ...s, enabled } : s)
      )
    } catch (err) {
      console.error('Failed to toggle source:', err)
    }
  }

  const handleAdd = async (name, url) => {
    const resp = await api.post('/api/settings/sources', { name, url })
    setSources(prev => [...prev, resp.data])
  }

  const handleDelete = async (sourceId) => {
    try {
      await api.delete(`/api/settings/sources/${sourceId}`)
      setSources(prev => prev.filter(s => s.id !== sourceId))
    } catch (err) {
      console.error('Failed to delete source:', err)
    }
  }

  const enabledCount = sources.filter(s => s.enabled).length

  if (loading) {
    return (
      <div className="flex items-center justify-center py-16">
        <div className="w-8 h-8 border-3 border-indigo-200 dark:border-indigo-800 border-t-indigo-600 dark:border-t-indigo-400 rounded-full animate-spin" />
      </div>
    )
  }

  return (
    <div>
      <div className="mb-6">
        <h1 className="text-2xl font-bold">Settings</h1>
        <p className="text-sm text-gray-500 dark:text-gray-400 mt-1">
          Manage your data sources. {enabledCount} of {sources.length} sources enabled.
        </p>
      </div>

      <div className="space-y-6">
        <AddSourceForm onAdd={handleAdd} />

        <div>
          <h2 className="text-sm font-semibold mb-3 text-gray-600 dark:text-gray-300 uppercase tracking-wider">
            Data Sources
          </h2>
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-3">
            {sources.map((source) => (
              <SourceCard
                key={source.id}
                source={source}
                onToggle={handleToggle}
                onDelete={handleDelete}
              />
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}
