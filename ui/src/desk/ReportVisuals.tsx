// The report window's visuals, drawn from the answer's checked `edgewise` block (desk/answer.ts): stat tiles, a real
// candle chart with the levels, bar comparisons, a score breakdown and a checklist. Colours are tokens; text stays in
// text tokens and status always comes with an icon and words, never colour alone.
import { CandlestickSeries, createChart, CrosshairMode, LineStyle } from 'lightweight-charts'
import { AlertTriangle, Check, CircleCheck, CircleX, X } from 'lucide-react'
import { useEffect, useRef, useState, type CSSProperties, type ReactNode } from 'react'
import { api, useQuery, type Candles } from '../api'
import { cssVar } from '../components/PriceChart'
import { Notice, Segmented, Skeleton } from '../components/ui'
import { fmtNum, fmtPct, fmtPrice, priceDecimals, tickerOf } from '../lib/format'
import { rMultiples, type Bars, type Check as CheckItem, type Level, type Metric, type Scores, type Tone } from './answer'

const ICON = { size: 14, strokeWidth: 1.8, 'aria-hidden': true } as const
const TONE_ICON: Record<Tone, ReactNode> = {
  good: <CircleCheck {...ICON} />, bad: <CircleX {...ICON} />, warn: <AlertTriangle {...ICON} />, neutral: null,
}
const TONE_WORD: Record<Tone, string> = { good: 'good', bad: 'bad', warn: 'caution', neutral: '' }

/** Up to 1 place from 100, 2 from 1, 3 below 1, trailing zeros dropped: 2, 2.5, 29.5, 0.031. */
const places = (v: number) => (Math.abs(v) >= 100 ? 1 : Math.abs(v) >= 1 ? 2 : 3)
const trim = (s: string) => (s.includes('.') ? s.replace(/\.?0+$/, '') : s)
// %, R, x, bps and "/10" sit on the number; a word unit gets a space
const withUnit = (text: string, unit?: string) => (!unit ? text : /^(%|R|x|bps|\/.*)$/.test(unit) ? text + unit : `${text} ${unit}`)
export const fmtValue = (v: number | string, unit?: string) => withUnit(typeof v === 'number' ? trim(fmtNum(v, places(v))) : v, unit)

export function VerdictChip({ verdict, tone = 'neutral' }: { verdict: string; tone?: Tone }) {
  return <span className="rep-verdict" data-tone={tone}>{TONE_ICON[tone]}{verdict}</span>
}

export function MetricTiles({ metrics, compact }: { metrics: Metric[]; compact?: boolean }) {
  return (
    <ul className="rep-tiles" data-compact={compact || undefined}>
      {metrics.map((m, i) => (
        <li key={i} className="rep-tile" data-tone={m.tone}>
          <span className="rep-tile-label">{m.label}</span>
          <b className="rep-tile-value">{fmtValue(m.value, m.unit)}</b>
          {!compact && (m.note || (m.tone && m.tone !== 'neutral')) && (
            <span className="rep-tile-note">
              {m.tone && <span className="rep-tone" data-tone={m.tone}>{TONE_ICON[m.tone]}<span className="sr-only">{TONE_WORD[m.tone]}</span></span>}
              {m.note}
            </span>
          )}
        </li>
      ))}
    </ul>
  )
}

// ── price chart with the levels ──────────────────────────────────────────────
const LEVEL_COLOR: Record<Level['kind'], string> = { entry: '--text-1', stop: '--down', target: '--up', level: '--ind-3' }
const LEVEL_WORD: Record<Level['kind'], string> = { entry: 'Entry', stop: 'Stop', target: 'Target', level: 'Level' }

