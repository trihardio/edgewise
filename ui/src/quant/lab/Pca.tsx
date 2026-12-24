// Quant → Models → PCA: the factor structure of a basket of daily returns. Principal component analysis finds the
// directions in which the cloud of days is longest. "Your data" shows a real dataset (the backend decomposes it,
// src/lemma/quant/pca.py); "Parametric" draws three hidden factors from the sliders (pcamath.ts, in the browser).
// It describes the past and claims no edge.
import { useId, useMemo, useState, type FormEvent, type ReactNode } from 'react'
import { request, useQuery } from '../../api'
import { Info, More } from '../../components/ui'
import { LineChart, PAD, Panel, Pick, Placeholder, Readout, Ready, scale, tick, ticks, useWidth, xAxis, type Line } from '../charts'
import { Cloud3D, type CloudLabel, type CloudLine, type CloudPoint } from '../Cloud3D'
import { fmtDay, fmtInt, fmtMonth, pct, saved } from '../format'
import './pca.css'
import { DEFAULTS, aboveNoise, along, axisEnds, dot, fitFactors, mpEdge, pca3, synth, type Factors, type Pca3 } from './pcamath'

type Method = 'corr' | 'cov'
type Source = 'data' | 'sliders'
interface Asset { symbol: string; name: string }
interface DatasetInfo { key: string; label: string; note: string; method: Method; assets: Asset[] }
interface Result {
  dataset: string; label: string; method: Method; unit: string; sources: string[]
  n_assets: number; n_days: number; first: string; last: string
  assets: Asset[]; eigenvalues: number[]; explained: number[]; cumulative: number[]; loadings: number[][]
  noise: { edge: number; edge_share: number; above: number; basis: string }
  dates: string[]; scores: number[][]; coords?: number[][]
  absorption: { window: number; dates: string[]; pc1: number[] }
  ew_corr: number
  halves?: { split: string; pc1_first: number; pc1_second: number; cosine: number[] }
  pc_names?: (string | null)[]
  dropped: { days_any: number; days_used: number; days_dropped: number; left_out: { symbol: string; why: string }[] }
}

const KEYS = ['idx', 'us', 'crypto', 'cross', 'curve', 'three'] as const
type Key = (typeof KEYS)[number]
const isKey = (v: unknown): v is Key => KEYS.includes(v as Key)
const isStr = (v: unknown): v is string => typeof v === 'string'
const THREE: DatasetInfo = { key: 'three', label: 'Three series', note: 'Any three symbols; each day is one point.', method: 'corr', assets: [] }
const SYMS0 = 'IDX:BBCA,IDX:BBRI,IDX:TLKM'
const METHODS = [{ key: 'corr' as const, label: 'Correlation' }, { key: 'cov' as const, label: 'Covariance' }]
const MODES = [{ key: 'data' as const, label: 'Your data' }, { key: 'sliders' as const, label: 'Parametric' }]
const AXIS_INK = ['--text-1', '--text-2', '--mute']
const SD = 3 // an axis is drawn this many standard deviations each way
const share = (x: number) => pct(x * 100, 1)
const dayNum = (iso: string) => Date.parse(iso) / 864e5
const dayLabel = (n: number) => fmtDay(new Date(n * 864e5).toISOString().slice(0, 10))

/** Everything the tiles, the cloud and the three charts show, whichever the source. */
interface View {
  label: string; shares: number[]; names: (string | null)[]; top3: number; above: string; aboveNote: string
  points: CloudPoint[]; lines: CloudLine[]; labels: CloudLabel[]; titles: [string, string, string]
  idle: ReactNode; tip: (i: number) => ReactNode; cloudLabel: string
  scree: { shares: number[]; edge: number | null }
  heat: { heads: string[]; rows: { name: string; v: number[] }[] }
}

const ticker = (s: string) => s.split(':')[1] ?? s
const seg = (e: number[][]) => e as [number, number, number][] // the two ends of an axis, as Cloud3D wants them

