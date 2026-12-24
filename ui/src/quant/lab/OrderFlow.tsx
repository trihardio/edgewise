// Quant > Models > Order flow: a Level 1 trade tape beside what a free feed can show of Level 2 and 3 (best bid and ask, the
// ladder, book changes inferred from level sizes) and the book over time as a depth heat map with the price path through it.
// Data: Binance's free public websockets (top 20 levels every 100 ms, aggregated trades), read straight from the browser.
// Everything is client side: ring buffers hold the last minutes, the page redraws at most four times a second and the
// sockets close when the page does. The maths is in ./orderbook.ts, tested in ui/tests/orderbook.test.ts.
import { useEffect, useRef, useState } from 'react'
import { api, useQuery } from '../../api'
import { Info, More, Notice } from '../../components/ui'
import { Panel, Pick, PAD, Placeholder, ticks, useWidth } from '../charts'
import { saved } from '../format'
import { COL_MS, FlowStore, heatGrid, imbalance, midOf, parseMessage, spreadBps, spreadOf, streamUrls, type Heat, type Level, type Trade, type Venue } from './orderbook'
import './orderflow.css'

const SYMBOLS = ['BTCUSDT', 'ETHUSDT', 'SOLUSDT', 'BNBUSDT', 'XRPUSDT', 'DOGEUSDT'] as const
const SYMBOL_OPTS = SYMBOLS.map((s) => ({ key: s, label: s.replace('USDT', '') }))
const VENUES = [{ key: 'spot', label: 'Spot' }, { key: 'perp', label: 'USDT futures' }] as const
const WINDOWS = [{ key: 1, label: '1 min' }, { key: 4, label: '4 min' }] as const // store columns are 250 ms: 1 per column, or 4 (1 s)
const LADDER = 8
const ROWS = 16
const REDRAW_MS = 250 // at most four redraws a second
const SILENT_MS = 20_000 // these books change many times a second: this long without a message is a dead socket (after sleep, say)
const HEAT_H = 340
const WINDOW_COLS = 240 // grid columns across the heat map: 1 min of 250 ms, or 4 min of 1 s

type State = 'connecting' | 'live' | 'reconnecting' | 'blocked'
const oneOf = <T extends string | number>(list: readonly { key: T }[]) => (v: unknown): v is T => list.some((o) => o.key === v)
const isSymbol = (v: unknown): v is (typeof SYMBOLS)[number] => SYMBOLS.includes(v as (typeof SYMBOLS)[number])

/** Price decimals by magnitude: the tick of Binance's majors (100+: 0.01, 10+: 0.001, 1+: 0.0001, under 1: 0.00001 or finer). */
const dp = (p: number) => (p >= 100 ? 2 : p >= 10 ? 3 : p >= 1 ? 4 : p >= 0.1 ? 5 : 6)
const fmtPx = (p: number) => p.toLocaleString('en-US', { minimumFractionDigits: dp(p), maximumFractionDigits: dp(p) })
const fmtQty = (q: number) => q.toLocaleString('en-US', { maximumFractionDigits: q >= 100 ? 1 : q >= 1 ? 3 : 5 })

// ── the feed ────────────────────────────────────────────────────────────────────────────────────

/** Opens the symbol's sockets, feeds the store, comes back 3 s after a drop (Binance ends every connection after 24 h) and
 *  closes everything when the symbol changes or the page goes. `now` moves every 250 ms: that is the redraw clock. */
function useFlow(symbol: string, venue: Venue) {
  const [store] = useState(() => new FlowStore())
  const [state, setState] = useState<State>('connecting')
  const [now, setNow] = useState(() => Date.now())
  useEffect(() => {
    store.clear()
    setState('connecting')
    const urls = streamUrls(symbol, venue)
    if (!urls) { setState('blocked'); return }
    let stopped = false, got = false, fails = 0
    const up = urls.map(() => false), heard = urls.map(() => Date.now())
    const sockets: (WebSocket | null)[] = urls.map(() => null)
    const timers: number[] = []
    const connect = (i: number) => {
      const ws = new WebSocket(urls[i])
      sockets[i] = ws
      heard[i] = Date.now()
      ws.onmessage = (e) => {
        heard[i] = Date.now()
        const p = parseMessage(String(e.data), Date.now())
        if (!p) return
        if (!up[i]) { up[i] = got = true; fails = 0; if (up.every(Boolean)) setState('live') }
        if (p.kind === 'book') store.onBook(p.book); else store.onTrade(p.trade)
      }
      ws.onclose = () => {
        if (stopped) return
        store.gap()
        up[i] = false
        fails += 1
        setState(got || fails < 3 ? 'reconnecting' : 'blocked') // never connected after three tries: the network or country refuses Binance
        timers.push(window.setTimeout(() => connect(i), 3000))
      }
    }
    urls.forEach((_, i) => connect(i))
    const clock = window.setInterval(() => {
      if (!document.hidden) setNow(Date.now())
      sockets.forEach((s, i) => { if (Date.now() - heard[i] > SILENT_MS) s?.close() }) // onclose then connects again
    }, REDRAW_MS)
    return () => { stopped = true; window.clearInterval(clock); timers.forEach(window.clearTimeout); sockets.forEach((s) => s?.close()) }
  }, [symbol, venue, store])
  return { store, state, now }
}

