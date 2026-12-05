// The small charts in the Chart screen's symbol details panel: performance tiles, seasonal lines, EPS dots and the
// technical-rating gauges. SVG only, colours from tokens.css. The maths is in lib/details.ts.
import { useState } from 'react'
import type { SymbolDetailsData } from '../api'
import { epsLabel, PERF_KEYS, ratingOf, seasonValueAt, type Group, type RatingLabel, type SeasonLine } from '../lib/details'
import { fmtPct, tone } from '../lib/format'

// ── performance ────────────────────────────────────────────────────────────────────────
export function PerfTiles({ rows }: { rows: { key: (typeof PERF_KEYS)[number]; ret: number | null }[] }) {
  return (
    <div className="sd-perf arrive-fade">
      {rows.map(({ key, ret }) => (
        <div key={key} className={'sd-tile ' + (ret == null ? '' : tone(ret))} data-flat={ret != null && Math.abs(ret) < 0.005}>
          <b className="num">{ret == null ? '—' : fmtPct(ret, 2)}</b>
          <span>{key}</span>
        </div>
      ))}
    </div>
  )
}

// ── seasonals ──────────────────────────────────────────────────────────────────────────
const W = 280
const H = 120
const PAD = { l: 4, r: 4, t: 8, b: 16 }
const MONTHS = [['Jan', 1], ['Mar', 60], ['May', 121], ['Jul', 182], ['Sep', 244], ['Nov', 305]] as const
const LINE_COLOURS = ['var(--ind-3)', 'var(--ind-2)', 'var(--accent)'] // two years ago, last year, this year
const dayLabel = (day: number) => new Date(Date.UTC(2023, 0, day)).toLocaleDateString('en-GB', { day: 'numeric', month: 'short', timeZone: 'UTC' })

export function SeasonalChart({ lines }: { lines: SeasonLine[] }) {
  const [hover, setHover] = useState<number | null>(null)
  const all = lines.flatMap((l) => l.points.map((p) => p[1]))
  const lo = Math.min(0, ...all)
  const hi = Math.max(0, ...all)
  const span = hi - lo || 1
  const x = (d: number) => PAD.l + ((d - 1) / 364) * (W - PAD.l - PAD.r)
  const y = (v: number) => PAD.t + (1 - (v - lo) / span) * (H - PAD.t - PAD.b)
  const colour = (i: number) => LINE_COLOURS[LINE_COLOURS.length - lines.length + i]
  const move = (e: React.PointerEvent<SVGSVGElement>) => {
    const r = e.currentTarget.getBoundingClientRect()
    const d = Math.round(1 + (((e.clientX - r.left) / r.width) * W - PAD.l) / (W - PAD.l - PAD.r) * 364)
    setHover(Math.min(365, Math.max(1, d)))
  }
  const now = lines[lines.length - 1]
  return (
    <div className="sd-season arrive-fade">
      <ul className="sd-legend">
        {[...lines].reverse().map((l, k) => {
          const i = lines.length - 1 - k
          const v = hover != null ? seasonValueAt(l, hover) : l.points[l.points.length - 1]?.[1] ?? null
          return (
            <li key={l.year}>
              <i style={{ background: colour(i) }} aria-hidden="true" />{l.year}
              <span className={'num ' + tone(v)}>{v == null ? '—' : fmtPct(v, 1)}</span>
            </li>
          )
        })}
      </ul>
      <svg viewBox={`0 0 ${W} ${H}`} role="img" aria-label={`Cumulative return by day of year, ${lines.map((l) => l.year).join(', ')}`}
        onPointerMove={move} onPointerLeave={() => setHover(null)}>
        <line x1={PAD.l} x2={W - PAD.r} y1={y(0)} y2={y(0)} className="sd-zero" />
        {MONTHS.map(([m, d]) => <text key={m} x={x(d)} y={H - 3} className="sd-axis">{m}</text>)}
        {lines.map((l, i) => (
          <polyline key={l.year} fill="none" stroke={colour(i)} strokeWidth={i === lines.length - 1 ? 1.8 : 1.3} strokeLinejoin="round"
            opacity={i === lines.length - 1 ? 1 : 0.85} points={l.points.map(([d, v]) => `${x(d).toFixed(1)},${y(v).toFixed(1)}`).join(' ')} />
        ))}
        {hover != null && <line x1={x(hover)} x2={x(hover)} y1={PAD.t} y2={H - PAD.b} className="sd-cursor" />}
        {hover != null && <text x={W - PAD.r} y={H - 3} textAnchor="end" className="sd-axis sd-hint">{dayLabel(hover)}</text>}
        {hover == null && now && <circle cx={x(now.points[now.points.length - 1][0])} cy={y(now.points[now.points.length - 1][1])} r={2.6} fill={colour(lines.length - 1)} />}
      </svg>
    </div>
  )
}