function dataView(r: Result, set: DatasetInfo): View {
  const sd = r.eigenvalues.slice(0, 3).map(Math.sqrt)
  const three = r.dataset === 'three'
  const col = (k: number) => r.loadings.map((row) => row[k])
  const pts = three ? r.coords! : r.scores
  const points = pts.map((p, i) => ({ x: p[0], y: p[1], z: p[2], t: along(r.scores[i][0], sd[0]) }))
  const zero = [0, 0, 0]
  const ends = [0, 1, 2].map((k) => (three ? axisEnds(zero, col(k), sd[k], SD) : axisEnds(zero, [0, 1, 2].map((j) => +(j === k)), sd[k], SD)))
  const names = r.pc_names ?? [null, null, null]
  return {
    label: r.label, shares: r.explained.slice(0, 3), names, top3: r.cumulative[2],
    above: `${r.noise.above} of ${r.n_assets}`, aboveNote: `correlation matrix, edge ${r.noise.edge.toFixed(2)}`,
    points, titles: three ? [ticker(r.assets[0].symbol), ticker(r.assets[1].symbol), ticker(r.assets[2].symbol)] : ['PC1', 'PC2', 'PC3'],
    lines: ends.map((e, k) => ({ pts: seg(e), color: AXIS_INK[k], width: 2 })),
    labels: ends.map((e, k) => ({ at: seg(e)[1], text: `PC${k + 1} ${pct(r.explained[k] * 100, 0)}${names[k] ? ' ' + names[k] : ''}` })),
    idle: `${set.label} · each point is one day · colour runs along PC1 · drag to rotate`,
    tip: (i) => <>{fmtDay(r.dates[i])} · PC1 <b>{r.scores[i][0].toFixed(2)}</b> · PC2 <b>{r.scores[i][1].toFixed(2)}</b> · PC3 <b>{r.scores[i][2].toFixed(2)}</b></>,
    cloudLabel: `Cloud of ${fmtInt(r.n_days)} days of ${set.label}, ${r.n_assets} series, along the first three principal components, which hold ${share(r.cumulative[2])} of the movement; PC1 alone holds ${share(r.explained[0])}.`,
    scree: { shares: r.explained.slice(0, 10), edge: r.method === 'corr' ? r.noise.edge_share : null },
    heat: { heads: [0, 1, 2].map((k) => `PC${k + 1} ${pct(r.explained[k] * 100, 1)}${names[k] ? ' ' + names[k] : ''}`), rows: r.assets.map((a, i) => ({ name: three ? ticker(a.symbol) : a.name, v: r.loadings[i] })) },
  }
}

function simView(pts: number[][], p: Pca3): View {
  const sd = p.values.map(Math.sqrt)
  const points = pts.map((q) => ({ x: q[0], y: q[1], z: q[2], t: along(dot(q.map((v, k) => v - p.mean[k]), p.vectors[0]), sd[0]) }))
  const ends = [0, 1, 2].map((k) => axisEnds(p.mean, p.vectors[k], sd[k], SD))
  return {
    label: 'Parametric cloud', shares: p.explained, names: [null, null, null], top3: 1,
    above: `${aboveNoise(p.corrValues, pts.length)} of 3`, aboveNote: `correlation matrix, edge ${mpEdge(3, pts.length).toFixed(2)}`,
    points, titles: ['Series 1', 'Series 2', 'Series 3'],
    lines: ends.map((e, k) => ({ pts: seg(e), color: AXIS_INK[k], width: 2 })),
    labels: ends.map((e, k) => ({ at: seg(e)[1], text: `PC${k + 1} ${pct(p.explained[k] * 100, 0)}` })),
    idle: `Three hidden factors from the sliders · ${fmtInt(pts.length)} days · drag to rotate`,
    tip: (i) => <>Day {i + 1} · series 1 <b>{pts[i][0].toFixed(2)}</b> · series 2 <b>{pts[i][1].toFixed(2)}</b> · series 3 <b>{pts[i][2].toFixed(2)}</b></>,
    cloudLabel: `Synthetic cloud of ${pts.length} days of three series drawn from the sliders; the first principal component holds ${share(p.explained[0])} of the movement.`,
    scree: { shares: p.explained, edge: null },
    heat: { heads: p.explained.map((e, k) => `PC${k + 1} ${pct(e * 100, 1)}`), rows: [0, 1, 2].map((j) => ({ name: `Series ${j + 1}`, v: p.vectors.map((v) => v[j]) })) },
  }
}

// ── pieces ───────────────────────────────────────────────────

function Slider({ label, value, min, max, step, fmt, onChange }: {
  label: string; value: number; min: number; max: number; step: number; fmt: (v: number) => string; onChange: (v: number) => void
}) {
  const id = useId()
  return (
    <div className="qm-pca-slider">
      <label htmlFor={id}>{label}</label>
      <output htmlFor={id} className="num">{fmt(value)}</output>
      <input id={id} type="range" min={min} max={max} step={step} value={value} onChange={(e) => onChange(Number(e.target.value))} />
    </div>
  )
}

