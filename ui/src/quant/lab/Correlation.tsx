// Quant → Models → Correlation: a live Pearson correlation matrix of returns across markets, a tape of the ticks behind it,
// and where every symbol's bars come from. Maths, window rules and the stale-market rule: src/edgewise/quant/corr.py.
// The matrix is rebuilt by the server once a minute; the tape is the live feed (lib/livefeed.ts).
import { useCallback, useEffect, useMemo, useRef, useState, type CSSProperties } from 'react'
import { request, useQuery } from '../../api'
import { Info, More, Skeleton } from '../../components/ui'
import { fmtNum, fmtPrice, fmtSigned } from '../../lib/format'
import { useLiveTicks, type LiveTick } from '../../lib/livefeed'
import { Panel, PanelSkeletons, Pick, Readout, Ready } from '../charts'
import { saved } from '../format'
import './corr.css'

interface CorrSymbol {
  symbol: string; label: string; group: string; name: string; source: string; state: 'live' | 'stale' | 'none'
  last_bar: number | null; age_s: number | null; last: number | null; error: string | null; in_matrix: boolean; why_out: string | null
}
interface Pair { a: string; b: string; r: number }
interface CorrData {
  preset: 'cross' | 'idx'; tf: string; n: number; mode: 'live' | 'session'; asof: number
  symbols: CorrSymbol[]; keys: string[]; matrix: (number | null)[][]; pairs_n: number[][]
  rows: number; window: { from: number | string | null; to: number | string | null }; crit_r: number | null
  stats: { mean_abs: number | null; strongest: Pair | null; inverse: Pair | null; pairs: number }
  cluster_order: string[]; live_count: number; total: number
}

const PRESETS = [{ key: 'cross', label: 'Cross-market' }, { key: 'idx', label: 'IDX daily' }] as const
const TFS = [{ key: '1m', label: '1m' }, { key: '5m', label: '5m' }, { key: '15m', label: '15m' }] as const
const NS = [{ key: 60, label: '60' }, { key: 120, label: '120' }, { key: 250, label: '250' }] as const
const MODES = [{ key: 'live', label: 'Live' }, { key: 'session', label: 'Last session' }] as const
const ORDERS = [{ key: 'group', label: 'By market' }, { key: 'cluster', label: 'Clustered' }] as const
const oneOf = <T extends string | number>(list: readonly { key: T }[]) => (v: unknown): v is T => list.some((o) => o.key === v)
const isNum = (v: unknown): v is number => typeof v === 'number'
const TAPE_ROWS = 40

const r2 = (v: number) => (v < -0.005 ? '−' : '') + Math.abs(v).toFixed(2)
const signed = (v: number) => (v < -0.005 ? '−' : '+') + Math.abs(v).toFixed(2)
const clock = (ms: number) => new Date(ms).toLocaleTimeString('en-GB', { hour12: false })
const stamp = (t: number | string | null, daily: boolean) => {
  if (t === null) return ''
  if (typeof t === 'string') return t
  const d = new Date(t * 1000)
  return daily ? d.toISOString().slice(0, 10) : d.toLocaleString('en-GB', { day: '2-digit', month: 'short', hour: '2-digit', minute: '2-digit', hour12: false })
}
const ageText = (s: number | null) => (s === null ? '' : s < 90 ? `${s} s ago` : s < 5400 ? `${Math.round(s / 60)} min ago` : s < 129600 ? `${Math.round(s / 3600)} h ago` : `${Math.round(s / 86400)} days ago`)

/** The cell colour: violet for negative, cyan for positive (the data scale), darker towards zero. Text flips to dark on strong cells. */
function cellStyle(r: number): CSSProperties {
  const a = Math.min(1, Math.abs(r))
  return { background: `color-mix(in srgb, var(${r >= 0 ? '--data' : '--data-2'}) ${Math.round(a * 88)}%, var(--bg))`, color: a >= 0.6 ? 'var(--on-accent)' : 'var(--text-2)' }
}

// ── tape ───────────────────────────────────────────────────────────────────────────────────────────────────────────────

interface TapeRow { id: number; t: number; label: string; symbol: string; price: number; chg: number | null; source: string }

