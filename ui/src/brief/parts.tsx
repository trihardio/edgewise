// Small shared pieces of the Brief screen. Cards, tiles and tables come from desk/report.css; layout from views/brief.css.
import { useState, type CSSProperties, type ReactNode } from 'react'

/** A titled card that folds. Open by default; the button on the right of the heading collapses it to its title.
 *  `aria-label` is the title, so a screen reader can jump section to section. A folded panel is not rendered. */
export function Section({ title, aside, children, bare }: { title: string; aside?: ReactNode; children: ReactNode; bare?: boolean }) {
  const [open, setOpen] = useState(true)
  return (
    // `bare`: no outer card, for sections whose content is already cards (BarChart, Checklist)
    <section className={bare ? 'bf-sec bf-bare' : 'rep-card bf-sec'} aria-label={title} data-open={open}>
      <header className="rep-card-head bf-sec-head">
        <h2>{title}</h2>
        {aside ? <span className="mute">{aside}</span> : null}
        <button type="button" className="btn btn-quiet btn-sm bf-fold" aria-expanded={open} onClick={() => setOpen(!open)}
          aria-label={`${open ? 'Collapse' : 'Expand'} ${title}`}>{open ? 'Collapse' : 'Expand'}</button>
      </header>
      {open ? children : null}
    </section>
  )
}

export function Tile({ label, value, note, tone }: { label: string; value: ReactNode; note?: ReactNode; tone?: '' | 'up' | 'dn' }) {
  return (
    <li className="rep-tile">
      <span className="rep-tile-label">{label}</span>
      <b className={`rep-tile-value num ${tone ?? ''}`}>{value}</b>
      {note ? <span className="rep-tile-note">{note}</span> : null}
    </li>
  )
}

/** A word in a small box. `tone` adds a dot; the word is always there, so colour is never the only signal. */
export function Chip({ children, tone }: { children: ReactNode; tone?: 'up' | 'dn' | 'warn' }) {
  return (
    <span className="bf-chip" data-tone={tone}>
      {tone ? <i className="bf-dot" aria-hidden="true" /> : null}
      {children}
    </span>
  )
}

/** A line sample for chart legends, reusing report.css's `.rep-key`. */
export function Key({ colour, kind, children }: { colour: string; kind?: 'stop' | 'level'; children: ReactNode }) {
  return (
    <span className="bf-key">
      <span className="rep-key" data-kind={kind} style={{ '--key': colour } as CSSProperties} aria-hidden="true" />
      {children}
    </span>
  )
}

/** Flow label to a dot tone: accumulation up, distribution down, anything else none. */
export const flowTone = (label: string): 'up' | 'dn' | undefined =>
  /ACCUMULATION/i.test(label) ? 'up' : /DISTRIBUTION/i.test(label) ? 'dn' : undefined