// ── the heat map (canvas: a few thousand cells, redrawn four times a second) ────────────────────

const rgbOf = (g: CanvasRenderingContext2D, css: CSSStyleDeclaration, name: string): [number, number, number] => {
  g.fillStyle = css.getPropertyValue(name).trim() // the canvas turns any CSS colour into #rrggbb or rgb(), whatever syntax the token uses
  const s = String(g.fillStyle)
  if (s.startsWith('#')) return [parseInt(s.slice(1, 3), 16), parseInt(s.slice(3, 5), 16), parseInt(s.slice(5, 7), 16)]
  const m = s.match(/[\d.]+/g)
  return m ? [+m[0], +m[1], +m[2]] : [0, 0, 0]
}

const R = 56 // room for the price axis on the right
const T = 8
const B = 20

function paint(cv: HTMLCanvasElement, w: number, h: number, heat: Heat, trades: Trade[]) {
  const dpr = window.devicePixelRatio || 1
  cv.width = w * dpr; cv.height = h * dpr
  const g = cv.getContext('2d')!
  g.setTransform(dpr, 0, 0, dpr, 0, 0)
  g.clearRect(0, 0, w, h)
  const css = getComputedStyle(cv)
  const stops = ['--bg', '--data-2', '--data'].map((n) => rgbOf(g, css, n))
  const shade = (t: number) => { // 0..1 along dark, violet, cyan
    const f = Math.max(0, Math.min(1, t)) * (stops.length - 1), i = Math.min(stops.length - 2, Math.floor(f))
    return `rgb(${stops[i].map((v, k) => Math.round(v + (stops[i + 1][k] - v) * (f - i))).join(' ')})`
  }
  const left = PAD.l, pw = w - left - R, ph = h - T - B
  const cw = pw / WINDOW_COLS, rh = ph / heat.rows
  const x0 = left + pw - heat.cols * cw // the picture grows in from the right until the window is full
  const yOf = (p: number) => T + ph * ((heat.hi - p) / (heat.hi - heat.lo || 1))
  const xOf = (ms: number) => x0 + ((ms / COL_MS - heat.t0) / heat.step) * cw
  for (let x = 0; x < heat.cols; x++) {
    for (let r = 0; r < heat.rows; r++) {
      const v = heat.cells[x * heat.rows + r]
      if (v <= 0) continue
      g.fillStyle = shade(Math.sqrt(Math.min(1, v / heat.vmax)))
      g.fillRect(x0 + x * cw, T + ph - (r + 1) * rh, cw + 0.6, rh + 0.6)
    }
  }
  // the price path
  g.strokeStyle = css.getPropertyValue('--text-1').trim(); g.lineWidth = 1.5; g.lineJoin = 'round'
  g.beginPath()
  heat.path.forEach((p, x) => { if (p !== null) { const px = x0 + (x + 0.5) * cw; if (x === 0) g.moveTo(px, yOf(p)); else g.lineTo(px, yOf(p)) } })
  g.stroke()
  // trades: size is the dot's area, green bought (the buyer hit the ask), red sold
  const tMin = heat.t0 * COL_MS
  const inView = trades.filter((t) => t.rt >= tMin && t.p >= heat.lo && t.p <= heat.hi)
  const sizes = inView.map((t) => t.q).sort((a, b) => a - b)
  const q95 = sizes.length ? sizes[Math.floor(sizes.length * 0.95)] || sizes[sizes.length - 1] : 1
  const up = css.getPropertyValue('--up').trim(), dn = css.getPropertyValue('--down').trim(), ring = css.getPropertyValue('--panel-2').trim()
  g.lineWidth = 1; g.strokeStyle = ring
  for (const t of inView) {
    g.fillStyle = t.sell ? dn : up
    g.beginPath(); g.arc(xOf(t.rt), yOf(t.p), 2 + 6 * Math.sqrt(Math.min(1, t.q / q95)), 0, Math.PI * 2); g.fill(); g.stroke()
  }
  // axes
  const faint = css.getPropertyValue('--faint').trim()
  g.fillStyle = faint; g.font = `400 11px ${css.getPropertyValue('--font')}`; g.textBaseline = 'middle'; g.textAlign = 'left'
  for (const v of ticks(heat.lo, heat.hi, 5)) g.fillText(fmtPx(v), w - R + 6, yOf(v))
  g.textBaseline = 'alphabetic'
  const secs = (WINDOW_COLS * heat.step * COL_MS) / 1000, end = left + pw
  g.textAlign = 'left'; g.fillText(`−${Math.round(secs)} s`, left, h - 5)
  g.textAlign = 'center'; g.fillText(`−${Math.round(secs / 2)} s`, left + pw / 2, h - 5)
  g.textAlign = 'right'; g.fillText('now', end, h - 5)
}

