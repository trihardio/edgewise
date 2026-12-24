// Chart pieces shared by the Quant groups. Plain SVG and CSS, coloured from styles/tokens.css through the
// classes in views/quant.css. Every plot has a hover readout line above it instead of a floating tooltip.
import { useEffect, useLayoutEffect, useRef, useState, type CSSProperties, type PointerEvent, type ReactNode } from 'react'
import type { Query } from '../api'
import { Notice, Skeleton } from '../components/ui'

export const PAD = { l: 8, r: 48, t: 10, b: 22 } // value axis on the right, as on the price chart
export const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']

/** Width of the element, and its height (a chart in a panel that is stretched to its row grows into the spare height). */
export function useWidth() {
  const ref = useRef<HTMLDivElement>(null)
  const [box, setBox] = useState({ w: 0, h: 0 })
  useLayoutEffect(() => {
    const el = ref.current
    if (!el) return
    const ro = new ResizeObserver(([e]) => setBox({ w: Math.floor(e.contentRect.width), h: Math.floor(e.contentRect.height) }))
    ro.observe(el)
    return () => ro.disconnect()
  }, [])
  return [ref, box.w, box.h] as const
}
/** The style that lets a plot grow past `h` when its panel has spare height (quant.css: `.q-plot.is-grow`). */
export const grow = (h: number): CSSProperties => ({ height: h, ['--h' as string]: `${h}px` })

/** Round-number ticks between lo and hi. */
export function ticks(lo: number, hi: number, count = 5): number[] {
  const raw = (hi - lo) / count || 1
  const mag = 10 ** Math.floor(Math.log10(raw))
  const step = [1, 2, 2.5, 5, 10].map((m) => m * mag).find((s) => s >= raw)!
  const out: number[] = []
  for (let v = Math.ceil(lo / step) * step; v <= hi + step * 1e-6; v += step) out.push(+v.toFixed(10))
  return out
}

export function scale(d0: number, d1: number, r0: number, r1: number) {
  const k = d1 === d0 ? 0 : (r1 - r0) / (d1 - d0)
  return (v: number) => r0 + (v - d0) * k
}

export function extent(values: Iterable<number | null | undefined>): [number, number] {
  let lo = Infinity, hi = -Infinity
  for (const v of values) if (v !== null && v !== undefined && Number.isFinite(v)) { if (v < lo) lo = v; if (v > hi) hi = v }
  return lo > hi ? [0, 1] : [lo, hi]
}

export function padded([lo, hi]: [number, number], f = 0.08): [number, number] {
  const span = hi - lo || Math.abs(hi) || 1
  return [lo - span * f, hi + span * f]
}

/** Tick label that never rounds to a wrong value: 2.5 stays 2.5, 20 stays 20. */
export const tick = (v: number) => String(+v.toFixed(Number.isInteger(v) ? 0 : Number.isInteger(v * 10) ? 1 : 2))

/** A bordered panel (the shared `.panel` look) with its heading. `info` is an <Info> beside the heading (method, source, how
 *  to read it); `aside` sits on the heading's row, right-aligned (a picker or a short reading). */
export function Panel({ title, plain, aside, info, cls = '', children }: { title: string; plain?: ReactNode; aside?: ReactNode; info?: ReactNode; cls?: string; children: ReactNode }) {
  return (
    <section className={`panel q-panel ${cls}`} aria-label={title}>
      <header className="q-head"><h2 className="panel-head">{title}{info}</h2>{aside && <div className="q-aside">{aside}</div>}</header>
      {plain && <p className="plain">{plain}</p>}
      {children}
    </section>
  )
}

/** A heading-height row, then blocks no taller than 160px: a loading stand-in shaped like a panel's content. */
export function Placeholder({ blocks = [140, 140] }: { blocks?: number[] }) {
  return (
    <div className="q-ph" aria-hidden="true">
      <Skeleton w="40%" h={18} />
      {blocks.map((b, i) => <Skeleton key={i} h={Math.min(b, 160)} />)}
    </div>
  )
}

/** `n` flat panels of placeholders, for a grid that is still loading. */
export function PanelSkeletons({ n, blocks, cls = '' }: { n: number; blocks?: number[]; cls?: string }) {
  return <>{Array.from({ length: n }, (_, i) => <section key={i} className={`panel q-panel ${cls}`} aria-hidden="true"><div className="q-head" /><Placeholder blocks={blocks} /></section>)}</>
}

/** One query's three states: a placeholder while loading, the reason and a retry when it failed, the content when ready.
 *  `fallback` is the loading shape; without it a heading row and two short blocks stand in (never one tall slab). */
