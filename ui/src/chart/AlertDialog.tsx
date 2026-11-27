// Local price alerts: the store (localStorage terminal.alerts.v1), the price watcher, the create / edit dialog and the
// alerts list. The watcher polls GET /api/quotes every 30 s for symbols with an active alert (only while the window is
// visible) and PriceChart may feed it the live close too. On a trigger: a toast, a desktop notification when allowed,
// and the avatar's badge. Paper only: an alert never places or routes an order.
import { Pencil, RotateCcw, Trash2 } from 'lucide-react'
import { useEffect, useState, type FormEvent } from 'react'
import { api } from '../api'
import { fmtPrice, tickerOf } from '../lib/format'
import { checkAlert, cleanAlerts, condText, CONDS, type Alert, type AlertCond } from './alerts'
import { Dialog } from './Dialog'
import { draw, drawingsOf } from './drawings'
import { createStore, readJson, writeJson } from './mini'
import { toast } from './state'

interface Draft {
  id: string | null // editing this alert; null = new
  symbol: string; cond: AlertCond; price: string; lineId: string | null
  message: string; once: boolean; expires: string // '' = open-ended, else a datetime-local value
}
interface AlertsState { list: Alert[]; draft: Draft | null; panel: boolean }

const KEY = 'terminal.alerts.v1'
export const alerts = createStore<AlertsState>(
  { list: cleanAlerts(readJson(KEY)), draft: null, panel: false },
  (s) => writeJson(KEY, s.list),
)
const setList = (list: Alert[]) => alerts.set({ list })

/** Alerts that fired and were not looked at yet: the avatar's badge. */
export const unseenAlerts = (s: AlertsState) => s.list.filter((a) => !a.seen).length
export const markAlertsSeen = () => { if (alerts.get().list.some((a) => !a.seen)) setList(alerts.get().list.map((a) => (a.seen ? a : { ...a, seen: true }))) }