export function LevelsChart({ symbol, tf, levels }: { symbol: string; tf: string; levels: Level[] }) {
  const q = useQuery<Candles>(`report-candles:${symbol}:${tf}`, () => api.candles(symbol, tf, 200))
  const box = useRef<HTMLDivElement>(null)
  const candles = q.data?.candles

  useEffect(() => {
    if (!box.current || !candles?.length) return
    const last = candles[candles.length - 1].c
    const dec = priceDecimals(symbol, last)
    const line = cssVar('--line'), text = cssVar('--chart-scale-text')
    // shortcut: the time axis is UTC, not the display zone the main chart uses; fine for a report preview
    const chart = createChart(box.current, {
      autoSize: true,
      layout: { background: { color: cssVar('--chart-bg') }, textColor: text, fontFamily: cssVar('--font'), fontSize: 11 },
      grid: { vertLines: { color: cssVar('--chart-grid') }, horzLines: { color: cssVar('--chart-grid') } },
      rightPriceScale: { borderColor: line, scaleMargins: { top: 0.08, bottom: 0.08 } },
      timeScale: { borderColor: line, timeVisible: !/[dw]$/.test(tf), rightOffset: 4 },
      crosshair: { mode: CrosshairMode.Normal },
      localization: { priceFormatter: (p: number) => fmtNum(p, dec) },
    })
    const up = cssVar('--chart-up'), dn = cssVar('--chart-down')
    const prices = levels.map((l) => l.price)
    const series = chart.addSeries(CandlestickSeries, {
      upColor: up, downColor: dn, borderUpColor: up, borderDownColor: dn, wickUpColor: up, wickDownColor: dn,
      priceFormat: { type: 'price', precision: dec, minMove: 1 / 10 ** dec },
      // keep every level on screen, even one far from the recent bars
      autoscaleInfoProvider: (base: () => { priceRange: { minValue: number; maxValue: number } } | null) => {
        const r = base()
        if (!r || !prices.length) return r
        return { ...r, priceRange: { minValue: Math.min(r.priceRange.minValue, ...prices), maxValue: Math.max(r.priceRange.maxValue, ...prices) } }
      },
    })
    series.setData(candles.map((b) => ({ time: b.t as never, open: b.o, high: b.h, low: b.l, close: b.c })))
    for (const l of levels) {
      series.createPriceLine({
        price: l.price, title: l.label, color: cssVar(LEVEL_COLOR[l.kind]), lineWidth: 1, axisLabelVisible: true,
        lineStyle: l.kind === 'level' ? LineStyle.Dotted : l.kind === 'entry' ? LineStyle.Solid : LineStyle.Dashed,
      })
    }
    chart.timeScale().setVisibleLogicalRange({ from: candles.length - 120, to: candles.length + 4 })
    return () => chart.remove()
  }, [candles, levels, symbol, tf])

  const last = candles?.length ? candles[candles.length - 1].c : null
  const rs = rMultiples(levels)
  const sorted = [...levels].sort((a, b) => b.price - a.price)
  return (
    <section className="rep-card rep-chart" aria-label={`${tickerOf(symbol)} ${tf} chart with the plan's levels`}>
      <header className="rep-card-head">
        <h3>{tickerOf(symbol)} <span className="mute">· {tf}</span></h3>
        {last !== null && <span className="mute num">Last {fmtPrice(symbol, last)}</span>}
      </header>
      <div className="rep-chart-body">
        <div className="rep-chart-pane">
          {q.error && !candles ? (
            <Notice title={`${tickerOf(symbol)} ${tf} bars didn't load`}>{q.error.message}</Notice>
          ) : !candles ? <Skeleton h={300} /> : <div ref={box} className="rep-chart-canvas" />}
        </div>
        {levels.length > 0 && (
          <table className="rep-levels">
            <thead><tr><th scope="col">Level</th><th scope="col">Price</th><th scope="col">From last</th>{rs && <th scope="col">R</th>}</tr></thead>
            <tbody>
              {sorted.map((l, i) => (
                <tr key={i}>
                  <th scope="row">
                    <span className="rep-key" data-kind={l.kind} style={{ '--key': `var(${LEVEL_COLOR[l.kind]})` } as CSSProperties} aria-hidden="true" />
                    {l.label}<span className="sr-only"> ({LEVEL_WORD[l.kind]})</span>
                  </th>
                  <td className="num">{fmtPrice(symbol, l.price)}</td>
                  <td className="num">{last ? fmtPct(((l.price - last) / last) * 100, 1) : '—'}</td>
                  {rs && <td className="num">{rs.has(l) ? fmtValue(Math.round(rs.get(l)! * 10) / 10, 'R') : ''}</td>}
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </section>
  )
}

// ── bar comparison ───────────────────────────────────────────────────────────
export function BarChart({ bars }: { bars: Bars }) {
  const [view, setView] = useState<'Chart' | 'Table'>('Chart')
  const [tip, setTip] = useState<{ i: number; x: number; y: number } | null>(null)
  const vals = bars.items.flatMap((i) => (i.ref === undefined ? [i.value] : [i.value, i.ref]))
  const lo = Math.min(0, ...vals), hi = Math.max(0, ...vals)
  const at = (v: number) => ((v - lo) / (hi - lo || 1)) * 100
  const zero = at(0)
  const signed = lo < 0
  const hasRef = bars.items.some((i) => i.ref !== undefined)
  const fmt = (v: number) => fmtValue(v, bars.unit)
  // the gap to the reference, signed; a gap between two percentages is in points
  const diff = (v: number, ref: number) => { const d = Math.round((v - ref) * 100) / 100; return (d > 0 ? '+' : '') + fmtValue(d, bars.unit === '%' ? 'pts' : bars.unit) }
  const tipItem = tip ? bars.items[tip.i] : null

  return (
    <section className="rep-card" aria-label={bars.title}>
      <header className="rep-card-head">
        <h3>{bars.title}</h3>
        <Segmented options={['Chart', 'Table'] as const} value={view} onChange={setView} label={`${bars.title}: chart or table`} />
      </header>
      {hasRef && view === 'Chart' && (
        <p className="rep-legend"><span className="rep-ref-key" aria-hidden="true" />{bars.refLabel ?? 'Reference'}</p>
      )}
      {view === 'Table' ? (
        <table className="rep-table">
          <thead><tr><th scope="col">Item</th><th scope="col">Value</th>{hasRef && <><th scope="col">{bars.refLabel ?? 'Reference'}</th><th scope="col">Difference</th></>}</tr></thead>
          <tbody>
            {bars.items.map((it, i) => (
              <tr key={i}>
                <th scope="row">{it.label}</th><td className="num">{fmt(it.value)}</td>
                {hasRef && <><td className="num">{it.ref === undefined ? '—' : fmt(it.ref)}</td><td className="num">{it.ref === undefined ? '—' : diff(it.value, it.ref)}</td></>}
              </tr>
            ))}
          </tbody>
        </table>
      ) : (
        <ul className="rep-bars" onMouseLeave={() => setTip(null)}>
          {bars.items.map((it, i) => {
            const end = at(it.value), neg = it.value < 0
            const color = signed ? (neg ? 'var(--down)' : 'var(--up)') : 'var(--accent)'
            return (
              <li key={i} className="rep-bar-row" tabIndex={0}
                aria-label={`${it.label}: ${fmt(it.value)}${it.ref !== undefined ? `, ${bars.refLabel ?? 'reference'} ${fmt(it.ref)}` : ''}`}
                onMouseMove={(e) => setTip({ i, x: e.clientX, y: e.clientY })}
                onFocus={(e) => { const r = e.currentTarget.getBoundingClientRect(); setTip({ i, x: r.left + r.width / 2, y: r.top }) }}
                onBlur={() => setTip(null)}>
                <span className="rep-bar-label">{it.label}</span>
                <span className="rep-bar-track">
                  {signed && <span className="rep-zero" style={{ left: `${zero}%` }} />}
                  <span className="rep-bar" data-neg={neg || undefined}
                    style={{ left: `${Math.min(zero, end)}%`, width: `${Math.abs(end - zero)}%`, background: color }} />
                  {it.ref !== undefined && <span className="rep-ref" style={{ left: `${at(it.ref)}%` }} />}
                </span>
                {/* values in their own column: at the tip they collide with the reference marks */}
                <span className="rep-bar-value num">{fmt(it.value)}</span>
              </li>
            )
          })}
        </ul>
      )}
      {tip && tipItem && view === 'Chart' && (
        <div className="rep-tip" role="tooltip" style={{ left: tip.x + 14, top: tip.y + 14 }}>
          <b>{tipItem.label}</b>
          <span className="num">{fmt(tipItem.value)}</span>
          {tipItem.ref !== undefined && (
            <span className="mute num">{diff(tipItem.value, tipItem.ref)} vs {bars.refLabel ?? 'reference'} ({fmt(tipItem.ref)})</span>
          )}
        </div>
      )}
    </section>
  )
}

// ── score breakdown ──────────────────────────────────────────────────────────
export function ScoreCard({ scores }: { scores: Scores }) {
  const total = scores.items.reduce((s, i) => s + i.value, 0)
  const max = scores.items.reduce((s, i) => s + i.max, 0)
  const passes = scores.min === undefined ? null : total >= scores.min
  return (
    <section className="rep-card" aria-label={scores.title}>
      <header className="rep-card-head"><h3>{scores.title}</h3></header>
      <div className="rep-score-total">
        <b className="rep-hero">{fmtValue(total)}</b><span className="mute"> / {fmtValue(max)}</span>
        {passes !== null && (
          <span className="rep-verdict" data-tone={passes ? 'good' : 'bad'}>
            {passes ? <Check {...ICON} /> : <X {...ICON} />}{passes ? 'Meets' : 'Below'} the pass mark of {fmtValue(scores.min!)}
          </span>
        )}
      </div>
      <div className="rep-meter" role="img" aria-label={`${fmtValue(total)} of ${fmtValue(max)}`}>
        <span style={{ width: `${(total / max) * 100}%` }} />
        {scores.min !== undefined && <i style={{ left: `${Math.min(100, (scores.min / max) * 100)}%` }} />}
      </div>
      <ul className="rep-score-rows">
        {scores.items.map((it, i) => (
          <li key={i}>
            <span>{it.label}</span>
            <span className="rep-meter rep-meter-thin" aria-hidden="true"><span style={{ width: `${(it.value / it.max) * 100}%` }} /></span>
            <span className="num mute">{fmtValue(it.value)} / {fmtValue(it.max)}</span>
          </li>
        ))}
      </ul>
    </section>
  )
}

// ── checklist ────────────────────────────────────────────────────────────────
export function Checklist({ checks }: { checks: CheckItem[] }) {
  const passed = checks.filter((c) => c.pass).length
  return (
    <section className="rep-card" aria-label="Checks">
      <header className="rep-card-head">
        <h3>Checks</h3>
        <span className="mute num">{passed} of {checks.length} passed</span>
      </header>
      <ul className="rep-checks">
        {checks.map((c, i) => (
          <li key={i} data-pass={c.pass}>
            <span className="rep-check-icon">{c.pass ? <Check {...ICON} /> : <X {...ICON} />}<span className="sr-only">{c.pass ? 'Passed' : 'Failed'}</span></span>
            <span>{c.label}</span>
            {c.note && <span className="mute num">{c.note}</span>}
          </li>
        ))}
      </ul>
    </section>
  )
}
