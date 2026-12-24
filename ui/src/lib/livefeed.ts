// Live prices for any list of symbols, each from the best free source it has (no key in the browser, nothing paid):
//   BINANCE: symbols straight from Binance's public miniTicker sockets (chart/binancelive.ts);
//   US stocks, forex, futures and indices through Lemma's LSE Data relay (/api/live/ws: one upstream stream shared by
//   every tab, src/lemma/api/live.py), only while GET /api/live/status says LSE_API_KEY is set;
//   everything else, IDX included (LSE Data has no IDX), from GET /api/quotes once a minute.
import { useEffect, useMemo, useRef, useState } from 'react'
import { request, useQuery, type Quote } from '../api'
import { parseMiniTicker, tickerStreams, useBinanceKline, useBinanceLast, type Bar } from '../chart/binancelive'
import { tfSeconds } from '../chart/ranges'
import { localParts } from './hours'

export interface LiveTick { symbol: string; price: number; bid?: number; ask?: number; volume?: number; t: number /* ms epoch */; source: 'lse' | 'binance' | 'poll' }
export interface LiveStatus { lse: boolean; reason: string; connected: boolean; symbols: number }
type Feed = 'binance' | 'lse' | 'poll'
type Status = 'connecting' | 'live' | 'polling' | 'off'

const US = new Set(['NASDAQ', 'NYSE', 'AMEX', 'ARCA', 'BATS', 'US'])
// the prefixes the relay can map (src/lemma/data/lse.py to_lse); it answers {"unavailable": [...]} for any it cannot
const RELAY = new Set([...US, 'FX', 'OANDA', 'TVC', 'COMEX', 'NYMEX', 'CBOT', 'ICEUS', 'CME'])
const NAMES: Record<Feed, string> = { binance: 'Binance', lse: 'LSE Data', poll: 'Quotes every 60 s' }
const EMPTY: Record<string, number> = {}

/** Which feed a symbol uses: Binance's own socket, the LSE relay (only when it is on), or the 60 s quote poll. */
export function feedOf(symbol: string, lse: boolean): Feed {
  if (tickerStreams([symbol]).length) return 'binance'
  return lse && RELAY.has(symbol.split(':')[0].toUpperCase()) ? 'lse' : 'poll'
}

/** One relay message to a tick, or null for anything else (status and unavailable messages included). */
export function parseRelay(msg: string): LiveTick | null {
  try {
    const m = JSON.parse(msg)
    if (typeof m?.symbol !== 'string' || !Number.isFinite(m.price) || !Number.isFinite(m.t)) return null
    const opt = (x: unknown) => (typeof x === 'number' && Number.isFinite(x) ? x : undefined)
    return { symbol: m.symbol, price: m.price, bid: opt(m.bid), ask: opt(m.ask), volume: opt(m.volume), t: m.t, source: 'lse' }
  } catch { return null }
}

/** Polled quotes to ticks. `t` is when the poll answered: /api/quotes only carries the daily bar's date. */
export function quoteTicks(quotes: Pick<Quote, 'symbol' | 'last' | 'error'>[], now: number): LiveTick[] {
  return quotes.filter((q) => !q.error && Number.isFinite(q.last)).map((q) => ({ symbol: q.symbol, price: q.last as number, t: now, source: 'poll' }))
}

/** US stocks: only regular-session ticks (09:30-16:00 New York, weekdays) count, as the chart's Yahoo bars have no
 *  pre- or after-market. shortcut: holidays and half days are not known here (same as lib/sessions.ts). */
export function inSession(symbol: string, ms: number): boolean {
  if (!US.has(symbol.split(':')[0].toUpperCase())) return true
  const { weekday, minutes } = localParts('America/New_York', new Date(ms))
  return weekday !== 'Sat' && weekday !== 'Sun' && minutes >= 570 && minutes < 960
}

/** High, low and last of the ticks inside one bar (t: the bar's open, unix seconds). */
export interface Acc { t: number; h: number; l: number; c: number }

/** Folds one tick into the running high/low/last of the bar `last`. A tick outside that bar's window is ignored: the
 *  next bar comes with the chart's 30 s refresh, so no bar is ever opened at a guessed time. */
export function foldTick(acc: Acc | null, last: Bar, tfSec: number, price: number, ms: number): Acc | null {
  const s = ms / 1000
  if (!Number.isFinite(price) || s < last.t || s >= last.t + tfSec) return acc
  const a = acc && acc.t === last.t ? acc : { t: last.t, h: price, l: price, c: price }
  return { t: last.t, h: Math.max(a.h, price), l: Math.min(a.l, price), c: price }
}

const TICK_LASTS = 60_000
const drawn = new WeakMap<Acc, number>() // when each tick was first drawn (foldTick makes a new Acc for every one)
/** The last bar moved by its ticks. Null when no tick has landed in it, or when the last one is over a minute old: the polled
 *  bar is newer then (the official close after hours, or a relay whose source went quiet). Volume stays the polled bar's. */