export function Ready<T>({ q, h, fallback, failed = 'This did not load', children }: { q: Query<T>; h: number; fallback?: ReactNode; failed?: string; children: (d: T) => ReactNode }) {
  if (q.data) return <>{children(q.data)}</>
  if (q.error) return (
    <Notice title={failed} action={<button type="button" className="btn btn-quiet btn-sm" onClick={q.refresh}>Try again</button>}>
      {q.error.message}
    </Notice>
  )
  return <><SlowNote />{fallback ?? <Placeholder blocks={h > 300 ? [160, 160, 64] : [140, 80]} />}</>
}

/** Grey blocks alone look stuck after a few seconds, so then a line says the work goes on. */
function SlowNote() {
  const [slow, setSlow] = useState(false)
  useEffect(() => {
    const id = setTimeout(() => setSlow(true), 3000)
    return () => clearTimeout(id)
  }, [])
  return slow ? <p className="q-slow arrive-fade" role="status">Still working on this. The first time in a day can take up to a minute; after that it opens at once.</p> : null
}

/** The line under a heading that names what the pointer is on; `idle` shows when it is on nothing. */
export const Readout = ({ children }: { children: ReactNode }) => <p className="q-readout num">{children}</p>

export interface Line { key: string; label: string; cls: string; pts: [number, number][] }

/** The x domain of some lines and three ticks at 10%, 50% and 90% of it. */
export function xAxis(lines: Line[]) {
  const xs = lines.flatMap((l) => l.pts.map((p) => p[0]))
  const lo = Math.min(...xs), hi = Math.max(...xs), span = hi - lo
  return { xDomain: [lo, hi] as [number, number], xTicks: [0.1, 0.5, 0.9].map((f) => lo + f * span) }
}

/** Lines on one shared y axis, with a crosshair. `tip` gets the hovered x and each line's value there (or null). */
export function LineChart({ lines, h: h0, xDomain, xTicks, xFmt, yFmt, idle, tip, label, zero = true, band }: {
  lines: Line[]; h: number; xDomain: [number, number]; xTicks: number[]; xFmt: (x: number) => string; yFmt: (y: number) => string
  idle: ReactNode; tip: (x: number, ys: (number | null)[]) => ReactNode; label: string; zero?: boolean
  /** an x window to shade, for example the week a report is about */
  band?: [number, number]
}) {
  const [ref, w, bh] = useWidth()
  const h = Math.max(h0, bh)
  const [at, setAt] = useState<number | null>(null)
  const [y0, y1] = padded(extent(lines.flatMap((l) => l.pts.map((p) => p[1]))))
  const x = scale(xDomain[0], xDomain[1], PAD.l, w - PAD.r), y = scale(y0, y1, h - PAD.b, PAD.t)
  const near = (l: Line, v: number) => {
    let best: [number, number] | null = null
    for (const p of l.pts) if (!best || Math.abs(p[0] - v) < Math.abs(best[0] - v)) best = p
    const gap = (xDomain[1] - xDomain[0]) / 40 // a line that has not reached the pointer yet has no value there
    return best && Math.abs(best[0] - v) <= gap ? best : null
  }
  const move = (e: PointerEvent<SVGSVGElement>) => {
    const px = e.clientX - e.currentTarget.getBoundingClientRect().left
    const v = xDomain[0] + (px - PAD.l) / Math.max(1, w - PAD.l - PAD.r) * (xDomain[1] - xDomain[0])
    setAt(Math.max(xDomain[0], Math.min(xDomain[1], v)))
  }
  const hits = at === null ? [] : lines.map((l) => near(l, at))
  return (
    <>
      <Readout>{at === null ? idle : tip(at, hits.map((p) => (p ? p[1] : null)))}</Readout>
      <div ref={ref} className="q-plot is-grow" style={grow(h0)}>
        {w > 0 && (
          <svg width={w} height={h} role="img" aria-label={label} onPointerMove={move} onPointerLeave={() => setAt(null)}>
            <g className="q-axis">
              {ticks(y0, y1, 5).map((v) => (
                <g key={v}><line className="q-gl" x1={PAD.l} x2={w - PAD.r} y1={y(v)} y2={y(v)} />
                  <text x={w - PAD.r + 6} y={y(v)} dy="0.32em">{yFmt(v)}</text></g>))}
              {xTicks.map((v) => <text key={v} x={x(v)} y={h - 6} textAnchor={v === xDomain[0] ? 'start' : 'middle'}>{xFmt(v)}</text>)}
            </g>
            {band && <rect className="q-band" x={x(band[0])} y={PAD.t} width={Math.max(2, x(band[1]) - x(band[0]))} height={h - PAD.t - PAD.b} />}
            {zero && y0 < 0 && y1 > 0 && <line className="q-zero" x1={PAD.l} x2={w - PAD.r} y1={y(0)} y2={y(0)} />}
            {lines.map((l) => (
              <polyline key={l.key} className={`q-line ${l.cls}`} points={l.pts.map((p) => `${x(p[0]).toFixed(1)},${y(p[1]).toFixed(1)}`).join(' ')} />))}
            {at !== null && <line className="q-cursor" x1={x(at)} x2={x(at)} y1={PAD.t} y2={h - PAD.b} />}
            {hits.map((p, i) => p && <circle key={lines[i].key} className={`q-dot ${lines[i].cls}`} cx={x(p[0])} cy={y(p[1])} r={4} />)}
          </svg>
        )}
      </div>
    </>
  )
}

