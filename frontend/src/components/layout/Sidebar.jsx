import { NavLink } from 'react-router-dom'
import { categories } from '../../constants/categories'
import { Home, ChevronLeft, ChevronRight, Settings, Crosshair, BookOpen, Zap,
  Newspaper, Box, FileText, Users, BarChart3, Database,
  TrendingUp, Package, GraduationCap, Lightbulb, Tags, Sparkles
} from 'lucide-react'

const iconMap = {
  Newspaper, Box, FileText, Users, BarChart3, Database,
  TrendingUp, Package, GraduationCap, Lightbulb, Tags, Sparkles,
}

export default function Sidebar({ collapsed, setCollapsed }) {
  return (
    <aside className={`${collapsed ? 'w-16' : 'w-60'} shrink-0 h-screen sticky top-0 bg-white dark:bg-gray-900 border-r border-gray-200 dark:border-gray-800 transition-all duration-200 flex flex-col z-20`}>
      <div className="flex items-center gap-2 px-4 h-14 border-b border-gray-200 dark:border-gray-800">
        {!collapsed && (
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 rounded-lg bg-indigo-600 flex items-center justify-center text-white font-bold text-sm">DP</div>
            <span className="font-bold text-sm">DataSci Pulse</span>
          </div>
        )}
        <button
          onClick={() => setCollapsed(!collapsed)}
          className={`${collapsed ? 'mx-auto' : 'ml-auto'} p-1 rounded hover:bg-gray-100 dark:hover:bg-gray-800 text-gray-400`}
        >
          {collapsed ? <ChevronRight size={16} /> : <ChevronLeft size={16} />}
        </button>
      </div>

      <nav className="flex-1 overflow-y-auto py-2 px-2">
        <NavLink
          to="/"
          end
          className={({ isActive }) =>
            `flex items-center gap-3 px-3 py-2 rounded-lg text-sm transition-colors mb-1 ${
              isActive
                ? 'bg-indigo-50 dark:bg-indigo-900/30 text-indigo-700 dark:text-indigo-300 font-medium'
                : 'text-gray-600 dark:text-gray-400 hover:bg-gray-50 dark:hover:bg-gray-800'
            }`
          }
        >
          <Home size={18} />
          {!collapsed && <span>Dashboard</span>}
        </NavLink>

        <NavLink
          to="/focus"
          className={({ isActive }) =>
            `flex items-center gap-3 px-3 py-2 rounded-lg text-sm transition-colors mb-1 ${
              isActive
                ? 'bg-indigo-50 dark:bg-indigo-900/30 text-indigo-700 dark:text-indigo-300 font-medium'
                : 'text-gray-600 dark:text-gray-400 hover:bg-gray-50 dark:hover:bg-gray-800'
            }`
          }
          title="Focus Topic"
        >
          <Crosshair size={18} className="text-indigo-500" />
          {!collapsed && <span>Focus Topic</span>}
        </NavLink>

        <NavLink
          to="/digest"
          className={({ isActive }) =>
            `flex items-center gap-3 px-3 py-2 rounded-lg text-sm transition-colors mb-1 ${
              isActive
                ? 'bg-indigo-50 dark:bg-indigo-900/30 text-indigo-700 dark:text-indigo-300 font-medium'
                : 'text-gray-600 dark:text-gray-400 hover:bg-gray-50 dark:hover:bg-gray-800'
            }`
          }
          title="Daily Digest"
        >
          <BookOpen size={18} className="text-amber-500" />
          {!collapsed && <span>Daily Digest</span>}
        </NavLink>

        <NavLink
          to="/llm-arena"
          className={({ isActive }) =>
            `flex items-center gap-3 px-3 py-2 rounded-lg text-sm transition-colors mb-1 ${
              isActive
                ? 'bg-indigo-50 dark:bg-indigo-900/30 text-indigo-700 dark:text-indigo-300 font-medium'
                : 'text-gray-600 dark:text-gray-400 hover:bg-gray-50 dark:hover:bg-gray-800'
            }`
          }
          title="LLM Arena"
        >
          <Zap size={18} className="text-yellow-500" />
          {!collapsed && <span>LLM Arena</span>}
        </NavLink>

        {!collapsed && (
          <div className="text-[10px] uppercase tracking-wider text-gray-400 dark:text-gray-600 px-3 mt-4 mb-2 font-semibold">
            Categories
          </div>
        )}

        {categories.map((cat) => {
          const Icon = iconMap[cat.icon] || Newspaper
          return (
            <NavLink
              key={cat.id}
              to={`/category/${cat.id}`}
              className={({ isActive }) =>
                `flex items-center gap-3 px-3 py-2 rounded-lg text-sm transition-colors mb-0.5 ${
                  isActive
                    ? 'bg-indigo-50 dark:bg-indigo-900/30 text-indigo-700 dark:text-indigo-300 font-medium'
                    : 'text-gray-600 dark:text-gray-400 hover:bg-gray-50 dark:hover:bg-gray-800'
                }`
              }
              title={cat.label}
            >
              <Icon size={18} style={{ color: cat.color }} />
              {!collapsed && <span>{cat.label}</span>}
            </NavLink>
          )
        })}
      </nav>

      <div className="border-t border-gray-200 dark:border-gray-800 p-2">
        <NavLink
          to="/settings"
          className={({ isActive }) =>
            `flex items-center gap-3 px-3 py-2 rounded-lg text-sm transition-colors ${
              isActive
                ? 'bg-indigo-50 dark:bg-indigo-900/30 text-indigo-700 dark:text-indigo-300 font-medium'
                : 'text-gray-600 dark:text-gray-400 hover:bg-gray-50 dark:hover:bg-gray-800'
            }`
          }
          title="Settings"
        >
          <Settings size={18} />
          {!collapsed && <span>Settings</span>}
        </NavLink>
      </div>
    </aside>
  )
}
