// Screener: Orion Terminal's screener table, in three groups (IDX · US · Crypto). Crypto is Binance and Bybit
// together, one row per coin with the logos of the exchanges that list it.
// Free public data only (GET /api/screener); the server refreshes once a minute for crypto and every 5 minutes for
// stocks, and only while this screen is open. The Screener bot lives here (it left the Desk scene, 2026-11-24).
import { ArrowDown, ArrowUp, ChartCandlestick, ChevronsUpDown, ScanSearch, Star } from 'lucide-react'
import { useMemo, useState } from 'react'
import { api, useQuery, type Meta, type QuickFilter, type ScreenerGroup, type ScreenRow, type ScreenTable } from '../api'
import { Dialog } from '../chart/Dialog'
import { openSetup } from '../chart/openSetup'
import { addSymbol, inWatchlist, removeSymbol } from '../chart/state'
import { Info, Notice, PageBar, Skeleton, Stat } from '../components/ui'
import { Report } from '../desk/Report'
import { ForwardBot } from '../screener/ForwardBot'
import { VenueLogos } from '../screener/VenueLogos'
import { update, useDesk } from '../desk/runs'
import { fmtNum, fmtPrice, tickerOf } from '../lib/format'
import { setState, useStore } from '../lib/store'
import '../desk/report.css'
import './desk.css'
import './screener.css'

const GROUPS: Record<string, ScreenerGroup> = { IDX: 'idx', US: 'us', Crypto: 'crypto' }
const NF = new Intl.NumberFormat('en-US', { notation: 'compact', maximumFractionDigits: 2 })

type Num = number | null | undefined
const ok = (v: Num): v is number => v !== null && v !== undefined && Number.isFinite(v)
const compact = (v: Num, cur = '') => (ok(v) ? cur + NF.format(v) : '—')
const signed = (v: Num, d = 2) => (ok(v) ? (v > 0 ? '+' : '') + fmtNum(v, d) + '%' : '—')
// funding is tiny: keep three significant digits (+0.000458%), as Orion does
const funding = (v: Num) => (!ok(v) ? '—' : v === 0 ? '0.0000%' : signed(v, Math.min(8, Math.max(4, 2 - Math.floor(Math.log10(Math.abs(v)))))))
const toneOf = (v: Num) => (!ok(v) || v === 0 ? '' : v > 0 ? 'up' : 'dn')

interface Col { key: string; label: string; title: string; cell: (r: ScreenRow) => string; tone?: boolean }

