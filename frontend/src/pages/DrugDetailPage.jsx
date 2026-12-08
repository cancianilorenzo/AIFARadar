import { useState } from 'react'
import { BellRing, ChevronLeft, Clock3 } from 'lucide-react'
import { Link, useParams } from 'react-router-dom'
import { api } from '../api'
import { useRequest } from '../hooks'
import { ErrorState, formatDate, Loading, NotifyModal, ReasonPanel, StatusBadge } from '../components'

export default function DrugDetailPage() {
  const { aic } = useParams()
  const { data, loading, error } = useRequest(signal => api.drugHistory(aic, signal), [aic])
  const [notifyOpen, setNotifyOpen] = useState(false)
  if (loading) return <Loading label="Apro la scheda del farmaco…" />
  if (error) return <section className="mx-auto max-w-2xl px-4 py-16"><ErrorState />{error.message === 'NOT_FOUND' && <p className="mt-4 text-center text-slate-600">Questo codice AIC non è presente nel nostro storico.</p>}</section>
  const active = data.events.find(event => event.status === 'Active')
  return <section className="mx-auto max-w-3xl px-4 py-8 sm:px-6 sm:py-12"><Link to="/" className="inline-flex items-center gap-1 text-sm font-bold text-sky-800 hover:underline"><ChevronLeft size={18} />Torna alla ricerca</Link><div className="mt-6 rounded-3xl bg-white p-6 shadow-sm ring-1 ring-slate-200 sm:p-8"><div className="flex flex-col justify-between gap-5 sm:flex-row"><div><p className="text-sm font-bold uppercase tracking-wide text-slate-500">Confezione AIC {data.drug.aic}</p><h1 className="mt-2 text-3xl font-extrabold text-slate-950">{data.drug.name}</h1><p className="mt-2 text-lg text-slate-600">{data.drug.active_principle || 'Principio attivo non indicato'}</p>{data.drug.presentation && <p className="mt-2 text-slate-600">{data.drug.presentation}</p>}</div><StatusBadge status={active?.status || 'Resolved'} /></div>{active && <div className="mt-6 rounded-2xl bg-orange-50 p-4 text-orange-950"><strong>Fine prevista:</strong> {formatDate(active.expected_end_date)}</div>}<button onClick={() => setNotifyOpen(true)} className="button-primary mt-6"><BellRing size={19} />Avvisami se scompare</button></div>
    <section className="mt-10"><div className="flex items-center gap-2"><Clock3 className="text-sky-700" /><h2 className="text-2xl font-bold">Storico delle carenze</h2></div><p className="mt-2 text-slate-600">{data.events.length} {data.events.length === 1 ? 'episodio registrato' : 'episodi registrati'} per questo farmaco.</p><ol className="timeline mt-7">{data.events.map(event => <li key={event.id} className="timeline-item"><span className={`timeline-dot ${event.status === 'Active' ? 'bg-orange-500' : 'bg-emerald-500'}`} /><article className="rounded-2xl bg-white p-5 shadow-sm ring-1 ring-slate-200"><div className="flex flex-wrap items-center justify-between gap-3"><StatusBadge status={event.status} /><time className="text-sm font-semibold text-slate-500">Inizio: {formatDate(event.start_date)}</time></div><dl className="mt-4 grid gap-3 text-sm sm:grid-cols-2"><div><dt className="text-slate-500">Fine prevista</dt><dd className="font-semibold">{formatDate(event.expected_end_date)}</dd></div>{event.status === 'Resolved' && <div><dt className="text-slate-500">Risolta il</dt><dd className="font-semibold">{formatDate(event.resolved_at?.slice(0, 10))}</dd></div>}</dl><ReasonPanel reason={event.reason} /></article></li>)}</ol></section>{notifyOpen && <NotifyModal aic={aic} onClose={() => setNotifyOpen(false)} />}</section>
}
