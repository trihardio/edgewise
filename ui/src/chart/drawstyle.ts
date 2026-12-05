// How a drawing looks (line, fill, text, stats, fib levels, position colours) and on which timeframes it shows, as
// plain data. Defaults come from Rassam's TradingView: the per-tool settings in config/tradingview/settings-snapshot-*.json
// are mapped here (fromTradingView) onto TradingView's factory values, so a line drawn here looks like one drawn there.
// Pure: no React, no store, no runtime imports, so the tests load it directly (tests/drawstyle.test.ts).
import type { LineStyle, LineWidth } from 'lightweight-charts'
import type { Anchor, Drawing, Extras, ShapeTool } from './drawings'

export type Dash = 'solid' | 'dashed' | 'dotted'
export type Extend = 'none' | 'left' | 'right' | 'both'
export type End = 'normal' | 'arrow'
export type Stats = 'hidden' | 'compact' | 'values'
export type HAlign = 'left' | 'center' | 'right'
export type VAlign = 'top' | 'middle' | 'bottom'
export interface Level { v: number; on: boolean; color: string; width?: number; dash?: Dash } // a fib or channel level
export type StyleKey = 'trend' | 'hline' | 'long' | 'short' | ShapeTool

export interface Style {
  color: string; width: number; dash: Dash // the line or border
  extend: Extend; leftEnd: End; rightEnd: End
  middle: boolean; midColor: string; midWidth: number; midDash: Dash // trend line: middle point; rectangle: middle line
  prices: boolean // price labels (trend line, horizontal line, fib, position)
  stats: Stats; statsPos: HAlign; statsAlways: boolean
  fill: boolean; fillColor: string // background (fib: between levels, in their colours at bgAlpha)
  textColor: string; fontSize: number; bold: boolean; italic: boolean; vAlign: VAlign; hAlign: HAlign
  // fib retracement (channel uses levels too)
  levels: Level[]; trend: boolean; trendColor: string; trendWidth: number; trendDash: Dash
  bgAlpha: number; reverse: boolean; levelLabels: boolean; levelMode: 'values' | 'percents'; log: boolean
  textOn: boolean; textH: HAlign; textV: VAlign // fib: the drawing's own text, apart from the level labels
  // long / short position (TradingView's risk/reward tool); the levels themselves are the trade plan
  stopColor: string; targetColor: string; compact: boolean
  account: number; lot: number; risk: number; riskMode: 'percent' | 'money'; leverage: number
  // Elliott waves: TradingView's degree (0 Supermillennium … 7 Intermediate … 14 Miniscule, ELLIOTT_DEGREES) and "Show wave"
  degree: number; wave: boolean
  // regression trend: the deviation bands (in standard deviations; lower is negative) and Pearson's R
  devUp: number; devLow: number; useUp: boolean; useLow: boolean; pearson: boolean
  // volume profiles (fixed range, anchored): rows, value area %, the longest row's share of the range's width, and the
  // value area's up and down colours (outside it they are fainter); the POC is the line (color, width), its label `prices`
  rows: number; va: number; rowWidth: number; upColor: string; downColor: string
}

export const FONT_SIZES = [10, 11, 12, 14, 16, 20, 24, 28, 32, 40]
export const DASHES: Dash[] = ['solid', 'dashed', 'dotted']
export const DASH_PX: Record<Dash, number[]> = { solid: [], dashed: [6, 4], dotted: [2, 3] } // tvdrawings.ts DASH 0, 2, 1
export const TV_DASH: Record<Dash, number> = { solid: 0, dotted: 1, dashed: 2 } // TradingView's linestyle numbers

// ── colours ──────────────────────────────────────────────────────────────────

/** TradingView's colour picker: 10 greys, 10 hues, then 6 rows of tints and shades of those hues. */
// TradingView's picker, checked against its CSS colour scales (TradingView Desktop, 2026-11-27): greys are cold-gray
// 200-900, the bright row is each hue's 500, then its 100, 200, 300, 400, 700 and 900.
export const PALETTE: string[][] = [
  ['#FFFFFF', '#DBDBDB', '#B8B8B8', '#9C9C9C', '#808080', '#636363', '#464646', '#222222', '#131313', '#000000'],
  ['#F23645', '#FF9800', '#FFEB3B', '#4CAF50', '#089981', '#00BCD4', '#2962FF', '#673AB7', '#9C27B0', '#E91E63'],
  ['#FCCBCD', '#FFE0B2', '#FFF9C4', '#C8E6C9', '#ACE5DC', '#B2EBF2', '#BBD9FB', '#D1C4E9', '#E1BEE7', '#F8BBD0'],
  ['#FAA1A4', '#FFCC80', '#FFF59D', '#A5D6A7', '#70CCBD', '#80DEEA', '#90BFF9', '#B39DDB', '#CE93D8', '#F48FB1'],
  ['#F77C80', '#FFB74D', '#FFF176', '#81C784', '#42BDA8', '#4DD0E1', '#5B9CF6', '#9575CD', '#BA68C8', '#F06292'],
  ['#F7525F', '#FFA726', '#FFEE58', '#66BB6A', '#22AB94', '#26C6DA', '#3179F5', '#7E57C2', '#AB47BC', '#EC407A'],
  ['#B22833', '#F57C00', '#FBC02D', '#388E3C', '#056656', '#0097A7', '#1848CC', '#512DA8', '#7B1FA2', '#C2185B'],
  ['#801922', '#E65100', '#F57F17', '#1B5E20', '#00332A', '#006064', '#0C3299', '#311B92', '#4A148C', '#880E4F'],
]

export interface Rgba { r: number; g: number; b: number; a: number }
const byte = (v: number) => Number.isInteger(v) && v >= 0 && v <= 255

/** #rgb, #rrggbb, #rrggbbaa, rgb() and rgba(); anything else is null. */
export function parseColor(s: unknown): Rgba | null {
  if (typeof s !== 'string') return null
  const t = s.trim()
  let m = /^#([0-9a-f]{3}|[0-9a-f]{6}|[0-9a-f]{8})$/i.exec(t)
  if (m) {
    const h = m[1].length === 3 ? [...m[1]].map((c) => c + c).join('') : m[1]
    const n = (i: number) => parseInt(h.slice(i, i + 2), 16)
    return { r: n(0), g: n(2), b: n(4), a: h.length === 8 ? Math.round((n(6) / 255) * 1000) / 1000 : 1 }
  }
  m = /^rgba?\(\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})\s*(?:,\s*([\d.]+)\s*)?\)$/i.exec(t)
  if (!m) return null
  const [r, g, b] = [m[1], m[2], m[3]].map(Number), a = m[4] === undefined ? 1 : Number(m[4])
  return byte(r) && byte(g) && byte(b) && Number.isFinite(a) && a >= 0 && a <= 1 ? { r, g, b, a } : null
}
export const isColor = (s: unknown): s is string => parseColor(s) !== null
const hex2 = (v: number) => v.toString(16).padStart(2, '0').toUpperCase()
export const hexOf = (c: Rgba) => `#${hex2(c.r)}${hex2(c.g)}${hex2(c.b)}`
/** A colour at an opacity (0..1): #RRGGBB when opaque, rgba() otherwise. */
export function withAlpha(color: string, a: number): string {
  const c = parseColor(color)
  if (!c) return color
  const al = Math.round(Math.max(0, Math.min(1, a)) * 1000) / 1000
  return al >= 1 ? hexOf(c) : `rgba(${c.r}, ${c.g}, ${c.b}, ${al})`
}
export const alphaOf = (color: string) => parseColor(color)?.a ?? 1
/** Dark or light ink for text on a colour (price labels): whichever reads. */
export function inkOn(color: string, dark: string, light: string): string {
  const c = parseColor(color)
  if (!c) return light
  const lum = (0.2126 * c.r + 0.7152 * c.g + 0.0722 * c.b) / 255
  return c.a > 0.5 && lum > 0.6 ? dark : light
}