function columns(group: ScreenerGroup): Col[] {
  const cur = group === 'idx' ? '' : '$'
  const price = (r: ScreenRow) => cur + fmtPrice(r.symbol, r.last)
  const n = (r: ScreenRow, k: string) => r[k] as Num
  if (group === 'crypto') return [
    { key: 'last', label: 'Price', title: 'Last trade price', cell: price },
    { key: 'trd_15m', label: 'TRD (15M)', title: 'Trades in the last three 5-minute candles. Binance only: Bybit candles carry no trade count.', cell: (r) => compact(n(r, 'trd_15m')) },
    { key: 'chg_5m', label: 'CHG % (5M)', title: 'Last price against the close one 5-minute candle back', cell: (r) => signed(n(r, 'chg_5m')), tone: true },
    { key: 'chg_1h', label: 'CHG % (1H)', title: 'Last price against the close twelve 5-minute candles back', cell: (r) => signed(n(r, 'chg_1h')), tone: true },
    { key: 'chg_1d', label: 'CHG % (1D)', title: "The venue's rolling 24-hour change", cell: (r) => signed(n(r, 'chg_1d')), tone: true },
    { key: 'vol_1h', label: 'VOL (1H)', title: 'Quote volume of the last twelve 5-minute candles', cell: (r) => compact(n(r, 'vol_1h'), '$') },
    { key: 'vol_1d', label: 'VOL (1D)', title: 'Rolling 24-hour quote volume', cell: (r) => compact(n(r, 'vol_1d'), '$') },
    { key: 'oi', label: 'OI $', title: 'Open interest in USD', cell: (r) => compact(n(r, 'oi'), '$') },
    { key: 'oi_chg_1h', label: 'OI CHG % (1H)', title: 'Change in open interest (contracts) over the last hour, from 5-minute data', cell: (r) => signed(n(r, 'oi_chg_1h')), tone: true },
    { key: 'funding_h', label: 'FUNDING/H', title: 'Current funding rate divided by its interval in hours', cell: (r) => funding(n(r, 'funding_h')), tone: true },
    { key: 'vlt_1h', label: 'VLT (1H)', title: 'Volatility: high-low range of the last hour as % of its low', cell: (r) => (ok(n(r, 'vlt_1h')) ? fmtNum(n(r, 'vlt_1h') as number, 2) + '%' : '—') },
    { key: 'yz_vol', label: 'YZ VOL (1D)', title: 'Yang-Zhang volatility, last 24 hours (288 five-minute candles), annualised %', cell: (r) => (ok(n(r, 'yz_vol')) ? fmtNum(n(r, 'yz_vol') as number, 2) + '%' : '—') },
  ]
  const idx = group === 'idx'
  return [
    { key: 'last', label: 'Price', title: 'Last daily close (Yahoo Finance, delayed)', cell: price },
    { key: 'chg_1d', label: 'CHG % (1D)', title: 'Against the previous close', cell: (r) => signed(n(r, 'chg_1d')), tone: true },
    { key: 'chg_5d', label: 'CHG % (5D)', title: 'Against the close 5 sessions back', cell: (r) => signed(n(r, 'chg_5d')), tone: true },
    { key: 'chg_1m', label: 'CHG % (1M)', title: 'Against the close 21 sessions back', cell: (r) => signed(n(r, 'chg_1m')), tone: true },
    { key: 'gap', label: 'GAP %', title: "Today's open against the previous close", cell: (r) => signed(n(r, 'gap')), tone: true },
    { key: idx ? 'lots' : 'volume', label: idx ? 'LOT' : 'VOL', title: idx ? 'Volume in lots of 100 shares' : 'Shares traded', cell: (r) => compact(n(r, idx ? 'lots' : 'volume')) },
    { key: 'value', label: 'VALUE', title: 'Volume × last price', cell: (r) => compact(n(r, 'value'), idx ? 'Rp' : '$') },
    { key: 'rvol', label: 'RVOL', title: "Today's volume against the 20 sessions before. Low while a session is still trading.", cell: (r) => (ok(n(r, 'rvol')) ? fmtNum(n(r, 'rvol') as number, 2) + '×' : '—') },
    { key: 'vlt', label: 'VLT', title: 'Volatility: ATR(14) as % of the last price', cell: (r) => (ok(n(r, 'vlt')) ? fmtNum(n(r, 'vlt') as number, 2) + '%' : '—') },
    { key: 'yz_vol', label: 'YZ VOL', title: 'Yang-Zhang volatility, 20 daily bars, annualised %', cell: (r) => (ok(n(r, 'yz_vol')) ? fmtNum(n(r, 'yz_vol') as number, 2) + '%' : '—') },
    { key: 'from_high', label: 'VS 52W HIGH', title: 'Last price against the 52-week high (dividend-adjusted)', cell: (r) => signed(n(r, 'from_high')), tone: true },
  ]
}

function Spark({ v }: { v: number[] }) {
  if (v.length < 2) return <span className="scr-spark-none">—</span>
  const lo = Math.min(...v), hi = Math.max(...v), span = hi - lo || 1
  const pts = v.map((c, i) => `${((i / (v.length - 1)) * 100).toFixed(1)},${(20 - 1 - ((c - lo) / span) * 18).toFixed(1)}`).join(' ')
  return (
    <svg className="scr-spark" viewBox="0 0 100 20" preserveAspectRatio="none" data-dir={v[v.length - 1] >= v[0] ? 'up' : 'down'} aria-hidden="true">
      <polyline points={pts} />
    </svg>
  )
}

const passes = (r: ScreenRow, f: QuickFilter) => {
  const raw = r[f.field]
  if (typeof raw !== 'number' || !Number.isFinite(raw)) return false
  const v = f.abs ? Math.abs(raw) : raw
  return f.op === '>=' ? v >= f.value : f.op === '<=' ? v <= f.value : f.op === '>' ? v > f.value : v < f.value
}

