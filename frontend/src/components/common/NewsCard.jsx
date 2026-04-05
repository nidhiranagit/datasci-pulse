import { ExternalLink, MessageSquare, ArrowUp, Download, Clock } from 'lucide-react'
import SourceBadge from './SourceBadge'

function timeAgo(dateStr) {
  if (!dateStr) return ''
  const diff = Date.now() - new Date(dateStr).getTime()
  const mins = Math.floor(diff / 60000)
  if (mins < 60) return `${mins}m ago`
  const hrs = Math.floor(mins / 60)
  if (hrs < 24) return `${hrs}h ago`
  const days = Math.floor(hrs / 24)
  if (days < 30) return `${days}d ago`
  return `${Math.floor(days / 30)}mo ago`
}

export default function NewsCard({ item }) {
  const { title, url, source, source_display, published_at, summary, tags, author, score, extra } = item

  return (
    <a
      href={url}
      target="_blank"
      rel="noopener noreferrer"
      className="group block bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-800 p-4 hover:shadow-lg hover:-translate-y-0.5 transition-all duration-200 hover:border-indigo-300 dark:hover:border-indigo-700"
    >
      <div className="flex items-start justify-between gap-2 mb-2">
        <SourceBadge source={source} sourceDisplay={source_display} />
        <div className="flex items-center gap-1 text-xs text-gray-400 dark:text-gray-500 shrink-0">
          <Clock size={12} />
          <span>{timeAgo(published_at)}</span>
        </div>
      </div>

      <h3 className="text-sm font-semibold leading-snug mb-1.5 group-hover:text-indigo-600 dark:group-hover:text-indigo-400 line-clamp-2">
        {title}
        <ExternalLink size={12} className="inline ml-1 opacity-0 group-hover:opacity-100 transition-opacity" />
      </h3>

      {summary && (
        <p className="text-xs text-gray-500 dark:text-gray-400 line-clamp-2 mb-2">{summary}</p>
      )}

      <div className="flex items-center justify-between mt-auto">
        <div className="flex items-center gap-2 flex-wrap">
          {tags?.slice(0, 3).map((tag, i) => {
            const label = typeof tag === 'string' ? tag : (tag?.name || tag?.term || String(tag))
            return (
              <span key={i} className="text-[10px] px-1.5 py-0.5 rounded bg-gray-100 dark:bg-gray-800 text-gray-500 dark:text-gray-400">
                {label}
              </span>
            )
          })}
        </div>
        <div className="flex items-center gap-3 text-xs text-gray-400 dark:text-gray-500">
          {author && <span className="truncate max-w-[100px]">{author}</span>}
          {score != null && (
            <span className="flex items-center gap-0.5">
              <ArrowUp size={12} />
              {score >= 1000 ? `${(score / 1000).toFixed(1)}k` : score}
            </span>
          )}
          {extra?.num_comments > 0 && (
            <span className="flex items-center gap-0.5">
              <MessageSquare size={12} />
              {extra.num_comments}
            </span>
          )}
          {extra?.downloads > 0 && (
            <span className="flex items-center gap-0.5">
              <Download size={12} />
              {extra.downloads >= 1000000
                ? `${(extra.downloads / 1000000).toFixed(1)}M`
                : extra.downloads >= 1000
                ? `${(extra.downloads / 1000).toFixed(1)}k`
                : extra.downloads}
            </span>
          )}
        </div>
      </div>
    </a>
  )
}
