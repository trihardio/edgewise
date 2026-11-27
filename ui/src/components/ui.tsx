// Shared building blocks. Styles live in styles/base.css.
import { Info as InfoIcon } from 'lucide-react'
import { useEffect, useId, useRef, useState, type ReactNode } from 'react'
import type { Gate, Verdict } from '../api'
import { fmtGate, GATE_LABELS, verdictWord } from '../lib/format'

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

export function Segmented<T extends string>({ options, value, onChange, label, show = (o) => o }: {
  options: readonly T[]; value: T; onChange: (v: T) => void; label: string; show?: (o: T) => string
}) {
  return (
    <div className="seg num" role="group" aria-label={label}>
      {options.map((o) => (
        <button key={o} type="button" aria-pressed={o === value} onClick={() => onChange(o)}>{show(o)}</button>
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
  const id = useId()
  const btn = useRef<HTMLButtonElement>(null)
  const pop = useRef<HTMLSpanElement>(null)
  useEffect(() => {
    const p = pop.current!
    const place = (e: Event) => {
      if ((e as ToggleEvent).newState !== 'open') return
      const r = btn.current!.getBoundingClientRect()
      const below = r.bottom + 6
      p.style.left = `${Math.max(8, Math.min(r.left, window.innerWidth - p.offsetWidth - 8))}px`
      p.style.top = `${below + p.offsetHeight > window.innerHeight - 8 ? Math.max(8, r.top - p.offsetHeight - 6) : below}px`
    }
    p.addEventListener('toggle', place)
    return () => p.removeEventListener('toggle', place)
  }, [])
  return (
    <>
      <button ref={btn} type="button" className="info-btn" popoverTarget={id} aria-label={label} title={label}>
        <InfoIcon size={14} strokeWidth={1.6} aria-hidden="true" />
      </button>
      <span ref={pop} id={id} popover="auto" className="info-pop selectable" role="note">{children}</span>
    </>
  )
}

/** Detail most days do not need: closed until asked for, opened in place. */
export function More({ label, children }: { label: string; children: ReactNode }) {
  return (
    <details className="more">
      <summary>{label}</summary>
      <div className="more-body selectable">{children}</div>
    </details>
  )
}