function Table({ meta, data, group }: { meta: Meta; data: ScreenTable; group: ScreenerGroup }) {
  const extras = useStore((s) => s.extraSymbols)
  const hidden = useStore((s) => s.hiddenSymbols)
  const cols = useMemo(() => columns(group), [group])
  const defaultSort = group === 'crypto' ? 'vol_1h' : 'value'
  const [sort, setSort] = useState<{ key: string; desc: boolean; abs?: boolean }>({ key: defaultSort, desc: true })
  const [chips, setChips] = useState<string[]>([])
  const [q, setQ] = useState('')

  const filters = data.quick_filters.filter((f) => chips.includes(f.id))
  const needle = q.trim().toUpperCase()
  const shown = useMemo(() => {
    const key = cols.some((c) => c.key === sort.key) || sort.key === 'symbol' ? sort.key : defaultSort
    const val = (r: ScreenRow) => { const v = r[key]; return typeof v === 'number' ? (sort.abs ? Math.abs(v) : v) : null }
    return data.rows
      .filter((r) => !needle || String(r.ticker ?? r.symbol).toUpperCase().includes(needle) || String(r.name ?? '').toUpperCase().includes(needle))
      .filter((r) => filters.every((f) => passes(r, f)))
      .sort((a, b) => {
        if (key === 'symbol') return (sort.desc ? -1 : 1) * String(a.ticker).localeCompare(String(b.ticker))
        const x = val(a), y = val(b)
        if (x === null) return y === null ? 0 : 1 // missing values sink, whichever way the column sorts
        if (y === null) return -1
        return sort.desc ? y - x : x - y
      })
  }, [data.rows, needle, filters, sort, cols, defaultSort])

  const toggleChip = (f: QuickFilter) => {
    const on = !chips.includes(f.id)
    setChips(on ? [...chips, f.id] : chips.filter((c) => c !== f.id))
    if (on) setSort({ key: f.sort, desc: true, abs: f.abs })
  }
  const head = (key: string, label: string, title: string) => {
    const on = sort.key === key
    return (
      <th key={key} scope="col" title={title} aria-sort={on ? (sort.desc ? 'descending' : 'ascending') : 'none'}>
        <button type="button" onClick={() => setSort(on ? { key, desc: !sort.desc, abs: sort.abs } : { key, desc: key !== 'symbol' })}>
          {label}<span className="scr-arrow" data-on={on} aria-hidden="true">
            {on ? (sort.desc ? <ArrowDown size={11} strokeWidth={2} /> : <ArrowUp size={11} strokeWidth={2} />) : <ChevronsUpDown size={11} strokeWidth={1.8} />}
          </span>
        </button>
      </th>
    )
  }

  return (
    <>
      <div className="scr-bar">
        <input className="input scr-search" placeholder="Search…" value={q} onChange={(e) => setQ(e.target.value)} aria-label="Search symbols" />
        <span className="scr-count num">{shown.length}/{data.rows.length} symbols</span>
        <div className="scr-chips" role="group" aria-label="Quick filters">
          {data.quick_filters.map((f) => (
            <button key={f.id} type="button" className="scr-chip" aria-pressed={chips.includes(f.id)}
              title={`${f.field} ${f.abs ? '(either way) ' : ''}${f.op} ${f.value} · thresholds in config/screener.yaml`} onClick={() => toggleChip(f)}>
              {f.label}
            </button>
          ))}
        </div>
      </div>
      <div className="scr-wrap">
        <table className="scr-table num">
          <thead>
            <tr>
              <th scope="col" className="scr-act"><span className="sr-only">Actions</span></th>
              <th scope="col" className="scr-trend">{group === 'crypto' ? '24H TREND' : '30D TREND'}</th>
              {head('symbol', 'SYMBOL', 'Ticker')}
              {cols.map((c) => head(c.key, c.label, c.title))}
            </tr>
          </thead>
          <tbody>
            {shown.map((r) => {
              const watched = inWatchlist(r.symbol, meta, extras, hidden)
              const open = () => openSetup(r.symbol)
              return (
                <tr key={r.symbol} onDoubleClick={open}>
                  <td className="scr-act">
                    <button type="button" className="scr-icon" title="Open the chart" aria-label={`Open the ${tickerOf(r.symbol)} chart`} onClick={open}>
                      <ChartCandlestick size={15} strokeWidth={1.6} />
                    </button>
                    <button type="button" className="scr-icon" data-on={watched} aria-pressed={watched}
                      title={watched ? 'In your watchlist: click to remove' : 'Add to your watchlist'} aria-label={`${watched ? 'Remove' : 'Add'} ${tickerOf(r.symbol)} ${watched ? 'from' : 'to'} the watchlist`}
                      onClick={() => (watched ? removeSymbol(r.symbol, meta) : addSymbol(r.symbol, meta))}>
                      <Star size={15} strokeWidth={1.6} />
                    </button>
                  </td>
                  <td className="scr-trend"><Spark v={r.spark} /></td>
                  <td className="scr-sym">
                    <div>
                      <span className="scr-mono" aria-hidden="true">{String(r.ticker).replace(/^\d+/, '').slice(0, 2)}</span>
                      <b>{r.ticker}</b>
                      {group === 'crypto' && <VenueLogos venues={r.venues} symbol={r.symbol} />}
                      {r.name ? <span className="scr-name">{r.name}</span> : null}
                    </div>
                  </td>
                  {cols.map((c) => <td key={c.key} className={c.tone ? toneOf(r[c.key] as Num) : ''}>{c.cell(r)}</td>)}
                </tr>
              )
            })}
          </tbody>
        </table>
        {!shown.length && <p className="scr-empty">No symbol matches{chips.length ? ' these filters' : ''}{needle ? ` “${q.trim()}”` : ''}.</p>}
      </div>
    </>
  )
}