/** Share of variance per component as bars; with correlation PCA a dashed line marks where pure noise would end. */
function Scree({ shares, edge }: { shares: number[]; edge: number | null }) {
  const [ref, w] = useWidth()
  const [at, setAt] = useState<number | null>(null)
  const h = 200
  const hi = Math.max(...shares, edge ?? 0) * 1.14
  const y = scale(0, hi, h - PAD.b, PAD.t)
  const slot = (w - PAD.l - PAD.r) / shares.length, bw = Math.min(40, slot * 0.62)
  const over = (s: number) => edge !== null && s > edge
  const idle = edge === null ? 'Share of all movement on each component' : `Dashed line: the noise edge, ${share(edge)}. Bars under it are what chance alone gives`
  return (
    <>
      <Readout>{at === null ? idle : <>PC{at + 1} · <b>{share(shares[at])}</b>{edge === null ? '' : over(shares[at]) ? ' · above the noise edge' : ' · inside the noise'}</>}</Readout>
      <div ref={ref} className="q-plot" style={{ height: h }}>
        {w > 0 && (
          <svg width={w} height={h} role="img" onPointerLeave={() => setAt(null)}
            aria-label={`Variance share of the first ${shares.length} components: ${shares.map((s, i) => `PC${i + 1} ${share(s)}`).join(', ')}.${edge === null ? '' : ` Noise edge ${share(edge)}.`}`}>
            <g className="q-axis">
              {ticks(0, hi, 4).map((v) => (
                <g key={v}><line className="q-gl" x1={PAD.l} x2={w - PAD.r} y1={y(v)} y2={y(v)} />
                  <text x={w - PAD.r + 6} y={y(v)} dy="0.32em">{tick(v * 100)}%</text></g>))}
            </g>
            {shares.map((s, i) => {
              const cx = PAD.l + slot * (i + 0.5)
              return (
                <g key={i} onPointerEnter={() => setAt(i)}>
                  <rect className="q-hit" x={PAD.l + slot * i} y={PAD.t} width={slot} height={h - PAD.t - PAD.b} />
                  <rect className={`qm-pca-bar${edge !== null && !over(s) ? ' is-noise' : ''}`} data-on={at === i} x={cx - bw / 2} y={y(s)} width={bw} height={Math.max(1, y(0) - y(s))} rx={2} />
                  <text className="q-bar-val" x={cx} y={y(s) - 5} textAnchor="middle">{pct(s * 100, 1)}</text>
                  <text className="q-axis-x" x={cx} y={h - 6} textAnchor="middle">PC{i + 1}</text>
                </g>
              )
            })}
            {edge !== null && (
              <g pointerEvents="none">
                <line className="qm-pca-edge" x1={PAD.l} x2={w - PAD.r} y1={y(edge)} y2={y(edge)} />
                <text className="qm-pca-edge-label" x={w - PAD.r - 4} y={y(edge) - 5} textAnchor="end">noise edge</text>
              </g>
            )}
            <line className="q-zero is-base" x1={PAD.l} x2={w - PAD.r} y1={y(0)} y2={y(0)} />
          </svg>
        )}
      </div>
    </>
  )
}

/** Assets by component. A cell is tinted violet (negative) or cyan (positive), stronger for a bigger loading. */
function Heat({ heads, rows }: View['heat']) {
  const big = Math.max(...rows.flatMap((r) => r.v.map(Math.abs)), 1e-9)
  return (
    <div className="qm-pca-heat-wrap">
      <table className="table qm-pca-heat num">
        <thead><tr><th scope="col">Series</th>{heads.map((h) => <th key={h} scope="col">{h}</th>)}</tr></thead>
        <tbody>
          {rows.map((r) => (
            <tr key={r.name}>
              <th scope="row">{r.name}</th>
              {r.v.map((x, k) => (
                <td key={k} className="qm-pca-cell" style={{ ['--c' as string]: x >= 0 ? 'var(--data)' : 'var(--data-2)', ['--a' as string]: `${Math.round(60 * Math.abs(x) / big)}%` }}>
                  {x.toFixed(2)}
                </td>))}
            </tr>))}
        </tbody>
      </table>
    </div>
  )
}

