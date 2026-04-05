import { Sun, Moon, RefreshCw } from 'lucide-react'
import { useTheme } from '../../contexts/ThemeContext'
import SearchBar from '../common/SearchBar'
import { useSearch } from '../../hooks/useSearch'
import { useNavigate } from 'react-router-dom'

export default function Header() {
  const { theme, toggleTheme } = useTheme()
  const { query, setQuery, loading } = useSearch()
  const navigate = useNavigate()

  const handleSearchChange = (val) => {
    setQuery(val)
    if (val.length >= 2) {
      navigate(`/search?q=${encodeURIComponent(val)}`)
    } else if (val === '') {
      navigate('/')
    }
  }

  return (
    <header className="h-14 border-b border-gray-200 dark:border-gray-800 bg-white dark:bg-gray-900 flex items-center justify-between px-4 gap-4 sticky top-0 z-10">
      <div className="flex-1 flex justify-center">
        <SearchBar query={query} setQuery={handleSearchChange} loading={loading} />
      </div>
      <div className="flex items-center gap-2">
        <button
          onClick={() => window.location.reload()}
          className="p-2 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-800 text-gray-500 dark:text-gray-400 transition-colors"
          title="Refresh"
        >
          <RefreshCw size={16} />
        </button>
        <button
          onClick={toggleTheme}
          className="p-2 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-800 text-gray-500 dark:text-gray-400 transition-colors"
          title="Toggle theme"
        >
          {theme === 'dark' ? <Sun size={16} /> : <Moon size={16} />}
        </button>
      </div>
    </header>
  )
}
