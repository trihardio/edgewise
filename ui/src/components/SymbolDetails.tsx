// The Chart screen's symbol details panel under the watchlist, laid out like TradingView's: header, name, price,
// volume, news, key statistics, EPS, performance, seasonals, technicals and profile for the selected symbol.
// Sources: /api/quotes (price, polled every 5 s while the tab is visible), /api/symbol-details (Yahoo, CoinGecko,
// the exchange), /api/candles 1d (volume, performance, seasonals, technicals), /api/news/search. No AI, no orders.
// A figure no free source gives prints "—".
import { ChevronDown, ChevronRight, ExternalLink, Grid2x2, MoreHorizontal, Pencil, Plus } from 'lucide-react'
import { useEffect, useMemo, useRef, useState, type ReactNode } from 'react'
import { api, useQuery, type Meta, type Quote, type SymbolDetailsData } from '../api'
import { marketOpen, useNow } from '../chart/clock'
import { addSymbol, venueOf } from '../chart/state'
import { changedFrom, fmtBig, performance, seasonals, technicals, volumeVsAvg } from '../lib/details'
import { ago, fmtClock, fmtPct, fmtPrice, fmtSigned, marketOf, priceDecimals, tickerOf, tone } from '../lib/format'
import { handOff } from '../lib/handoff'
import { setState } from '../lib/store'
import { EpsChart, Gauge, PerfTiles, SeasonalChart } from './DetailsCharts'
import { DoNotHold } from './DoNotHold'
import { PriceFloor } from './PriceFloor'
import { Collapse, Skeleton, usePresence } from './ui'
import './symbol-details.css'

const NOTES_KEY = 'terminal.notes.v1'
const readNotes = (): Record<string, string> => {
  try { return JSON.parse(localStorage.getItem(NOTES_KEY) ?? '{}') } catch { return {} }
}
const writeNote = (symbol: string, text: string) => {
  try {
    const all = readNotes()
    if (text.trim()) all[symbol] = text
    else delete all[symbol]
    localStorage.setItem(NOTES_KEY, JSON.stringify(all))
  } catch { /* private window: the note lives until the panel closes */ }
}

/** TradingView's own symbol for a link: US stocks are written bare, the rest as they are. */
const tvSymbol = (s: string) => (s.startsWith('US:') ? s.slice(3) : s)

function Logo({ symbol, url }: { symbol: string; url: string | null }) {
  const [bad, setBad] = useState(false)
  useEffect(() => setBad(false), [url])
  const t = tickerOf(symbol)
  if (url && !bad) return <img className="sd-logo" src={url} alt="" referrerPolicy="no-referrer" onError={() => setBad(true)} />
  const hue = [...t].reduce((h, ch) => (h * 31 + ch.charCodeAt(0)) % 360, 7)
  return <span className="sd-logo" style={{ background: `hsl(${hue} 42% 34%)` }} aria-hidden="true">{t.replace(/^\d+/, '').charAt(0)}</span>
}

/** A button with a dropdown under it; closes on an outside press or Esc. */
function Dropdown({ label, icon, children, active }: { label: string; icon: ReactNode; children: (close: () => void) => ReactNode; active?: boolean }) {
  const [open, setOpen] = useState(false)
  const shown = usePresence(open) // the menu grows in from its button's corner and leaves faster (base.css .float-in)
  const box = useRef<HTMLDivElement>(null)
  useEffect(() => {
    if (!open) return
    const down = (e: PointerEvent) => { if (!box.current?.contains(e.target as Node)) setOpen(false) }
    const key = (e: KeyboardEvent) => { if (e.key === 'Escape') setOpen(false) }
    document.addEventListener('pointerdown', down)
    document.addEventListener('keydown', key)
    return () => { document.removeEventListener('pointerdown', down); document.removeEventListener('keydown', key) }
  }, [open])
  return (
    <div className="sd-dd" ref={box}>
      <button type="button" className="tb-btn tb-icon" aria-label={label} title={label} aria-expanded={open} aria-haspopup="menu" data-active={active} onClick={() => setOpen(!open)}>{icon}</button>
      {shown && <div className="sd-menu float-in" data-leaving={shown === 'leaving' || undefined} role="menu">{children(() => setOpen(false))}</div>}
    </div>
  )
}