// ── defaults: TradingView's factory values, then Rassam's own (fromTradingView) ──

const FIB_COEFFS = [0, 0.236, 0.382, 0.5, 0.618, 0.786, 1, 1.618, 2.618, 3.618, 4.236, 1.272, 1.414, 2.272, 2.414, 2, 3, 3.272, 3.414, 4, 4.272, 4.414, 4.618, 4.764]
const FIB_COLORS = ['#787B86', '#F23645', '#FF9800', '#4CAF50', '#089981', '#00BCD4', '#787B86', '#2962FF', '#F23645', '#9C27B0', '#E91E63', '#FF9800',
  '#F23645', '#FF9800', '#4CAF50', '#089981', '#00BCD4', '#787B86', '#2962FF', '#F23645', '#9C27B0', '#E91E63', '#FF9800', '#089981']
const FIB_FACTORY: Level[] = FIB_COEFFS.map((v, i) => ({ v, on: i < 11, color: FIB_COLORS[i] }))
const CHANNEL_FACTORY: Level[] = [-0.25, 0, 0.25, 0.5, 0.75, 1, 1.25].map((v) => ({ v, on: v === 0 || v === 0.5 || v === 1, color: '#2962FF', width: 1, dash: v === 0.5 ? 'dashed' : 'solid' }))

const BASE: Style = {
  color: '#2962FF', width: 2, dash: 'solid', extend: 'none', leftEnd: 'normal', rightEnd: 'normal',
  middle: false, midColor: '#2962FF', midWidth: 1, midDash: 'dashed', prices: false, stats: 'hidden', statsPos: 'right', statsAlways: false,
  fill: false, fillColor: 'rgba(41, 98, 255, 0.2)', textColor: '#2962FF', fontSize: 14, bold: false, italic: false, vAlign: 'bottom', hAlign: 'center',
  levels: [], trend: true, trendColor: '#787B86', trendWidth: 1, trendDash: 'dashed', bgAlpha: 0.2, reverse: false, levelLabels: true, levelMode: 'values', log: false,
  textOn: false, textH: 'center', textV: 'middle',
  stopColor: 'rgba(242, 54, 69, 0.2)', targetColor: 'rgba(8, 153, 129, 0.2)', compact: false,
  account: 1000, lot: 1, risk: 25, riskMode: 'percent', leverage: 1,
  degree: 7, wave: true,
  devUp: 2, devLow: -2, useUp: true, useLow: true, pearson: true,
  rows: 24, va: 70, rowWidth: 30, upColor: 'rgba(41, 98, 255, 0.7)', downColor: 'rgba(251, 192, 45, 0.7)',
}
// a pitchfork's levels as TradingView's factory (Rassam's one pitchfork has exactly these): 0.5 and 1 on
const PITCH_FACTORY: Level[] = ([[0.25, '#FFB74D'], [0.382, '#81C784'], [0.5, '#089981'], [0.618, '#089981'], [0.75, '#00BCD4'], [1, '#2962FF'],
  [1.5, '#9C27B0'], [1.75, '#E91E63'], [2, '#F77C80']] as [number, string][]).map(([v, color]) => ({ v, on: v === 0.5 || v === 1, color, width: 1, dash: 'solid' }))