const pad = (n: number) => String(n).padStart(2, '0')
const toLocalInput = (ms: number) => { const d = new Date(ms); return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}T${pad(d.getHours())}:${pad(d.getMinutes())}` }
const hlinesOf = (symbol: string) => drawingsOf(draw.get(), symbol).flatMap((d) => (d.kind === 'hline' ? [d] : []))

/** Opens the create-alert dialog for a symbol; without a price, the last quote fills it in. */
export function openAlertDialog(symbol: string, price?: number, lineId: string | null = null) {
  const p = price !== undefined && Number.isFinite(price) ? String(+price.toPrecision(10)) : ''
  alerts.set({ draft: { id: null, symbol, cond: 'cross', price: p, lineId, message: '', once: true, expires: '' } })
  if (p || lineId) return
  api.quotes([symbol]).then((r) => {
    const last = r.quotes.find((q) => q.symbol === symbol)?.last
    const d = alerts.get().draft
    if (last != null && d && d.id === null && d.symbol === symbol && !d.price) alerts.set({ draft: { ...d, price: String(last) } })
  }).catch(() => { /* the price field stays empty: the dialog asks for one */ })
}

/** An alert on a horizontal-line drawing: its level follows the line when the line is moved. */
export const openLineAlert = (symbol: string, lineId: string) => {
  const line = hlinesOf(symbol).find((d) => d.id === lineId)
  openAlertDialog(symbol, line?.p, lineId)
}

export function editAlert(id: string) {
  const a = alerts.get().list.find((x) => x.id === id)
  if (!a) return
  alerts.set({ draft: { id, symbol: a.symbol, cond: a.cond, price: String(a.price), lineId: a.lineId, message: a.message, once: a.once, expires: a.expires ? toLocalInput(a.expires) : '' } })
}

export const removeAlert = (id: string) => setList(alerts.get().list.filter((a) => a.id !== id))
export const restartAlert = (id: string) =>
  setList(alerts.get().list.map((a) => (a.id === id ? { ...a, status: 'active', last: null, expires: a.expires && a.expires < Date.now() ? null : a.expires, seen: true } : a)))

// ── the watcher ─────────────────────────────────────────────────────────────
function notify(a: Alert) {
  const text = `${tickerOf(a.symbol)}: ${condText(a)}${a.message ? ` · ${a.message}` : ''}`
  toast(`Alert · ${text}`)
  try {
    if ('Notification' in window && Notification.permission === 'granted') new Notification('Lemma alert', { body: text, tag: a.id })
  } catch { /* notifications unavailable in this shell: the toast and the badge still show it */ }
}

/** Checks the symbol's active alerts against a price. PriceChart may call it with each refreshed last close. */
export function feedPrice(symbol: string, price: number) {
  if (!Number.isFinite(price)) return
  const now = Date.now()
  const lines = new Map<string, number>()
  for (const d of hlinesOf(symbol)) lines.set(d.id, d.p)
  const fired: Alert[] = []
  let changed = false
  const list = alerts.get().list.map((a) => {
    if (a.symbol !== symbol || a.status !== 'active') return a
    const r = checkAlert(a, price, now, (a.lineId ? lines.get(a.lineId) : undefined) ?? a.price)
    if (r.fired) fired.push(r.alert)
    if (r.alert.last !== a.last || r.alert.status !== a.status || r.alert.price !== a.price) changed = true
    return r.alert
  })
  if (changed) setList(list)
  fired.forEach(notify)
}

let polling = false
async function poll() {
  const syms = [...new Set(alerts.get().list.filter((a) => a.status === 'active').map((a) => a.symbol))]
  if (!syms.length || document.hidden || polling) return
  polling = true
  try {
    const r = await api.quotes(syms)
    for (const q of r.quotes) if (q.last != null && !q.error) feedPrice(q.symbol, q.last)
  } catch { /* offline or the API is down: the next poll tries again */ } finally { polling = false }
}

if (typeof window !== 'undefined') {
  setInterval(() => void poll(), 30_000)
  setTimeout(() => void poll(), 3_000)
  // the price-axis "+" menu and ⌥A (PriceChart, keymap) ask for the dialog with this event
  window.addEventListener('lemma:add-alert', (e) => {
    const d = (e as CustomEvent<{ symbol?: string; price?: number }>).detail
    if (d?.symbol) openAlertDialog(d.symbol, d.price)
  })
}

// ── the dialog ──────────────────────────────────────────────────────────────
export function AlertDialog() {
  const d = alerts.use((s) => s.draft)
  const [problem, setProblem] = useState<string | null>(null)
  const [perm, setPerm] = useState(() => ('Notification' in window ? Notification.permission : 'unsupported'))
  useEffect(() => setProblem(null), [d?.id, d?.symbol])
  const close = () => alerts.set({ draft: null })
  const patch = (p: Partial<Draft>) => d && alerts.set({ draft: { ...d, ...p } })
  const lines = d ? hlinesOf(d.symbol) : []

  const save = (e: FormEvent) => {
    e.preventDefault()
    if (!d) return
    const line = d.lineId ? lines.find((x) => x.id === d.lineId) : null
    const price = line ? line.p : Number(d.price)
    if ((!d.price.trim() && !line) || !Number.isFinite(price)) { setProblem('Enter a price.'); return }
    const expires = d.expires ? new Date(d.expires).getTime() : null
    if (expires !== null && (!Number.isFinite(expires) || expires <= Date.now())) { setProblem('The expiry must be in the future.'); return }
    const old = d.id ? alerts.get().list.find((a) => a.id === d.id) : null
    const a: Alert = {
      id: old?.id ?? `al-${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 6)}`,
      symbol: d.symbol, cond: d.cond, price, lineId: line ? line.id : null, message: d.message.trim().slice(0, 500),
      once: d.once, expires, status: 'active', created: old?.created ?? Date.now(), last: null, fired: old?.fired ?? [], seen: true,
    }
    setList(old ? alerts.get().list.map((x) => (x.id === a.id ? a : x)) : [...alerts.get().list, a])
    if (perm === 'default') Notification.requestPermission().then(setPerm).catch(() => { /* ignored: the toast still shows */ })
    toast(`${old ? 'Alert saved' : 'Alert created'}: ${tickerOf(a.symbol)} ${condText(a)}`)
    close()
  }

  return (
    <Dialog open={!!d} onClose={close} label="Create alert" className="td">
      {d && (
        <form className="td-box al-form" onSubmit={save}>
          <strong>{d.id ? 'Edit alert' : 'Create alert'} on {tickerOf(d.symbol)}</strong>
          <div className="dfp-grid">
            <label htmlFor="al-cond" className="label">Condition</label>
            <select id="al-cond" className="input" value={d.cond} onChange={(e) => patch({ cond: e.target.value as AlertCond })}>
              {CONDS.map((c) => <option key={c.id} value={c.id}>{c.label}</option>)}
            </select>
            {lines.length > 0 && (
              <>
                <label htmlFor="al-on" className="label">Level</label>
                <select id="al-on" className="input" value={d.lineId ?? ''} onChange={(e) => {
                  const l = lines.find((x) => x.id === e.target.value)
                  patch({ lineId: l ? l.id : null, price: l ? String(l.p) : d.price })
                }}>
                  <option value="">Price</option>
                  {lines.map((l) => <option key={l.id} value={l.id}>Horizontal line {fmtPrice(d.symbol, l.p)}</option>)}
                </select>
              </>
            )}
            <label htmlFor="al-price" className="label">Value</label>
            <input id="al-price" className="input num" type="number" step="any" inputMode="decimal" value={d.price} disabled={!!d.lineId}
              autoFocus={!d.lineId} onChange={(e) => patch({ price: e.target.value })} />
            <span className="label" id="al-trig">Trigger</span>
            <div className="al-seg" role="radiogroup" aria-labelledby="al-trig">
              <button type="button" role="radio" aria-checked={d.once} className="tb-btn" onClick={() => patch({ once: true })}>Only once</button>
              <button type="button" role="radio" aria-checked={!d.once} className="tb-btn" onClick={() => patch({ once: false })}>Every time</button>
            </div>
            <label htmlFor="al-exp" className="label">Expiration</label>
            <div className="al-exp">
              <label className="dfp-check"><input type="checkbox" checked={!d.expires} onChange={(e) => patch({ expires: e.target.checked ? '' : toLocalInput(Date.now() + 30 * 86400_000) })} />Open-ended</label>
              {d.expires && <input id="al-exp" className="input num" type="datetime-local" value={d.expires} onChange={(e) => patch({ expires: e.target.value })} />}
            </div>
          </div>
          <label htmlFor="al-msg" className="label">Message</label>
          <textarea id="al-msg" className="input al-msg" rows={3} maxLength={500} value={d.message} placeholder={`${tickerOf(d.symbol)} ${condText({ cond: d.cond, price: Number(d.price) || 0, lineId: d.lineId })}`}
            onChange={(e) => patch({ message: e.target.value })} />
          <p className="mute dfp-note">
            Checked against the quote every 30 s while the app is open{d.lineId ? '; the level follows the line' : ''}.
            {' '}{perm === 'granted' ? 'Desktop notifications on.' : perm === 'denied' ? 'Desktop notifications are blocked: a toast shows instead.' : perm === 'default' ? 'Saving asks to allow desktop notifications.' : ''}
          </p>
          {problem && <p className="kp-problem" role="alert">{problem}</p>}
          <div className="td-act">
            <button type="button" className="btn btn-quiet btn-sm" onClick={close}>Cancel</button>
            <button type="submit" className="btn btn-sm">{d.id ? 'Save' : 'Create'}</button>
          </div>
        </form>
      )}
    </Dialog>
  )
}

// ── the list ────────────────────────────────────────────────────────────────
export const openAlertsPanel = () => { alerts.set({ panel: true }); markAlertsSeen() }

export function AlertsPanel({ tz, symbol }: { tz: string; symbol: string }) {
  const open = alerts.use((s) => s.panel)
  const list = alerts.use((s) => s.list)
  const when = new Intl.DateTimeFormat('en-GB', { timeZone: tz, day: '2-digit', month: 'short', hour: '2-digit', minute: '2-digit', hourCycle: 'h23' })
  const active = list.filter((a) => a.status === 'active')
  const done = list.filter((a) => a.status !== 'active')
  const row = (a: Alert) => (
    <li key={a.id} className="al-row">
      <div className="al-what">
        <b className="num">{tickerOf(a.symbol)}</b>
        <span className="num">{condText(a)}</span>
        <span className="mute">
          {a.status === 'expired' ? 'Expired' : a.status === 'triggered' ? `Triggered ${when.format(a.fired.at(-1) ?? 0)}`
            : `${a.once ? 'Once' : 'Every time'}${a.expires ? ` · until ${when.format(a.expires)}` : ''}${a.fired.length ? ` · fired ${a.fired.length}×, last ${when.format(a.fired.at(-1)!)}` : ''}`}
        </span>
        {a.message && <span className="al-note">{a.message}</span>}
      </div>
      <div className="al-acts">
        {a.status !== 'active' && <button type="button" className="tb-btn tb-icon" onClick={() => restartAlert(a.id)} aria-label="Restart alert" title="Restart"><RotateCcw size={15} strokeWidth={1.6} /></button>}
        <button type="button" className="tb-btn tb-icon" onClick={() => editAlert(a.id)} aria-label="Edit alert" title="Edit"><Pencil size={15} strokeWidth={1.6} /></button>
        <button type="button" className="tb-btn tb-icon" onClick={() => removeAlert(a.id)} aria-label="Delete alert" title="Delete"><Trash2 size={15} strokeWidth={1.6} /></button>
      </div>
    </li>
  )
  return (
    <Dialog open={open} onClose={() => alerts.set({ panel: false })} label="Alerts" className="al-dlg">
      <div className="al-box">
        <header className="al-head">
          <strong>Alerts</strong>
          <button type="button" className="btn btn-sm" onClick={() => openAlertDialog(symbol)}>Create alert</button>
        </header>
        <h3 className="al-group">Active · {active.length}</h3>
        {active.length ? <ul className="al-list">{active.map(row)}</ul> : <p className="mute al-empty">No active alerts. ⌥A or the price scale's + adds one.</p>}
        {done.length > 0 && (
          <>
            <h3 className="al-group">Triggered and expired · {done.length}
              <button type="button" className="tb-btn al-clear" onClick={() => setList(active)}>Clear</button>
            </h3>
            <ul className="al-list">{done.map(row)}</ul>
          </>
        )}
        <p className="mute al-empty">Alerts live in this browser and only run while the app is open. They never place orders.</p>
      </div>
    </Dialog>
  )
}