function Absorption({ r }: { r: Result }) {
  const a = r.absorption
  const lines: Line[] = [
    { key: 'roll', label: `PC1 share, rolling ${a.window} days`, cls: 'is-ink', pts: a.dates.map((d, i) => [dayNum(d), a.pc1[i] * 100] as [number, number]) },
    { key: 'all', label: 'Whole sample', cls: 'is-s3', pts: [[dayNum(a.dates[0]), r.explained[0] * 100], [dayNum(a.dates[a.dates.length - 1]), r.explained[0] * 100]] },
  ]
  const lo = Math.min(...a.pc1), hi = Math.max(...a.pc1)
  const h = r.halves
  return (
    <>
      <LineChart lines={lines} h={200} {...xAxis(lines)} xFmt={(x) => fmtMonth(new Date(x * 864e5).toISOString().slice(0, 10))} yFmt={(v) => `${tick(v)}%`}
        label={`Share of variance on PC1 over a rolling ${a.window}-day window, from ${share(lo)} to ${share(hi)}; whole sample ${share(r.explained[0])}.`}
        idle={`Range ${share(lo)} to ${share(hi)} · whole sample ${share(r.explained[0])} (dashed)`}
        tip={(x, ys) => <>{dayLabel(x)} · PC1 share <b>{ys[0] === null ? '—' : pct(ys[0], 1)}</b></>} zero={false} />
      {h && (
        <p className="q-note">PC1 held <b>{share(h.pc1_first)}</b> before {fmtDay(h.split)} and <b>{share(h.pc1_second)}</b> after it. The PC1 loadings of the two halves point the same way to a cosine of <b className="num">{h.cosine[0].toFixed(2)}</b>
          {' '}(PC2 {h.cosine[1].toFixed(2)}, PC3 {h.cosine[2].toFixed(2)}; 1 is identical).</p>
      )}
    </>
  )
}

// ── page ─────────────────────────────────────────────────────

export function Pca() {
  const meta = useQuery('pca:datasets', () => request<DatasetInfo[]>('/api/lab/pca/datasets'), 3_600_000)
  return <Ready q={meta} h={560} failed="The datasets could not be listed" fallback={<Placeholder blocks={[160, 160, 64]} />}>{(list) => <Body list={[...list, THREE]} />}</Ready>
}

