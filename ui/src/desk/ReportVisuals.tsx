// The report window's visuals, drawn from the answer's checked `lemma` block (desk/answer.ts): stat tiles, a real
// candle chart with the levels, bar comparisons, a score breakdown and a checklist. Colours are tokens; text stays in
// text tokens and status always comes with an icon and words, never colour alone.
import { CandlestickSeries, createChart, CrosshairMode, HistogramSeries, LineSeries, LineStyle } from 'lightweight-charts'
import { AlertTriangle, Check, CircleCheck, CircleX, TrendingDown, TrendingUp, X } from 'lucide-react'
import { useEffect, useRef, useState, type CSSProperties, type ReactNode } from 'react'
import { api, useQuery, type Candles, type StructureMap } from '../api'
import { TvPrimitive } from '../chart/tvdrawings'
import { cssVar } from '../components/PriceChart'
import { Info, Notice, Segmented, Skeleton } from '../components/ui'
import { fmtNum, fmtPct, fmtPrice, priceDecimals, tickerOf } from '../lib/format'
import {
  rMultiples, type Bars, type CasePoint, type Cases, type Catalyst, type Check as CheckItem, type Grade, type Level, type Metric,
  type Scores, type Tone, type Valuation,
} from './answer'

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
              {m.tone && m.tone !== 'neutral' && <span className="rep-tone" data-tone={m.tone}>{TONE_ICON[m.tone]}<span className="sr-only">{TONE_WORD[m.tone]}</span></span>}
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

// The structure map's layers (research/structure_map.py), plus three the chart draws itself. Each can be switched off.
const LAYERS = [['levels', 'Levels'], ['structure', 'Structure'], ['trend', 'Trend lines'], ['zones', 'Zones'],
  ['fib', 'Fibonacci'], ['patterns', 'Patterns'], ['gaps', 'Gaps'], ['ma', 'Averages'], ['volume', 'Volume']] as const
const MA_COLOR: Record<string, string> = { '20': '--ind-3', '50': '--ind-2', '200': '--ind-4' }
const BARS = 1000 // about four years of daily bars: scroll or zoom out to read the older structure
const MAP_BARS = 5000 // the structure chart asks for every daily bar the source has (about twenty years at most)
const TREND_WORD = { up: 'Uptrend', down: 'Downtrend', mixed: 'No clear trend', unknown: 'Structure not known yet' }