const PITCH: Partial<Style> = { levels: PITCH_FACTORY, midColor: '#F23645', midWidth: 1, midDash: 'solid', fill: true, bgAlpha: 0.2, width: 1 }
// TradingView's chart patterns and cycles. Rassam's export has none of these (settings or drawings, 2026-11-27), so these are
// TradingView's factory look: line colour, white labels on line-coloured chips, the fill at 85% transparency.
const pattern = (color: string, fill: boolean): Partial<Style> => ({ color, width: 2, textColor: '#FFFFFF', fontSize: 12, fill, fillColor: withAlpha(color, 0.15) })
const ELLIOTT: Partial<Style> = { color: '#3D85C6', textColor: '#3D85C6', fontSize: 12, width: 2, degree: 7, wave: true }
// The rest of TradingView's Fibonacci, Gann, forecasting, volume, shape and note tools. Where Rassam's settings snapshot
// has the tool (trend-based fib extension, speed resistance fan, pitchfan, triangle, arc) fromTradingView reads his values
// over these; his drawings give the arrow, arrow mark up and curve looks. The rest are TradingView's factory look as far
// as known (2026-11-27): the level sets follow TradingView's defaults, colours from its palette; not checked one by one.
const lv = (list: [number, string, boolean?][]): Level[] => list.map(([v, color, on]) => ({ v, color, on: on !== false }))
const FIB_GREYS: [number, string][] = [[0, '#787B86'], [0.236, '#F23645'], [0.382, '#FF9800'], [0.5, '#4CAF50'], [0.618, '#089981'], [0.786, '#00BCD4'], [1, '#787B86']]
const FIB_TIME_ZONES = lv([0, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89].map((v, i) => [v, i === 0 ? '#787B86' : '#2962FF']))
const FIB_TIME = lv([[0, '#787B86'], [0.382, '#F23645'], [0.5, '#FF9800'], [0.618, '#4CAF50'], [1, '#089981'], [1.382, '#00BCD4'], [1.618, '#2962FF'], [2, '#9C27B0'], [2.618, '#E91E63'], [4.236, '#787B86', false]])
const FIB_RINGS = lv([[0.236, '#F23645'], [0.382, '#FF9800'], [0.5, '#4CAF50'], [0.618, '#089981'], [0.786, '#00BCD4'], [1, '#787B86'], [1.618, '#2962FF'], [2.618, '#9C27B0', false], [3.618, '#E91E63', false], [4.236, '#F23645', false]])
const FAN = lv([[0, '#787B86'], [0.25, '#FF9800'], [0.382, '#00BCD4'], [0.5, '#4CAF50'], [0.618, '#089981'], [0.75, '#2962FF'], [1, '#787B86']]) // = Rassam's settings
const GANN_LEVELS = lv([[0, '#787B86'], [0.25, '#FF9800'], [0.382, '#00BCD4'], [0.5, '#4CAF50'], [0.618, '#089981'], [0.75, '#2962FF'], [1, '#787B86']])
// the fan's angles as price units per time unit of the 1x1 (the two points): 1x8 … 8x1
const GANN_FAN = lv([[1 / 8, '#FF9800'], [1 / 4, '#4CAF50'], [1 / 3, '#089981'], [1 / 2, '#00BCD4'], [1, '#2962FF'], [2, '#9C27B0'], [3, '#E91E63'], [4, '#F23645'], [8, '#FF9800']])
const VWAP_BANDS: Level[] = [1, 2, 3].map((v) => ({ v, on: v === 1, color: '#4CAF50' }))
const FIBISH = (levels: Level[], extra: Partial<Style> = {}): Partial<Style> => ({ width: 1, levels, fontSize: 12, prices: true, bgAlpha: 0.2, fill: true, trend: true, trendColor: '#787B86', trendWidth: 1, trendDash: 'dashed', ...extra })
const note = (extra: Partial<Style> = {}): Partial<Style> => ({ color: '#2962FF', width: 1, fill: true, fillColor: 'rgba(41, 98, 255, 0.2)', textColor: '#FFFFFF', fontSize: 14, ...extra })
// Checked against the full properties of Rassam's 450 TradingView drawings (drawings-2026-11-24.json): for fields his
// settings never set, the value on his drawings is TradingView's factory value (2026-11-27).
const FACTORY: Record<StyleKey, Partial<Style>> = {
  trend: {}, ray: {}, hray: { hAlign: 'right', prices: true },
  hline: { width: 1, prices: true, hAlign: 'center', vAlign: 'middle', fontSize: 12 },
  rect: { width: 1, fill: true, vAlign: 'middle', fontSize: 14, midColor: '#9c27b0' },
  circle: { width: 1, fill: true },
  fib: { width: 1, dash: 'dotted', levels: FIB_FACTORY, fontSize: 12, hAlign: 'left', vAlign: 'middle', prices: true, bgAlpha: 0.2, trendWidth: 2, textOn: true },
  channel: { width: 1, fill: true, levels: CHANNEL_FACTORY, fillColor: 'rgba(41, 98, 255, 0.2)', hAlign: 'left' },
  brush: { color: '#FF9800' }, path: { color: '#2962FF', rightEnd: 'arrow' },
  elliott5: ELLIOTT, elliottabc: ELLIOTT, elliotttri: ELLIOTT, elliottwxy: ELLIOTT, elliottwxyxz: ELLIOTT, // checked: his imported waves' defaults
  xabcd: pattern('#2962FF', true), cypher: pattern('#2962FF', true), hs: pattern('#089981', true), abcd: pattern('#089981', false),
  tripattern: pattern('#673AB7', true), threedrives: pattern('#673AB7', false),
  trendangle: {}, vline: { width: 1, prices: true }, crossline: { width: 1, prices: true },
  regression: { color: 'rgba(41, 98, 255, 0.3)', width: 2, midColor: 'rgba(242, 54, 69, 0.3)', midWidth: 1, midDash: 'dashed', bgAlpha: 0.3 }, // his one drawing = factory
  flatbottom: { fill: true, fillColor: 'rgba(41, 98, 255, 0.2)' }, disjoint: { fill: true, fillColor: 'rgba(41, 98, 255, 0.2)' },
  pitchfork: PITCH, schiff: PITCH, modschiff: PITCH, insidepf: PITCH,
  cyclic: { color: '#80CCDB', width: 1 }, timecycles: { color: '#159980', width: 1, fill: true, fillColor: 'rgba(106, 168, 79, 0.5)' }, sine: { color: '#159980', width: 1 },
  text: { textColor: '#2962FF', fontSize: 14, hAlign: 'left', vAlign: 'middle' },
  prange: { width: 1, fill: true, textColor: '#FFFFFF', fontSize: 12, stats: 'values' },
  emoji: { fontSize: 28 },
  long: { color: '#787B86', width: 1, textColor: '#FFFFFF', fontSize: 12, prices: true, leverage: 10000 }, // TradingView's own default, display only
  short: { color: '#787B86', width: 1, textColor: '#FFFFFF', fontSize: 12, prices: true },
  // Fibonacci and Gann
  fibext: FIBISH(FIB_FACTORY, { fill: false, hAlign: 'left', width: 2, dash: 'solid', trendWidth: 2, trendColor: '#808080' }), // = his 10 imported ones' factory fields
  fibchannel: FIBISH(lv(FIB_GREYS), { hAlign: 'left' }),
  fibtimezone: FIBISH(FIB_TIME_ZONES, { fill: false, prices: false }), fibtime: FIBISH(FIB_TIME, { fill: false, prices: false }),
  fibfan: FIBISH(FAN, { bgAlpha: 0.1, midColor: 'rgba(21, 56, 153, 0.8)' }), fibarcs: FIBISH(FIB_RINGS, { fill: false }), fibcircles: FIBISH(FIB_RINGS, { fill: false }),
  fibwedge: FIBISH(lv(FIB_GREYS), { fill: false }), fibspiral: { color: '#F23645', width: 1 },
  pitchfan: { ...PITCH, midWidth: 2, bgAlpha: 0.05 },
  gannbox: FIBISH(GANN_LEVELS, { bgAlpha: 0.1, prices: false, midColor: '#787B86' }), gannsquare: FIBISH(GANN_LEVELS, { bgAlpha: 0.1, prices: false, midColor: '#787B86' }),
  gannfixed: FIBISH(GANN_LEVELS, { bgAlpha: 0.1, prices: false, midColor: '#787B86' }), gannfan: FIBISH(GANN_FAN, { bgAlpha: 0.1, fill: false }),
  // forecasting, volume, measurers
  forecast: { color: '#2962FF', width: 1, fill: true, fillColor: 'rgba(41, 98, 255, 0.2)', textColor: '#FFFFFF', fontSize: 12 },
  barspattern: { color: '#2962FF', width: 1, bgAlpha: 0.5 }, ghostfeed: { color: '#2962FF', width: 1, bgAlpha: 0.5 },
  sector: { color: '#2962FF', width: 1, fill: true, fillColor: 'rgba(41, 98, 255, 0.2)' },
  avwap: { color: '#2962FF', width: 1, levels: VWAP_BANDS, fill: true, bgAlpha: 0.05 },
  frvp: { color: '#F44336', width: 2, prices: true, fill: true }, avp: { color: '#F44336', width: 2, prices: true, fill: true },
  daterange: { width: 1, fill: true, fillColor: 'rgba(41, 98, 255, 0.15)', textColor: '#FFFFFF', fontSize: 12 },
  dprange: { width: 1, fill: true, fillColor: 'rgba(41, 98, 255, 0.15)', textColor: '#FFFFFF', fontSize: 12 },
  // brushes, arrows, shapes
  highlighter: { color: 'rgba(255, 235, 59, 0.38)', width: 4 }, // drawn 4x wider than its width, so it reads as a marker
  arrowmarker: { color: '#1E53E5', textColor: '#1E53E5', fontSize: 16, fill: true },
  arrow: { color: '#2962FF', width: 2, rightEnd: 'arrow', textColor: '#2962FF', fontSize: 14 }, // = his imported arrows
  arrowup: { color: '#089981', textColor: '#089981', fontSize: 14 }, arrowdown: { color: '#CC2F3C', textColor: '#CC2F3C', fontSize: 14 },
  rotrect: { width: 1, fill: true, color: '#9C27B0', fillColor: 'rgba(156, 39, 176, 0.2)' }, ellipse: { width: 1, fill: true, color: '#F23645', fillColor: 'rgba(242, 54, 69, 0.2)' },
  polyline: { width: 1, fill: true, fillColor: 'rgba(41, 98, 255, 0.2)' }, triangle: { width: 2, fill: true, color: '#FF9800', fillColor: 'rgba(255, 152, 0, 0.2)' },
  arc: { width: 2, fill: true, color: '#E91E63', fillColor: 'rgba(233, 30, 99, 0.2)' }, curve: { width: 2, fillColor: 'rgba(41, 98, 255, 0.2)' }, doublecurve: { width: 2, fillColor: 'rgba(41, 98, 255, 0.2)' },
  // text and notes, content
  note: note({ textColor: '#FFFFFF', fillColor: 'rgba(41, 98, 255, 0.9)' }), pricenote: note({ textColor: '#2962FF', fill: false }),
  pin: note({ color: '#2962FF', fillColor: 'rgba(41, 98, 255, 0.9)' }), table: note({ color: '#787B86', textColor: '#E6EAF3', fillColor: 'rgba(19, 23, 34, 0.9)', fontSize: 12 }),
  callout: note({ fillColor: 'rgba(41, 98, 255, 0.9)' }), comment: note({ fillColor: 'rgba(41, 98, 255, 0.9)' }),
  pricelabel: note({ fillColor: 'rgba(41, 98, 255, 0.9)', fontSize: 12 }), signpost: note({ color: '#2962FF', fillColor: 'rgba(41, 98, 255, 0.9)' }),
  flagmark: note({ color: '#2962FF', fillColor: '#2962FF' }),
  image: { color: '#787B86', width: 1, fill: false }, post: note({ color: '#787B86', textColor: '#E6EAF3', fillColor: 'rgba(19, 23, 34, 0.95)', fontSize: 12 }),
  idea: note({ color: '#FF9800', textColor: '#E6EAF3', fillColor: 'rgba(19, 23, 34, 0.95)', fontSize: 12 }),
}
export const STYLE_KEYS = Object.keys(FACTORY) as StyleKey[]
export const factory = (k: StyleKey): Style => ({ ...BASE, ...FACTORY[k] })