/** Ticks for every symbol with data, folded to at most one row per symbol every half second, newest on top. */
function useTape(symbols: CorrSymbol[]) {
  const [rows, setRows] = useState<TapeRow[]>([])
  const buf = useRef<Map<string, LiveTick>>(new Map())
  const prev = useRef<Map<string, number>>(new Map())
  const seq = useRef(0)
  const label = useRef(new Map<string, string>())
  const listKey = symbols.filter((s) => s.state !== 'none').map((s) => s.symbol).join(',')
  const list = useMemo(() => (listKey ? listKey.split(',') : []), [listKey])
  useEffect(() => {
    label.current = new Map(symbols.map((s) => [s.symbol, s.label]))
    for (const s of symbols) if (s.last !== null && !prev.current.has(s.symbol)) prev.current.set(s.symbol, s.last) // the first change is against the last closed bar
  }, [symbols])
  const onTick = useCallback((t: LiveTick) => { buf.current.set(t.symbol, t) }, [])
  const feed = useLiveTicks(list, onTick)
  useEffect(() => {
    const id = window.setInterval(() => {
      if (!buf.current.size) return
      const out: TapeRow[] = []
      for (const t of buf.current.values()) {
        const before = prev.current.get(t.symbol)
        if (t.source === 'poll' && before === t.price) continue // a polled quote that did not move is not news
        prev.current.set(t.symbol, t.price)
        out.push({ id: ++seq.current, t: t.t, label: label.current.get(t.symbol) ?? t.symbol, symbol: t.symbol, price: t.price,
          chg: before ? (100 * (t.price - before)) / before : null, source: t.source })
      }
      buf.current.clear()
      if (out.length) setRows((r) => [...out.sort((a, b) => b.t - a.t), ...r].slice(0, TAPE_ROWS))
    }, 500)
    return () => window.clearInterval(id)
  }, [])
  return { rows, feed }
}

function Tape({ symbols }: { symbols: CorrSymbol[] }) {
  const { rows, feed } = useTape(symbols)
  const status = feed.status === 'live' ? `Live, ${feed.source}` : feed.status === 'polling' ? `Polled once a minute, ${feed.source}` : feed.status === 'connecting' ? 'Connecting' : 'Off'
  return (
    <Panel title="Tape" plain="The latest moves of the markets being compared." aside={<span className="qm-corr-status num" data-status={feed.status}>{status}</span>}
      info={<Info label="About the tape">Each row is the latest tick of one symbol, at most twice a second. Change is against that symbol's previous row, or against its last closed bar on its first row. Crypto streams from Binance; other symbols come from the LSE relay when its key is set, else from the quote feed once a minute. A market that is shut sends nothing. Times are this computer's clock.</Info>}>
      {rows.length === 0 ? <p className="qm-corr-empty">Waiting for the first tick. A shut market sends none.</p> : (
        <div className="qm-corr-tape" role="log" aria-label="Live ticks">
          <table className="table qm-corr-tape-table">
            <thead><tr><th>Time</th><th>Symbol</th><th className="r">Price</th><th className="r">Change</th></tr></thead>
            <tbody>
              {rows.map((t) => (
                <tr key={t.id}>
                  <td className="num">{clock(t.t)}</td><td>{t.label}</td>
                  <td className="num r">{fmtPrice(t.symbol, t.price)}</td>
                  <td className={`num r ${t.chg === null ? '' : t.chg > 0 ? 'up' : t.chg < 0 ? 'dn' : ''}`}>{t.chg === null ? '—' : fmtSigned(t.chg, 3) + '%'}</td>
                </tr>))}
            </tbody>
          </table>
        </div>)}
    </Panel>
  )
}

// ── heat map ───────────────────────────────────────────────────────────────────────────────────────────────────────────

