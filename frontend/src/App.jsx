import { BrowserRouter, Routes, Route } from 'react-router-dom'
import { ThemeProvider } from './contexts/ThemeContext'
import Layout from './components/layout/Layout'
import Dashboard from './pages/Dashboard'
import CategoryPage from './pages/CategoryPage'
import SearchPage from './pages/SearchPage'
import SettingsPage from './pages/SettingsPage'
import FocusTopicPage from './pages/FocusTopicPage'
import DigestPage from './pages/DigestPage'
import LLMArenaPage from './pages/LLMArenaPage'

export default function App() {
  return (
    <ThemeProvider>
      <BrowserRouter>
        <Routes>
          <Route element={<Layout />}>
            <Route path="/" element={<Dashboard />} />
            <Route path="/category/:categoryId" element={<CategoryPage />} />
            <Route path="/search" element={<SearchPage />} />
            <Route path="/focus" element={<FocusTopicPage />} />
            <Route path="/digest" element={<DigestPage />} />
            <Route path="/llm-arena" element={<LLMArenaPage />} />
            <Route path="/settings" element={<SettingsPage />} />
          </Route>
        </Routes>
      </BrowserRouter>
    </ThemeProvider>
  )
}