/** Our drawing kinds -> TradingView's tool names (templates) and settings keys (lowercase). */
export const TV_TOOL: Record<StyleKey, string | null> = {
  trend: 'LineToolTrendLine', ray: 'LineToolRay', hline: 'LineToolHorzLine', hray: 'LineToolHorzRay', rect: 'LineToolRectangle',
  circle: 'LineToolCircle', fib: 'LineToolFibRetracement', channel: 'LineToolParallelChannel', path: 'LineToolPath', brush: 'LineToolBrush',
  elliott5: 'LineToolElliottImpulse', elliottabc: 'LineToolElliottCorrection', prange: 'LineToolPriceRange', text: 'LineToolText',
  emoji: null, long: 'LineToolRiskRewardLong', short: 'LineToolRiskRewardShort',
  xabcd: 'LineTool5PointsPattern', cypher: 'LineToolCypherPattern', hs: 'LineToolHeadAndShoulders', abcd: 'LineToolABCD',
  tripattern: 'LineToolTrianglePattern', threedrives: 'LineToolThreeDrivers', elliotttri: 'LineToolElliottTriangle',
  elliottwxy: 'LineToolElliottDoubleCombo', elliottwxyxz: 'LineToolElliottTripleCombo', cyclic: 'LineToolCircleLines',
  timecycles: 'LineToolTimeCycles', sine: 'LineToolSineLine', trendangle: 'LineToolTrendAngle', vline: 'LineToolVertLine',
  crossline: 'LineToolCrossLine', regression: 'LineToolRegressionTrend', flatbottom: 'LineToolFlatBottom', disjoint: 'LineToolDisjointAngle',
  pitchfork: 'LineToolPitchfork', schiff: 'LineToolSchiffPitchfork', modschiff: 'LineToolSchiffPitchfork2', insidepf: 'LineToolInsidePitchfork',
  fibext: 'LineToolTrendBasedFibExtension', fibchannel: 'LineToolFibChannel', fibtimezone: 'LineToolFibTimeZone', fibfan: 'LineToolFibSpeedResistanceFan',
  fibtime: 'LineToolTrendBasedFibTime', fibcircles: 'LineToolFibCircles', fibspiral: 'LineToolFibSpiral', fibarcs: 'LineToolFibSpeedResistanceArcs',
  fibwedge: 'LineToolFibWedge', pitchfan: 'LineToolPitchfan', gannbox: 'LineToolGannComplex', gannfixed: 'LineToolGannFixed', gannsquare: 'LineToolGannSquare',
  gannfan: 'LineToolGannFan', forecast: 'LineToolPrediction', barspattern: 'LineToolBarsPattern', ghostfeed: 'LineToolGhostFeed', sector: 'LineToolProjection',
  avwap: 'LineToolAnchoredVWAP', frvp: 'LineToolFixedRangeVolumeProfile', avp: 'LineToolAnchoredVolumeProfile', daterange: 'LineToolDateRange',
  dprange: 'LineToolDateAndPriceRange', highlighter: 'LineToolHighlighter', arrowmarker: 'LineToolArrowMarker', arrow: 'LineToolArrow',
  arrowup: 'LineToolArrowMarkUp', arrowdown: 'LineToolArrowMarkDown', rotrect: 'LineToolRotatedRectangle', ellipse: 'LineToolEllipse', polyline: 'LineToolPolyline',
  triangle: 'LineToolTriangle', arc: 'LineToolArc', curve: 'LineToolBezierQuadro', doublecurve: 'LineToolBezierCubic', note: 'LineToolNote',
  pricenote: 'LineToolPriceNote', pin: 'LineToolPin', table: 'LineToolTable', callout: 'LineToolCallout', comment: 'LineToolComment',
  pricelabel: 'LineToolPriceLabel', signpost: 'LineToolSignpost', flagmark: 'LineToolFlagMark', image: 'LineToolImage', post: 'LineToolTweet', idea: 'LineToolIdea',
}
const PITCHFORKS: StyleKey[] = ['pitchfork', 'schiff', 'modschiff', 'insidepf']
export const isPitchfork = (k: StyleKey) => PITCHFORKS.includes(k)
/** Tools whose levels are TradingView's fib record (levelN objects in settings, [coeff, colour, visible] on drawings), with a trend line. */
const FIB_LIKE: StyleKey[] = ['fib', 'fibext', 'fibchannel', 'fibtimezone', 'fibtime', 'fibcircles', 'fibarcs', 'fibwedge']
export const isFibLike = (k: StyleKey) => FIB_LIKE.includes(k)
/** Tools that are a box of text (or a card) at their point: placed, then their Text tab opens. */
const NOTES: StyleKey[] = ['note', 'pin', 'table', 'callout', 'comment', 'signpost', 'flagmark', 'post', 'idea', 'arrowmarker']
export const isNote = (k: StyleKey) => NOTES.includes(k)
export const isVolumeProfile = (k: StyleKey) => k === 'frvp' || k === 'avp'
const PATTERN_KEYS: StyleKey[] = ['xabcd', 'cypher', 'hs', 'abcd', 'tripattern', 'threedrives']
export const isPattern = (k: StyleKey) => PATTERN_KEYS.includes(k)
export const isElliott = (k: StyleKey) => k.startsWith('elliott')

// ── Elliott wave labels ──────────────────────────────────────────────────────

/** TradingView's Elliott wave degrees, largest first (its `degree` property, 0..14; 7 Intermediate is the default). Labels:
 * Grand Supercycle … Subminuette follow the Frost & Prechter notation (Primary and Minute circled); the six rare degrees
 * (Supermillennium, Millennium, Submillennium, Micro, Submicro, Miniscule) have no standard, so they repeat the bracket
 * pattern one size up or down. Not checked against TradingView's own glyphs (2026-11-27). */
export const ELLIOTT_DEGREES: { name: string; num: 'I' | 'i' | '1'; letter: 'A' | 'a'; wrap: '' | '()' | '(())' | 'circle' }[] = [
  { name: 'Supermillennium', num: 'I', letter: 'A', wrap: '(())' },
  { name: 'Millennium', num: 'I', letter: 'A', wrap: '()' },
  { name: 'Submillennium', num: 'I', letter: 'A', wrap: '' },
  { name: 'Grand Supercycle', num: 'I', letter: 'a', wrap: '(())' },
  { name: 'Supercycle', num: 'I', letter: 'a', wrap: '()' },
  { name: 'Cycle', num: 'I', letter: 'a', wrap: '' },
  { name: 'Primary', num: '1', letter: 'A', wrap: 'circle' },
  { name: 'Intermediate', num: '1', letter: 'A', wrap: '()' },
  { name: 'Minor', num: '1', letter: 'A', wrap: '' },
  { name: 'Minute', num: 'i', letter: 'a', wrap: 'circle' },
  { name: 'Minuette', num: 'i', letter: 'a', wrap: '()' },
  { name: 'Subminuette', num: 'i', letter: 'a', wrap: '' },
  { name: 'Micro', num: '1', letter: 'a', wrap: '(())' },
  { name: 'Submicro', num: '1', letter: 'a', wrap: '()' },
  { name: 'Miniscule', num: '1', letter: 'a', wrap: '' },
]
const ROMAN = ['I', 'II', 'III', 'IV', 'V']
/** The waves each Elliott tool names at its turns (point 1 onwards; point 0 is where the wave starts). */
export const WAVE_NAMES: Record<string, string[]> = {
  elliott5: ['1', '2', '3', '4', '5'], elliottabc: ['A', 'B', 'C'], elliotttri: ['A', 'B', 'C', 'D', 'E'],
  elliottwxy: ['W', 'X', 'Y'], elliottwxyxz: ['W', 'X', 'Y', 'X', 'Z'],
}
/** One wave's label at a degree: "1" at Intermediate is "(1)", at Minute "i" in a circle. */
export function waveLabel(name: string, degree: number): { text: string; circle: boolean } {
  const d = ELLIOTT_DEGREES[Math.max(0, Math.min(14, Math.round(degree)))] ?? ELLIOTT_DEGREES[7]
  const n = Number(name)
  const core = Number.isInteger(n) && n >= 1 ? (d.num === '1' ? name : d.num === 'I' ? ROMAN[n - 1] : ROMAN[n - 1].toLowerCase())
    : d.letter === 'A' ? name.toUpperCase() : name.toLowerCase()
  if (d.wrap === 'circle') return { text: core, circle: true }
  return { text: d.wrap === '()' ? `(${core})` : d.wrap === '(())' ? `((${core}))` : core, circle: false }
}