function HeatMap({ d, order }: { d: CorrData; order: 'group' | 'cluster' }) {
  const [hover, setHover] = useState<[number, number] | null>(null)
  const daily = d.tf === '1d'
  const at = useMemo(() => new Map(d.keys.map((k, i) => [k, i])), [d.keys])
  const rowsOrder = useMemo(() => {
    const inM = d.symbols.filter((s) => s.in_matrix)
    const out = d.symbols.filter((s) => !s.in_matrix)
    const sorted = order === 'cluster' ? d.cluster_order.map((l) => inM.find((s) => s.label === l)!).filter(Boolean) : inM
    return [...sorted, ...out]
  }, [d.symbols, d.cluster_order, order])
  const cell = (a: CorrSymbol, b: CorrSymbol) => {
    const i = at.get(a.symbol), j = at.get(b.symbol)
    return i === undefined || j === undefined ? null : { r: d.matrix[i][j], n: d.pairs_n[i][j] }
  }
  const reading = hover ? (() => {
    const a = rowsOrder[hover[0]], b = rowsOrder[hover[1]], c = cell(a, b)
    if (!c || c.r === null) return <>{a.label} with {b.label}: no value ({a.in_matrix && b.in_matrix ? 'too few shared bars' : a.why_out ?? b.why_out})</>
    return <><b>{a.label}</b> with <b>{b.label}</b>: r = <b>{signed(c.r)}</b> over {c.n} returns{d.crit_r !== null && Math.abs(c.r) < d.crit_r ? ', not distinguishable from 0' : ''}</>
  })() : <>Hover a cell. {d.crit_r !== null ? `|r| above ${d.crit_r.toFixed(2)} is significant at p < 0.05 with ${d.rows} returns.` : ''}</>
  const from = stamp(d.window.from, daily), to = stamp(d.window.to, daily)
  const bySource = [...d.symbols.reduce((m, s) => m.set(s.source, (m.get(s.source) ?? 0) + 1), new Map<string, number>())].map(([k, v]) => `${k} ${v}`).join(' · ')
  return (
    <Panel title="Correlation matrix" plain="Which markets move together. 1 is in step, 0 unrelated, −1 opposite."
      aside={<span className="num qm-corr-window">{d.mode === 'session' ? 'Last session, not live. ' : ''}{d.rows} {daily ? 'daily' : d.tf} returns{from ? `, ${from} to ${to}${daily ? '' : ' (your time)'}` : ''}</span>}
      info={<Info label="About this matrix">Pearson r of one-bar log returns. Only bars both symbols have are used and nothing is carried forward, so a market that is shut is never filled in. In the live view a symbol whose last bar is stale is left out of the matrix and the statistics; Last session puts every symbol with data back in, on the latest window most of them traded together, and is not a live reading. Cells need at least half of the returns; fewer is blank. Correlation is not causation, moves with the market make many pairs look related, and r changes with the window: it is a description, not a forecast. Daily closes of different exchanges are taken on their own calendar date, so a Jakarta close and a New York close the same day are paired although they are hours apart.</Info>}>
      <Readout>{reading}</Readout>
      {d.keys.length < 2 ? <p className="qm-corr-empty">Fewer than two symbols have shared bars at this window. {d.mode === 'live' ? 'Try Last session, or a longer window.' : 'Try a longer window.'}</p> : (
        <div className="qm-corr-scroll">
          <table className="qm-corr-table" aria-label="Correlation matrix" onPointerLeave={() => setHover(null)}>
            <thead>
              <tr><td />{rowsOrder.map((s, j) => (
                <th key={s.symbol} scope="col" className="qm-corr-col" data-out={!s.in_matrix} data-on={hover?.[1] === j} title={`${s.name}. ${s.source}`}><span>{s.label}</span></th>))}</tr>
            </thead>
            <tbody>
              {rowsOrder.map((a, i) => (
                <tr key={a.symbol} data-out={!a.in_matrix}>
                  <th scope="row" className="qm-corr-row" data-on={hover?.[0] === i} title={`${a.name}. ${a.source}. ${a.in_matrix ? (a.state === 'live' ? 'Live' : 'Last session') : a.why_out ?? ''}`}>
                    <i className="qm-corr-dot" data-state={a.state} aria-hidden="true" />{a.label}
                  </th>
                  {rowsOrder.map((b, j) => {
                    const c = a.symbol === b.symbol ? (a.in_matrix ? { r: 1, n: d.rows } : null) : cell(a, b)
                    const on = hover !== null && (hover[0] === i || hover[1] === j)
                    return c && c.r !== null
                      ? <td key={b.symbol} className="qm-corr-cell num" data-self={i === j} data-on={on} style={i === j ? undefined : cellStyle(c.r)}
                          onPointerEnter={() => setHover([i, j])}>{i === j ? '1' : r2(c.r)}</td>
                      : <td key={b.symbol} className="qm-corr-cell qm-corr-blank num" data-on={on} onPointerEnter={() => setHover([i, j])}>·</td>
                  })}
                </tr>))}
            </tbody>
          </table>
        </div>)}
      <div className="qm-corr-legend num" aria-label="Colour scale from −1 to +1">
        <span>−1</span><i className="qm-corr-ramp" /><span>+1</span>
        <small>violet inverse, dark none, cyan together. Blank: market shut, no data or too few shared bars. Bars: {bySource}.</small>
      </div>
      <More label={`Sources and freshness, ${d.symbols.length} symbols`}>
        <table className="table qm-corr-src">
          <thead><tr><th>Symbol</th><th>Name</th><th>Source</th><th>Last closed bar</th><th>In matrix</th></tr></thead>
          <tbody>
            {d.symbols.map((s) => (
              <tr key={s.symbol}>
                <td>{s.label}</td><td>{s.name}</td><td>{s.source}</td>
                <td className="num">{s.last_bar ? `${stamp(s.last_bar, daily)}, ${ageText(s.age_s)}` : '—'}</td>
                <td>{s.in_matrix ? (s.state === 'live' ? 'Live' : 'Last session') : s.why_out ?? ''}{s.error ? `: ${s.error}` : ''}</td>
              </tr>))}
          </tbody>
        </table>
      </More>
    </Panel>
  )
}

