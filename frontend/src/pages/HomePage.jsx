import { useEffect, useState } from 'react'
import { Search, ShieldCheck } from 'lucide-react'
import { useNavigate } from 'react-router-dom'
import { api } from '../api'
import { useDebounced } from '../hooks'
import { DrugCard, ErrorState, Loading } from '../components'

export default function HomePage() {
  const [query, setQuery] = useState('')
  const [state, setState] = useState({ loading: false, data: null, error: null })
  const search = useDebounced(query.trim())
  const navigate = useNavigate()
  useEffect(() => {
    if (!search) { setState({ loading: false, data: null, error: null }); return }
    const controller = new AbortController()
    setState({ loading: true, data: null, error: null })
    api.activeShortages(search, controller.signal).then(data => setState({ loading: false, data, error: null })).catch(error => {
      if (error.name !== 'AbortError') setState({ loading: false, data: null, error })
    })
    return () => controller.abort()
  }, [search])
  return <>
    <section className="hero px-4 py-16 sm:py-24"><div className="mx-auto max-w-3xl text-center"><p className="eyebrow">Controllo rapido delle carenze AIFA</p><h1 className="mt-4 text-4xl font-extrabold tracking-tight text-slate-950 sm:text-6xl">Il tuo farmaco è <span className="text-sky-700">disponibile?</span></h1><p className="mx-auto mt-5 max-w-xl text-lg text-slate-600">Cerca per nome commerciale o principio attivo. Una risposta chiara, senza registrazione.</p>
      <label className="search-box mt-9" aria-label="Cerca un farmaco"><Search className="text-sky-700" aria-hidden="true" /><input autoFocus value={query} onChange={event => setQuery(event.target.value)} placeholder="Es. Tachipirina o paracetamolo" /><span className="hidden text-sm text-slate-400 sm:inline">Cerca</span></label>
      <p className="mt-4 text-sm text-slate-500">Dati aggiornati dall'Agenzia Italiana del Farmaco.</p></div></section>
    <section aria-live="polite" className="mx-auto max-w-4xl px-4 sm:px-6">{state.loading && <Loading label="Cerco tra le carenze attive…" />}{state.error && <ErrorState retry={() => setQuery(`${query} `)} />}{state.data && <div className="pb-5"><div className="mb-4 flex items-center justify-between"><h2 className="text-xl font-bold">Risultati</h2><span className="text-sm text-slate-500">{state.data.total} {state.data.total === 1 ? 'carenza trovata' : 'carenze trovate'}</span></div>{state.data.items.length ? <div className="grid gap-4 sm:grid-cols-2">{state.data.items.map(item => <DrugCard key={item.id} item={item} onOpen={() => navigate(`/drug/${item.drug.aic}`)} />)}</div> : <div className="rounded-3xl border border-amber-200 bg-amber-50 p-8 text-center"><ShieldCheck className="mx-auto mb-3 text-amber-700" size={36} /><h2 className="text-xl font-bold text-amber-950">Nessuna corrispondenza trovata</h2><p className="mt-2 text-amber-900">Questo elenco mostra solo le carenze attive: il risultato non conferma la disponibilità nella tua farmacia. Chiedi sempre al farmacista.</p></div>}</div>}</section>
  </>
}