// ── TradingView properties -> Style ──────────────────────────────────────────

type Props = Record<string, unknown>
const pick = <T,>(p: Props, keys: string[], ok: (v: unknown) => v is T): T | undefined => {
  for (const k of keys) if (ok(p[k])) return p[k] as T
  return undefined
}
const isFin = (v: unknown): v is number => typeof v === 'number' && Number.isFinite(v)
const isBool = (v: unknown): v is boolean => typeof v === 'boolean'
const isStr = (v: unknown): v is string => typeof v === 'string'
const isObj = (v: unknown): v is Props => !!v && typeof v === 'object' && !Array.isArray(v)
const dashOf = (n: unknown): Dash | undefined => (n === 0 ? 'solid' : n === 1 || n === 4 ? 'dotted' : n === 2 || n === 3 ? 'dashed' : undefined)
const widthOf = (n: unknown) => (isFin(n) ? Math.max(1, Math.min(4, Math.round(n))) : undefined)
const hOf = (v: unknown): HAlign | undefined => (v === 'left' || v === 'center' || v === 'right' ? v : undefined)
const vOf = (v: unknown): VAlign | undefined => (v === 'top' || v === 'middle' || v === 'bottom' ? v : undefined)
const sizeOf = (n: unknown) => (isFin(n) ? FONT_SIZES.reduce((b, s) => (Math.abs(s - n) < Math.abs(b - n) ? s : b)) : undefined)
/** A background: TradingView keeps the opacity in the rgba(); `transparency` (0-100, % see-through) only counts when the colour is opaque. */
function bgOf(color: unknown, transparency: unknown): string | undefined {
  if (!isColor(color)) return undefined
  return alphaOf(color) >= 1 && isFin(transparency) ? withAlpha(color, 1 - transparency / 100) : color
}
const set = <K extends keyof Style>(o: Partial<Style>, k: K, v: Style[K] | undefined) => { if (v !== undefined) o[k] = v }

function levelsOf(p: Props, base: Level[], n: number): Level[] {
  const out = base.length ? base.map((l) => ({ ...l })) : []
  for (let i = 0; i < n; i++) {
    const saved = p[`level${i + 1}`] // an object in settings; on a drawing, a list: [coeff, colour, visible, …]
    const raw = Array.isArray(saved) ? { coeff: saved[0], color: saved[1], visible: saved[2], linestyle: saved[3], linewidth: saved[4] } as Props : saved
    if (!isObj(raw)) continue
    const prev = out[i] ?? { v: 0, on: false, color: '#787B86' }
    out[i] = {
      ...prev,
      v: isFin(raw.coeff) ? raw.coeff : prev.v,
      on: isBool(raw.visible) ? raw.visible : prev.on,
      color: isColor(raw.color) ? raw.color : prev.color,
      ...(widthOf(raw.lineWidth ?? raw.linewidth) !== undefined ? { width: widthOf(raw.lineWidth ?? raw.linewidth) } : {}),
      ...(dashOf(raw.lineStyle ?? raw.linestyle) !== undefined ? { dash: dashOf(raw.lineStyle ?? raw.linestyle) } : {}),
    }
  }
  return out
}

/**
 * One TradingView tool's properties (a settings entry or a named template) as our Style, on top of `base`.
 * TradingView's key casing differs per tool (fontsize / fontSize, textcolor / textColor, linewidth / lineWidth); all are read.
 * Returns the template's text too, when it has one.
 */