function Body({ list }: { list: DatasetInfo[] }) {
  const [init, save] = saved<Key>('pca-set', 'idx', isKey)
  const [symInit, saveSyms] = saved<string>('pca-syms', SYMS0, isStr)
  const [dataset, setDataset] = useState<Key>(init)
  const [method, setMethod] = useState<Method | null>(null) // null: the dataset's own default
  const [source, setSource] = useState<Source>('data')
  const [params, setParams] = useState<Factors>(DEFAULTS)
  const [fitted, setFitted] = useState<string | null>(null)
  const [viewKey, setViewKey] = useState(0)
  const [syms, setSyms] = useState(symInit)
  const [draft, setDraft] = useState(symInit.split(','))
  const set = list.find((d) => d.key === dataset) ?? list[0]
  const m = method ?? set.method
  const path = dataset === 'three' ? `/api/lab/pca/three?symbols=${encodeURIComponent(syms)}&method=${m}` : `/api/lab/pca/run?dataset=${dataset}&method=${m}`
  const q = useQuery<Result>(`pca:${dataset}:${dataset === 'three' ? syms : ''}:${m}`, () => request<Result>(path), 3_600_000)
  const sim = useMemo(() => {
    if (source !== 'sliders') return null
    const pts = synth(params)
    return { pts, p: pca3(pts) }
  }, [source, params])
  const view = useMemo(() => (source === 'sliders' && sim ? simView(sim.pts, sim.p) : q.data ? dataView(q.data, set) : null), [source, sim, q.data, set])
  const r = source === 'data' ? q.data : undefined
  const symbols = useMemo(() => [...new Set(list.flatMap((d) => d.assets.map((a) => a.symbol)))], [list])

  const pick = (k: Key) => { setDataset(k); save(k); setMethod(null); setSource('data') }
  const edit = (next: Partial<Factors>) => { setParams({ ...params, ...next }); setSource('sliders'); setFitted(null) }
  const fit = () => {
    if (!q.data) return
    const f = fitFactors(q.data.eigenvalues)
    setParams({ ...f, noise: Math.min(f.noise, 2), n: params.n }); setFitted(q.data.label); setSource('sliders')
  }
  const apply = (e: FormEvent) => {
    e.preventDefault()
    const next = draft.map((s) => s.trim()).join(',')
    setSyms(next); saveSyms(next); setSource('data')
  }

  return (
    <>
      {view && (
        <div className="tiles">
          {[0, 1, 2].map((k) => (
            <div key={k} className="tile"><span>PC{k + 1}</span><b className="num">{share(view.shares[k])}</b><small>{view.names[k] ?? 'of all movement'}</small></div>))}
          <div className="tile"><span>Top 3 together</span><b className="num">{share(view.top3)}</b><small>{view.label}</small></div>
          <div className="tile"><span>Components above noise</span><b className="num">{view.above}</b><small>{view.aboveNote}</small></div>
        </div>
      )}

      <div className="q-grid is-side">
        <Panel title="Factor cloud" plain="Each dot is one day. A long, thin cloud means the markets mostly moved together." cls="is-fill"
          aside={<button type="button" className="btn btn-quiet btn-sm" onClick={() => setViewKey(viewKey + 1)}>Reset view</button>}
          info={<Info label="How PCA works">
            Each point is one day. With three series it is that day's three returns; with more, it is the day's score on the first three components.
            Principal component analysis looks for the direction in which the cloud is longest (PC1), then the longest direction at right angles to
            that (PC2), then PC3. The percentage on an axis is the share of all the movement along it. Colour runs along PC1.
            Correlation PCA first puts every series on the same scale, so a jumpy stock does not decide the answer; covariance PCA keeps their sizes,
            which suits series in one unit, like yields. It describes the past and does not forecast.</Info>}>
          {view ? (
            <Cloud3D key={viewKey} points={view.points} lines={view.lines} labels={view.labels} titles={view.titles} h={460} scale="equal"
              label={view.cloudLabel} idle={view.idle} tip={view.tip} />
          ) : <Ready q={q} h={460} failed="This dataset did not load" fallback={<Placeholder blocks={[160, 160, 64]} />}>{() => null}</Ready>}
          {r && (
            <p className="q-note is-foot num">{fmtInt(r.n_days)} days, {fmtDay(r.first)} to {fmtDay(r.last)} · {r.n_assets} series · {fmtInt(r.dropped.days_dropped)} days dropped where a close was missing
              · {r.sources.join(', ')}</p>)}
          {r && (r.dropped.left_out.length > 0 || r.dropped.days_dropped > 0) && (
            <More label="What was left out">
              <p>Days are kept only when every series closed. Nothing is carried forward from an earlier day, so a missing close drops that day for all of them
                ({fmtInt(r.dropped.days_dropped)} of {fmtInt(r.dropped.days_any)} here; weekends of 24-hour markets count).</p>
              {r.dropped.left_out.length > 0 && (
                <ul className="qm-pca-left">{r.dropped.left_out.map((x) => <li key={x.symbol}>{x.symbol}: {x.why}</li>)}</ul>)}
            </More>)}
        </Panel>

        <div className="qm-pca-side">
          <Panel title="Factor parameters" plain="Make up a cloud of your own and see how each hidden factor stretches it."
            info={<Info label="About the sliders">Three hidden factors each push three series along a fixed direction. A factor's variance is how far the cloud
              stretches that way; noise adds a round fuzz; points are days. Touch a slider and the cloud switches to these values.</Info>}>
            <div className="qm-pca-sliders">
              <Slider label="Factor 1 variance" value={params.v1} min={0} max={5} step={0.05} fmt={(v) => v.toFixed(2)} onChange={(v) => edit({ v1: v })} />
              <Slider label="Factor 2 variance" value={params.v2} min={0} max={5} step={0.05} fmt={(v) => v.toFixed(2)} onChange={(v) => edit({ v2: v })} />
              <Slider label="Factor 3 variance" value={params.v3} min={0} max={5} step={0.05} fmt={(v) => v.toFixed(2)} onChange={(v) => edit({ v3: v })} />
              <Slider label="Noise (std dev)" value={params.noise} min={0} max={2} step={0.05} fmt={(v) => v.toFixed(2)} onChange={(v) => edit({ noise: v })} />
              <Slider label="Points" value={params.n} min={100} max={2000} step={50} fmt={(v) => fmtInt(v)} onChange={(v) => edit({ n: v })} />
            </div>
            {fitted && <p className="qm-pca-state">Fitted to {fitted}: its top three factors, rescaled to add to 3.65. Only their ratios come from the data.</p>}
          </Panel>

          <Panel title="Fit to"
            info={<Info label="About fitting">Fit to my data copies the dataset's three biggest factors into the sliders: each one minus the average of the unused components,
              which stands for noise (the maximum-likelihood factor model of Tipping and Bishop, 1999). Your data shows the real days instead.</Info>}>
            <div className="seg qm-pca-list" role="group" aria-label="Dataset">
              {list.map((d) => (
                <button key={d.key} type="button" aria-pressed={d.key === dataset} onClick={() => pick(d.key as Key)} title={d.note}>
                  <span>{d.label}</span><small className="num">{d.assets.length ? `${d.assets.length} series` : '3 series'}</small>
                </button>))}
            </div>
            {dataset === 'three' && (
              <form className="qm-pca-syms" onSubmit={apply}>
                {[0, 1, 2].map((i) => (
                  <input key={i} className="input num" list="qm-pca-symbols" aria-label={`Symbol ${i + 1}`} value={draft[i] ?? ''} spellCheck={false} placeholder="IDX:BBRI"
                    onChange={(e) => setDraft(draft.map((s, j) => (j === i ? e.target.value : s)))} />))}
                <datalist id="qm-pca-symbols">{symbols.map((s) => <option key={s} value={s} />)}</datalist>
                <button type="submit" className="btn btn-quiet btn-sm">Use these three</button>
              </form>)}
            <div className="qm-pca-set"><span>Method</span><Pick options={METHODS} value={m} onChange={setMethod} label="Method" /></div>
            <div className="qm-pca-set"><span>Cloud shows</span><Pick options={MODES} value={source} onChange={setSource} label="Cloud shows" /></div>
            <div className="qm-pca-actions">
              <button type="button" className="btn btn-quiet btn-sm" disabled={!q.data} onClick={fit}>Fit to my data</button>
              <button type="button" className="btn btn-quiet btn-sm" disabled={!fitted && params === DEFAULTS} onClick={() => { setParams(DEFAULTS); setFitted(null); setSource('sliders') }}>Clear fit</button>
            </div>
          </Panel>
        </div>
      </div>

      {view && (
        <div className={`q-grid${r && r.absorption.pc1.length ? '' : ' is-two'}`}>
          <Panel title="Variance by component" plain="How much of all the movement each hidden driver explains." aside={<span className="num">{m === 'corr' ? 'correlation PCA' : 'covariance PCA'}</span>}
            info={<Info label="About the noise edge">With correlation PCA, N series over T days of pure noise give eigenvalues that stay under (1 + √(N/T))², the Marchenko–Pastur edge (1967).
              A bar above the dashed line carries more than chance would. The edge assumes independent, thin-tailed days; real returns have fat tails, so a bar just over it is weak evidence.
              With covariance PCA the sizes differ and the edge does not apply, so no line is drawn; the tile still counts on the correlation matrix.</Info>}>
            <Scree shares={view.scree.shares} edge={view.scree.edge} />
          </Panel>
          <Panel title="Loadings" plain="How strongly each asset follows each driver." aside={r ? <span className="num">PC1 vs equal-weight basket {r.ew_corr.toFixed(2)}</span> : undefined}
            info={<Info label="About loadings">How much each series moves with a component, from −1 to 1. Cyan is positive, violet negative. The sign of a whole component is arbitrary,
              so Lemma flips each one until its biggest loading is positive. For an equity basket PC1 is the market. For the Treasury curve PC1 is the level of all yields, PC2 the slope
              (short against long) and PC3 the curvature (the middle against the ends), the textbook result of Litterman and Scheinkman (1991).
              The 1-month bill is left out of the curve: with it, PC2 turned into that one bill (loading 0.98), a bill-supply effect and not the slope.</Info>}>
            <Heat {...view.heat} />
          </Panel>
          {r && r.absorption.pc1.length > 0 && (
            <Panel title="Absorption ratio over time" plain="How much the assets are moving as one. High means little to hide in." aside={<span className="num">PC1 share, rolling {r.absorption.window} days</span>}
              info={<Info label="About the absorption ratio">The share of all variance on PC1 in each trailing window (Kritzman, Li, Page and Rigobon, 2011, who used several eigenvectors).
                When it is high the series move as one and diversification is thin. The dashed line is the whole-sample value. A window counts days every series traded, so for 24-hour markets it is not a calendar year.</Info>}>
              <Absorption r={r} />
            </Panel>)}
        </div>
      )}
    </>
  )
}
