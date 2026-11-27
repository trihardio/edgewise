// TradingView's built-in RSI / MACD / Volume maths as pure functions over number arrays (null = TradingView draws nothing).
// Sources: tradingview.com/support/solutions/43000502338 (RSI) · /43000502344 (MACD) · /43000742042 (Smoothing) ·
// raw.githubusercontent.com/majiddarvishan/pinescript/main/rsi.pine (copy of the built-in RSI source) ·
// pineify.app/pine-script/reference/ta/ema (mirrors the Pine reference's ta.ema code) · TradingView Volume metainfo (Volume@tv-basicstudies-262).

type S = (number | null)[]

// Colours and inputs verified where noted; "unconfirmed" = not found in a source, kept from memory of the built-in script.
export const TV_DEFAULTS = {
  rsi: {
    length: 14,
    source: 'close',
    line: '#7E57C2',
    bands: { upper: 70, middle: 50, lower: 30 },
    bandLine: '#787B86', // middle band: same colour at 50% transparency
    bandFill: 'rgba(126,87,194,0.10)', // color.rgb(126, 87, 194, 90)
    // unconfirmed: the support page says the smoothing default is "SMA" or "None" per indicator; colour of "RSI-based MA" and the green/red gradient fills not found
    ma: { type: 'SMA' as 'None' | 'SMA' | 'SMA + Bollinger Bands', length: 14, color: '#FDD835', bbStdDev: 2 },
  },
  macd: {
    fast: 12,
    slow: 26,
    signal: 9,
    oscillatorMa: 'EMA' as 'EMA' | 'SMA',
    signalMa: 'EMA' as 'EMA' | 'SMA',
    hist: { upRising: '#26A69A', upFalling: '#B2DFDB', downRising: '#FFCDD2', downFalling: '#FF5252' },
    // Pine built-in (STD;MACD), what the indicator search adds; the legacy built-in MACD@tv-basicstudies, read from
    // TradingView Desktop 2026-11-27, uses #0094ff / #ff6a00 with one histogram colour #ff006e instead
    macdLine: '#2962FF', // unconfirmed for the Pine built-in
    signalLine: '#FF6D00', // unconfirmed for the Pine built-in
    zeroLine: '#787B86', // at 50% transparency
  },
  volume: {
    maLength: 20,
    maShown: false,
    maColor: '#2962FF',
    colorByPrevClose: false,
    up: '#26A69A',
    down: '#EF5350',
    alpha: 0.5, // plot transparency 50
  },
}

/** Simple moving average; a value only where the last n inputs are all non-null. */
export function smaSeries(src: S, n: number): S {
  const out: S = src.map(() => null)
  let run = 0
  let sum = 0
  for (let i = 0; i < src.length; i++) {
    const v = src[i]
    if (v == null) { run = 0; sum = 0; continue }
    run++
    sum += v
    if (run > n) sum -= src[i - n] as number
    if (run >= n) out[i] = sum / n
  }
  return out
}

// SMA-seeded recursion: first value at the first run of n non-null inputs, then prev + alpha * (x - prev). A null input yields null and keeps the state.
// shortcut: Pine's reference code for ta.ema seeds with the first source value, not an SMA (see ta.ema doc); SMA seed (as ta.rma documents) used for both, so the first bars can differ slightly.
function recur(src: S, n: number, alpha: number): S {
  const sma = smaSeries(src, n)
  const out: S = src.map(() => null)
  let prev: number | null = null
  for (let i = 0; i < src.length; i++) {
    const v = src[i]
    if (v == null) continue
    if (prev == null) { if (sma[i] != null) prev = out[i] = sma[i] }
    else prev = out[i] = prev + alpha * (v - prev)
  }
  return out
}

/** ta.rma: Wilder smoothing, alpha = 1/n. */
export const rma = (src: S, n: number): S => recur(src, n, 1 / n)
/** ta.ema: alpha = 2/(n+1). */
export const emaSeries = (src: S, n: number): S => recur(src, n, 2 / (n + 1))

/** ta.rsi: up/down = rma of the positive/negative close change; down == 0 -> 100, then up == 0 -> 0. First value at index n. */
export function rsi(closes: number[], n = 14): S {
  const up: S = closes.map((c, i) => (i ? Math.max(c - closes[i - 1], 0) : null))
  const dn: S = closes.map((c, i) => (i ? -Math.min(c - closes[i - 1], 0) : null))
  const u = rma(up, n)
  const d = rma(dn, n)
  return closes.map((_, i) => {
    const a = u[i]
    const b = d[i]
    if (a == null || b == null) return null
    return b === 0 ? 100 : a === 0 ? 0 : 100 - 100 / (1 + a / b)
  })
}

/** MACD: ema(fast) - ema(slow), signal = ema(macd), hist = macd - signal. First values at index slow-1, slow+signal-2, slow+signal-2. */
export function macd(closes: number[], fast = 12, slow = 26, signal = 9): { macd: S; signal: S; hist: S } {
  const f = emaSeries(closes, fast)
  const s = emaSeries(closes, slow)
  const m: S = closes.map((_, i) => (f[i] != null && s[i] != null ? (f[i] as number) - (s[i] as number) : null))
  const sig = emaSeries(m, signal)
  const hist: S = m.map((v, i) => (v != null && sig[i] != null ? v - (sig[i] as number) : null))
  return { macd: m, signal: sig, hist }
}

export type HistColor = 'upRising' | 'upFalling' | 'downRising' | 'downFalling'

/** TradingView's rule: hist >= 0 picks above/below zero, hist[1] < hist picks rising (a missing previous bar counts as falling, as in Pine). */
export function histColor(hist: S, i: number): HistColor | null {
  const h = hist[i]
  if (h == null) return null
  const p = i > 0 ? hist[i - 1] : null
  const rising = p != null && p < h
  return h >= 0 ? (rising ? 'upRising' : 'upFalling') : rising ? 'downRising' : 'downFalling'
}

/** Volume MA: SMA of volume, default length 20. */
export const volumeMa = (vol: number[], n = 20): S => smaSeries(vol, n)