export function mapTv(key: StyleKey, p: Props, base: Style = factory(key)): { style: Style; text?: string } {
  const o: Partial<Style> = {}
  const marks = key === 'arrowup' || key === 'arrowdown'
  const line = key === 'text' ? undefined : pick(p, marks ? ['arrowColor', 'color'] : key === 'rect' || key === 'circle' || key.startsWith('elliott') || isPattern(key) ? ['color', 'linecolor'] : ['linecolor', 'lineColor', 'color'], isColor)
  set(o, 'color', line)
  set(o, 'width', widthOf(pick(p, ['linewidth', 'lineWidth'], isFin)))
  set(o, 'dash', dashOf(pick(p, ['linestyle', 'lineStyle'], isFin)))
  const l = pick(p, isFibLike(key) ? ['extendLinesLeft'] : ['extendLeft'], isBool), r = pick(p, isFibLike(key) ? ['extendLines'] : ['extendRight'], isBool)
  if (l !== undefined || r !== undefined) {
    const L = l ?? (base.extend === 'left' || base.extend === 'both'), R = r ?? (base.extend === 'right' || base.extend === 'both')
    o.extend = L && R ? 'both' : L ? 'left' : R ? 'right' : 'none'
  }
  if (isFin(p.leftEnd)) o.leftEnd = p.leftEnd === 1 ? 'arrow' : 'normal'
  if (isFin(p.rightEnd)) o.rightEnd = p.rightEnd === 1 ? 'arrow' : 'normal'
  set(o, 'middle', pick(p, ['showMiddlePoint'], isBool))
  if (isObj(p.middleLine)) {
    const m = p.middleLine
    set(o, 'middle', isBool(m.showLine) ? m.showLine : undefined)
    set(o, 'midColor', isColor(m.lineColor) ? m.lineColor : undefined)
    set(o, 'midWidth', widthOf(m.lineWidth))
    set(o, 'midDash', dashOf(m.lineStyle))
  }
  set(o, 'prices', pick(p, ['showPriceLabels', 'showPrice', 'showPrices'], isBool))
  const statFlags = ['showPriceRange', 'showPercentPriceRange', 'showPipsPriceRange', 'showBarsRange', 'showDateTimeRange', 'showDistance', 'showAngle']
  if (statFlags.some((k) => isBool(p[k]))) o.stats = statFlags.some((k) => p[k] === true) ? 'values' : 'hidden'
  if (isFin(p.statsPosition)) o.statsPos = (['left', 'center', 'right'] as const)[Math.max(0, Math.min(2, Math.round(p.statsPosition)))]
  set(o, 'statsAlways', pick(p, ['alwaysShowStats'], isBool))
  set(o, 'fill', pick(p, ['fillBackground'], isBool))
  set(o, 'fillColor', bgOf(p.backgroundColor, p.transparency))
  set(o, 'textColor', pick(p, key === 'text' || marks ? ['color'] : key === 'channel' ? ['labelTextColor'] : ['textcolor', 'textColor'], isColor) ?? (key.startsWith('elliott') ? line : undefined))
  set(o, 'fontSize', sizeOf(pick(p, isFibLike(key) || key === 'channel' ? ['labelFontSize'] : ['fontsize', 'fontSize'], isFin)))
  set(o, 'bold', pick(p, ['bold', 'labelBold'], isBool))
  set(o, 'italic', pick(p, ['italic', 'labelItalic'], isBool))
  set(o, 'hAlign', hOf(p.horzLabelsAlign ?? p.labelHorzAlign))
  set(o, 'vAlign', vOf(p.vertLabelsAlign ?? p.labelVertAlign))
  if (isFibLike(key) || key === 'channel') {
    o.levels = levelsOf(p, base.levels, key === 'channel' ? 7 : 24)
    if (key === 'channel') { // the rails' look is the first visible level's
      const first = o.levels.find((x) => x.on)
      if (first) { o.color = first.color; if (first.width) o.width = first.width; if (first.dash) o.dash = first.dash }
    }
  }
  if (isFibLike(key)) {
    if (isObj(p.trendline)) {
      const t = p.trendline
      set(o, 'trend', isBool(t.visible) ? t.visible : undefined)
      set(o, 'trendColor', isColor(t.color) ? t.color : undefined)
      set(o, 'trendWidth', widthOf(t.linewidth))
      set(o, 'trendDash', dashOf(t.linestyle))
    }
    if (isObj(p.levelsStyle)) { set(o, 'width', widthOf(p.levelsStyle.linewidth)); set(o, 'dash', dashOf(p.levelsStyle.linestyle)) }
    if (isFin(p.transparency)) o.bgAlpha = Math.max(0, Math.min(1, 1 - p.transparency / 100))
    delete o.fillColor // fib backgrounds are the levels' colours
    set(o, 'reverse', pick(p, ['reverse'], isBool))
    set(o, 'levelLabels', pick(p, ['showCoeffs'], isBool))
    if (isBool(p.coeffsAsPercents)) o.levelMode = p.coeffsAsPercents ? 'percents' : 'values'
    set(o, 'log', pick(p, ['fibLevelsBasedOnLogScale'], isBool))
    set(o, 'textOn', pick(p, ['showText'], isBool))
    set(o, 'textH', hOf(p.horzTextAlign))
    set(o, 'textV', vOf(p.vertTextAlign))
  }
  if (key === 'long' || key === 'short') {
    set(o, 'stopColor', bgOf(p.stopBackground, p.stopBackgroundTransparency))
    set(o, 'targetColor', bgOf(p.profitBackground, p.profitBackgroundTransparency))
    set(o, 'compact', pick(p, ['compact'], isBool))
    set(o, 'account', pick(p, ['accountSize'], (v): v is number => isFin(v) && v > 0))
    set(o, 'lot', pick(p, ['lotSize'], (v): v is number => isFin(v) && v > 0))
    set(o, 'risk', pick(p, ['risk'], (v): v is number => isFin(v) && v > 0))
    if (p.riskDisplayMode === 'percents' || p.riskDisplayMode === 'money') o.riskMode = p.riskDisplayMode === 'money' ? 'money' : 'percent'
    set(o, 'leverage', pick(p, ['leverage'], (v): v is number => isFin(v) && v > 0))
  }
  if (key === 'fibfan') { // TradingView's fan: hlevelN (price) and vlevelN (time); one list here, from the price levels
    const hl = Object.entries(p).filter(([k, v]) => /^hlevel\d+$/.test(k) && isObj(v)).map(([, v]) => v as Props)
    if (hl.length) o.levels = hl.filter((v) => isFin(v.coeff) && isColor(v.color)).map((v) => ({ v: v.coeff as number, color: v.color as string, on: v.visible !== false }))
    if (isObj(p.grid)) { set(o, 'midColor', isColor(p.grid.color) ? p.grid.color : undefined); set(o, 'midWidth', widthOf(p.grid.linewidth)) }
    if (isFin(p.transparency)) o.bgAlpha = Math.max(0, Math.min(1, Math.round(1000 - p.transparency * 10) / 1000))
    set(o, 'reverse', pick(p, ['reverse'], isBool))
  }
  if (isPitchfork(key) || key === 'pitchfan') { // levels as [coeff, colour, visible, linestyle, linewidth] (settings: objects); the median as its own line
    const lv = Object.entries(p).filter(([k, v]) => /^level\d+$/.test(k) && (Array.isArray(v) || isObj(v)))
      .map(([, v]) => (Array.isArray(v) ? v : [(v as Props).coeff, (v as Props).color, (v as Props).visible, (v as Props).linestyle, (v as Props).linewidth]) as unknown[])
    if (lv.length) o.levels = lv.filter((v) => isFin(v[0]) && isColor(v[1])).map((v) => ({ v: v[0] as number, color: v[1] as string, on: v[2] === true, width: widthOf(v[4]) ?? 1, dash: dashOf(v[3]) ?? 'solid' }))
    if (isObj(p.median)) { set(o, 'midColor', isColor(p.median.color) ? p.median.color : undefined); set(o, 'midWidth', widthOf(p.median.linewidth)); set(o, 'midDash', dashOf(p.median.linestyle)) }
    if (isFin(p.transparency)) o.bgAlpha = Math.max(0, Math.min(1, Math.round(1000 - p.transparency * 10) / 1000))
    if (isBool(p.extendLines)) o.extend = p.extendLines ? 'both' : 'none'
  }
  if (key === 'regression' && isObj(p.styles)) {
    const sty = p.styles, up = isObj(sty.upLine) ? sty.upLine : {}, base = isObj(sty.baseLine) ? sty.baseLine : {}, inp = isObj(p.inputs) ? p.inputs : {}
    set(o, 'color', isColor(up.color) ? up.color : undefined); set(o, 'width', widthOf(up.linewidth)); set(o, 'dash', dashOf(up.linestyle))
    set(o, 'midColor', isColor(base.color) ? base.color : undefined); set(o, 'midWidth', widthOf(base.linewidth)); set(o, 'midDash', dashOf(base.linestyle))
    set(o, 'pearson', isBool(sty.showPearsons) ? sty.showPearsons : undefined)
    if (isBool(sty.extendLines)) o.extend = sty.extendLines ? 'right' : 'none'
    set(o, 'devUp', isFin(inp['upper diviation']) ? inp['upper diviation'] : undefined); set(o, 'devLow', isFin(inp['lower diviation']) ? inp['lower diviation'] : undefined)
    set(o, 'useUp', isBool(inp['use upper diviation']) ? inp['use upper diviation'] : undefined); set(o, 'useLow', isBool(inp['use lower diviation']) ? inp['use lower diviation'] : undefined)
  }
  if (isElliott(key)) {
    set(o, 'degree', pick(p, ['degree'], (v): v is number => isFin(v) && Number.isInteger(v) && v >= 0 && v <= 14))
    set(o, 'wave', pick(p, ['showWave'], isBool))
  }
  const text = key === 'channel' ? p.labelText : p.text
  return { style: { ...base, ...o }, ...(isStr(text) && text ? { text } : {}) }
}

/** Every tool's default style from a TradingView settings export (`settings` of settings-snapshot-*.json). */
export function fromTradingView(settings: Props | null | undefined): Record<StyleKey, Style> {
  const out = {} as Record<StyleKey, Style>
  for (const k of STYLE_KEYS) {
    const tv = TV_TOOL[k]
    const p = tv && settings ? settings[tv.toLowerCase()] : null
    out[k] = isObj(p) ? mapTv(k, p).style : factory(k)
  }
  // Where Rassam's screenshots (2026-11-27) differ from the 2026-11-23 snapshot, the screenshots win: his fib set
  // includes 0.382, and the levels are dotted with a "0.5 (price)" label on the right.
  out.fib = { ...out.fib, dash: 'dotted', levelLabels: true, prices: true, hAlign: 'right', levels: out.fib.levels.map((l) => (l.v === 0.382 ? { ...l, on: true } : l)) }
  return out
}

/** Named templates from a TradingView export ({ templates: { LineToolX: { name: props } } }), per drawing kind. */
export function templatesFrom(file: unknown): Partial<Record<StyleKey, Record<string, Props>>> {
  const t = isObj(file) && isObj(file.templates) ? file.templates : null
  const out: Partial<Record<StyleKey, Record<string, Props>>> = {}
  if (!t) return out
  for (const k of STYLE_KEYS) {
    const tool = TV_TOOL[k]
    const list = tool ? t[tool] : null
    if (!isObj(list)) continue
    const ok = Object.entries(list).filter(([, v]) => isObj(v)) as [string, Props][]
    if (ok.length) out[k] = Object.fromEntries(ok)
  }
  return out
}

