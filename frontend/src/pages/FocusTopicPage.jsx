import { useState, useEffect } from 'react'
import { useSearchParams } from 'react-router-dom'
import { Search, Crosshair, FileText, Box, Database, Layout, Newspaper, Users } from 'lucide-react'
import api from '../lib/api'
import NewsCard from '../components/common/NewsCard'

const SECTION_CONFIG = [
  { key: 'papers', label: 'Research Papers', icon: FileText, color: '#eab308' },
  { key: 'models', label: 'Models', icon: Box, color: '#f97316' },
  { key: 'datasets', label: 'Datasets', icon: Database, color: '#06b6d4' },
  { key: 'spaces', label: 'Spaces', icon: Layout, color: '#6366f1' },
  { key: 'news', label: 'News & Discussions', icon: Newspaper, color: '#ef4444' },
  { key: 'researchers', label: 'Researchers', icon: Users, color: '#22c55e' },
]

const SUGGESTIONS = [
  "commonsense reasoning by LLM",
  "text to image generation",
  "retrieval augmented generation",
  "reinforcement learning from human feedback",
  "vision transformer",
  "graph neural network",
  "federated learning",
  "multimodal learning",
  "chain of thought prompting",
  "knowledge distillation",
]

function FocusSection({ sectionKey, label, Icon, color, data }) {
  if (!data || !data.items?.length) return null

  return (
    <section className="mb-8">
      <div className="flex items-center gap-2 mb-3">
        <span className="w-2.5 h-2.5 rounded-full" style={{ backgroundColor: color }} />
        <Icon size={18} style={{ color }} />
        <h2 className="text-sm font-semibold">{label}</h2>
        <span className="text-xs text-gray-400 dark:text-gray-500 ml-1">({data.total} found)</span>
      </div>
      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-3">
        {data.items.slice(0, 9).map((item) => (
          <NewsCard key={item.id} item={item} />
        ))}
      </div>
    </section>
  )
}

function LoadingSkeleton() {
  return (
    <div className="space-y-8 animate-pulse">
      {[1, 2, 3].map((i) => (
        <div key={i}>
          <div className="h-4 bg-gray-200 dark:bg-gray-800 rounded w-40 mb-3" />
          <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-3">
            {[1, 2, 3].map((j) => (
              <div key={j} className="h-32 bg-gray-100 dark:bg-gray-800 rounded-xl" />
            ))}
          </div>
        </div>
      ))}
    </div>
  )
}

export default function FocusTopicPage() {
  const [searchParams, setSearchParams] = useSearchParams()
  const initialTopic = searchParams.get('topic') || ''
  const [input, setInput] = useState(initialTopic)
  const [topic, setTopic] = useState(initialTopic)
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  const handleExplore = (t) => {
    const topicToUse = t || input.trim()
    if (!topicToUse || topicToUse.length < 2) return
    setInput(topicToUse)
    setTopic(topicToUse)
    setSearchParams({ topic: topicToUse })
  }

  useEffect(() => {
    if (!topic) return
    let cancelled = false
    setLoading(true)
    setError(null)
    setData(null)

    api.get('/api/focus', { params: { topic }, timeout: 60000 })
      .then((resp) => {
        if (!cancelled) setData(resp.data)
      })
      .catch((err) => {
        if (!cancelled) setError(err.message || 'Failed to fetch')
      })
      .finally(() => {
        if (!cancelled) setLoading(false)
      })

    return () => { cancelled = true }
  }, [topic])

  const totalItems = data
    ? Object.values(data.sections || {}).reduce((sum, s) => sum + (s.total || 0), 0)
    : 0

  return (
    <div>
      <div className="mb-6">
        <h1 className="text-2xl font-bold flex items-center gap-2">
          <Crosshair size={24} className="text-indigo-500" />
          Focus Topic
        </h1>
        <p className="text-sm text-gray-500 dark:text-gray-400 mt-1">
          Enter any topic to find related papers, models, datasets, news, and researchers
        </p>
      </div>

      {/* Search input */}
      <div className="mb-6">
        <form onSubmit={(e) => { e.preventDefault(); handleExplore() }} className="flex gap-3">
          <div className="relative flex-1">
            <Search size={18} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="e.g. commonsense reasoning by LLM, vision transformer, RAG..."
              className="w-full pl-10 pr-4 py-3 text-sm bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-xl outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-500/20 transition-all"
            />
          </div>
          <button
            type="submit"
            disabled={loading || !input.trim()}
            className="px-6 py-3 bg-indigo-600 text-white rounded-xl hover:bg-indigo-700 transition-colors disabled:opacity-50 font-medium text-sm flex items-center gap-2"
          >
            <Crosshair size={16} />
            {loading ? 'Exploring...' : 'Explore'}
          </button>
        </form>

        {/* Suggestion chips */}
        {!topic && (
          <div className="mt-3 flex flex-wrap gap-2">
            <span className="text-xs text-gray-400 dark:text-gray-500 py-1">Try:</span>
            {SUGGESTIONS.map((s) => (
              <button
                key={s}
                onClick={() => { setInput(s); handleExplore(s) }}
                className="text-xs px-3 py-1.5 rounded-full bg-gray-100 dark:bg-gray-800 text-gray-600 dark:text-gray-400 hover:bg-indigo-50 hover:text-indigo-600 dark:hover:bg-indigo-900/30 dark:hover:text-indigo-400 transition-colors"
              >
                {s}
              </button>
            ))}
          </div>
        )}
      </div>

      {/* Error */}
      {error && (
        <div className="p-4 rounded-lg bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 text-red-700 dark:text-red-300 text-sm mb-6">
          {error}
        </div>
      )}

      {/* Loading */}
      {loading && <LoadingSkeleton />}

      {/* Results */}
      {data && !loading && (
        <>
          <div className="mb-6 p-4 rounded-xl bg-indigo-50 dark:bg-indigo-900/20 border border-indigo-200 dark:border-indigo-800">
            <p className="text-sm font-medium text-indigo-700 dark:text-indigo-300">
              Found {totalItems} results for "{data.topic}" across {Object.values(data.sections || {}).filter(s => s.total > 0).length} categories
            </p>
          </div>

          {SECTION_CONFIG.map(({ key, label, icon: Icon, color }) => (
            <FocusSection
              key={key}
              sectionKey={key}
              label={label}
              Icon={Icon}
              color={color}
              data={data.sections?.[key]}
            />
          ))}

          {totalItems === 0 && (
            <div className="text-center py-16 text-gray-400 dark:text-gray-600">
              <p className="text-lg">No results found for "{data.topic}"</p>
              <p className="text-sm mt-1">Try a different or broader topic</p>
            </div>
          )}
        </>
      )}

      {/* Empty state */}
      {!topic && !loading && (
        <div className="text-center py-20 text-gray-400 dark:text-gray-600">
          <Crosshair size={48} className="mx-auto mb-4 opacity-30" />
          <p className="text-lg">Enter a topic to explore</p>
          <p className="text-sm mt-1">All related papers, models, datasets, and news will be fetched</p>
        </div>
      )}
    </div>
  )
}