export function liveBar(last: Bar, acc: Acc | null, now = Date.now()): Bar | null {
  if (!acc || acc.t !== last.t) return null
  if (!drawn.has(acc)) drawn.set(acc, now)
  if (now - drawn.get(acc)! > TICK_LASTS) return null
  return { ...last, h: Math.max(last.h, acc.h), l: Math.min(last.l, acc.l), c: acc.c }
}

/** What a closed relay socket means. Only the relay itself ends it for good (1000: it is off, no key; 1008: refused).
 *  After any other three failed tries in a row the quote poll takes over while the socket goes on trying. */
export function relayClosed(code: number, opened: boolean, fails: number): { fails: number; shut: boolean; poll: boolean } {
  const shut = code === 1000 || code === 1008, n = opened ? 0 : fails + 1
  return { fails: n, shut, poll: shut || n === 3 }
}

/** A websocket that comes back after a drop, 3 s doubling to 60 s. `close` returning false keeps it shut. */
function keepOpen(url: string, h: { open?: (ws: WebSocket) => void; message: (d: string) => void; close?: (code: number, opened: boolean) => boolean }): () => void {
  let ws: WebSocket | null = null, stopped = false, timer = 0, wait = 3000
  const connect = () => {
    let opened = false
    const sock = new WebSocket(url)
    ws = sock
    sock.onopen = () => { opened = true; wait = 3000; h.open?.(sock) }
    sock.onmessage = (e) => h.message(String(e.data))
    sock.onclose = (e) => {
      if (stopped || h.close?.(e.code, opened) === false) return
      timer = window.setTimeout(connect, wait)
      wait = Math.min(wait * 2, 60_000)
    }
  }
  connect()
  return () => { stopped = true; window.clearTimeout(timer); ws?.close() }
}

/** Whether the backend's LSE relay is on (LSE_API_KEY set). Undefined until it answers; an old backend without the
 *  route answers 404, which reads as off. */
export function useLiveStatus(): LiveStatus | undefined {
  return useQuery<LiveStatus>('live-status', () => request<LiveStatus>('/api/live/status'), 300_000).data
}

function useFeeds(symbols: string[], onTick: (t: LiveTick) => void, poll: boolean): { status: Status; source: string } {
  const cb = useRef(onTick)
  cb.current = onTick // callers may pass an inline lambda; the sockets stay open across renders
  const lse = !!useLiveStatus()?.lse
  const key = [...new Set(symbols)].sort().join(',')
  const tag = `${key}|${lse}|${poll}`
  const [st, setSt] = useState({ tag: '', status: 'off' as Status, source: '' })
  useEffect(() => {
    const syms = key ? key.split(',') : []
    if (!syms.length) return
    const emit = (t: LiveTick) => cb.current(t)
    const by: Record<Feed, string[]> = { binance: [], lse: [], poll: [] }
    for (const s of syms) by[feedOf(s, lse)].push(s)
    const polled = new Set(poll ? by.poll : [])
    const up = new Map<string, Feed>() // open sockets by url
    let stopped = false
    const report = () => {
      if (stopped) return
      const feeds = [...new Set(up.values()), ...(polled.size ? ['poll' as const] : [])]
      setSt({ tag, status: up.size ? 'live' : polled.size ? 'polling' : 'connecting', source: feeds.map((f) => NAMES[f]).join(' · ') })
    }
    let asking = 0 // quote calls without an answer yet
    const pollNow = (list: string[]) => {
      if (stopped || !list.length || document.hidden) return
      for (let i = 0; i < list.length; i += 50) { // /api/quotes takes at most 50 symbols a call
        asking++
        request<{ quotes: Quote[] }>(`/api/quotes?symbols=${encodeURIComponent(list.slice(i, i + 50).join(','))}`)
          .then((r) => { if (!stopped) quoteTicks(r.quotes, Date.now()).forEach(emit) })
          .catch(() => {}) // the next minute tries again
          .finally(() => { asking-- })
      }
    }
    const fallBack = (list: string[]) => {
      if (!poll || !list.length) return
      list.forEach((s) => polled.add(s))
      report(); pollNow(list)
    }
    const stops: (() => void)[] = []
    for (const { url, names } of tickerStreams(by.binance)) {
      stops.push(keepOpen(url, {
        open: () => { up.set(url, 'binance'); report() },
        // t: when the message arrived (parseMiniTicker keeps only the price)
        message: (d) => { const m = parseMiniTicker(d); if (m && names[m[0]]) emit({ symbol: names[m[0]], price: m[1], t: Date.now(), source: 'binance' }) },
        close: () => { up.delete(url); report(); return true },
      }))
    }
    if (by.lse.length) {
      const url = `${location.protocol === 'https:' ? 'wss:' : 'ws:'}//${location.host}/api/live/ws`
      let fails = 0
      stops.push(keepOpen(url, {
        open: (ws) => { ws.send(JSON.stringify({ subscribe: by.lse })); by.lse.forEach((s) => polled.delete(s)); up.set(url, 'lse'); report() },
        message: (d) => {
          const t = parseRelay(d)
          if (t) { emit(t); return }
          let m: { status?: string; unavailable?: unknown } | null = null
          try { m = JSON.parse(d) } catch { return }
          if (Array.isArray(m?.unavailable)) fallBack(by.lse.filter((s) => (m!.unavailable as unknown[]).includes(s)))
        },
        close: (code, opened) => {
          up.delete(url)
          const end = relayClosed(code, opened, fails)
          fails = end.fails
          if (end.poll) fallBack(by.lse)
          report()
          return !end.shut
        },
      }))
    }
    pollNow([...polled])
    const timer = window.setInterval(() => { if (!asking) pollNow([...polled]) }, 60_000) // a stuck backend gets no second set
    report()
    return () => { stopped = true; stops.forEach((s) => s()); window.clearInterval(timer) }
  }, [key, lse, poll, tag])
  return st.tag === tag ? { status: st.status, source: st.source } : { status: key ? 'connecting' : 'off', source: '' }
}