function HeatMap({ store, now, step, label }: { store: FlowStore; now: number; step: number; label: string }) {
  const [box, w] = useWidth()
  const cv = useRef<HTMLCanvasElement>(null)
  useEffect(() => {
    const c = cv.current
    if (!c || !w) return
    const heat = heatGrid(store.cols.toArray().slice(-WINDOW_COLS * step), Math.max(24, Math.floor((HEAT_H - T - B) / 5)), step)
    if (heat) paint(c, w, HEAT_H, heat, store.trades.toArray())
    else c.getContext('2d')?.clearRect(0, 0, c.width, c.height)
  }, [store, now, w, step])
  return (
    <div ref={box} className="qm-flow-heat" style={{ height: HEAT_H }}>
      <canvas ref={cv} role="img" aria-label={label} style={{ width: w, height: HEAT_H }} />
    </div>
  )
}

// ── small pieces ────────────────────────────────────────────────────────────────────────────────

function Ladder({ asks, bids }: { asks: Level[]; bids: Level[] }) {
  const a = asks.slice(0, LADDER), b = bids.slice(0, LADDER)
  const top = Math.max(1e-12, ...a.map((l) => l.q), ...b.map((l) => l.q))
  const row = (l: Level | undefined, cls: string, k: string) => (
    <div key={k} className={`qm-flow-lrow ${cls}`}>
      {l && <><i style={{ width: `${(l.q / top) * 100}%` }} /><span className="num">{fmtPx(l.p)}</span><span className="num">{fmtQty(l.q)}</span></>}
    </div>
  )
  return (
    <div className="qm-flow-ladder" role="table" aria-label="Price ladder, asks above and bids below">
      <div className="qm-flow-lhead"><span>Price</span><span>Size</span></div>
      {Array.from({ length: LADDER }, (_, i) => row(a[LADDER - 1 - i], 'is-ask', `a${i}`))}
      <div className="qm-flow-lmid num">
        {asks.length && bids.length ? <>spread {fmtPx(asks[0].p - bids[0].p)} · {(((asks[0].p - bids[0].p) / ((asks[0].p + bids[0].p) / 2)) * 1e4).toFixed(2)} bps</> : '—'}
      </div>
      {Array.from({ length: LADDER }, (_, i) => row(b[i], 'is-bid', `b${i}`))}
    </div>
  )
}

const KIND = { add: 'Added', cancel: 'Cancelled', fill: 'Filled' } as const

