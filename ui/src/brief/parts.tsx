// Small shared pieces of the Brief screen. Cards, tiles and tables come from desk/report.css; layout from views/brief.css.
import { ChevronDown } from 'lucide-react'
import { useState, type CSSProperties, type ReactNode } from 'react'
import { Collapse, Info, More } from '../components/ui'

/** A bordered panel (the shared `.panel`) that folds. Open by default; the button at the right of the heading collapses
 *  it to its title. `aria-label` is the title, so a screen reader can jump panel to panel. A folded panel is not rendered.
 *  `cols` is its width in a twelve-column grid (`.bf-grid`, `.sa-body`); left out, it takes the whole row. `fill` lets a
 *  `.bf-foot` row sit at the panel's bottom when its row-mate is taller. */
export function Section({ title, aside, info, children, cols, fill }: { title: string; aside?: ReactNode; info?: ReactNode; children: ReactNode; bare?: boolean; cols?: 4 | 5 | 6 | 7 | 8; fill?: boolean }) {
  const [open, setOpen] = useState(true)
  return (
    <section className={cols ? `panel bf-sec bf-c${cols}` : 'panel bf-sec'} aria-label={title} data-open={open}>
      <h2 className="panel-head">
        {title}{info ? <Info label={`About ${title}`}>{info}</Info> : null}
        {aside ? <small>{aside}</small> : null}
        <button type="button" className="bf-fold" aria-expanded={open} onClick={() => setOpen(!open)}
          aria-label={`${open ? 'Collapse' : 'Expand'} ${title}`} title={open ? 'Collapse' : 'Expand'}>
          <ChevronDown size={14} strokeWidth={1.8} aria-hidden="true" />
        </button>
      </h2>
      <Collapse open={open}><div className="bf-sec-body" data-fill={fill || undefined}>{children}</div></Collapse>
    </section>
  )
}

/** `note` is one short line; anything longer goes in `info`, an (i) beside the label. */
export function Tile({ label, value, note, info, tone }: { label: string; value: ReactNode; note?: ReactNode; info?: ReactNode; tone?: '' | 'up' | 'dn' }) {
  return (
    <li className="rep-tile">
      <span className="rep-tile-label">{label}{info ? <Info label={`About ${label}`}>{info}</Info> : null}</span>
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

/** Text budget: the first sentence is shown, the rest sits behind `More`. */
export function Lead({ text, className = 'sa-do selectable', label = 'More', prefix }: { text: string; className?: string; label?: string; prefix?: ReactNode }) {
  const m = /^(.+?[.!?])\s+(?=[A-Z“(])([\s\S]+)$/.exec(text)
  return (
    <>
      <p className={className}>{prefix}{m ? m[1] : text}</p>
      {m ? <More label={label}><p>{m[2]}</p></More> : null}
    </>
  )
}
