import { AlertCircle, CalendarDays, CheckCircle2, CircleHelp, ExternalLink, Factory, LoaderCircle, ShoppingBag, TrendingUp, X } from 'lucide-react'

export function formatDate(value) {
  return value ? new Intl.DateTimeFormat('it-IT', { dateStyle: 'long' }).format(new Date(`${value}T12:00:00`)) : 'Non comunicata'
}

export function Loading({ label = 'Caricamento dati…' }) { return <div className="flex items-center justify-center gap-3 py-12 text-slate-600"><LoaderCircle className="animate-spin text-sky-700" aria-hidden="true" />{label}</div> }
export function ErrorState({ retry }) { return <div role="alert" className="rounded-2xl border border-red-200 bg-red-50 p-6 text-center text-red-900"><AlertCircle className="mx-auto mb-2" aria-hidden="true" /><strong>Non riusciamo a raggiungere il server.</strong><p className="mt-1 text-sm">Riprova tra qualche istante.</p>{retry && <button onClick={retry} className="button-secondary mt-4">Riprova</button>}</div> }

export function StatusBadge({ status = 'Active' }) {
  const active = status === 'Active'
  return <span className={`status-badge ${active ? 'status-active' : 'status-resolved'}`}>{active ? <AlertCircle size={16} /> : <CheckCircle2 size={16} />}{active ? 'Attualmente carente' : 'Carenza risolta'}</span>
}

export function reasonInfo(reason) {
  const value = (reason || '').toLowerCase()
  if (value.includes('cessata commercializzazione')) return { Icon: ShoppingBag, title: 'Commercializzazione cessata', tone: 'reason-slate', summary: 'Il medicinale non viene più commercializzato, in modo temporaneo o definitivo.' }
  if (value.includes('elevata richiesta') && value.includes('produttiv')) return { Icon: AlertCircle, title: 'Richiesta elevata e problemi produttivi', tone: 'reason-red', summary: 'La domanda è alta e la produzione non riesce a coprire le richieste.' }
  if (value.includes('elevata richiesta')) return { Icon: TrendingUp, title: 'Richiesta elevata', tone: 'reason-orange', summary: 'La domanda del medicinale è superiore alla disponibilità.' }
  if (value.includes('produttiv')) return { Icon: Factory, title: 'Problemi produttivi', tone: 'reason-red', summary: 'Ci sono difficoltà nella produzione o nella fornitura del medicinale.' }
  if (value.includes('commercial')) return { Icon: ShoppingBag, title: 'Motivi commerciali', tone: 'reason-purple', summary: 'La disponibilità è influenzata da decisioni commerciali del titolare AIC.' }
  if (value.includes('regolator')) return { Icon: AlertCircle, title: 'Problemi regolatori', tone: 'reason-blue', summary: 'La disponibilità dipende da aspetti autorizzativi o regolatori.' }
  return { Icon: CircleHelp, title: 'Motivazione comunicata da AIFA', tone: 'reason-blue', summary: reason || 'Motivazione non comunicata.' }
}

export function ReasonPanel({ reason, compact = false }) {
  const { Icon, title, tone, summary } = reasonInfo(reason)
  return <div className={`reason-panel ${tone} ${compact ? 'reason-compact' : ''}`}>
    <span className="reason-icon"><Icon size={compact ? 18 : 21} aria-hidden="true" /></span>
    <div><p className="reason-label">Motivo della carenza</p><p className="font-bold">{title}</p>{!compact && <p className="mt-1 text-sm leading-5 opacity-85">{summary}</p>}{reason && reason !== title && <p className="mt-2 text-xs leading-5 opacity-75">Dettaglio AIFA: {reason}</p>}</div>
  </div>
}

export function DrugCard({ item, onOpen }) {
  const { drug } = item
  return <button onClick={onOpen} className="drug-card group w-full text-left" aria-label={`Apri scheda di ${drug.name}`}>
    <div className="card-accent" /><div className="flex items-start justify-between gap-3"><div><p className="text-lg font-bold text-slate-900 group-hover:text-sky-800">{drug.name}</p><p className="mt-1 text-sm font-medium text-slate-600">{drug.active_principle || 'Principio attivo non indicato'}</p></div><StatusBadge /></div>
    <div className="mt-4 grid gap-3"><ReasonPanel reason={item.reason} compact /><div className="card-facts"><div><span>Confezione</span><strong>AIC {drug.aic}</strong></div>{drug.presentation && <div><span>Dosaggio</span><strong>{drug.presentation}</strong></div>}</div></div>
    <div className="mt-4 flex items-center gap-2 rounded-xl bg-orange-50 px-3 py-2.5 text-sm text-orange-950"><CalendarDays size={18} className="shrink-0 text-orange-700" /><span>Fine prevista: <strong>{formatDate(item.expected_end_date)}</strong></span></div>
  </button>
}

export function NotifyModal({ aic, onClose }) {
  return <div className="fixed inset-0 z-50 grid place-items-center bg-slate-950/50 p-4" role="presentation" onMouseDown={onClose}>
    <section role="dialog" aria-modal="true" aria-labelledby="notify-title" className="w-full max-w-md rounded-3xl bg-white p-6 shadow-2xl" onMouseDown={event => event.stopPropagation()}>
      <div className="flex items-start justify-between"><div><h2 id="notify-title" className="text-xl font-bold">Ricevi un avviso</h2><p className="mt-2 text-slate-600">Apri il nostro bot Telegram per seguire questo farmaco.</p></div><button onClick={onClose} className="rounded-lg p-2 text-slate-500 hover:bg-slate-100" aria-label="Chiudi"><X /></button></div>
      <a className="button-primary mt-6 w-full justify-center" href={`https://t.me/AifaRadarBot?start=${encodeURIComponent(aic)}`} target="_blank" rel="noreferrer">Apri Telegram <ExternalLink size={18} /></a>
    </section>
  </div>
}