// ── cleaning what comes back from localStorage ──────────────────────────────

const ENUMS: Partial<Record<keyof Style, readonly string[]>> = {
  dash: DASHES, midDash: DASHES, trendDash: DASHES, extend: ['none', 'left', 'right', 'both'], leftEnd: ['normal', 'arrow'], rightEnd: ['normal', 'arrow'],
  stats: ['hidden', 'compact', 'values'], statsPos: ['left', 'center', 'right'], hAlign: ['left', 'center', 'right'], textH: ['left', 'center', 'right'],
  vAlign: ['top', 'middle', 'bottom'], textV: ['top', 'middle', 'bottom'], levelMode: ['values', 'percents'], riskMode: ['percent', 'money'],
}
const COLORS: (keyof Style)[] = ['color', 'midColor', 'fillColor', 'textColor', 'trendColor', 'stopColor', 'targetColor', 'upColor', 'downColor']
const WIDTHS: (keyof Style)[] = ['width', 'midWidth', 'trendWidth']
const BOOLS: (keyof Style)[] = ['middle', 'prices', 'statsAlways', 'fill', 'bold', 'italic', 'trend', 'reverse', 'levelLabels', 'log', 'textOn', 'compact', 'wave', 'useUp', 'useLow', 'pearson']
const POSITIVE: (keyof Style)[] = ['account', 'lot', 'risk', 'leverage']

/** Keeps only the fields that are valid; null when nothing is left. */
export function cleanStyle(raw: unknown): Partial<Style> | null {
  if (!isObj(raw)) return null
  const o: Record<string, unknown> = {}
  for (const [k, list] of Object.entries(ENUMS)) if (isStr(raw[k]) && list!.includes(raw[k] as string)) o[k] = raw[k]
  for (const k of COLORS) if (isColor(raw[k])) o[k] = raw[k]
  for (const k of WIDTHS) if (isFin(raw[k]) && Number.isInteger(raw[k]) && (raw[k] as number) >= 1 && (raw[k] as number) <= 4) o[k] = raw[k]
  for (const k of BOOLS) if (isBool(raw[k])) o[k] = raw[k]
  for (const k of POSITIVE) if (isFin(raw[k]) && (raw[k] as number) > 0) o[k] = raw[k]
  if (FONT_SIZES.includes(raw.fontSize as number)) o.fontSize = raw.fontSize
  if (isFin(raw.bgAlpha) && raw.bgAlpha >= 0 && raw.bgAlpha <= 1) o.bgAlpha = raw.bgAlpha
  if (Number.isInteger(raw.degree) && (raw.degree as number) >= 0 && (raw.degree as number) <= 14) o.degree = raw.degree
  if (isFin(raw.devUp) && raw.devUp >= 0 && raw.devUp <= 50) o.devUp = raw.devUp
  if (isFin(raw.devLow) && raw.devLow <= 0 && raw.devLow >= -50) o.devLow = raw.devLow
  if (Number.isInteger(raw.rows) && (raw.rows as number) >= 2 && (raw.rows as number) <= 400) o.rows = raw.rows
  if (isFin(raw.va) && raw.va >= 10 && raw.va <= 100) o.va = raw.va
  if (isFin(raw.rowWidth) && raw.rowWidth >= 5 && raw.rowWidth <= 100) o.rowWidth = raw.rowWidth
  if (Array.isArray(raw.levels) && raw.levels.length <= 40) {
    const lv = raw.levels.filter((l): l is Level => isObj(l) && isFin(l.v) && isBool(l.on) && isColor(l.color))
      .map((l) => ({ v: l.v, on: l.on, color: l.color, ...(widthOf(l.width) ? { width: widthOf(l.width) } : {}), ...(l.dash && DASHES.includes(l.dash) ? { dash: l.dash } : {}) }))
    if (lv.length) o.levels = lv
  }
  return Object.keys(o).length ? (o as Partial<Style>) : null
}

// ── which timeframes show a drawing (TradingView's Visibility tab) ──────────

export const UNITS = ['ticks', 'seconds', 'minutes', 'hours', 'days', 'weeks', 'months', 'ranges'] as const
export type Unit = (typeof UNITS)[number]
export interface VisRule { on: boolean; min: number; max: number }
export type Vis = Partial<Record<Unit, VisRule>>
/** The range each unit's slider spans; ticks and ranges have none (checkbox only). */
export const UNIT_RANGE: Record<Unit, [number, number] | null> = {
  ticks: null, seconds: [1, 59], minutes: [1, 59], hours: [1, 24], days: [1, 366], weeks: [1, 52], months: [1, 12], ranges: null,
}
export const ruleOf = (vis: Vis | undefined, u: Unit): VisRule => {
  const r = UNIT_RANGE[u] ?? [0, 0]
  return vis?.[u] ?? { on: true, min: r[0], max: r[1] }
}

export function cleanVis(raw: unknown): Vis | null {
  if (!isObj(raw)) return null
  const out: Vis = {}
  for (const u of UNITS) {
    const x = raw[u]
    if (!isObj(x) || !isBool(x.on)) continue
    const r = UNIT_RANGE[u]
    if (!r) { out[u] = { on: x.on, min: 0, max: 0 }; continue }
    const clamp = (v: unknown, d: number) => (isFin(v) ? Math.max(r[0], Math.min(r[1], Math.round(v))) : d)
    const a = clamp(x.min, r[0]), b = clamp(x.max, r[1])
    out[u] = { on: x.on, min: Math.min(a, b), max: Math.max(a, b) }
  }
  return Object.keys(out).length ? out : null
}

/** "15m" -> minutes 15, "4h" -> hours 4, "1d" -> days 1, "1w" -> weeks 1; null for anything else. */
export function tfUnit(tf: string): { unit: Unit; n: number } | null {
  const m = /^(\d+)([smhdwM])$/.exec(tf.trim()) ?? /^(\d+)([DW])$/.exec(tf.trim())
  if (!m) return null
  const unit: Record<string, Unit> = { s: 'seconds', m: 'minutes', h: 'hours', d: 'days', D: 'days', w: 'weeks', W: 'weeks', M: 'months' }
  return { unit: unit[m[2]], n: Number(m[1]) }
}

/** Is a drawing shown on this chart timeframe? A timeframe we can't read is never filtered. */
export function shownOn(vis: Vis | undefined | null, tf: string): boolean {
  const u = tfUnit(tf)
  if (!vis || !u) return true
  const r = vis[u.unit]
  if (!r) return true
  return r.on && u.n >= r.min && u.n <= r.max
}

// ── geometry for painting and hit testing, in pane pixels ───────────────────

