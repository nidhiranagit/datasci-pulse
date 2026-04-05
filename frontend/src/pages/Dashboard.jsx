import { useApi } from '../hooks/useApi'
import { categories } from '../constants/categories'
import NewsCard from '../components/common/NewsCard'
import LoadingSpinner from '../components/common/LoadingSpinner'
import { Link } from 'react-router-dom'
import { ArrowRight } from 'lucide-react'

function DashboardSection({ category }) {
  const { data, loading, error } = useApi(category.endpoint, { limit: 6 })

  if (loading) {
    return (
      <div className="animate-pulse">
        <div className="h-4 bg-gray-200 dark:bg-gray-800 rounded w-32 mb-4" />
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-3">
          {[1, 2, 3].map(i => (
            <div key={i} className="h-36 bg-gray-100 dark:bg-gray-800 rounded-xl" />
          ))}
        </div>
      </div>
    )
  }

  if (error || !data?.items?.length) return null

  return (
    <section>
      <div className="flex items-center justify-between mb-3">
        <h2 className="text-sm font-semibold flex items-center gap-2">
          <span className="w-2 h-2 rounded-full" style={{ backgroundColor: category.color }} />
          {category.label}
        </h2>
        <Link
          to={`/category/${category.id}`}
          className="text-xs text-indigo-600 dark:text-indigo-400 hover:underline flex items-center gap-1"
        >
          View all <ArrowRight size={12} />
        </Link>
      </div>
      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-3">
        {data.items.slice(0, 6).map(item => (
          <NewsCard key={item.id} item={item} />
        ))}
      </div>
    </section>
  )
}

export default function Dashboard() {
  return (
    <div>
      <div className="mb-6">
        <h1 className="text-2xl font-bold">Dashboard</h1>
        <p className="text-sm text-gray-500 dark:text-gray-400 mt-1">
          Your data science news at a glance
        </p>
      </div>
      <div className="space-y-8">
        {categories.map(cat => (
          <DashboardSection key={cat.id} category={cat} />
        ))}
      </div>
    </div>
  )
}
