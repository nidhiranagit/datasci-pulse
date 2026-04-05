export const categories = [
  { id: 'news', label: 'Latest News', icon: 'Newspaper', color: '#ef4444', endpoint: '/api/news', description: 'ML/AI news from HN, Reddit, Dev.to' },
  { id: 'models', label: 'New Models', icon: 'Box', color: '#f97316', endpoint: '/api/models', description: 'Newly released models on HuggingFace' },
  { id: 'papers', label: 'Research Papers', icon: 'FileText', color: '#eab308', endpoint: '/api/papers', description: 'Latest papers from arXiv & Semantic Scholar' },
  { id: 'researchers', label: 'Top Researchers', icon: 'Users', color: '#22c55e', endpoint: '/api/researchers', description: 'Active researchers and their work' },
  { id: 'benchmarks', label: 'Benchmarks', icon: 'BarChart3', color: '#14b8a6', endpoint: '/api/benchmarks', description: 'New benchmarks from Papers With Code' },
  { id: 'datasets', label: 'Datasets', icon: 'Database', color: '#06b6d4', endpoint: '/api/datasets', description: 'New datasets from HuggingFace & PwC' },
  { id: 'trending', label: 'Trending HF', icon: 'TrendingUp', color: '#6366f1', endpoint: '/api/trending', description: 'Trending models & spaces on HuggingFace' },
  { id: 'releases', label: 'Library Releases', icon: 'Package', color: '#8b5cf6', endpoint: '/api/releases', description: 'ML library updates & deprecations' },
  { id: 'courses', label: 'Courses', icon: 'GraduationCap', color: '#d946ef', endpoint: '/api/courses', description: 'New courses & tutorials' },
  { id: 'techniques', label: 'Techniques', icon: 'Lightbulb', color: '#ec4899', endpoint: '/api/techniques', description: 'New methods from Papers With Code' },
  { id: 'classification', label: 'Classification', icon: 'Tags', color: '#f43f5e', endpoint: '/api/classification', description: 'Classification & recommendation models' },
  { id: 'research-ideas', label: 'Research Ideas', icon: 'Sparkles', color: '#0ea5e9', endpoint: '/api/research-ideas', description: 'Research ideas & discussion' },
]

export const getCategoryById = (id) => categories.find(c => c.id === id)
