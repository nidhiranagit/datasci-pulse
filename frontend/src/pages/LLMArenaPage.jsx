import { useState, useEffect, useCallback } from 'react'
import { Zap, Search, RefreshCw, Eye, MessageSquare, Brain, Cloud, Download, ArrowUpDown, ChevronDown, ChevronUp, ExternalLink } from 'lucide-react'
import api from '../lib/api'

function Badge({ children, color = 'gray' }) {
  const colors = {
    green: 'bg-emerald-100 dark:bg-emerald-900/30 text-emerald-700 dark:text-emerald-400',
    blue: 'bg-blue-100 dark:bg-blue-900/30 text-blue-700 dark:text-blue-400',
    purple: 'bg-purple-100 dark:bg-purple-900/30 text-purple-700 dark:text-purple-400',
    orange: 'bg-orange-100 dark:bg-orange-900/30 text-orange-700 dark:text-orange-400',
    gray: 'bg-gray-100 dark:bg-gray-800 text-gray-600 dark:text-gray-400',
  }
  return <span className={`text-[10px] px-1.5 py-0.5 rounded ${colors[color]}`}>{children}</span>
}

function CapabilityDots({ model }) {
  return (
    <div className="flex items-center gap-1.5">
      {model.supports_vision && <Eye size={12} className="text-blue-500" title="Vision" />}
      {model.supports_function_calling && <MessageSquare size={12} className="text-green-500" title="Function Calling" />}
      {model.supports_reasoning && <Brain size={12} className="text-purple-500" title="Reasoning" />}
    </div>
  )
}

function formatCost(cost) {
  if (cost == null) return '-'
  if (cost === 0) return 'Free'
  if (cost < 0.01) return `$${cost.toFixed(4)}`
  if (cost < 1) return `$${cost.toFixed(2)}`
  return `$${cost.toFixed(2)}`
}

function formatTokens(n) {
  if (!n) return '-'
  if (n >= 1000000) return `${(n / 1000000).toFixed(0)}M`
  if (n >= 1000) return `${(n / 1000).toFixed(0)}K`
  return n.toString()
}

function formatDownloads(n) {
  if (!n) return '-'
  if (n >= 1000000) return `${(n / 1000000).toFixed(1)}M`
  if (n >= 1000) return `${(n / 1000).toFixed(1)}K`
  return n.toString()
}

function ModelRow({ model, expanded, onToggle }) {
  return (
    <>
      <tr
        onClick={onToggle}
        className="border-b border-gray-100 dark:border-gray-800 hover:bg-gray-50 dark:hover:bg-gray-800/50 cursor-pointer transition-colors"
      >
        <td className="py-2.5 px-3">
          <div className="flex items-center gap-2">
            {expanded ? <ChevronUp size={12} className="text-gray-400" /> : <ChevronDown size={12} className="text-gray-400" />}
            <div>
              <div className="text-sm font-medium">{model.name}</div>
              <div className="text-[10px] text-gray-400">{model.provider}{model.known_for ? ` - ${model.known_for.split(',')[0]}` : ''}</div>
            </div>
          </div>
        </td>
        <td className="py-2.5 px-3 text-xs text-right">{formatCost(model.input_cost_per_million)}</td>
        <td className="py-2.5 px-3 text-xs text-right">{formatCost(model.output_cost_per_million)}</td>
        <td className="py-2.5 px-3 text-xs text-right">{formatTokens(model.max_input_tokens)}</td>
        <td className="py-2.5 px-3"><CapabilityDots model={model} /></td>
        <td className="py-2.5 px-3">
          <div className="flex gap-1 flex-wrap">
            {model.cloud_availability?.map(c => (
              <Badge key={c} color="blue">{c}</Badge>
            ))}
            {(!model.cloud_availability || model.cloud_availability.length === 0) && (
              <Badge color="gray">API</Badge>
            )}
          </div>
        </td>
        <td className="py-2.5 px-3 text-xs text-right text-gray-500">{formatDownloads(model.hf_downloads)}</td>
      </tr>
      {expanded && (
        <tr className="border-b border-gray-100 dark:border-gray-800">
          <td colSpan={7} className="px-3 py-3 bg-gray-50 dark:bg-gray-800/30">
            {model.known_for && (
              <p className="text-xs text-indigo-600 dark:text-indigo-400 mb-3 italic">{model.known_for}</p>
            )}
            <div className="grid grid-cols-2 md:grid-cols-4 gap-3 text-xs">
              <div>
                <span className="text-gray-400">Input Cost</span>
                <p className="font-medium">{formatCost(model.input_cost_per_million)}/1M tokens</p>
              </div>
              <div>
                <span className="text-gray-400">Output Cost</span>
                <p className="font-medium">{formatCost(model.output_cost_per_million)}/1M tokens</p>
              </div>
              <div>
                <span className="text-gray-400">Max Input</span>
                <p className="font-medium">{formatTokens(model.max_input_tokens)} tokens</p>
              </div>
              <div>
                <span className="text-gray-400">Max Output</span>
                <p className="font-medium">{formatTokens(model.max_output_tokens)} tokens</p>
              </div>
              <div>
                <span className="text-gray-400">Downloads</span>
                <p className="font-medium">{formatDownloads(model.hf_downloads)}</p>
              </div>
              <div>
                <span className="text-gray-400">Likes</span>
                <p className="font-medium">{formatDownloads(model.hf_likes)}</p>
              </div>
              <div>
                <span className="text-gray-400">Capabilities</span>
                <div className="flex gap-1 mt-0.5 flex-wrap">
                  {model.supports_vision && <Badge color="blue">Vision</Badge>}
                  {model.supports_function_calling && <Badge color="green">Functions</Badge>}
                  {model.supports_reasoning && <Badge color="purple">Reasoning</Badge>}
                  {model.supports_streaming && <Badge color="gray">Streaming</Badge>}
                </div>
              </div>
              <div>
                <span className="text-gray-400">Available On</span>
                <div className="flex gap-1 mt-0.5 flex-wrap">
                  {model.cloud_availability?.map(c => <Badge key={c} color="blue">{c}</Badge>)}
                  {(!model.cloud_availability?.length) && <Badge>Direct API</Badge>}
                </div>
              </div>
            </div>
          </td>
        </tr>
      )}
    </>
  )
}

