// A stock's research file: A4 pages in a reader inside the app, like Preview (asked by Rassam 2026-12-22, D-222).
// The text comes from src/lemma/research/memo.py, the tables from the stock analysis; no AI, nothing is typed in here.
import { Minus, Plus, X } from 'lucide-react'
import { useEffect, useRef, useState, type ReactNode } from 'react'
import { api, useQuery, type MemoPeriod, type StockAnalysis, type StockTable } from '../api'
import { BotWait } from '../components/BotWait'
import { fmtNum } from '../lib/format'

const PAGE_W = 794, PAGE_H = 1122 // A4 at 96 dots an inch
const ZOOMS = [0.5, 0.65, 0.8, 1, 1.2, 1.45, 1.75]
const rp = (v: number | null | undefined) => (v == null ? '—' : `Rp${fmtNum(v, 0)}`)
const big = (v: number | null | undefined) => (v == null ? '—' : v >= 1e12 ? `Rp${fmtNum(v / 1e12, 1)} trillion` : `Rp${fmtNum(v / 1e9, 1)} billion`)
const signed = (v: number | null | undefined, d = 1) => (v == null ? '—' : `${v > 0 ? '+' : v < 0 ? '−' : ''}${fmtNum(Math.abs(v), d)}%`)
const day = (d: string) => new Intl.DateTimeFormat('en-GB', { day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC' }).format(new Date(d))

// ── figures: ink on white, drawn once, no hover (a page, not a screen) ──────
function PriceLine({ path }: { path: [string, number][] }) {
  if (path.length < 2) return null
  const W = 650, H = 190, R = 62, B = 22
  const v = path.map((p) => p[1]), lo = Math.min(...v), hi = Math.max(...v), span = hi - lo || 1
  const x = (i: number) => (i / (path.length - 1)) * (W - R), y = (p: number) => 8 + (1 - (p - lo) / span) * (H - B - 16)
  const d = path.map((p, i) => `${i ? 'L' : 'M'}${x(i).toFixed(1)} ${y(p[1]).toFixed(1)}`).join('')
  const last = v[v.length - 1]
  const ends = [lo, hi].filter((p) => Math.abs(y(p) - y(last)) > 13)
  return (
    <figure>
      <figcaption>Closing price, {day(path[0][0])} to {day(path[path.length - 1][0])}</figcaption>
      <svg viewBox={`0 0 ${W} ${H}`} role="img" aria-label={`Closing price from ${rp(v[0])} to ${rp(last)}, lowest ${rp(lo)}, highest ${rp(hi)}`}>
        {[lo, hi].map((p) => <line key={p} className="rf-grid" x1={0} x2={W - R} y1={y(p)} y2={y(p)} />)}
        <path className="rf-area" d={`${d}L${W - R} ${H - B}L0 ${H - B}Z`} /><path className="rf-line" d={d} />
        <circle className="rf-now" cx={W - R} cy={y(last)} r={3.5} />
        <text className="is-now" x={W - R + 9} y={y(last) + 4}>{fmtNum(last, 0)}</text>
        {ends.map((p) => <text key={p} x={W - R + 9} y={y(p) + 4}>{fmtNum(p, 0)}</text>)}
        {[0, 0.5, 1].map((f) => { const i = Math.round(f * (path.length - 1)); return <text key={f} x={x(i)} y={H - 5} textAnchor={f === 0 ? 'start' : f === 1 ? 'end' : 'middle'}>{day(path[i][0])}</text> })}
      </svg>
    </figure>
  )
}

type Key = 'revenue' | 'operating' | 'profit' | 'cash'
const WORD: Record<Key, string> = { revenue: 'Sales', operating: 'Operating profit', profit: 'Profit for the owners', cash: 'Free cash flow' }
const label = (p: string, quarters?: boolean) => (quarters ? `Q${Math.ceil(Number(p.slice(5, 7)) / 3)} ${p.slice(0, 4)}` : `FY${p.slice(0, 4)}`)

function Bars({ rows, keys, unit, title }: { rows: MemoPeriod[]; keys: Key[]; unit: string; title: string }) {
  const all = rows.flatMap((r) => keys.map((k) => r[k])).filter((v): v is number => v != null)
  if (!all.length) return null
  const W = 650, H = 190, T = 18, B = 22
  const hi = Math.max(0, ...all), lo = Math.min(0, ...all), span = hi - lo || 1
  const y = (v: number) => T + ((hi - v) / span) * (H - T - B - (lo < 0 ? 14 : 0))
  const slot = W / rows.length, w = Math.min(54, (slot - 24) / keys.length)
  return (
    <figure>
      <figcaption>{title}, {unit}<span className="rf-keys">{keys.map((k, i) => <span key={k}><i data-i={i} />{WORD[k]}</span>)}</span></figcaption>
      <svg viewBox={`0 0 ${W} ${H}`} role="img" aria-label={rows.map((r) => `${label(r.period)}: ${keys.map((k) => `${WORD[k]} ${r[k] == null ? 'not reported' : fmtNum(r[k], 1)}`).join(', ')}`).join('; ')}>
        {rows.map((r, i) => {
          const x0 = slot * (i + 0.5) - (w * keys.length + 4 * (keys.length - 1)) / 2
          return (
            <g key={r.period}>
              {keys.map((k, j) => {
                const v = r[k], x = x0 + j * (w + 4)
                if (v == null) return <text key={k} x={x + w / 2} y={y(0) - 5} textAnchor="middle">n/a</text>
                return <g key={k}><rect data-i={j} x={x} width={w} y={Math.min(y(v), y(0))} height={Math.max(1, Math.abs(y(v) - y(0)))} />
                  <text x={x + w / 2} y={v < 0 ? y(v) + 12 : y(v) - 5} textAnchor="middle">{fmtNum(v, Math.abs(v) >= 100 ? 0 : 1)}</text></g>
              })}
              <text x={slot * (i + 0.5)} y={H - 4} textAnchor="middle">{label(r.period)}</text>
            </g>
          )
        })}
        <line className="rf-axis" x1={0} x2={W} y1={y(0)} y2={y(0)} />
      </svg>
    </figure>
  )
}

function Periods({ rows, unit, quarters }: { rows: MemoPeriod[]; unit: string; quarters?: boolean }) {
  if (!rows.length) return null
  return (
    <table>
      <caption>{quarters ? 'By quarter' : 'By year'}, {unit}</caption>
      <thead><tr><th scope="col" />{rows.map((r) => <th key={r.period} scope="col">{label(r.period, quarters)}</th>)}</tr></thead>
      <tbody>{(Object.keys(WORD) as Key[]).map((k) => (
        <tr key={k}><th scope="row">{WORD[k]}</th>{rows.map((r) => <td key={r.period}>{r[k] == null ? 'n/a' : fmtNum(r[k], Math.abs(r[k]!) >= 1000 ? 0 : 1)}</td>)}</tr>))}</tbody>
    </table>
  )
}

/** One of the stock analysis's own tables, cut to what a page holds; the count says what was left out. */
function Sheet({ t, max = 8 }: { t: StockTable | null | undefined; max?: number }) {
  if (!t?.rows.length) return null
  const figure = (i: number) => !t.prose && t.rows.every((r) => r[i] == null || typeof r[i] === 'number' || /^[\d.,%−+\-–\sRp]*$/.test(String(r[i])))
  return (
    <table>
      <caption>{t.title}{t.note && t.note.length < 60 ? <span>, {t.note}</span> : null}</caption>
      <thead><tr>{t.columns.map((c, i) => <th key={c} scope="col" className={figure(i) ? undefined : 'is-text'}>{c}</th>)}</tr></thead>
      <tbody>{t.rows.slice(0, max).map((r, n) => <tr key={n}>{r.map((v, i) => (
        <td key={i} className={figure(i) ? undefined : 'is-text'}>{v == null || v === '' ? '—' : typeof v === 'number' ? fmtNum(v, Number.isInteger(v) ? 0 : 2) : v}</td>))}</tr>)}</tbody>
      {t.rows.length > max ? <tfoot><tr><td colSpan={t.columns.length} className="is-text">and {t.rows.length - max} more, on the Brief's Stock tab</td></tr></tfoot> : null}
    </table>
  )
}

const Points = ({ title, tone, items }: { title: string; tone: string; items: string[] }) => (
  <section className="rf-case" data-tone={tone}><h3>{title}</h3>{items.length ? <ul>{items.map((x) => <li key={x}>{x}</li>)}</ul> : <p>Nothing of weight in the numbers.</p>}</section>
)

// ── the pages ───────────────────────────────────────────────────────────────
function pagesOf(a: StockAnalysis): { title: string; body: ReactNode }[] {
  const m = a.memo, s = a.snapshot, chapter = (id: string) => m?.chapters.find((c) => c.id === id)
  const Chapter = ({ id }: { id: string }) => {
    const c = chapter(id)
    return c ? <section><h2>{c.title}</h2>{c.lead ? <p className="rf-lead">{c.lead}</p> : null}{c.paras.map((p) => <p key={p}>{p}</p>)}</section> : null
  }
  const table = (from: 'company' | 'ownership' | 'quality', name: string) => a[from]?.tables?.find((t) => t.title.startsWith(name))
  const st = m?.strength
  const year = a.performance
  const owners = <Sheet t={table('ownership', 'Shareholders')} max={10} />
  const board = <><Sheet t={table('company', 'Directors')} max={12} /><Sheet t={table('company', 'Commissioners')} max={8} /></>
  // a big company's lists need a page of their own
  const crowded = ['Shareholders', 'Directors', 'Commissioners', 'Subsidiaries'].reduce((n, t) => n + (table(t === 'Shareholders' ? 'ownership' : 'company', t)?.rows.length ?? 0), 0) > 12
  const pages: { title: string; body: ReactNode }[] = [{
    title: 'Summary',
    body: (
      <>
        <header className="rf-cover">
          <p>Research file · {a.symbol}</p>
          <h1>{a.name}</h1>
          <p>{a.company?.tiles?.find((t) => t.label === 'Sector')?.value ?? 'Indonesia Stock Exchange'} · figures to the close of {day(a.as_of)}</p>
        </header>
        <p className="rf-verdict" data-tone={st?.tone ?? a.summary.tone}>
          {st ? st.summary : <>No financial statements are available for {a.ticker} in the free sources, so this file covers the business and the price only. The chart reads: {a.summary.bias.toLowerCase()}.</>}
        </p>
        <dl className="rf-facts">
          <div><dt>Close</dt><dd>{rp(s.close)}</dd><small>{signed(s.change_pct)} on the day</small></div>
          <div><dt>Company value</dt><dd>{big(s.market_cap)}</dd><small>all listed shares</small></div>
          <div><dt>Traded that day</dt><dd>{big(s.value)}</dd><small>{fmtNum(s.lots, 0)} lots</small></div>
          <div><dt>From its 52-week high</dt><dd>{signed(year.from_52w_high_pct, 0)}</dd><small>{signed(year.from_52w_low_pct, 0)} from the low</small></div>
        </dl>
        <PriceLine path={year.path} />
        {m ? <table className="rf-short"><caption>The short version</caption><tbody>
          {m.chapters.filter((c) => c.lead).map((c) => <tr key={c.id}><th scope="row">{c.title}</th><td className="is-text">{c.lead}</td></tr>)}
        </tbody></table> : null}
      </>
    ),
  }, {
    title: 'The business',
    body: <>
      {m ? <Chapter id="business" /> : <section><h2>The business</h2><p>{a.company?.about ?? 'The exchange has no description of this company.'}</p></section>}
      {crowded ? null : owners}<Sheet t={table('company', 'Subsidiaries')} max={7} />{crowded ? null : board}
    </>,
  }]
  if (crowded) pages.push({ title: 'Owners and board', body: <><h2>Owners and board</h2>{owners}{board}</> })
  if (m?.years.length) pages.push({
    title: 'Growth',
    body: <><Chapter id="growth" /><Bars rows={m.years} keys={['revenue', 'profit']} unit={m.unit} title="Sales and profit" /><Periods rows={m.years} unit={m.unit} /><Periods rows={m.quarters} unit={m.unit} quarters /></>,
  }, {
    title: 'Profit quality',
    body: <><Chapter id="margins" /><Chapter id="cash" /><Bars rows={m.years} keys={['profit', 'cash']} unit={m.unit} title="Profit against the cash that arrived" /></>,
  }, {
    title: 'Debt and strength',
    body: <><Chapter id="debt" />
      {st ? <table><caption>The checks{st.score != null ? `: ${fmtNum(st.score, 1)} of 5` : ''}</caption><thead><tr><th scope="col" className="is-text">Check</th><th scope="col">Score</th><th scope="col" className="is-text">Why</th></tr></thead>
        <tbody>{st.dims.map((d) => <tr key={d.name}><th scope="row">{d.name}</th><td>{d.score} of 5</td><td className="is-text">{d.why}</td></tr>)}</tbody></table> : null}
      {st?.outlook.length ? <table><caption>What lies ahead</caption><tbody>{st.outlook.map((o) => <tr key={o.horizon}><th scope="row">{o.horizon}</th><td className="is-text"><b>{o.label}.</b> {o.text}</td></tr>)}</tbody></table> : null}</>,
  }, {
    title: 'Value',
    body: <><Chapter id="value" />
      {m.grid ? <><table className="rf-gridtable"><caption>{m.grid.title}</caption>
        <thead><tr><th scope="col" className="is-text">If profit is</th>{m.grid.columns.map((c) => <th key={c} scope="col">{c} profit</th>)}</tr></thead>
        <tbody>{m.grid.rows.map((r) => <tr key={r.profit}><th scope="row">{r.profit}</th>{r.cells.map((c, i) => <td key={i}>{rp(c.price)}<small data-tone={c.pct >= 0 ? 'good' : 'bad'}>{signed(c.pct, 0)}</small></td>)}</tr>)}</tbody></table>
        <p className="rf-note">{m.grid.base}. The small figure is the distance from today&apos;s price. This is arithmetic, not a target: it shows what has to be true for a price to make sense.</p></> : null}</>,
  })
  pages.push({
    title: 'Price',
    body: <>{m ? <Chapter id="price" /> : <section><h2>The share price</h2><PriceLine path={year.path} /></section>}<Sheet t={a.bands} max={7} />
      <table><caption>What could happen next</caption><thead><tr>{['Case', 'It starts when', 'Then', 'What spoils it'].map((c) => <th key={c} scope="col" className="is-text">{c}</th>)}</tr></thead>
        <tbody>{a.summary.scenarios.map((x) => <tr key={x.name}><th scope="row">{x.name}</th><td className="is-text">{x.trigger}</td><td className="is-text">{x.route}</td><td className="is-text">{x.risk}</td></tr>)}</tbody></table></>,
  }, {
    title: 'For and against',
    body: <>
      <h2>For and against</h2>
      <div className="rf-cases"><Points title="For" tone="good" items={m?.bull ?? []} /><Points title="Against" tone="bad" items={[...(m?.bear ?? []), ...(m ? [] : a.summary.wrong)]} /></div>
      <Sheet t={table('quality', 'What to check')} />
      <section><h3>What to do now</h3><p>{a.summary.do}</p></section>
      <footer className="rf-sources">
        <h3>Where this comes from</h3>
        <p>{a.sources.join('. ')}.</p>
        {st ? <p>{st.rules} {st.note}</p> : null}
        {a.errors.length ? <p>Not loaded: {a.errors.join('; ')}</p> : null}
        <p>Written by rules from free data on {day(a.built_at)}. It describes the company; it is not a tested signal and not advice.</p>
      </footer></>,
  })
  return pages
}

/** Print the pages alone: they are copied, with the app's styles, into a frame nobody sees. The system's print window saves the PDF. */
function savePdf(sheets: HTMLElement, title: string) {
  const frame = document.createElement('iframe')
  frame.className = 'rf-frame'
  frame.setAttribute('aria-hidden', 'true')
  const styles = [...document.querySelectorAll('style, link[rel="stylesheet"]')].map((n) => n.outerHTML).join('')
  frame.srcdoc = `<!doctype html><html lang="en" class="rf-print"><head><meta charset="utf-8">${styles}</head><body>${sheets.innerHTML}</body></html>`
  frame.onload = () => {
    const w = frame.contentWindow
    if (!w) return
    const was = document.title // the browser names the file after the page
    document.title = title
    w.document.title = title
    for (const p of w.document.querySelectorAll<HTMLElement>('.rf-page')) if (p.offsetHeight > PAGE_H) p.style.zoom = String((PAGE_H * 0.96) / p.offsetHeight) // a long page is drawn a little smaller, never cut in two
    w.onafterprint = () => { document.title = was; setTimeout(() => frame.remove(), 500) }
    w.focus()
    w.print()
  }
  document.body.append(frame)
}

export default function ResearchFile({ ticker, onClose }: { ticker: string; onClose: () => void }) {
  const q = useQuery<StockAnalysis>(`stock:${ticker}`, () => api.stockAnalysis(`IDX:${ticker}`))
  const a = q.data?.ticker === ticker ? q.data : undefined
  const [zoom, setZoom] = useState(1)
  const [at, setAt] = useState(0)
  const desk = useRef<HTMLDivElement>(null), sheets = useRef<HTMLDivElement>(null)
  const pages = a ? pagesOf(a) : []

  const fit = () => { const el = desk.current; if (el) setZoom(Math.min(1.75, Math.max(0.4, (el.clientWidth - 48) / PAGE_W))) }
  useEffect(() => { // a window narrower than a page starts fitted
    if (a && desk.current) { desk.current.focus({ preventScroll: true }); if (desk.current.clientWidth < PAGE_W + 48) fit() }
  }, [!a])
  const step = (up: boolean) => setZoom((z) => (up ? ZOOMS.find((v) => v > z + 0.01) : [...ZOOMS].reverse().find((v) => v < z - 0.01)) ?? z)
  const go = (i: number) => {
    const el = desk.current, p = sheets.current?.children[i]
    if (el && p) el.scrollTo({ top: el.scrollTop + p.getBoundingClientRect().top - el.getBoundingClientRect().top - 20, behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' })
  }
  const onScroll = () => { // the page across the middle of the window is the current one
    const el = desk.current
    if (!el || !sheets.current) return
    const mid = el.getBoundingClientRect().top + el.clientHeight / 2
    const i = [...sheets.current.children].findIndex((p) => p.getBoundingClientRect().bottom >= mid)
    setAt(i < 0 ? pages.length - 1 : i)
  }
  const Sheets = pages.map((p, i) => (
    <article key={p.title} className="rf-page" aria-label={`Page ${i + 1}: ${p.title}`}>
      <div className="rf-body">{p.body}</div>
      <footer className="rf-foot"><span>{a!.ticker} · {p.title}</span><span>{day(a!.as_of)}</span><span>{i + 1} of {pages.length}</span></footer>
    </article>
  ))

  return (
    <div className="rf-app">
      <header className="rf-bar">
        <div><b>{ticker} research file</b><small className="num" aria-live="polite">{a ? `Page ${at + 1} of ${pages.length}` : q.loading ? 'Opening' : 'Not available'}</small></div>
        <div className="rf-tools" role="group" aria-label="Zoom">
          <button type="button" className="tb-btn tb-icon" onClick={() => step(false)} disabled={!a || zoom <= ZOOMS[0]} aria-label="Zoom out" title="Zoom out"><Minus size={16} strokeWidth={1.8} aria-hidden="true" /></button>
          <button type="button" className="btn btn-quiet btn-sm num" onClick={() => setZoom(1)} disabled={!a} title="Actual size">{Math.round(zoom * 100)}%</button>
          <button type="button" className="tb-btn tb-icon" onClick={() => step(true)} disabled={!a || zoom >= ZOOMS[ZOOMS.length - 1]} aria-label="Zoom in" title="Zoom in"><Plus size={16} strokeWidth={1.8} aria-hidden="true" /></button>
          <button type="button" className="btn btn-quiet btn-sm" onClick={fit} disabled={!a}>Fit width</button>
        </div>
        <div className="rf-tools">
          <button type="button" className="btn btn-quiet btn-sm" disabled={!a} onClick={() => sheets.current && savePdf(sheets.current, `${ticker} research file ${a!.as_of}`)}>Save as PDF</button>
          <button type="button" className="tb-btn tb-icon" onClick={onClose} aria-label="Close the file" title="Close (Esc)"><X size={18} strokeWidth={1.6} aria-hidden="true" /></button>
        </div>
      </header>
      {a ? (
        <div className="rf-main">
          <nav className="rf-thumbs" aria-label="Pages">
            {pages.map((p, i) => (
              <button key={p.title} type="button" aria-current={i === at ? 'page' : undefined} onClick={() => go(i)}>
                <span className="rf-thumb" aria-hidden="true" inert>{Sheets[i]}</span>
                <span>{i + 1}. {p.title}</span>
              </button>
            ))}
          </nav>
          <div className="rf-desk" ref={desk} onScroll={onScroll} tabIndex={0} role="document" aria-label={`${ticker} research file`}>
            <div className="rf-sheets selectable" ref={sheets} style={{ zoom }}>{Sheets}</div>
          </div>
        </div>
      ) : q.loading ? <BotWait bot="research" move="write" title={`Putting the ${ticker} file together`} sheets={['Company', 'Statements', 'Owners', 'Price history', 'Valuation']}>Statements, owners, price history. About ten seconds the first time.</BotWait> : (
        <div className="rf-wait" role="status">
          <b>No file for {ticker}</b><span>{q.error?.message ?? 'The stock could not be read.'}</span><button type="button" className="btn btn-quiet btn-sm" onClick={q.refresh}>Try again</button>
        </div>
      )}
    </div>
  )
}