/** Live ticks for the symbols: Binance, the LSE relay or the 60 s quote poll, each symbol on the best one it has. */
export function useLiveTicks(symbols: string[], onTick: (t: LiveTick) => void): { status: Status; source: string } {
  return useFeeds(symbols, onTick, true)
}

/** The chart's live last bar: Binance's kline stream for BINANCE: symbols; for US stocks, forex, futures and indices
 *  the LSE relay's ticks folded into the last polled bar, at most one redraw a second. Null with neither. */
export function useLiveBar(symbol: string, tf: string, last: Bar | undefined): Bar | null {
  const kline = useBinanceKline(symbol, tf)
  const lse = !!useLiveStatus()?.lse
  const secs = tfSeconds(tf)
  const on = !!secs && feedOf(symbol, lse) === 'lse'
  const lastRef = useRef(last)
  lastRef.current = last
  const acc = useRef<{ id: string; a: Acc | null; dirty: boolean }>({ id: '', a: null, dirty: false })
  const id = `${symbol}|${tf}`
  const [flushes, setFlushes] = useState(0)
  useFeeds(on ? [symbol] : [], (t) => {
    const l = lastRef.current
    if (t.source !== 'lse' || !l || !secs || !inSession(symbol, t.t)) return
    const cur = acc.current.id === id ? acc.current.a : null
    acc.current = { id, a: foldTick(cur, l, secs, t.price, t.t), dirty: true }
  }, false)
  useEffect(() => {
    if (!on) return
    const flush = window.setInterval(() => {
      if (acc.current.id !== id || !acc.current.dirty) return
      acc.current.dirty = false
      setFlushes((n) => n + 1)
    }, 1000)
    return () => window.clearInterval(flush)
  }, [id, on])
  // built from the newest polled bar, so a refresh's own high or low is never hidden; the same object until the next
  // flush or refresh (the chart redraws on a new one). liveBar is null once the refresh has moved on to a newer bar.
  const mine = useMemo(() => (on && last && acc.current.id === id ? liveBar(last, acc.current.a) : null),
    [on, last, id, flushes]) // eslint-disable-line react-hooks/exhaustive-deps
  return kline ?? mine
}

/** The watchlist's live last prices: Binance's miniTicker for BINANCE: rows and, when it is on, the LSE relay for US
 *  stocks, forex, futures and indices, at most once a second. Other rows keep the 60 s quote refresh. */
export function useLiveLast(symbols: string[]): Record<string, number> {
  const bin = useBinanceLast(symbols)
  const lse = !!useLiveStatus()?.lse
  const relay = lse ? symbols.filter((s) => feedOf(s, true) === 'lse') : []
  const key = [...new Set(relay)].sort().join(',')
  const pending = useRef<Record<string, number>>({})
  const [px, setPx] = useState<{ key: string; px: Record<string, number> }>({ key: '', px: {} })
  // US stocks: regular-session ticks only, so the change stays against the same daily close the quote API used
  useFeeds(relay, (t) => { if (t.source === 'lse' && inSession(t.symbol, t.t)) pending.current[t.symbol] = t.price }, false)
  useEffect(() => {
    if (!key) return
    let cur: Record<string, number> = {}
    pending.current = {}
    const flush = window.setInterval(() => {
      if (!Object.keys(pending.current).length) return
      cur = { ...cur, ...pending.current }
      pending.current = {}
      setPx({ key, px: cur })
    }, 1000)
    return () => window.clearInterval(flush)
  }, [key])
  const r = px.key === key ? px.px : EMPTY // prices from an older list never show against a new one
  return useMemo(() => (Object.keys(r).length ? { ...bin, ...r } : bin), [bin, r])
}