export interface Bar { label: string; value: number | null; cls: string; mark?: string }

/** Vertical bars from a zero baseline. Twelve or fewer carry their value; `mark` puts a word over one bar. */
export function BarChart({ bars, h: h0, fmt, idle, tip, label }: {
  bars: Bar[]; h: number; fmt: (v: number) => string; idle: ReactNode; tip: (i: number) => ReactNode; label: string
}) {
  const [ref, w, bh] = useWidth()
  const h = Math.max(h0, bh)
  const [at, setAt] = useState<number | null>(null)
  const [lo, hi] = extent(bars.map((b) => b.value))
  const [y0, y1] = padded([Math.min(lo, 0), Math.max(hi, 0)], 0.16)
  const y = scale(y0, y1, h - PAD.b, PAD.t), slot = (w - PAD.l - PAD.r) / bars.length
  const bw = Math.min(46, slot * 0.62)
  return (
    <>
      <Readout>{at === null ? idle : tip(at)}</Readout>
      <div ref={ref} className="q-plot is-grow" style={grow(h0)}>
        {w > 0 && (
          <svg width={w} height={h} role="img" aria-label={label} onPointerLeave={() => setAt(null)}>
            <g className="q-axis">
              {ticks(y0, y1, 4).map((v) => (
                <g key={v}><line className="q-gl" x1={PAD.l} x2={w - PAD.r} y1={y(v)} y2={y(v)} />
                  <text x={w - PAD.r + 6} y={y(v)} dy="0.32em">{fmt(v)}</text></g>))}
            </g>
            {bars.map((b, i) => {
              const cx = PAD.l + slot * (i + 0.5), v = b.value
              const top = v === null ? y(0) : Math.min(y(v), y(0)), bh = v === null ? 0 : Math.abs(y(v) - y(0))
              return (
                <g key={b.label} onPointerEnter={() => setAt(i)}>
                  <rect className="q-hit" x={PAD.l + slot * i} y={PAD.t} width={slot} height={h - PAD.t - PAD.b} />
                  {v !== null && <rect className={`q-bar ${b.cls}`} data-on={at === i} x={cx - bw / 2} y={top} width={bw} height={Math.max(1, bh)} rx={2} />}
                  {v !== null && bars.length <= 12 && (
                    <text className="q-bar-val" x={cx} y={v >= 0 ? top - 5 : top + bh + 12} textAnchor="middle">{fmt(v)}</text>)}
                  {b.mark && <text className="q-bar-mark" x={cx} y={PAD.t + 2} textAnchor="middle">{b.mark}</text>}
                  <text className="q-axis-x" x={cx} y={h - 6} textAnchor="middle">{b.label}</text>
                </g>
              )
            })}
            <line className="q-zero is-base" x1={PAD.l} x2={w - PAD.r} y1={y(0)} y2={y(0)} />
          </svg>
        )}
      </div>
    </>
  )
}

/** Where a value sits between a low and a high (0 to 1). Always shown beside the number it describes. */
export function RangeBar({ pos, label }: { pos: number | null; label: string }) {
  if (pos === null) return <span className="mute">—</span>
  return <span className="q-range" role="img" aria-label={label}><i style={{ left: `${Math.max(0, Math.min(1, pos)) * 100}%` }} /></span>
}

/** A button row that picks one value: used for the asset, market and period switches above the charts. */
export function Pick<T extends string | number>({ options, value, onChange, label }: {
  options: readonly { key: T; label: string }[]; value: T; onChange: (v: T) => void; label: string
}) {
  return (
    <div className="seg num q-pick" role="group" aria-label={label}>
      {options.map((o) => (
        <button key={o.key} type="button" aria-pressed={o.key === value} onClick={() => onChange(o.key)}>{o.label}</button>))}
    </div>
  )
}
