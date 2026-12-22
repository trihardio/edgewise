// Small shared pieces of the Brief screen. Cards, tiles and tables come from desk/report.css; layout from views/brief.css.
import { ChevronDown } from 'lucide-react'
import { useState, type CSSProperties, type ReactNode } from 'react'
import { Collapse, Info, More } from '../components/ui'

/** A bordered panel (the shared `.panel`) that folds. Open by default; the button at the right of the heading collapses
 *  it to its title. `aria-label` is the title, so a screen reader can jump panel to panel. A folded panel is not rendered.
 *  `cols` is its width in a twelve-column grid (`.bf-grid`, `.sa-body`); left out, it takes the whole row. `fill` lets a
 *  `.bf-foot` row sit at the panel's bottom when its row-mate is taller. */
export function Section({ title, aside, info, children, cols, fill, closed, plain }: { title: string; aside?: ReactNode; info?: ReactNode; children: ReactNode; bare?: boolean; cols?: 4 | 5 | 6 | 7 | 8; fill?: boolean; closed?: boolean; plain?: ReactNode }) {
  const [open, setOpen] = useState(!closed)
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
      <Collapse open={open}><div className="bf-sec-body" data-fill={fill || undefined}>{plain ? <p className="plain">{plain}</p> : null}{children}</div></Collapse>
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

/** The top of a tab: the answer in plain words, then the few figures behind it. `children` is the honest status. */
export function Answer({ say, sub, figs, children }: { say: ReactNode; sub?: ReactNode; figs?: { label: ReactNode; value: ReactNode; note?: ReactNode; tone?: string }[]; children?: ReactNode }) {
  return (
    <section className="panel bf-answer" aria-label="The answer">
      <p className="bf-say selectable">{say}</p>
      {sub ? <p className="bf-say-sub selectable">{sub}</p> : null}
      {figs?.length ? (
        <dl>{figs.map((f, i) => <div key={i}><dt>{f.label}</dt><dd className={`num ${f.tone ?? ''}`}>{f.value}</dd>{f.note ? <dd className="bf-say-note">{f.note}</dd> : null}</div>)}</dl>
      ) : null}
      {children ? <div className="bf-say-foot">{children}</div> : null}
    </section>
  )
}

/** A compact line that opens its detail in place. The detail is not rendered until asked for. */
export function Row({ id, label, head, children }: { id?: string; label: string; head: ReactNode; children: ReactNode }) {
  const [open, setOpen] = useState(false)
  return (
    <div className="bf-row" id={id} data-open={open}>
      <button type="button" className="bf-row-btn" aria-expanded={open} aria-label={`${open ? 'Close' : 'Open'} ${label}`} onClick={() => setOpen(!open)}>
        {head}<ChevronDown size={14} strokeWidth={1.8} aria-hidden="true" />
      </button>
      <Collapse open={open}>{children}</Collapse>
    </div>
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