export function OrderFlow() {
  const [sInit, saveS] = saved<(typeof SYMBOLS)[number]>('flow-symbol', 'BTCUSDT', isSymbol)
  const [vInit, saveV] = saved<Venue>('flow-venue', 'spot', oneOf(VENUES))
  const [wInit, saveW] = saved<1 | 4>('flow-window', 1, oneOf(WINDOWS))
  const [symbol, setSymbol] = useState(sInit)
  const [venue, setVenue] = useState(vInit)
  const [step, setStep] = useState(wInit)
  const { store, state, now } = useFlow(symbol, venue)
  const meta = useQuery('meta', api.meta)
  const tz = meta.data?.display_timezone ?? 'UTC'
  const [clock] = useState(() => new Map<string, Intl.DateTimeFormat>())
  const fmtTime = (ms: number) => {
    let f = clock.get(tz)
    if (!f) { f = new Intl.DateTimeFormat('en-GB', { hour: '2-digit', minute: '2-digit', second: '2-digit', fractionalSecondDigits: 3, hour12: false, timeZone: tz }); clock.set(tz, f) }
    return f.format(ms)
  }
  const base = symbol.replace('USDT', '')
  const book = store.book
  const vol = store.volume(60_000, now), act = store.actions(60_000, now)
  const buyShare = vol.buy + vol.sell > 0 ? vol.buy / (vol.buy + vol.sell) : null
  const imb = book ? imbalance(book, 10) : null
  const trades = store.trades.latest(ROWS), changes = store.changes.latest(ROWS)
  const pad = <T,>(xs: T[]) => [...xs, ...Array.from<undefined>({ length: Math.max(0, ROWS - xs.length) })] as (T | undefined)[]

  return (
    <>
      <div className="qm-flow-bar">
        <Pick options={SYMBOL_OPTS} value={symbol} onChange={(k) => { setSymbol(k); saveS(k) }} label="Symbol" />
        <Pick options={VENUES} value={venue} onChange={(k) => { setVenue(k); saveV(k) }} label="Market" />
        <span className="qm-flow-state" data-state={state} role="status">
          {state === 'live' ? 'Live from Binance' : state === 'connecting' ? 'Connecting to Binance' : state === 'reconnecting' ? 'Connection dropped, reconnecting' : 'Not connected'}
        </span>
      </div>
      {state === 'blocked' && (
        <Notice title="Binance's feed did not connect">This network or country may be refused by Binance's public websocket. Nothing is shown rather than made-up data.</Notice>
      )}
      <div className="tiles">
        <div className="tile"><span>Best bid</span><b className="num">{book ? fmtPx(book.bids[0].p) : '—'}</b><small className="num">{book ? `${fmtQty(book.bids[0].q)} ${base}` : 'waiting'}</small></div>
        <div className="tile"><span>Best ask</span><b className="num">{book ? fmtPx(book.asks[0].p) : '—'}</b><small className="num">{book ? `${fmtQty(book.asks[0].q)} ${base}` : 'waiting'}</small></div>
        <div className="tile"><span>Spread</span><b className="num">{book ? `${spreadBps(book).toFixed(2)} bps` : '—'}</b><small className="num">{book ? `${fmtPx(spreadOf(book))} on a mid of ${fmtPx(midOf(book))}` : ' '}</small></div>
        <div className="tile"><span>Buy vs sell, last minute</span><b className={`num ${buyShare === null ? '' : buyShare >= 0.5 ? 'up' : 'dn'}`}>{buyShare === null ? '—' : `${(buyShare * 100).toFixed(0)}% buy`}</b>
          <small className="num">{buyShare === null ? 'no trades yet' : `bought ${fmtQty(vol.buy)} · sold ${fmtQty(vol.sell)} ${base}`}</small></div>
        <div className="tile"><span>Top-10 imbalance</span><b className={`num ${imb === null ? '' : imb >= 0 ? 'up' : 'dn'}`}>{imb === null ? '—' : `${imb >= 0 ? '+' : '−'}${Math.abs(imb).toFixed(2)}`}</b>
          <small className="num">{imb === null ? ' ' : `bids are ${((1 + imb) * 50).toFixed(0)}% of the size`}</small></div>
      </div>

      <div className="qm-flow-grid">
        <div className="qm-flow-tape">
          <Panel title="Trade tape" plain="Trades as they happen." aside={<span className="q-src">Level 1: last trades</span>}
            info={<Info label="About the tape">Level 1 is the best bid, the best ask and the last trades. The side is the aggressor's: a buy lifted the ask, a sell hit the bid. Trades arrive aggregated by price and moment.</Info>}>
            <table className="qm-flow-t num" aria-label="Last trades, newest first">
              <thead><tr><th scope="col">Time</th><th scope="col" className="r">Price</th><th scope="col" className="r">Size</th><th scope="col">Side</th></tr></thead>
              <tbody>{pad(trades).map((t, i) => t
                ? <tr key={`${t.t}-${i}`}><td>{fmtTime(t.t)}</td><td className="r">{fmtPx(t.p)}</td><td className="r">{fmtQty(t.q)}</td><td className={t.sell ? 'dn' : 'up'}>{t.sell ? 'Sell' : 'Buy'}</td></tr>
                : <tr key={`e${i}`}><td colSpan={4}>&nbsp;</td></tr>)}</tbody>
            </table>
          </Panel>
        </div>
        <div className="qm-flow-lad">
          <Panel title="Price ladder" plain="Orders waiting to buy and sell at each price." aside={<span className="q-src">Level 2: top {LADDER} each side</span>}
            info={<Info label="About the ladder">Level 2 is the size resting at each price. This is the top 20 levels Binance sends every 100 ms; the bar is the size at the level against the biggest shown.</Info>}>
            {book ? <Ladder asks={book.asks} bids={book.bids} /> : <Placeholder blocks={[160, 160]} />}
          </Panel>
        </div>
        <div className="qm-flow-chg">
          <Panel title="Book changes" plain="Orders added or pulled in the last moments." aside={<span className="q-src">inferred from level sizes</span>}
            info={<Info label="About book changes">Binance's free feed has no order ids, so this is not Level 3. Each row compares two snapshots against the trades between them: a trade at a level is a fill, size added is an add, size gone without a trade is a cancel. Cancels include orders that moved. Adds and cancels inside one 100 ms gap cancel out and do not show.</Info>}>
            <table className="qm-flow-t num" aria-label="Recent book changes, newest first">
              <thead><tr><th scope="col">Time</th><th scope="col">Side</th><th scope="col" className="r">Price</th><th scope="col" className="r">Size</th><th scope="col">Action</th></tr></thead>
              <tbody>{pad(changes).map((c, i) => c
                ? <tr key={`${c.t}-${i}`}><td>{fmtTime(c.t)}</td><td className={c.side === 'bid' ? 'up' : 'dn'}>{c.side === 'bid' ? 'Bid' : 'Ask'}</td><td className="r">{fmtPx(c.p)}</td><td className="r">{fmtQty(c.q)}</td><td data-kind={c.kind}>{KIND[c.kind]}</td></tr>
                : <tr key={`e${i}`}><td colSpan={5}>&nbsp;</td></tr>)}</tbody>
            </table>
            <p className="qm-flow-sum num">Last minute: added {fmtQty(act.add)} · cancelled {fmtQty(act.cancel)} · filled {fmtQty(act.fill)} {base}</p>
          </Panel>
        </div>
        <div className="qm-flow-book">
          <Panel title="Book over time" plain="Where waiting orders have sat over time." aside={<Pick options={WINDOWS} value={step} onChange={(k) => { setStep(k); saveW(k) }} label="Window" />}
            info={<Info label="About the depth heat map">Each column is the book at that moment ({step === 1 ? '250 ms' : '1 s'} per column): rows are prices, brightness is the size resting there. The white line is the last trade price; dots are trades, sized by volume.</Info>}>
            {book
              ? <HeatMap store={store} now={now} step={step} label={`Depth heat map of ${symbol}: best bid ${fmtPx(book.bids[0].p)}, best ask ${fmtPx(book.asks[0].p)}, price path in white, trades as dots`} />
              : <Placeholder blocks={[160, 160]} />}
            <p className="q-keyline" aria-hidden="true"><i className="q-key qm-flow-ramp" />Resting size, low to high <i className="q-key is-box qm-flow-buy" />Buy <i className="q-key is-box qm-flow-sell" />Sell (dot area is volume)</p>
          </Panel>
        </div>
      </div>

      <More label="What Level 1, 2 and 3 are, and what this page cannot show">
        <p>Level 1 is the best bid, the best ask and the last trade. Level 2 adds the size resting at each price. Level 3 is every single order with its own id, so adds, cancels and fills can be followed one by one, and the queue position of an order is known.</p>
        <p>A stock's Level 2 and 3 are paid feeds (Nasdaq TotalView; the same for CME futures), for example through a paid LSE Data plan, so this page uses Binance instead: free, public, read-only market data for crypto. It shows the top 20 levels every 100 ms and the aggregated trades, with no order ids.</p>
        <p>Book changes are inferred, not seen: two snapshots 100 ms apart are compared against the trades between them. Orders added and pulled inside one gap, and the exact queue order, stay invisible. A cancel can be an order that moved to another price. Depth beyond the 20th level is unknown, so a level that slides into or out of the window is never counted as a change.</p>
        <p>Nothing is stored: the last four minutes live in this page's memory and the connection closes when you leave. It claims no edge; imbalance and flow are ways to read the book, and whether they predict the next move is a separate measurement.</p>
      </More>
    </>
  )
}