// ── EPS ────────────────────────────────────────────────────────────────────────────────
export function EpsChart({ rows, currency }: { rows: SymbolDetailsData['eps']; currency: string | null }) {
  const vals = rows.flatMap((r) => [r.actual, r.estimate]).filter((v): v is number => v != null)
  if (!vals.length) return null
  const lo = Math.min(...vals)
  const hi = Math.max(...vals)
  const span = hi - lo || Math.abs(hi) || 1
  const pl = 6
  const pr = 6
  const step = (W - pl - pr) / rows.length
  const cx = (i: number) => pl + step * (i + 0.5)
  const y = (v: number) => 10 + (1 - (v - lo + span * 0.1) / (span * 1.2)) * 82
  const f = (v: number | null) => (v == null ? '—' : v.toFixed(2))
  return (
    <div className="sd-eps arrive-fade">
      <ul className="sd-legend">
        <li><i className="sd-dot" data-kind="beat" aria-hidden="true" />Reported</li>
        <li><i className="sd-dot" data-kind="est" aria-hidden="true" />Estimate</li>
        {currency && <li className="mute">{currency} per share</li>}
      </ul>
      <svg viewBox={`0 0 ${W} 118`} role="img" aria-label="Earnings per share, reported against estimate, by quarter">
        {lo < 0 && hi > 0 && <line x1={pl} x2={W - pr} y1={y(0)} y2={y(0)} className="sd-zero" />}
        {rows.map((r, i) => {
          const next = r.actual == null
          const kind = r.actual != null && r.estimate != null && r.actual < r.estimate ? 'miss' : 'beat'
          const tip = next ? `Next report: estimate ${f(r.estimate)}` : `Reported ${f(r.actual)} · estimate ${f(r.estimate)}`
          return (
            <g key={r.period}>
              <title>{`${epsLabel(r.period)}: ${tip}`}</title>
              {r.estimate != null && <circle cx={cx(i)} cy={y(r.estimate)} r={4.5} className="sd-dot-svg" data-kind="est" />}
              {r.actual != null && <circle cx={cx(i)} cy={y(r.actual)} r={4.5} className="sd-dot-svg" data-kind={kind} />}
              <text x={cx(i)} y={112} className="sd-axis" textAnchor="middle">{(rows.length - 1 - i) % 2 === 0 ? (next ? 'Next' : epsLabel(r.period)) : ''}</text>
            </g>
          )
        })}
      </svg>
    </div>
  )
}

// ── technical gauges ───────────────────────────────────────────────────────────────────
const ZONES = ['var(--down)', 'color-mix(in srgb, var(--down) 55%, var(--mute))', 'var(--faint)', 'color-mix(in srgb, var(--up) 60%, var(--mute))', 'var(--up)']
const point = (r: number, deg: number): [number, number] => [50 + r * Math.cos((deg * Math.PI) / 180), 50 - r * Math.sin((deg * Math.PI) / 180)]
const arc = (r: number, a0: number, a1: number) => {
  const [x0, y0] = point(r, a0)
  const [x1, y1] = point(r, a1)
  return `M${x0.toFixed(2)} ${y0.toFixed(2)} A${r} ${r} 0 0 1 ${x1.toFixed(2)} ${y1.toFixed(2)}`
}
const toneOf = (l: RatingLabel) => (l.endsWith('buy') ? 'up' : l.endsWith('sell') ? 'dn' : '')

export function Gauge({ title, g, big }: { title: string; g: Group | null; big?: boolean }) {
  const label = g ? ratingOf(g.score) : null
  const angle = g ? 180 - ((g.score + 1) / 2) * 180 : 90
  const [nx, ny] = point(big ? 30 : 28, angle)
  return (
    <figure className="sd-gauge" data-big={big}>
      <svg viewBox="0 0 100 58" role="img" aria-label={`${title}: ${label ?? 'no data'}`}>
        {ZONES.map((c, i) => <path key={i} d={arc(42, 180 - i * 36 - 1.5, 180 - (i + 1) * 36 + 1.5)} stroke={c} strokeWidth={7} fill="none" opacity={g ? 1 : 0.35} />)}
        {g && <><line x1={50} y1={50} x2={nx} y2={ny} stroke="var(--text-1)" strokeWidth={2.2} strokeLinecap="round" /><circle cx={50} cy={50} r={3.4} fill="var(--text-1)" /></>}
      </svg>
      <figcaption>
        <b className={label ? toneOf(label) : 'mute'}>{label ?? '—'}</b>
        <span>{title}</span>
      </figcaption>
    </figure>
  )
}
