import { lazy, Suspense } from 'react'
import { Routes, Route } from 'react-router-dom'
import { Activity, BarChart3, Home, Search } from 'lucide-react'
import { Link, NavLink } from 'react-router-dom'
const HomePage = lazy(() => import('./pages/HomePage'))
const DrugDetailPage = lazy(() => import('./pages/DrugDetailPage'))
const AnalyticsPage = lazy(() => import('./pages/AnalyticsPage'))

function Layout({ children }) {
  return <div className="min-h-screen bg-slate-50 text-slate-900">
    <header className="border-b border-sky-100 bg-white">
      <div className="mx-auto flex max-w-6xl items-center justify-between gap-4 px-4 py-4 sm:px-6">
        <Link to="/" className="flex items-center gap-3 font-bold text-slate-900" aria-label="AIFA Radar, home">
          <span className="grid h-10 w-10 place-items-center rounded-xl bg-sky-700 text-white"><Activity aria-hidden="true" /></span>
          <span>AIFA <span className="text-sky-700">Radar</span><small className="ml-2 hidden text-xs font-medium text-slate-500 sm:inline">Farmaci carenti</small></span>
        </Link>
        <nav aria-label="Navigazione principale" className="flex items-center gap-1 text-sm font-semibold">
          <NavLink to="/" end className={({ isActive }) => `nav-link ${isActive ? 'nav-link-active' : ''}`}><Home size={18} /> <span className="hidden sm:inline">Cerca</span></NavLink>
          <NavLink to="/analytics" className={({ isActive }) => `nav-link ${isActive ? 'nav-link-active' : ''}`}><BarChart3 size={18} /> <span className="hidden sm:inline">Situazione</span></NavLink>
        </nav>
      </div>
    </header>
    <main>{children}</main>
    <footer className="mt-14 border-t border-slate-200 bg-white px-4 py-7 text-center text-sm text-slate-500">Dati pubblicati da AIFA. Verifica sempre con il farmacista per la disponibilità locale.</footer>
  </div>
}

function NotFound() {
  return <section className="mx-auto max-w-xl px-4 py-24 text-center"><Search className="mx-auto mb-4 text-sky-700" size={48} /><h1 className="text-2xl font-bold">Pagina non trovata</h1><p className="mt-2 text-slate-600">Torniamo alla ricerca dei farmaci.</p><Link className="button-primary mt-6" to="/">Vai alla ricerca</Link></section>
}

export default function App() {
  return <Layout><Suspense fallback={<div className="py-20 text-center text-slate-600">Caricamento…</div>}><Routes>
    <Route path="/" element={<HomePage />} />
    <Route path="/drug/:aic" element={<DrugDetailPage />} />
    <Route path="/analytics" element={<AnalyticsPage />} />
    <Route path="*" element={<NotFound />} />
  </Routes></Suspense></Layout>
}
