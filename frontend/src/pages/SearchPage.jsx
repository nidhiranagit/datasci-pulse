import { useSearchParams } from 'react-router-dom'
import { useApi } from '../hooks/useApi'
import CardGrid from '../components/common/CardGrid'
import LoadingSpinner from '../components/common/LoadingSpinner'
import ErrorBanner from '../components/common/ErrorBanner'

export default function SearchPage() {
  const [searchParams] = useSearchParams()
  const query = searchParams.get('q') || ''

  const { data, loading, error, refetch } = useApi(
    '/api/search',
    { q: query, limit: 50 },
  )

  return (
    <div>
      <div className="mb-6">
        <h1 className="text-2xl font-bold">Search Results</h1>
        <p className="text-sm text-gray-500 dark:text-gray-400 mt-1">
          {query ? `Results for "${query}"` : 'Enter a search query'}
        </p>
      </div>
      {error && <ErrorBanner message={error} onRetry={refetch} />}
      {loading && <LoadingSpinner text="Searching across all sources..." />}
      {!loading && data && (
        <>
          <div className="text-xs text-gray-400 dark:text-gray-500 mb-3">
            Found {data.total || 0} results
          </div>
          <CardGrid items={data.items || []} />
        </>
      )}
    </div>
  )
}
