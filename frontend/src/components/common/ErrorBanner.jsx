import { AlertTriangle, RefreshCw } from 'lucide-react'

export default function ErrorBanner({ message, onRetry }) {
  return (
    <div className="flex items-center gap-3 p-4 rounded-lg bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 text-red-700 dark:text-red-300">
      <AlertTriangle size={20} />
      <span className="text-sm flex-1">{message || 'Something went wrong'}</span>
      {onRetry && (
        <button onClick={onRetry} className="flex items-center gap-1 text-sm font-medium hover:underline">
          <RefreshCw size={14} /> Retry
        </button>
      )}
    </div>
  )
}
