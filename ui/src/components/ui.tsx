// Shared building blocks. Styles live in styles/base.css.
import { Info as InfoIcon } from 'lucide-react'
import { useEffect, useId, useRef, useState, type ReactNode } from 'react'
import type { Gate, Verdict } from '../api'
import { fmtGate, GATE_LABELS, verdictWord } from '../lib/format'
import { GLOSSARY, type TermKey } from '../lib/glossary'

/** A ring that is filled when a test was passed. Always paired with words; never colour alone. */
export function Seal({ on, large, children, delay = 0, instant }: {
  on: boolean; large?: boolean; children?: ReactNode; delay?: number; instant?: boolean
}) {
  // the stamp (base.css) lands with the fill, so both take the same delay
  const style = instant ? { transition: 'none', animation: 'none' } : delay ? { transitionDelay: `${delay}ms`, animationDelay: `${delay}ms` } : undefined
  return (
    <i className={large ? 'seal seal-lg' : 'seal'} data-on={on} style={style} aria-hidden="true">
      {children}
    </i>
  )
}

/** `off`: options that cannot be picked here, each with the reason, which is its tooltip. */
export function Segmented<T extends string>({ options, value, onChange, label, show = (o) => o, off }: {
  options: readonly T[]; value: T; onChange: (v: T) => void; label: string; show?: (o: T) => string; off?: Partial<Record<T, string>>
}) {
  return (
    <div className="seg num" role="group" aria-label={label}>
      {options.map((o) => (
        <button key={o} type="button" aria-pressed={o === value} onClick={() => onChange(o)} disabled={!!off?.[o]} title={off?.[o]}
          style={off?.[o] ? { color: 'var(--faint)', cursor: 'not-allowed' } : undefined}>{show(o)}</button>
      ))}
    </div>
  )
}

/** Error, empty and "not yet" states: a title that names the situation, then what to do. */
export function Notice({ title, children, action }: { title: string; children?: ReactNode; action?: ReactNode }) {
  return (
    <div className="notice" role="status">
      <b>{title}</b>
      {children && <p>{children}</p>}
      {action}
    </div>
  )
}

export function Skeleton({ w = '100%', h = 14 }: { w?: number | string; h?: number }) {
  return <div className="skeleton" style={{ width: w, height: h }} aria-hidden="true" />
}

/**
 * Gate rows with their seals. When `stampKey` changes (a new result landed) the seals fill one
 * after another: the app's one authored motion.
 */
export function GateList({ gates, stampKey }: { gates: Record<string, Gate>; stampKey: string | number }) {
  const [stamped, setStamped] = useState(false)
  useEffect(() => {
    setStamped(false)
    // two frames: the cleared seals must paint once before they start to fill
    let id = requestAnimationFrame(() => { id = requestAnimationFrame(() => setStamped(true)) })
    return () => cancelAnimationFrame(id)
  }, [stampKey])

  // passed gates first, so the filled seals read as one run
  const rows = Object.entries(gates).sort(([, a], [, b]) => Number(b.pass) - Number(a.pass))
  return (
    <ul style={{ listStyle: 'none', padding: 0 }}>
      {rows.map(([name, g], i) => (
        <li className="gate" key={name}>
          <Seal on={stamped && g.pass} delay={i * 90} instant={!stamped} />
          <span>{GATE_LABELS[name] ?? name}<span className="sr-only">{g.pass ? ', passed' : ', not passed'}</span></span>
          <b className="num">{fmtGate(name, g.value, g.threshold)}</b>
        </li>
      ))}
    </ul>
  )
}

/** The engine's own verdict word beside a large seal showing gates passed. */
export function VerdictSeal({ verdict, passed, total, note }: { verdict: Verdict; passed: number; total: number; note?: ReactNode }) {
  return (
    <div style={{ display: 'flex', alignItems: 'center', gap: 14 }}>
      <Seal on={passed === total} large>{passed}/{total}</Seal>
      <div>
        <b style={{ fontSize: 22, letterSpacing: '0.04em', display: 'block', lineHeight: 1.2 }}>{verdictWord(verdict)}</b>
        <span className="sr-only">{passed} of {total} gates passed. </span>
        {note && <span className="mute">{note}</span>}
      </div>
    </div>
  )
}

/**
 * A small (i) button that keeps a long explanation one click away instead of on the page (method, sources,
 * caveats). Native popover: light dismiss and Esc come free. Inline content only: it can sit inside a heading,
 * a paragraph or a table cell.
 */
export function Info({ label = 'How to read this', children }: { label?: string; children: ReactNode }) {
  return <Pop label={label} className="info-btn" face={<InfoIcon size={14} strokeWidth={1.6} aria-hidden="true" />}>{children}</Pop>
}

