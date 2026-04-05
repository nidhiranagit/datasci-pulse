import { useState } from 'react'
import { useParams } from 'react-router-dom'
import { getCategoryById } from '../constants/categories'
import { useApi } from '../hooks/useApi'
import CardGrid from '../components/common/CardGrid'
import LoadingSpinner from '../components/common/LoadingSpinner'
import ErrorBanner from '../components/common/ErrorBanner'
import FilterBar from '../components/common/FilterBar'

export default function CategoryPage() {
  const { categoryId } = useParams()
  const category = getCategoryById(categoryId)
  const [days, setDays] = useState(7)
  const [page, setPage] = useState(1)

  const { data, loading, error, refetch } = useApi(
    category?.endpoint || '/api/news',
    { limit: 30, days, page }
  )

  if (!category) {
    return (
      <div className="text-center py-16 text-gray-500">
        Category not found
      </div>
    )
  }

  return (
    <div>
      <div className="mb-6">
        <h1 className="text-2xl font-bold flex items-center gap-2">
          <span className="w-3 h-3 rounded-full" style={{ backgroundColor: category.color }} />
          {category.label}
        </h1>
        <p className="text-sm text-gray-500 dark:text-gray-400 mt-1">{category.description}</p>
      </div>

      <FilterBar days={days} setDays={setDays} />

      {error && <ErrorBanner message={error} onRetry={refetch} />}
      {loading && <LoadingSpinner text={`Loading ${category.label.toLowerCase()}...`} />}
      {!loading && data && (
        <>
          <div className="text-xs text-gray-400 dark:text-gray-500 mb-3">
            Showing {data.items?.length || 0} of {data.total || 0} items
          </div>
          <CardGrid items={data.items || []} />
          {data.total > (data.items?.length || 0) + (page - 1) * 30 && (
            <div className="flex justify-center mt-6">
              <button
                onClick={() => setPage(p => p + 1)}
                className="px-4 py-2 text-sm bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 transition-colors"
              >
                Load More
              </button>
            </div>
          )}
        </>
      )}
    </div>
  )
}
