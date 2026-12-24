// Live data for BINANCE: symbols over Binance's public websockets (no key, read-only market data): the chart's last
// candle (kline stream) and the watchlist's last price (miniTicker). The browser connects straight to Binance; the
// REST refreshes (chart 30 s, quotes 60 s) stay as the backfill after a gap or reconnect.
// Spot: wss://stream.binance.com:9443, USDT perpetuals (TradingView's `.P`): wss://fstream.binance.com/market
// (measured 2026-11-28: the old fstream /ws and /stream paths open but send no market messages).
import { useEffect, useState } from 'react'

export interface Bar { t: number; o: number; h: number; l: number; c: number; v: number }

const HOSTS = { spot: 'wss://stream.binance.com:9443', perp: 'wss://fstream.binance.com/market' } as const

// shortcut: 3h has no Binance kline stream (the API resamples it from 1h), so 3h keeps the 30 s refresh only
const INTERVALS = new Set(['1m', '3m', '5m', '15m', '30m', '1h', '2h', '4h', '1d', '1w'])

/** BINANCE:BTCUSDT -> spot btcusdt, BINANCE:BTCUSDT.P -> perp btcusdt; null for any other venue or a malformed ticker. */
function binanceOf(symbol: string): { venue: keyof typeof HOSTS; stream: string } | null {
  const [prefix, raw = ''] = symbol.split(':')
  if (prefix.toUpperCase() !== 'BINANCE') return null
  const perp = raw.toUpperCase().endsWith('.P')
  const stream = (perp ? raw.slice(0, -2) : raw).toLowerCase()
  return /^[a-z0-9]+$/.test(stream) ? { venue: perp ? 'perp' : 'spot', stream } : null
}

/** The kline stream URL for a symbol and timeframe, or null when it is not a Binance symbol or the timeframe has no stream. */
export function streamUrl(symbol: string, tf: string): string | null {
  const b = binanceOf(symbol)
  return b && INTERVALS.has(tf) ? `${HOSTS[b.venue]}/ws/${b.stream}@kline_${tf}` : null
}

/** One combined miniTicker stream per venue for the Binance symbols in the list, with each stream name's symbol. */
export function tickerStreams(symbols: string[]): { url: string; names: Record<string, string> }[] {
  const by: Record<string, Record<string, string>> = {}
  for (const s of symbols) {
    const b = binanceOf(s)
    if (b) (by[b.venue] ??= {})[`${b.stream}@miniTicker`] = s
  }
  return (Object.keys(by) as (keyof typeof HOSTS)[]).map((v) => ({ url: `${HOSTS[v]}/stream?streams=${Object.keys(by[v]).join('/')}`, names: by[v] }))
}

/** One kline message to a bar (t in unix seconds, as /api/candles sends), or null for anything else. */
export function parseKline(msg: string): Bar | null {
  try {
    const k = JSON.parse(msg)?.k
    if (!k) return null
    const b = { t: Math.floor(k.t / 1000), o: +k.o, h: +k.h, l: +k.l, c: +k.c, v: +k.v }
    return Object.values(b).every(Number.isFinite) ? b : null
  } catch { return null }
}

/** One combined-stream miniTicker message to [stream name, last price], or null for anything else. */
export function parseMiniTicker(msg: string): [string, number] | null {
  try {
    const m = JSON.parse(msg)
    const c = +m?.data?.c
    return typeof m?.stream === 'string' && m.data?.e === '24hrMiniTicker' && Number.isFinite(c) ? [m.stream, c] : null
  } catch { return null }
}

/** The bars with the live bar on the end: replaces the last bar when it is the same one, appends a newer one,
 *  ignores an older one (the REST refresh is already past it). */
export function withTick<T extends Bar>(bars: T[], b: Bar): T[] {
  const last = bars.at(-1)
  if (!last || b.t < last.t) return bars
  return b.t === last.t ? [...bars.slice(0, -1), b as T] : [...bars, b as T]
}

interface QuoteLike { last: number | null; prev_close: number | null; change: number | null; change_pct: number | null }
/** A polled quote with the live last price; change is recomputed against the same previous daily close the API used. */
export function withLast<Q extends QuoteLike>(q: Q, last: number): Q {
  const prev = q.prev_close
  return prev ? { ...q, last, change: last - prev, change_pct: Math.round(1e6 * (last - prev) / prev) / 1e4 } : { ...q, last }
}

/** Opens a websocket and comes back 3 s after every close (Binance drops each connection after 24 h). Returns the stop.
 *  `onDrop` forgets its last prices: until it is back, the REST refreshes are newer. */
function keepOpen(url: string, onMessage: (data: string) => void, onDrop: () => void): () => void {
  let ws: WebSocket | null = null, stopped = false, retry = 0
  const connect = () => {
    ws = new WebSocket(url)
    ws.onmessage = (e) => onMessage(String(e.data))
    ws.onclose = () => { if (!stopped) { onDrop(); retry = window.setTimeout(connect, 3000) } }
  }
  connect()
  return () => { stopped = true; window.clearTimeout(retry); ws?.close() }
}

/** The latest live bar for this symbol and timeframe, at most once a second (perpetual streams push every 250 ms
 *  and each update redraws the chart and its indicators). Null when there is no stream or no message yet. */
export function useBinanceKline(symbol: string, tf: string): Bar | null {
  const url = streamUrl(symbol, tf)
  const [tick, setTick] = useState<{ url: string; bar: Bar } | null>(null)
  useEffect(() => {
    if (!url) return
    let latest: Bar | null = null
    const stop = keepOpen(url, (d) => { latest = parseKline(d) ?? latest }, () => { latest = null; setTick(null) })
    const flush = window.setInterval(() => { if (latest) { const bar = latest; latest = null; setTick({ url, bar }) } }, 1000)
    return () => { stop(); window.clearInterval(flush) }
  }, [url])
  return tick && tick.url === url ? tick.bar : null // a tick from the previous symbol never reaches this one
}

/** Live last prices for the Binance symbols in the list (symbol -> price), refreshed at most once a second. */
export function useBinanceLast(symbols: string[]): Record<string, number> {
  const key = JSON.stringify(tickerStreams(symbols)) // the effect reconnects only when the Binance list changes
  const [last, setLast] = useState<{ key: string; px: Record<string, number> }>({ key: '', px: {} })
  useEffect(() => {
    const streams: ReturnType<typeof tickerStreams> = JSON.parse(key)
    if (!streams.length) return
    let pending: Record<string, number> = {}, px: Record<string, number> = {}
    const stops = streams.map(({ url, names }) => keepOpen(url, (d) => {
      const m = parseMiniTicker(d)
      if (m && names[m[0]]) pending[names[m[0]]] = m[1]
    }, () => {
      const gone = new Set(Object.values(names)), left = (o: Record<string, number>) => Object.fromEntries(Object.entries(o).filter(([s]) => !gone.has(s)))
      pending = left(pending); px = left(px)
      setLast({ key, px })
    }))
    const flush = window.setInterval(() => {
      if (!Object.keys(pending).length) return
      px = { ...px, ...pending }; pending = {}
      setLast({ key, px })
    }, 1000)
    return () => { stops.forEach((s) => s()); window.clearInterval(flush) }
  }, [key])
  return last.key === key ? last.px : {} // prices from an older list never show against a new one
}