/** A trading word with its plain meaning one click away (lib/glossary.ts). Explain mode underlines it. */
export function Term({ k, children }: { k: TermKey; children?: ReactNode }) {
  const [name, meaning] = GLOSSARY[k]
  return <Pop label={`${name}: what it means`} className="term" face={children ?? name}><b>{name}.</b> {meaning}</Pop>
}

function Pop({ label, className, face, children }: { label: string; className: string; face: ReactNode; children: ReactNode }) {
  const id = useId()
  const btn = useRef<HTMLButtonElement>(null)
  const pop = useRef<HTMLSpanElement>(null)
  useEffect(() => {
    const p = pop.current!
    const place = (e: Event) => {
      if ((e as ToggleEvent).newState !== 'open') return
      const r = btn.current!.getBoundingClientRect()
      const below = r.bottom + 6
      const above = below + p.offsetHeight > window.innerHeight - 8
      const left = Math.max(8, Math.min(r.left, window.innerWidth - p.offsetWidth - 8))
      p.style.left = `${left}px`
      p.style.top = `${above ? Math.max(8, r.top - p.offsetHeight - 6) : below}px`
      // it grows out of the (i) it came from: above or below, at the button's x
      p.style.transformOrigin = `${r.left + r.width / 2 - left}px ${above ? '100%' : '0'}`
    }
    p.addEventListener('toggle', place)
    return () => p.removeEventListener('toggle', place)
  }, [])
  return (
    <>
      {/* inside a sortable header or a row that opens something, only this popover answers the click */}
      <button ref={btn} type="button" className={className} popoverTarget={id} aria-label={className === 'info-btn' ? label : undefined} title={label} onClick={(e) => e.stopPropagation()}>
        {face}
      </button>
      <span ref={pop} id={id} popover="auto" className="info-pop selectable" role="note">{children}</span>
    </>
  )
}

/**
 * Keeps something React shows and hides on screen long enough to leave: 'open' while shown, 'leaving' for `ms`
 * after `open` turns false (render it with data-leaving, see .float-in in base.css), then null (unmount).
 */
export function usePresence(open: boolean, ms = 110): 'open' | 'leaving' | null {
  const [shown, setShown] = useState(open)
  if (open && !shown) setShown(true) // decided in render, so the closing frame never drops the element
  useEffect(() => {
    if (open || !shown) return
    const id = window.setTimeout(() => setShown(false), ms)
    return () => window.clearTimeout(id)
  }, [open, shown, ms])
  return open ? 'open' : shown ? 'leaving' : null
}

/**
 * A section React opens and closes in place (a toggle, not a <details>): it grows to its content and shrinks
 * back. Only a toggle animates it; a section that is open when the screen loads is simply there.
 */
export function Collapse({ open, className, children }: { open: boolean; className?: string; children: ReactNode }) {
  const state = usePresence(open, 180) // --dur-pop, the fold's closing time
  const toggled = useRef(false)
  const first = useRef(open)
  if (open !== first.current) toggled.current = true
  if (!state) return null
  return (
    <div className={className ? `collapse ${className}` : 'collapse'} data-open={state === 'open'} data-enter={toggled.current || undefined} inert={state !== 'open'}>
      <div className="collapse-in">{children}</div>
    </div>
  )
}

/** Detail most days do not need: closed until asked for, opened in place. */
export function More({ label, wide, children }: { label: string; wide?: boolean; children: ReactNode }) {
  return (
    <details className="more">
      <summary>{label}</summary>
      <div className={`more-body selectable${wide ? ' wide' : ''}`}>{children}</div>
    </details>
  )
}

/** The title strip on top of every screen: its name, a few live numbers (Stat), then its tabs and actions. */
export function PageBar({ title, stats, children }: { title: string; stats?: ReactNode; children?: ReactNode }) {
  return (
    <div className="pagebar">
      <h1 className="pagebar-title">{title}</h1>
      {stats && <div className="pagebar-stats">{stats}</div>}
      {children && <div className="pagebar-end">{children}</div>}
    </div>
  )
}
export const Stat = ({ label, children }: { label: string; children: ReactNode }) => (
  <span className="pb-stat"><span>{label}</span><b className="num">{children}</b></span>
)
/** A panel with its heading and, at the right of the heading, one short note (a unit, a date, a legend). `plain` is one
 *  sentence for someone who has never seen this panel: what it shows and what to do with it (Explain mode only). */
export function Panel({ title, note, plain, className, children }: { title: string; note?: ReactNode; plain?: ReactNode; className?: string; children: ReactNode }) {
  return (
    <section className={className ? `panel ${className}` : 'panel'}>
      <h2 className="panel-head">{title}{note && <small>{note}</small>}</h2>
      {plain && <p className="plain">{plain}</p>}
      {children}
    </section>
  )
}
