export default function FilterBar({ days, setDays, sort, setSort }) {
  return (
    <div className="flex items-center gap-3 mb-4 flex-wrap">
      <div className="flex items-center gap-2">
        <label className="text-xs text-gray-500 dark:text-gray-400">Time range:</label>
        <select
          value={days}
          onChange={(e) => setDays(Number(e.target.value))}
          className="text-sm bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-lg px-2 py-1 focus:outline-none focus:ring-2 focus:ring-indigo-500"
        >
          <option value={1}>24 hours</option>
          <option value={3}>3 days</option>
          <option value={7}>7 days</option>
          <option value={14}>14 days</option>
          <option value={30}>30 days</option>
        </select>
      </div>
    </div>
  )
}