export default function ScreenerView({ meta }: { meta: Meta }) {
  const [groupLabel, setGroup] = useState('Crypto')
  const [botState, setBotState] = useState<string | null>(null)
  const group = GROUPS[groupLabel]
  const q = useQuery(`screener:${group}`, () => api.screener(group), group === 'crypto' ? 60_000 : 300_000)
  const data = q.data

  const bots = useQuery('bots', api.bots)
  const bot = bots.data?.bots.find((b) => b.id === 'screener')
  const { runs, report } = useDesk()
  const shownReport = runs.find((r) => r.key === report && r.bot === 'screener')
  const closeReport = () => update({ report: null })

  const where = group === 'crypto' ? 'Binance and Bybit USDT perpetuals' : group === 'idx' ? 'LQ45 + your IDX watchlist' : 'S&P 500 + your US watchlist'
  let body
  if (!data && q.loading) body = (
    <div className="scr-wait">
      <p className="mute scr-loading">Loading {where}.
        <Info label="Why the first load is slow">The first load reads every symbol{group === 'crypto' ? ' (up to a minute)' : ' from Yahoo (up to a minute for the S&P 500)'}; after that it opens at once.</Info>
      </p>
      {[0, 1, 2, 3, 4, 5].map((i) => <Skeleton key={i} h={30} />)}
    </div>
  )
  else if (!data) body = <Notice title="The screener did not load" action={<button type="button" className="btn btn-quiet btn-sm" onClick={q.refresh}>Try again</button>}>{q.error?.message}</Notice>
  else body = <Table key={group} meta={meta} data={data} group={group} />

  const asOf = data ? new Date(data.as_of).toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit', timeZone: meta.display_timezone }) : null
  const behind = data?.behind?.length ?? 0
  const liveAt = data?.live_at ? new Date(data.live_at * 1000).toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit', timeZone: meta.display_timezone }) : null
  return (
    <div className="page scr">
      <PageBar title="Screener" stats={<>
        {data && <Stat label="Symbols">{data.rows.length}</Stat>}
        {data && <Stat label="Updated">
          {asOf}{data.error ? ' · refresh failed' : data.stale ? ' · refreshing' : ''}
          <Info label="Data source">{data.source}.{group === 'crypto' ? ` One row per coin: ${Object.entries(data.listed ?? {}).map(([v, n]) => `${n} on ${v === 'bybit' ? 'Bybit' : 'Binance'}`).join(', ')}. A coin on both shows Binance's price, volume, open interest and funding (Bybit's when Binance has no trades); the two are never added together. Stocks, indexes and pre-market contracts are left out.` : ''}{liveAt ? ` Prices to ${liveAt}.` : ''}{data.error ? ` Refresh error: ${data.error}` : ''} Showing {where}.</Info>
        </Stat>}
        {(group === 'crypto' || group === 'idx') && botState && <Stat label="Bot">{botState}</Stat>}
      </>}>
        <div role="tablist" aria-label="Market">
          {Object.keys(GROUPS).map((g) => (
            <button key={g} type="button" role="tab" aria-selected={g === groupLabel} onClick={() => setGroup(g)}>{g}</button>
          ))}
        </div>
        <button type="button" className="btn btn-quiet btn-sm scr-botbtn" aria-haspopup="dialog" onClick={() => setState({ scanOpen: true })}
          title="Scan a market for setups (⌘J). Free data, no AI.">
          <ScanSearch size={15} strokeWidth={1.6} aria-hidden="true" /> Scan setups
        </button>
      </PageBar>
      <div className="page-body scr-body">
        {/* not key={group}: the Table below has that key, and a shared key left the old bot on the page */}
        {(group === 'crypto' || group === 'idx') && <ForwardBot key={`bot-${group}`} market={group} tz={meta.display_timezone} onState={setBotState} />}
        {!!data?.missing_venues?.length && (
          <p className="scr-note">{data.missing_venues.map((v) => (v === 'bybit' ? 'Bybit' : 'Binance')).join(' and ')} did not load, so coins only listed there are missing. It tries again every minute.</p>
        )}
        {behind > 0 && data?.session && (
          <p className="scr-note">
            Yahoo has no close yet for the {new Date(data.session * 1000).toLocaleDateString('en-GB', { day: 'numeric', month: 'short', timeZone: 'UTC' })} session
            on {behind} of {data.rows.length} symbols; they show their last close.
          </p>
        )}
        {body}
      </div>
      <Dialog open={!!shownReport} onClose={closeReport} label="Screener report" className="rep">
        {shownReport && <Report run={shownReport} bot={bot} onClose={closeReport} />}
      </Dialog>
    </div>
  )
}