function Row({ label, value, hint }: { label: string; value: string; hint?: string }) {
  return <div className="sd-row" title={hint}><dt>{label}</dt><dd className="num">{value}</dd></div>
}

const f2 = (v: number | null | undefined) => (v == null ? '—' : v.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 }))

export function SymbolDetails({ meta, symbol, quote, listed }: { meta: Meta; symbol: string; quote: Quote | undefined; listed: boolean }) {
  const root = useRef<HTMLElement>(null)
  const now = useNow(30_000)
  const market = marketOf(symbol)
  const q = useQuery('sd-quote:' + symbol, () => api.quotes([symbol]), 5_000)
  const live = q.data?.quotes.find((x) => x.symbol === symbol) ?? quote
  const det = useQuery('sd-details:' + symbol, () => api.symbolDetails(symbol), 60_000)
  const daily = useQuery('sd-daily:' + symbol, () => api.candles(symbol, '1d', 1300), 300_000)
  const news = useQuery('sd-news:' + symbol, () => api.newsLatest(symbol), 300_000)
  const d: SymbolDetailsData | undefined = det.data
  const bars = daily.data?.symbol === symbol ? daily.data.candles : undefined

  // when the quote last came in: TradingView's "Last update at"
  const [updated, setUpdated] = useState<Date | null>(null)
  useEffect(() => { if (q.data) setUpdated(new Date()) }, [q.data])
  useEffect(() => setUpdated(null), [symbol])

  const perf = useMemo(() => (bars ? performance(bars) : null), [bars])
  const seasons = useMemo(() => (bars ? seasonals(bars) : []), [bars])
  const tech = useMemo(() => (bars ? technicals(bars) : null), [bars])
  const vol = useMemo(() => (bars ? volumeVsAvg(bars) : null), [bars])

  const [more, setMore] = useState(false)
  const [noteOpen, setNoteOpen] = useState(false)
  const [note, setNote] = useState('')
  useEffect(() => { setNote(readNotes()[symbol] ?? ''); setNoteOpen(false); setMore(false) }, [symbol])

  const scrollTo = (sec: string) => root.current?.querySelector(`[data-sec="${sec}"]`)?.scrollIntoView({ behavior: 'smooth', block: 'start' })
  const open = marketOpen(symbol, meta.display_timezone, now)
  const dec = live?.last != null ? priceDecimals(symbol, live.last) : 2
  const cur = d?.kind === 'crypto' ? 'USD' : d?.currency ?? meta.markets[market].currency
  const isStock = d?.kind === 'stock'
  const filings = d?.links.find((l) => /filings|edgar/i.test(l.label))
  const news3 = (news.data?.items ?? []).filter((n) => n.about !== false).slice(0, 3)
  const goNews = () => { handOff('news-symbol', symbol); setState({ view: 'news' }) }
  const goStock = (tab: string) => { handOff('brief-page', 'stock'); handOff('stock-ticker', tickerOf(symbol)); handOff('stock-tab', tab); setState({ view: 'brief' }) }
  const goSeasonality = () => {
    try { localStorage.setItem('ew.quant.tab', JSON.stringify('Seasonality')) } catch { /* the Quant screen opens on its last tab */ }
    setState({ view: 'heatmap' })
  }

  // price text with the digits that changed since the last poll in colour
  const text = live?.error || live?.last == null ? '' : fmtPrice(symbol, live.last)
  const prev = useRef<{ symbol: string; text: string; n: number } | null>(null)
  const [mark, setMark] = useState<{ from: number; dir: 'up' | 'dn'; id: number } | null>(null)
  useEffect(() => {
    const p = prev.current
    if (live?.last == null || !text) return
    if (p && p.symbol === symbol && p.text !== text) setMark({ from: changedFrom(p.text, text), dir: live.last >= p.n ? 'up' : 'dn', id: Date.now() })
    else if (!p || p.symbol !== symbol) setMark(null)
    prev.current = { symbol, text, n: live.last }
  }, [symbol, text, live?.last])
  const shown = mark && prev.current?.symbol === symbol ? mark : null

  const s = d?.stats ?? {}
  const stockRows: [string, string, string?][] = [
    ['Market capitalization', s.market_cap == null ? '—' : `${fmtBig(s.market_cap)} ${cur}`],
    ['Dividend yield (indicated)', s.dividend_yield_pct == null ? '—' : `${s.dividend_yield_pct.toFixed(2)}%`],
    ['Price to earnings (TTM)', f2(s.pe_ttm)],
    ['Basic EPS (TTM)', s.eps_ttm == null ? '—' : `${f2(s.eps_ttm)} ${cur}`],
  ]
  const stockMore: [string, string, string?][] = [
    ['Revenue (TTM)', s.revenue_ttm == null ? '—' : `${fmtBig(s.revenue_ttm)} ${cur}`],
    ['Net margin', s.net_margin_pct == null ? '—' : `${s.net_margin_pct.toFixed(2)}%`],
    ['Shares outstanding', fmtBig(s.shares_outstanding)],
    ['52-week high', s.high_52w == null ? '—' : fmtPrice(symbol, s.high_52w)],
    ['52-week low', s.low_52w == null ? '—' : fmtPrice(symbol, s.low_52w)],
    ['Beta', f2(s.beta)],
  ]
  const coin = d?.base ?? tickerOf(symbol)
  const cryptoRows: [string, string, string?][] = [
    ['Trading volume 24h', s.volume_24h == null ? '—' : `${fmtBig(s.volume_24h)} USD`, 'On this exchange, rolling 24 hours'],
    ['Market capitalization', s.market_cap == null ? '—' : `${fmtBig(s.market_cap)} USD`, 'CoinGecko'],
    ['Fully diluted market cap', s.fdv == null ? '—' : `${fmtBig(s.fdv)} USD`, 'CoinGecko'],
    ['Volume / Market cap', s.vol_mcap == null ? '—' : s.vol_mcap.toFixed(4)],
    ['Circulating supply', s.circulating_supply == null ? '—' : `${fmtBig(s.circulating_supply)} ${coin}`, 'CoinGecko'],
    // no perpetual for this coin: the row is left out rather than shown empty. 24h liquidations have no free feed: not offered.
    ...(s.open_interest != null ? [['Open interest', `${fmtBig(s.open_interest)} USD`, 'Perpetual contract on this exchange'] as [string, string, string]] : []),
    ...(s.funding_rate_pct != null ? [['Funding rate', `${s.funding_rate_pct.toFixed(4)}%`, 'Perpetual contract, latest rate'] as [string, string, string]] : []),
  ]
  const rows = d?.kind === 'crypto' ? cryptoRows : isStock ? stockRows : []

  return (
    <section className="sd" ref={root} aria-label={`${tickerOf(symbol)} details`}>
      <header className="sd-head">
        <Logo symbol={symbol} url={d?.logo ?? null} />
        <h2 className="sd-ticker" title={symbol}>{tickerOf(symbol)}</h2>
        <span className="sd-grow" />
        <Dropdown label="Symbol sections" icon={<Grid2x2 size={17} strokeWidth={1.6} aria-hidden="true" />}>
            {(close) => (
              <>
                {isStock && <p className="sd-menu-h">Fundamentals</p>}
                {market === 'idx' && isStock && <button type="button" role="menuitem" onClick={() => { close(); goStock('Financials') }}>Financials</button>}
                {filings && <a role="menuitem" href={filings.url} target="_blank" rel="noopener noreferrer" onClick={close}>Filings<ExternalLink size={13} aria-hidden="true" /></a>}
                <p className="sd-menu-h">Analysis</p>
                {tech && <button type="button" role="menuitem" onClick={() => { close(); scrollTo('tech') }}>Technicals</button>}
                {seasons.length > 0 && <button type="button" role="menuitem" onClick={() => { close(); scrollTo('season') }}>Seasonals</button>}
                <button type="button" role="menuitem" onClick={() => { close(); goNews() }}>News</button>
              </>
            )}
          </Dropdown>
        <button type="button" className="tb-btn tb-icon" aria-label="Notes" title="Notes for this symbol (saved on this Mac)" aria-pressed={noteOpen}
          data-active={note.trim() ? true : undefined} onClick={() => setNoteOpen(!noteOpen)}>
          <Pencil size={16} strokeWidth={1.6} aria-hidden="true" />
        </button>
        <Dropdown label="More" icon={<MoreHorizontal size={18} strokeWidth={1.6} aria-hidden="true" />}>
          {(close) => (
            <>
              <button type="button" role="menuitem" onClick={() => { void navigator.clipboard?.writeText(symbol).catch(() => {}); close() }}>
                Copy symbol
              </button>
              <a role="menuitem" href={`https://www.tradingview.com/chart/?symbol=${encodeURIComponent(tvSymbol(symbol))}`} target="_blank" rel="noopener noreferrer" onClick={close}>
                Open in TradingView<ExternalLink size={13} aria-hidden="true" />
              </a>
              {!listed && <button type="button" role="menuitem" onClick={() => { addSymbol(symbol, meta); close() }}><Plus size={14} aria-hidden="true" />Add to watchlist</button>}
            </>
          )}
        </Dropdown>
      </header>
      <Collapse open={noteOpen}>
        <textarea className="sd-note" value={note} rows={4} placeholder={`Note on ${tickerOf(symbol)} (saved on this Mac)`} aria-label={`Note on ${tickerOf(symbol)}`}
          onChange={(e) => { setNote(e.target.value); writeNote(symbol, e.target.value) }} />
      </Collapse>

      <div className="sd-block sd-id">
        {det.loading && !d ? <Skeleton w={190} h={14} /> : <p className="sd-name selectable">{d?.name ?? venueOf(symbol, meta)}</p>}
        <p className="mute sd-where">
          {d ? `${d.exchange ?? venueOf(symbol, meta)} • ${d.type_label}` : meta.markets[market].name}
          {d?.sector && <> • {d.sector}{d.industry ? ` · ${d.industry}` : ''}</>}
        </p>
      </div>

      <div className="sd-block">
        {live?.error ? (
          <p className="mute sd-error" title={live.error}>No quote: {live.error}</p>
        ) : (
          <>
            <div className="sd-last"> {/* a div: the loading skeleton is a div */}
              <b className="num" aria-label={text || undefined}>
                {shown ? <>{text.slice(0, shown.from)}<span key={shown.id} className={'sd-flash ' + shown.dir}>{text.slice(shown.from)}</span></> : text || <Skeleton w={150} h={34} />}
              </b>
              <span className="mute">{d?.kind === 'crypto' ? d.currency : cur}</span>
            </div>
            <p className={'sd-chg num ' + tone(live?.change)}>{fmtSigned(live?.change, dec)} <span>{fmtPct(live?.change_pct)}</span></p>
          </>
        )}
        <p className="sd-open"><i className="dot" data-on={open} aria-hidden="true" />Market {open ? 'open' : 'closed'}
          {updated && <span className="mute">· Last update at {fmtClock(meta.display_timezone, updated)}</span>}</p>
      </div>

      {d?.avoid && <DoNotHold d={d.avoid} />}

      {vol && (
        <div className="sd-block" data-sec="volume">
          <div className="sd-vol">
            <span><small className="mute">Volume</small><b className="num">{fmtBig(vol.vol)}</b></span>
            <span><small className="mute">Avg Volume (30D)</small><b className="num">{fmtBig(vol.avg)}</b></span>
          </div>
          <div className="sd-split" role="img" aria-label={`Volume ${fmtBig(vol.vol)} against a 30-day average of ${fmtBig(vol.avg)}`}>
            <i style={{ width: `${(vol.share * 100).toFixed(1)}%` }} />
          </div>
        </div>
      )}

      <div className="sd-block" data-sec="news">
        <h3 className="sd-h">Latest news</h3>
        {news.loading && !news.data ? <Skeleton h={44} /> : news3.length ? (
          <ul className="sd-news arrive-fade">
            {news3.map((n) => (
              <li key={n.id}>
                <a href={n.url} target="_blank" rel="noopener noreferrer">{n.title}</a>
                <span className="mute">{n.source}{n.published ? ` · ${ago(n.published, now.getTime())}` : ''}</span>
              </li>
            ))}
          </ul>
        ) : <p className="mute sd-empty">{news.error ? `News did not load: ${news.error.message}` : 'No recent headlines about this symbol.'}</p>}
        <button type="button" className="sd-more" onClick={goNews}>More events<ChevronRight size={14} aria-hidden="true" /></button>
      </div>

      {(rows.length > 0 || det.error) && (
        <div className="sd-block" data-sec="stats">
          <h3 className="sd-h">Key stats</h3>
          {det.error && !d ? <p className="mute sd-empty">Details did not load: {det.error.message}</p> : (
            <>
              <dl className="sd-rows">
                {rows.map(([l, v, hint]) => <Row key={l} label={l} value={v} hint={hint} />)}
              </dl>
              {isStock && (
                <Collapse open={more}>
                  <dl className="sd-rows sd-rows-more">
                    {stockMore.map(([l, v, hint]) => <Row key={l} label={l} value={v} hint={hint} />)}
                  </dl>
                </Collapse>
              )}
            </>
          )}
          {isStock && (
            <button type="button" className="sd-more" aria-expanded={more} onClick={() => setMore(!more)}>
              {more ? 'Show less' : 'More stats'}<ChevronDown size={14} aria-hidden="true" data-open={more} />
            </button>
          )}
          {d?.notes.map((n) => <p key={n} className="mute sd-empty">{n}</p>)}
        </div>
      )}

      {d && d.eps.length > 0 && (
        <div className="sd-block" data-sec="eps">
          <h3 className="sd-h">Earnings per share</h3>
          <EpsChart rows={d.eps} currency={d.currency} />
        </div>
      )}

      <div className="sd-block" data-sec="perf">
        <h3 className="sd-h">Performance</h3>
        {daily.loading && !bars ? <Skeleton h={90} /> : perf ? <PerfTiles rows={perf} /> : <p className="mute sd-empty">Daily bars did not load.</p>}
      </div>

      {d?.floor && <div className="sd-block" data-sec="floor"><PriceFloor f={d.floor} price={(v) => fmtPrice(symbol, v)} /></div>}

      {seasons.length > 0 && (
        <div className="sd-block" data-sec="season">
          <h3 className="sd-h">Seasonals</h3>
          <SeasonalChart lines={seasons} />
          <button type="button" className="sd-more" onClick={goSeasonality}>More seasonals<ChevronRight size={14} aria-hidden="true" /></button>
        </div>
      )}

      <div className="sd-block" data-sec="tech">
        <h3 className="sd-h">Technicals</h3>
        {daily.loading && !bars ? <Skeleton h={80} /> : (
          <>
            <div className="sd-gauges arrive-fade">
              <Gauge title="Oscillators" g={tech?.osc ?? null} />
              <Gauge title="Summary" g={tech?.all ?? null} big />
              <Gauge title="Moving averages" g={tech?.ma ?? null} />
            </div>
            {tech && (
              <p className="mute sd-counts num" title="Votes of 16 simple rules on daily bars: 12 moving averages, RSI, MACD, Stochastic, Momentum. Rule set in ui/src/lib/details.ts.">
                Sell {tech.all.sell} · Neutral {tech.all.neutral} · Buy {tech.all.buy}
              </p>
            )}
          </>
        )}
        {market === 'idx' && isStock && <button type="button" className="sd-more" onClick={() => goStock('Technical')}>More technicals<ChevronRight size={14} aria-hidden="true" /></button>}
      </div>

      {d && d.links.length > 0 && (
        <div className="sd-block" data-sec="profile">
          <h3 className="sd-h">Profile</h3>
          <ul className="sd-links">
            {d.links.map((l) => <li key={l.url}><a href={l.url} target="_blank" rel="noopener noreferrer">{l.label}<ExternalLink size={12} aria-hidden="true" /></a></li>)}
          </ul>
        </div>
      )}
      <p className="mute sd-src">{d ? `Sources: ${d.sources.join(', ')}. Price: ${meta.markets[market].name}.` : ''}</p>
    </section>
  )
}
