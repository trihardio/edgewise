// The controls on the chart's paper position, after TradingView's (Rassam's two screenshots, 2026-11-29): the size and
// live profit on the line and, on hover, close, reverse, the TP and SL tags to drag and the ring. A tag moves the level
// the position has, and TP adds a target to one without (its strategy has none); the levels' own labels drag too. Paper only: each action goes to
// Edgewise's paper broker, which checks it again.
import { ArrowUpDown, X } from 'lucide-react'
import { useEffect, useRef, useState, type PointerEvent } from 'react'
import { api, type PaperPosition } from '../api'
import { fmtNum, fmtPrice, fmtQty, fmtSigned, marketOf, refusalText, tickerOf, tone } from '../lib/format'
import { handChanged, handClosed, handOpened, paperChanged } from './paper'
import { PAPER_BLUE, PAPER_GREEN, PAPER_RED, pnlAt, snapPrice, type Level, type PaperLayer } from './paperlayer'
import { toast } from './state'

type Part = 'stop' | 'target'
const NAME = { stop: 'Stop', target: 'Target' } as const, SHORT = { stop: 'SL', target: 'TP' } as const
const why = (e: unknown) => (e instanceof Error ? e.message : String(e))

export function PaperLines({ layer, pos, last, dec }: { layer: PaperLayer; pos: PaperPosition; last: number | null; dec: number }) {
  const root = useRef<HTMLDivElement>(null)
  const rows = useRef<Partial<Record<Level, HTMLDivElement | null>>>({})
  const grab = useRef<{ part: Part; y: number; moved: boolean } | null>(null)
  const [hot, setHot] = useState(false)
  const [dragging, setDragging] = useState(false)
  const [busy, setBusy] = useState(false)
  const [sent, setSent] = useState(false) // a bot's position, close or reverse accepted: the exit fills at the next bar's open
  // a dragged level stays where it was dropped until the server's own level changes: a read that was already running
  // when it was dropped still brings the old one
  const [move, setMove] = useState<{ part: Part; price: number; from: number | null } | null>(null)
  if (move && !dragging && pos[move.part] !== move.from) setMove(null)

  const levels = { entry: pos.entry, stop: pos.stop, target: pos.target, ...(move ? { [move.part]: move.price } : {}) }
  const closing = sent || pos.closing !== null
  const market = marketOf(pos.symbol), idx = market === 'idx'
  const cash = (v: number | null) => (v === null ? '—' : fmtSigned(v, idx ? 0 : 2))
  const upnl = last === null ? pos.upnl : pnlAt(pos, last)

  useEffect(() => { layer.set(pos, levels) }, [layer, pos, levels.stop, levels.target]) // eslint-disable-line react-hooks/exhaustive-deps
  const timer = useRef(0)
  // kept apart: moving from the line onto a button, the button's enter event comes before the chart's leave event
  const at = useRef({ line: false, buttons: false })
  const heat = (where: 'line' | 'buttons', on: boolean) => {
    at.current[where] = on
    clearTimeout(timer.current)
    if (at.current.line || at.current.buttons) setHot(true)
    else timer.current = window.setTimeout(() => setHot(false), 250) // the pointer may be on its way to a button
  }
  useEffect(() => {
    layer.onNear = (near) => heat('line', near)
    layer.onPaint = (y, left, w, h) => {
      const el = root.current
      if (!el) return
      el.style.left = `${left}px`; el.style.width = `${w}px`; el.style.height = `${h}px`
      for (const k of ['entry', 'stop', 'target'] as const) {
        const row = rows.current[k], top = y[k]
        if (!row) continue
        row.style.visibility = top === null || top < 0 || top > h ? 'hidden' : 'visible'
        if (top !== null) row.style.transform = `translateY(${Math.round(top)}px)`
      }
    }
    return () => { layer.onNear = null; layer.onPaint = null; layer.set(null, null); clearTimeout(timer.current) }
  }, [layer])
  useEffect(() => {
    if (!dragging) return
    const esc = (e: KeyboardEvent) => { if (e.key === 'Escape') { grab.current = null; setDragging(false); setMove(null) } }
    window.addEventListener('keydown', esc)
    return () => window.removeEventListener('keydown', esc)
  }, [dragging])

  const act = async (fn: () => Promise<void>) => {
    setBusy(true)
    try { await fn() } catch (e) { toast(why(e)); setMove(null) } finally { setBusy(false); if (pos.hand) handChanged(); else paperChanged() }
  }
  const close = () => act(async () => {
    await api.paperClose(pos.id, last)
    if (pos.hand) { handClosed(pos.id); toast(`${tickerOf(pos.symbol)}: closed${last === null ? '' : ` at ${fmtPrice(pos.symbol, last)}`}`); return }
    setSent(true)
    toast(`${tickerOf(pos.symbol)}: closes at the next bar's open`)
  })
  const reverse = () => act(async () => {
    const out = await api.paperReverse(pos.id, last)
    if (out.ok && out.position) {
      handClosed(pos.id); handOpened(out.position)
      toast(`${tickerOf(pos.symbol)}: now ${out.position.side} from ${fmtPrice(pos.symbol, out.position.entry)}`)
      return
    }
    if (out.ok) setSent(true)
    toast(out.ok ? `${tickerOf(pos.symbol)}: turns ${pos.side === 'long' ? 'short' : 'long'} at the next bar's open`
      : `Not reversed. ${out.checks.filter((c) => !c.pass).map(refusalText).join('; ')}`)
  })
  const drag = (part: Part) => ({
    onPointerDown: (e: PointerEvent<HTMLElement>) => {
      if (e.button !== 0 || busy || closing) return
      e.preventDefault()
      e.currentTarget.setPointerCapture(e.pointerId)
      grab.current = { part, y: e.clientY, moved: false }
    },
    onPointerMove: (e: PointerEvent<HTMLElement>) => {
      const g = grab.current, box = root.current?.getBoundingClientRect()
      if (!g || !box || (!g.moved && Math.abs(e.clientY - g.y) < 3)) return
      const price = layer.priceAt(Math.max(0, Math.min(box.height, e.clientY - box.top)))
      if (price === null) return
      g.moved = true
      setDragging(true)
      setMove({ part, price: snapPrice(price, idx, dec), from: pos[part] })
    },
    onPointerUp: () => {
      const g = grab.current
      grab.current = null
      setDragging(false)
      if (!g?.moved || !move) return
      if (move.price === pos[part]) { setMove(null); return }
      act(async () => {
        await api.paperAmend(pos.id, { [part]: move.price })
        toast(`${NAME[part]} moved to ${fmtPrice(pos.symbol, move.price)}`)
      })
    },
    onPointerCancel: () => { grab.current = null; setDragging(false); setMove(null) },
  })

  const tag = (part: Part) => (
    <span className="pl-tag pl-hot" data-part={part} data-below={(part === 'stop') === (pos.side === 'long') || undefined} {...drag(part)}
      title={`Drag to ${pos[part] === null ? 'add a' : 'move the'} ${NAME[part].toLowerCase()} (or type it in the Paper panel)`}>
      <svg width="39" height="18" viewBox="0 0 39 18" aria-hidden="true">
        <path d="M3.5.5H31L38.5 9 31 17.5H3.5a3 3 0 0 1-3-3v-11a3 3 0 0 1 3-3Z" />
        {[5, 9, 13].flatMap((y) => [6, 9].map((x) => <circle key={`${x}-${y}`} cx={x} cy={y} r="0.9" />))}
        <text x="22" y="13" textAnchor="middle">{SHORT[part]}</text>
      </svg>
    </span>
  )
  const money = (v: number | null) => <span className={`pl-pnl num ${tone(v)}`}>{cash(v)}<small>{pos.currency ?? ''}</small></span>
  const show = (hot || dragging) && !closing
  return (
    <div ref={root} className="pl" data-hot={show || undefined} role="group"
      aria-label={`Paper ${pos.side} ${fmtQty(pos.qty)} ${tickerOf(pos.symbol)} at ${fmtNum(pos.entry, dec)}`}>
      {(['stop', 'target'] as const).filter((part) => levels[part] !== null).map((part) => (
        <div key={part} ref={(el) => { rows.current[part] = el }} className="pl-row" style={{ '--c': part === 'stop' ? PAPER_RED : PAPER_GREEN } as React.CSSProperties}>
          <span className="pl-pill" data-drag={!closing || undefined} {...drag(part)} title={closing ? undefined : `Drag to move the ${NAME[part].toLowerCase()}`}>
            <span className="pl-qty">{SHORT[part]}</span>{money(pnlAt(pos, levels[part] ?? pos.entry))}
          </span>
        </div>
      ))}
      <div ref={(el) => { rows.current.entry = el }} className="pl-row" data-entry style={{ '--c': pos.side === 'long' ? PAPER_BLUE : PAPER_RED } as React.CSSProperties}
        onPointerEnter={() => heat('buttons', true)} onPointerLeave={() => heat('buttons', false)}>
        {closing ? null : (
          <>
            <button type="button" className="pl-btn pl-hot" data-fill disabled={busy} onClick={close} aria-label="Close position" title="Close position (paper)"><X size={12} strokeWidth={2} /></button>
            {idx ? null : <button type="button" className="pl-btn pl-hot" disabled={busy} onClick={reverse} aria-label="Reverse position" title="Reverse position (paper)"><ArrowUpDown size={10} strokeWidth={2} /></button>}
          </>
        )}
        <span className="pl-main">
          {closing ? null : tag('target')}
          <span className="pl-pill"><span className="pl-qty num">{fmtQty(pos.qty)}{closing ? ' closing' : ''}</span>{money(upnl)}</span>
          {closing ? null : tag('stop')}
        </span>
        <i className="pl-ring pl-hot" aria-hidden="true" />
      </div>
    </div>
  )
}