export default function LLMArenaPage() {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [search, setSearch] = useState('')
  const [provider, setProvider] = useState('')
  const [sort, setSort] = useState('provider')
  const [expandedId, setExpandedId] = useState(null)
  const [refreshing, setRefreshing] = useState(false)

  const fetchData = useCallback(async (refresh = false) => {
    try {
      if (refresh) setRefreshing(true)
      else setLoading(true)
      const resp = await api.get('/api/llm-arena', {
        params: { search: search || undefined, provider: provider || undefined, sort, limit: 200, refresh },
        timeout: 60000,
      })
      setData(resp.data)
      setError(null)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
      setRefreshing(false)
    }
  }, [search, provider, sort])

  useEffect(() => {
    const t = setTimeout(() => fetchData(), search ? 300 : 0)
    return () => clearTimeout(t)
  }, [fetchData])

  return (
    <div>
      <div className="flex items-center justify-between mb-4">
        <div>
          <h1 className="text-xl font-bold flex items-center gap-2">
            <Zap size={20} className="text-yellow-500" />
            LLM Arena
          </h1>
          <p className="text-xs text-gray-400 dark:text-gray-500 mt-0.5">
            {data ? `${data.total} of ${data.total_all} models` : 'Loading...'} | Pricing, capabilities, cloud availability
          </p>
        </div>
        <button
          onClick={() => fetchData(true)}
          disabled={refreshing}
          className="flex items-center gap-1.5 px-3 py-1.5 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 text-xs font-medium disabled:opacity-50"
        >
          <RefreshCw size={13} className={refreshing ? 'animate-spin' : ''} />
          {refreshing ? 'Refreshing...' : 'Refresh'}
        </button>
      </div>

      {/* Filters */}
      <div className="flex gap-3 mb-4 flex-wrap items-center">
        <div className="relative flex-1 min-w-[200px]">
          <Search size={14} className="absolute left-2.5 top-1/2 -translate-y-1/2 text-gray-400" />
          <input
            type="text"
            value={search}
            onChange={e => setSearch(e.target.value)}
            placeholder="Search models (gpt-4, claude, llama...)"
            className="w-full pl-8 pr-3 py-1.5 text-sm bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-lg outline-none focus:border-indigo-500"
          />
        </div>
        <select
          value={provider}
          onChange={e => setProvider(e.target.value)}
          className="text-xs bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-lg px-2 py-1.5 outline-none focus:border-indigo-500"
        >
          <option value="">All Providers</option>
          {data?.providers?.map(p => <option key={p} value={p}>{p}</option>)}
        </select>
        <select
          value={sort}
          onChange={e => setSort(e.target.value)}
          className="text-xs bg-white dark:bg-gray-900 border border-gray-200 dark:border-gray-700 rounded-lg px-2 py-1.5 outline-none focus:border-indigo-500"
        >
          <option value="provider">Sort: Provider</option>
          <option value="price_asc">Sort: Cheapest</option>
          <option value="price_desc">Sort: Most Expensive</option>
          <option value="popularity">Sort: Most Popular</option>
          <option value="context">Sort: Largest Context</option>
          <option value="name">Sort: Name</option>
        </select>
      </div>

      {error && <div className="text-sm text-red-500 mb-4">{error}</div>}

      {loading ? (
        <div className="flex items-center justify-center py-16">
          <div className="w-6 h-6 border-2 border-indigo-200 border-t-indigo-600 rounded-full animate-spin" />
        </div>
      ) : (
        <div className="bg-white dark:bg-gray-900 rounded-xl border border-gray-200 dark:border-gray-800 overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="border-b border-gray-200 dark:border-gray-800 text-[11px] uppercase tracking-wider text-gray-400 dark:text-gray-500">
                  <th className="py-2 px-3 text-left font-semibold">Model</th>
                  <th className="py-2 px-3 text-right font-semibold">Input $/1M</th>
                  <th className="py-2 px-3 text-right font-semibold">Output $/1M</th>
                  <th className="py-2 px-3 text-right font-semibold">Context</th>
                  <th className="py-2 px-3 text-left font-semibold">Caps</th>
                  <th className="py-2 px-3 text-left font-semibold">Cloud</th>
                  <th className="py-2 px-3 text-right font-semibold">Downloads</th>
                </tr>
              </thead>
              <tbody>
                {data?.models?.map(model => (
                  <ModelRow
                    key={model.id}
                    model={model}
                    expanded={expandedId === model.id}
                    onToggle={() => setExpandedId(expandedId === model.id ? null : model.id)}
                  />
                ))}
              </tbody>
            </table>
          </div>
          {data?.models?.length === 0 && (
            <div className="text-center py-8 text-gray-400 text-sm">No models found</div>
          )}
        </div>
      )}
    </div>
  )
}
