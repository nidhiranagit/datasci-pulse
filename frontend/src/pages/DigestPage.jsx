import { useState, useEffect } from 'react'
import { BookOpen, ExternalLink, FileDown } from 'lucide-react'
import api from '../lib/api'

function Section({ title, items }) {
  if (!items?.length) return null
  return (
    <div className="mb-6">
      <h2 className="text-xs font-semibold uppercase tracking-wider text-gray-400 dark:text-gray-500 mb-2">{title}</h2>
      <div className="space-y-1">
        {items.map((item, i) => (
          <a
            key={i}
            href={item.url}
            target="_blank"
            rel="noopener noreferrer"
            className="flex items-baseline gap-2 py-1.5 group"
          >
            <span className="text-[11px] text-gray-300 dark:text-gray-600 w-4 shrink-0">{i + 1}.</span>
            <span className="text-sm group-hover:text-indigo-500 transition-colors flex-1">{item.title}</span>
            <span className="text-[10px] text-gray-400 dark:text-gray-500 shrink-0">{item.source}</span>
            {item.score != null && item.score > 0 && (
              <span className="text-[10px] text-gray-400 dark:text-gray-500 shrink-0">+{item.score >= 1000 ? `${(item.score/1000).toFixed(1)}k` : item.score}</span>
            )}
          </a>
        ))}
      </div>
    </div>
  )
}

export default function DigestPage() {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    setLoading(true)
    api.get('/api/digest')
      .then((resp) => setData(resp.data))
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false))
  }, [])

  if (loading) {
    return (
      <div className="flex items-center justify-center py-20">
        <div className="w-6 h-6 border-2 border-indigo-200 dark:border-indigo-800 border-t-indigo-600 rounded-full animate-spin" />
      </div>
    )
  }

  if (error) return <div className="text-center py-16 text-red-500 text-sm">{error}</div>
  if (!data) return null

  const { sections, trending_keywords, category_stats, total_items } = data

  return (
    <div className="max-w-3xl">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-xl font-bold flex items-center gap-2">
            <BookOpen size={20} className="text-amber-500" />
            Daily Digest
          </h1>
          <p className="text-xs text-gray-400 dark:text-gray-500 mt-1">
            {total_items} items from {Object.keys(sections?.news?.sources || {}).length} sources
          </p>
        </div>
        <a
          href={`${import.meta.env.VITE_API_URL || 'http://localhost:8000'}/api/report`}
          target="_blank"
          rel="noopener noreferrer"
          className="flex items-center gap-1.5 px-3 py-1.5 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 transition-colors text-xs font-medium"
        >
          <FileDown size={13} />
          Full Report
        </a>
      </div>

      {/* Quick stats line */}
      <div className="flex gap-4 text-xs text-gray-500 dark:text-gray-400 mb-6 pb-4 border-b border-gray-200 dark:border-gray-800">
        <span><strong className="text-gray-700 dark:text-gray-200">{category_stats?.["Latest News"] || 0}</strong> news</span>
        <span><strong className="text-gray-700 dark:text-gray-200">{category_stats?.["Research Papers"] || 0}</strong> papers</span>
        <span><strong className="text-gray-700 dark:text-gray-200">{category_stats?.["New Models"] || 0}</strong> models</span>
        <span><strong className="text-gray-700 dark:text-gray-200">{category_stats?.["Library Releases"] || 0}</strong> releases</span>
      </div>

      {/* Trending keywords - simple inline */}
      {trending_keywords?.length > 0 && (
        <div className="flex items-center gap-2 flex-wrap mb-6 pb-4 border-b border-gray-200 dark:border-gray-800">
          <span className="text-[10px] uppercase tracking-wider text-gray-400 dark:text-gray-500 font-semibold">Trending:</span>
          {trending_keywords.slice(0, 10).map((kw) => (
            <span key={kw.word} className="text-xs px-2 py-0.5 rounded-full bg-gray-100 dark:bg-gray-800 text-gray-600 dark:text-gray-400">
              {kw.word}
            </span>
          ))}
        </div>
      )}

      <Section title="Top Stories" items={sections?.news?.writeups} />
      <Section title="Research Papers" items={sections?.papers?.writeups} />
      <Section title="Models" items={sections?.models?.writeups} />
      <Section title="Library Updates" items={sections?.releases?.writeups} />

      {sections?.researchers?.top?.length > 0 && (
        <div className="mb-6">
          <h2 className="text-xs font-semibold uppercase tracking-wider text-gray-400 dark:text-gray-500 mb-2">Researchers</h2>
          <div className="space-y-1">
            {sections.researchers.top.map((r, i) => (
              <a key={i} href={r.url} target="_blank" rel="noopener noreferrer" className="flex items-baseline gap-2 py-1.5 group">
                <span className="text-[11px] text-gray-300 dark:text-gray-600 w-4 shrink-0">{i + 1}.</span>
                <span className="text-sm group-hover:text-indigo-500 transition-colors">{r.title}</span>
                <span className="text-[10px] text-gray-400 dark:text-gray-500 flex-1 truncate">{r.summary}</span>
              </a>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