/** `structure`: also draw the computed structure map (swings, breaks, trend lines, zones, Fibonacci, gaps, averages, volume). */
export function LevelsChart({ symbol, tf, levels, structure = false }: { symbol: string; tf: string; levels: Level[]; structure?: boolean }) {
  const q = useQuery<Candles | StructureMap>(structure ? `structure-map:${symbol}:${tf}` : `report-candles:${symbol}:${tf}`,
    () => (structure ? api.structureMap(symbol, tf, MAP_BARS) : api.candles(symbol, tf, BARS)))
  const box = useRef<HTMLDivElement>(null)
  const candles = q.data?.candles
  const map = q.data && 'drawings' in q.data ? q.data : null
  const [off, setOff] = useState<string[]>(['gaps', 'ma'])
  const view = useRef<{ key: string; range: { from: number; to: number } | null } | null>(null) // kept across a layer switch

  useEffect(() => {
    if (!box.current || !candles?.length) return
    const on = (id: string) => !off.includes(id)
    const last = candles[candles.length - 1].c
    const dec = priceDecimals(symbol, last)
    const line = cssVar('--line'), text = cssVar('--chart-scale-text')
    // shortcut: bars older than BARS are not fetched on scroll-back; raise BARS (the API allows 2000) if that is needed
    // shortcut: the time axis is UTC, not the display zone the main chart uses; fine for a report preview
    const chart = createChart(box.current, {
      autoSize: true,
      layout: { background: { color: cssVar('--chart-bg') }, textColor: text, fontFamily: cssVar('--font'), fontSize: 11 },
      grid: { vertLines: { color: cssVar('--chart-grid') }, horzLines: { color: cssVar('--chart-grid') } },
      rightPriceScale: { borderColor: line, scaleMargins: { top: 0.08, bottom: map && on('volume') ? 0.2 : 0.08 } },
      timeScale: { borderColor: line, timeVisible: !/[dw]$/.test(tf), rightOffset: 4 },
      crosshair: { mode: CrosshairMode.Normal },
      localization: { priceFormatter: (p: number) => fmtNum(p, dec) },
    })
    const up = cssVar('--chart-up'), dn = cssVar('--chart-down')
    const shown = !map || on('levels') ? levels : []
    // with the structure map the bars need the height: a level more than 12% outside them stays in the table only
    const hi = Math.max(...candles.slice(-170).map((b) => b.h)), lo = Math.min(...candles.slice(-170).map((b) => b.l))
    const prices = shown.map((l) => l.price).filter((p) => !map || (p < hi * 1.12 && p > lo * 0.88))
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
    if (map) {
      if (on('volume')) {
        const upVol = cssVar('--chart-up-vol'), dnVol = cssVar('--chart-down-vol')
        const vol = chart.addSeries(HistogramSeries, { priceScaleId: 'vol', priceFormat: { type: 'volume' }, lastValueVisible: false, priceLineVisible: false })
        chart.priceScale('vol').applyOptions({ scaleMargins: { top: 0.84, bottom: 0 } })
        vol.setData(candles.map((b) => ({ time: b.t as never, value: b.v, color: b.c >= b.o ? upVol : dnVol })))
      }
      if (on('ma')) {
        for (const [period, col] of Object.entries(MA_COLOR)) {
          const ma = chart.addSeries(LineSeries, {
            color: cssVar(col), lineWidth: 1, lastValueVisible: false, priceLineVisible: false, crosshairMarkerVisible: false,
            autoscaleInfoProvider: () => null, // a far-off MA200 must not squash the candles
          })
          ma.setData(candles.flatMap((b, i) => { const v = map.ma[period]?.[i]; return v == null ? [] : [{ time: b.t as never, value: v }] }))
        }
      }
      const drawn = new TvPrimitive(() => candles)
      series.attachPrimitive(drawn)
      drawn.set(map.drawings.filter((s) => on(s.layer)), 1 / 10 ** dec)
    }
    for (const l of shown) {
      series.createPriceLine({
        price: l.price, title: l.label, color: cssVar(LEVEL_COLOR[l.kind]), lineWidth: 1, axisLabelVisible: true,
        lineStyle: l.kind === 'level' ? LineStyle.Dotted : l.kind === 'entry' ? LineStyle.Solid : LineStyle.Dashed,
      })
    }
    const key = `${symbol}:${tf}:${candles.length}`
    chart.timeScale().setVisibleLogicalRange((view.current?.key === key && view.current.range)
      || { from: candles.length - (map ? 170 : 120), to: candles.length + (map ? 8 : 4) })
    return () => { view.current = { key, range: chart.timeScale().getVisibleLogicalRange() }; chart.remove() }
  }, [candles, levels, symbol, tf, map, off])

  const last = candles?.length ? candles[candles.length - 1].c : null
  const rs = rMultiples(levels)
  const sorted = [...levels].sort((a, b) => b.price - a.price)
  return (
    <section className="rep-card rep-chart" aria-label={`${tickerOf(symbol)} ${tf} chart with the plan's levels`}>
      <header className="rep-card-head">
        <h3>{tickerOf(symbol)} <span className="mute">{tf} chart</span></h3>
        {last !== null && <span className="mute num">Last {fmtPrice(symbol, last)}</span>}
      </header>
      {map && (
        <div className="rep-structure">
          <p>
            <b>{TREND_WORD[map.summary.trend]}</b>: {map.summary.detail}
            {map.summary.last_break && <>. Last break: {map.summary.last_break.kind} {map.summary.last_break.dir} through {fmtPrice(symbol, map.summary.last_break.price)}</>}
            <Info label="How the drawings are made">
              Drawn by rule from closed bars, on this chart only. A swing needs {map.confirm_bars} bars on each side, so the newest {map.confirm_bars} bars
              carry no swing yet and a swing already drawn does not move.<br />
              <b>HH, HL, LH, LL</b>: each swing against the one before it. <b>BOS</b>: a close through the latest swing, with the trend. <b>CHoCH</b>: the
              first close against it.<br />
              <b>Trend lines</b>: a support line runs under the swing lows and a resistance line over the swing highs, so no swing sits through it. It counts with three touches (×3), or two touches at least 60 bars apart; a dashed parallel line is its channel. A line broken in the last 30 bars stops at the break, grey and dashed.<br />
              <b>Patterns</b>: the XABCD on the last five swings, the latest double top or bottom with its neckline and measured target, an RSI divergence on the last two swings, and the newest candlestick pattern of the last three bars. Not backtested: they are reading aids.<br />
              <b>Zones</b>: two or more swings within half an ATR, with the number of touches; the strongest two each side. <b>Fibonacci</b>: the main swing of the last 120 bars.
              <b> Gaps</b>: three-bar imbalances no later bar has filled.<br />
              <b>Averages</b>: MA20 (blue), MA50 (amber), MA200 (lilac).
            </Info>
          </p>
          <div className="seg" role="group" aria-label="Chart layers">
            {LAYERS.map(([id, name]) => (
              <button key={id} type="button" aria-pressed={!off.includes(id)}
                onClick={() => setOff((o) => (o.includes(id) ? o.filter((x) => x !== id) : [...o, id]))}>{name}</button>
            ))}
          </div>
        </div>
      )}
      <div className="rep-chart-body">
        <div className="rep-chart-pane">
          {q.error && !candles ? (
            <Notice title={`${tickerOf(symbol)} ${tf} bars didn't load`} action={<button type="button" className="btn btn-quiet btn-sm" onClick={q.refresh}>Try again</button>}>{q.error.message}</Notice>
          ) : !candles ? <Skeleton h={300} /> : <div ref={box} className="rep-chart-canvas" data-structure={structure || undefined} />}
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
        <table className="rep-table arrive-fade">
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
        <ul className="rep-bars arrive-fade" onMouseLeave={() => setTip(null)}>
          {bars.items.map((it, i) => {
            const end = at(it.value), neg = it.value < 0
            const color = signed ? (neg ? 'var(--down)' : 'var(--up)') : 'var(--data)'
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

// ── component grades: one 3-step gauge per component ─────────────────────────
const GAUGE: Record<Tone, number> = { bad: 1, warn: 2, good: 3, neutral: 0 }
const GRADE_SUM: [Tone, string][] = [['good', 'strong'], ['warn', 'mixed'], ['bad', 'weak']]
export function GradeCard({ grades }: { grades: Grade[] }) {
  const sum = GRADE_SUM.flatMap(([t, w]) => { const n = grades.filter((g) => g.tone === t).length; return n ? [`${n} ${w}`] : [] }).join(', ')
  return (
    <section className="rep-card" aria-label="Components">
      <header className="rep-card-head"><h3>Components</h3>{sum && <span className="mute num">{sum}</span>}</header>
      <ul className="rep-grades">
        {grades.map((g, i) => {
          const tone = g.tone ?? 'neutral'
          return (
            <li key={i}>
              <span className="rep-grade-name">{g.label}{g.note && <span className="mute num selectable">{g.note}</span>}</span>
              <span className="rep-gauge" data-tone={tone} data-level={GAUGE[tone]} aria-hidden="true"><i /><i /><i /></span>
              <span className="rep-grade"><span className="rep-tone" data-tone={tone}>{TONE_ICON[tone]}</span>{g.grade}</span>
            </li>
          )
        })}
      </ul>
    </section>
  )
}

// ── bull and bear case, side by side, each point led by its number ───────────
export function CaseCard({ cases }: { cases: Cases }) {
  const side = (title: string, tone: Tone, icon: ReactNode, items: CasePoint[]) => (
    <div className="rep-case" data-tone={tone}>
      <h3><span className="rep-tone" data-tone={tone}>{icon}</span>{title}</h3>
      {items.length ? (
        <ul>{items.map((p, i) => <li key={i}><b className="num">{p.value ?? ''}</b><span className="selectable">{p.point}</span></li>)}</ul>
      ) : <p className="mute">None given.</p>}
    </div>
  )
  return (
    <section className="rep-card rep-cases" aria-label="Bull and bear case">
      {side('Bull case', 'good', <TrendingUp {...ICON} />, cases.bull)}
      {side('Bear case', 'bad', <TrendingDown {...ICON} />, cases.bear)}
    </section>
  )
}

// ── valuation ranges against the price (a "football field") ───────────────────
export function ValuationChart({ v }: { v: Valuation }) {
  const [view, setView] = useState<'Chart' | 'Table'>('Chart')
  const [tip, setTip] = useState<{ i: number; x: number; y: number } | null>(null)
  const all = [v.price, ...(v.fair ? [v.fair] : []), ...v.items.flatMap((i) => [i.low, i.high])]
  const min = Math.min(...all), max = Math.max(...all), pad = (max - min) * 0.06 || max * 0.05
  const lo = Math.max(0, min - pad), hi = max + pad
  const at = (x: number) => ((x - lo) / (hi - lo)) * 100
  const vs = (x: number) => fmtPct((x / v.price - 1) * 100, 1)
  const f = (x: number) => fmtValue(x)
  const tipItem = tip ? v.items[tip.i] : null
  return (
    <section className="rep-card" aria-label={v.title ?? 'Valuation'}>
      <header className="rep-card-head">
        <h3>{v.title ?? 'Valuation'}</h3>
        <Segmented options={['Chart', 'Table'] as const} value={view} onChange={setView} label={`${v.title ?? 'Valuation'}: chart or table`} />
      </header>
      <p className="rep-legend">
        <span className="rep-ref-key rep-price-key" aria-hidden="true" />Price {f(v.price)}
        {v.fair !== undefined && <><span className="rep-fair-key" aria-hidden="true" />Fair value {f(v.fair)} ({vs(v.fair)})</>}
      </p>
      {view === 'Table' ? (
        <table className="rep-table arrive-fade">
          <thead><tr><th scope="col">Method</th><th scope="col">Low</th><th scope="col">High</th><th scope="col">Midpoint vs price</th></tr></thead>
          <tbody>
            {v.items.map((it, i) => (
              <tr key={i}><th scope="row">{it.label}</th><td className="num">{f(it.low)}</td><td className="num">{f(it.high)}</td><td className="num">{vs((it.low + it.high) / 2)}</td></tr>
            ))}
          </tbody>
        </table>
      ) : (
        <ul className="rep-bars arrive-fade" onMouseLeave={() => setTip(null)}>
          {v.items.map((it, i) => (
            <li key={i} className="rep-bar-row" tabIndex={0}
              aria-label={`${it.label}: ${f(it.low)} to ${f(it.high)}, midpoint ${vs((it.low + it.high) / 2)} against the price`}
              onMouseMove={(e) => setTip({ i, x: e.clientX, y: e.clientY })}
              onFocus={(e) => { const r = e.currentTarget.getBoundingClientRect(); setTip({ i, x: r.left + r.width / 2, y: r.top }) }}
              onBlur={() => setTip(null)}>
              <span className="rep-bar-label">{it.label}</span>
              <span className="rep-bar-track">
                <span className="rep-range" style={{ left: `${at(it.low)}%`, width: `max(4px, ${at(it.high) - at(it.low)}%)` }} />
                {v.fair !== undefined && <span className="rep-fair" style={{ left: `${at(v.fair)}%` }} />}
                <span className="rep-ref rep-price" style={{ left: `${at(v.price)}%` }} />
              </span>
              <span className="rep-bar-value num">{f(it.low)}–{f(it.high)}</span>
            </li>
          ))}
        </ul>
      )}
      {tip && tipItem && view === 'Chart' && (
        <div className="rep-tip" role="tooltip" style={{ left: tip.x + 14, top: tip.y + 14 }}>
          <b>{tipItem.label}</b>
          <span className="num">{f(tipItem.low)} – {f(tipItem.high)}</span>
          <span className="mute num">{vs(tipItem.low)} to {vs(tipItem.high)} vs the price ({f(v.price)})</span>
        </div>
      )}
    </section>
  )
}

// ── catalysts on a dated line; past ones dimmed ──────────────────────────────
function dateText(d: string) {
  const m = /^(\d{4})-(\d{2})(?:-(\d{2}))?$/.exec(d)
  if (!m) return d // "Q1 2027", "next report": shown as written
  const t = new Date(Date.UTC(+m[1], +m[2] - 1, m[3] ? +m[3] : 1))
  return t.toLocaleDateString('en-GB', { timeZone: 'UTC', day: m[3] ? 'numeric' : undefined, month: 'short', year: 'numeric' })
}
export function Timeline({ items }: { items: Catalyst[] }) {
  const today = new Date().toISOString().slice(0, 10)
  return (
    <section className="rep-card" aria-label="Catalysts">
      <header className="rep-card-head"><h3>Catalysts</h3><span className="mute num">{items.length}</span></header>
      <ol className="rep-timeline">
        {items.map((c, i) => {
          const tone = c.tone ?? 'neutral'
          const past = /^\d{4}-\d{2}/.test(c.date) && c.date < today.slice(0, c.date.length)
          return (
            <li key={i} data-tone={tone} data-past={past || undefined}>
              <span className="num mute">{dateText(c.date)}</span>
              <i aria-hidden="true" />
              <span className="selectable">
                {tone !== 'neutral' && <span className="rep-tone" data-tone={tone}>{TONE_ICON[tone]}<span className="sr-only">{TONE_WORD[tone]}</span></span>}
                {c.label}{past && <span className="sr-only"> (past)</span>}
              </span>
            </li>
          )
        })}
      </ol>
    </section>
  )
}