export interface P { x: number; y: number }
/** The segment a->b run on past the pane edges on the sides asked for (left = the smaller x). Vertical lines stay. */
export function extendSeg(a: P, b: P, ext: Extend, W: number): [P, P] {
  const dx = b.x - a.x
  if (ext === 'none' || Math.abs(dx) < 1e-6) return [a, b]
  const at = (x: number): P => ({ x, y: a.y + ((b.y - a.y) / dx) * (x - a.x) })
  const [l, r] = dx > 0 ? [a, b] : [b, a]
  return [ext === 'left' || ext === 'both' ? at(-50) : l, ext === 'right' || ext === 'both' ? at(W + 50) : r]
}
/** The two back corners of an arrowhead at `tip`, pointing away from `from`. */
export function arrowHead(from: P, tip: P, size: number): [P, P] {
  const ang = Math.atan2(tip.y - from.y, tip.x - from.x)
  return [
    { x: tip.x - size * Math.cos(ang - 0.45), y: tip.y - size * Math.sin(ang - 0.45) },
    { x: tip.x - size * Math.cos(ang + 0.45), y: tip.y - size * Math.sin(ang + 0.45) },
  ]
}
export function segDist(p: P, a: P, b: P): number {
  const dx = b.x - a.x, dy = b.y - a.y, len = dx * dx + dy * dy
  const t = len ? Math.max(0, Math.min(1, ((p.x - a.x) * dx + (p.y - a.y) * dy) / len)) : 0
  return Math.hypot(p.x - (a.x + t * dx), p.y - (a.y + t * dy))
}
/** Price of a fib level between the two anchors (level 0 on the second point, 1 on the first; `reverse` swaps). */
export function fibPrice(p1: number, p2: number, coeff: number, log: boolean, reverse: boolean): number {
  const [from, to] = reverse ? [p1, p2] : [p2, p1]
  if (log && from > 0 && to > 0) return Math.exp(Math.log(from) + (Math.log(to) - Math.log(from)) * coeff)
  return from + (to - from) * coeff
}

/** A horizontal line's price-line options (Lightweight Charts), from its style. */
export function hlineOptions(price: number, st: Style, selected: boolean, dark: string, light: string) {
  return {
    price, color: st.color, lineWidth: Math.min(4, st.width + (selected ? 1 : 0)) as LineWidth,
    lineStyle: (st.dash === 'solid' ? 0 : st.dash === 'dotted' ? 1 : 2) as LineStyle,
    axisLabelVisible: st.prices, axisLabelColor: withAlpha(st.color, 1), axisLabelTextColor: inkOn(withAlpha(st.color, 1), dark, light),
  }
}

// ── saved drawings ───────────────────────────────────────────────────────────

const SHAPE_TOOLS: ShapeTool[] = ['rect', 'circle', 'fib', 'channel', 'ray', 'hray', 'brush', 'path', 'elliott5', 'elliottabc', 'text', 'prange', 'emoji',
  'xabcd', 'cypher', 'hs', 'abcd', 'tripattern', 'threedrives', 'elliotttri', 'elliottwxy', 'elliottwxyxz', 'cyclic', 'timecycles', 'sine',
  'trendangle', 'vline', 'crossline', 'regression', 'flatbottom', 'disjoint', 'pitchfork', 'schiff', 'modschiff', 'insidepf',
  'fibext', 'fibchannel', 'fibtimezone', 'fibfan', 'fibtime', 'fibcircles', 'fibspiral', 'fibarcs', 'fibwedge', 'pitchfan',
  'gannbox', 'gannfixed', 'gannsquare', 'gannfan', 'forecast', 'barspattern', 'ghostfeed', 'sector', 'avwap', 'frvp', 'avp', 'daterange', 'dprange',
  'highlighter', 'arrowmarker', 'arrow', 'arrowup', 'arrowdown', 'rotrect', 'ellipse', 'polyline', 'triangle', 'arc', 'curve', 'doublecurve',
  'note', 'pricenote', 'pin', 'table', 'callout', 'comment', 'pricelabel', 'signpost', 'flagmark', 'image', 'post', 'idea']
const isAnchor = (a: unknown): a is Anchor => isObj(a) && isFin(a.t) && isFin(a.p)

/** The optional fields, cleaned: anything malformed is dropped, so an old or hand-edited save still loads. */
export function cleanExtras(x: Props): Extras {
  const o: Extras = {}
  const st = cleanStyle(x.style), vis = cleanVis(x.vis)
  if (st) o.style = st
  if (vis) o.vis = vis
  if (isStr(x.text) && x.text) o.text = x.text.slice(0, 2000)
  if (isStr(x.name) && x.name.trim()) o.name = x.name.trim().slice(0, 80)
  if (x.locked === true) o.locked = true
  if (x.hidden === true) o.hidden = true
  if (isImageSrc(x.src)) o.src = x.src
  return o
}

/** The Image tool's picture: a data URL of a raster image, at most IMAGE_MAX characters (it is kept in localStorage,
 * which holds about 5 MB for every drawing on every symbol). */
export const IMAGE_MAX = 400_000
export const isImageSrc = (v: unknown): v is string => isStr(v) && v.length <= IMAGE_MAX && /^data:image\/(png|jpeg|gif|webp);base64,[A-Za-z0-9+/=]+$/.test(v)

/** One saved drawing, or null when it can't be drawn. */
export function cleanDrawing(d: unknown): Drawing | null {
  if (!isObj(d) || !isStr(d.id)) return null
  const extra = cleanExtras(d)
  if (d.kind === 'trend' && isAnchor(d.a) && isAnchor(d.b)) return { id: d.id, kind: 'trend', a: d.a, b: d.b, ...extra }
  if (d.kind === 'hline' && isFin(d.p)) return { id: d.id, kind: 'hline', p: d.p, ...extra }
  if (d.kind === 'shape' && SHAPE_TOOLS.includes(d.shape as ShapeTool) && Array.isArray(d.pts) && d.pts.length > 0 && d.pts.every(isAnchor)) {
    return { id: d.id, kind: 'shape', shape: d.shape as ShapeTool, pts: d.pts, ...extra }
  }
  return null
}

export const styleKey = (d: Drawing): StyleKey => (d.kind === 'shape' ? d.shape : d.kind)
/** The tool's default, then the drawing's own changes. */
export const resolveStyle = (defaults: Record<StyleKey, Style>, d: Drawing): Style => ({ ...defaults[styleKey(d)], ...d.style })

/** What each kind offers in the bar and the dialog. */
const FILLS: StyleKey[] = ['rect', 'circle', 'channel', 'prange', 'xabcd', 'cypher', 'hs', 'tripattern', 'timecycles', 'flatbottom', 'disjoint', 'forecast', 'sector',
  'daterange', 'dprange', 'rotrect', 'ellipse', 'polyline', 'triangle', 'arc', 'curve', 'doublecurve']
const TEXTS: StyleKey[] = ['trend', 'ray', 'hray', 'hline', 'rect', 'text', 'channel', 'arrow', 'arrowup', 'arrowdown']
export const CAPS = (k: StyleKey) => ({
  line: k !== 'text' && k !== 'emoji' && k !== 'image',
  text: TEXTS.includes(k) || isNote(k),
  label: isPattern(k), // the pattern's point labels: colour, size, bold, italic (Elliott labels take the line colour, as in TradingView)
  fill: FILLS.includes(k),
  extend: k === 'trend' || k === 'rect' || k === 'channel' || k === 'fib' || isPitchfork(k) || k === 'regression' || k === 'fibext' || k === 'fibchannel',
  coords: k !== 'brush' && k !== 'highlighter',
})

// ── the favourites bar: which tools it holds (localStorage) ─────────────────

/** Rassam's starred tools in TradingView, in his order (config/tradingview/README.md): the bar's default. */
export const DEFAULT_FAVS = ['rect', 'trend', 'fib', 'brush', 'channel', 'ray', 'path', 'long', 'short', 'elliott5', 'text', 'elliottabc', 'hline', 'circle', 'hray', 'prange']
const OTHER_TOOLS = ['trend', 'hline', 'long', 'short', 'measure', 'range', 'infoline', 'extended']
/** A saved favourites list: known tools only, each once, in order; anything else (not a list) gives the default. */
export function cleanFavs(raw: unknown): string[] {
  if (!Array.isArray(raw)) return [...DEFAULT_FAVS]
  const ok = new Set<string>([...SHAPE_TOOLS, ...OTHER_TOOLS].filter((t) => t !== 'emoji'))
  return [...new Set(raw.filter((t): t is string => isStr(t) && ok.has(t)))]
}
/** Star or unstar a tool: added at the end, or taken out. */
export const toggleFavIn = (list: string[], id: string): string[] => (list.includes(id) ? list.filter((t) => t !== id) : [...list, id])