// ── page ───────────────────────────────────────────────────────────────────────────────────────────────────────────────

export function Correlation() {
  const [iP, sP] = saved<'cross' | 'idx'>('corr-preset', 'cross', oneOf(PRESETS))
  const [iT, sT] = saved<'1m' | '5m' | '15m'>('corr-tf', '1m', oneOf(TFS))
  const [iN, sN] = saved<number>('corr-n', 120, isNum)
  const [iM, sM] = saved<'live' | 'session'>('corr-mode', 'live', oneOf(MODES))
  const [iO, sO] = saved<'group' | 'cluster'>('corr-order', 'group', oneOf(ORDERS))
  const [preset, setPreset] = useState(iP)
  const [tf, setTf] = useState(iT)
  const [n, setN] = useState(NS.some((o) => o.key === iN) ? iN : 120)
  const [mode, setMode] = useState(iM)
  const [order, setOrder] = useState(iO)
  const daily = preset === 'idx'
  const q = useQuery(`lab:corr:${preset}:${daily ? '1d' : tf}:${n}:${mode}`,
    () => request<CorrData>(`/api/lab/corr/matrix?preset=${preset}&tf=${tf}&n=${n}&mode=${mode}`), 60_000)
  return (
    <div className="qm-corr">
      <div className="q-tools qm-corr-tools">
        <Pick label="Markets" options={PRESETS} value={preset} onChange={(v) => { setPreset(v); sP(v) }} />
        {!daily && <Pick label="Return window" options={TFS} value={tf} onChange={(v) => { setTf(v); sT(v) }} />}
        <Pick label="Number of returns" options={NS} value={n} onChange={(v) => { setN(v); sN(v) }} />
        <Pick label="View" options={MODES} value={mode} onChange={(v) => { setMode(v); sM(v) }} />
        <Pick label="Row order" options={ORDERS} value={order} onChange={(v) => { setOrder(v); sO(v) }} />
      </div>
      <Ready q={q} h={600} failed="The correlation matrix did not load" fallback={<><div className="tiles" aria-hidden="true">{[0, 1, 2, 3].map((i) => <div key={i} className="tile"><Skeleton w="50%" h={12} /><Skeleton w="40%" h={26} /></div>)}</div><PanelSkeletons n={1} blocks={[160, 160, 120]} /></>}>
        {(d) => (
          <>
            <div className="tiles">
              <div className="tile"><span>{d.mode === 'session' ? 'Mean |r|, last session' : 'Mean |r|'}</span>
                <b className="num">{d.stats.mean_abs === null ? '—' : fmtNum(d.stats.mean_abs, 2)}</b>
                <small>{d.stats.pairs} pairs over {d.rows} {daily ? 'days' : `${d.tf} returns`}</small></div>
              <div className="tile"><span>Strongest pair</span>
                <b className="num">{d.stats.strongest ? signed(d.stats.strongest.r) : '—'}</b>
                <small>{d.stats.strongest ? `${d.stats.strongest.a} with ${d.stats.strongest.b}` : 'no pair'}</small></div>
              <div className="tile"><span>Most inverse pair</span>
                <b className="num">{d.stats.inverse ? signed(d.stats.inverse.r) : '—'}</b>
                <small>{d.stats.inverse ? `${d.stats.inverse.a} with ${d.stats.inverse.b}` : 'no pair'}</small></div>
              <div className="tile"><span>{daily ? 'Symbols with fresh daily bars' : 'Symbols live'}</span>
                <b className="num">{d.live_count} / {d.total}</b>
                <small>{d.total - d.live_count > 0 ? `${d.total - d.live_count} shut or without data` : 'all trading'}{d.crit_r !== null ? `, |r| > ${d.crit_r.toFixed(2)} is p < 0.05` : ''}</small></div>
            </div>
            <div className="qm-corr-main">
              <HeatMap d={d} order={order} />
              <Tape key={d.preset} symbols={d.symbols} />
            </div>
          </>)}
      </Ready>
    </div>
  )
}
