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
}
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
  elliott5: { color: '#3D85C6', textColor: '#3D85C6', fontSize: 12 }, elliottabc: { color: '#3D85C6', textColor: '#3D85C6', fontSize: 12 },
  text: { textColor: '#2962FF', fontSize: 14, hAlign: 'left', vAlign: 'middle' },
  prange: { width: 1, fill: true, textColor: '#FFFFFF', fontSize: 12, stats: 'values' },
  emoji: { fontSize: 28 },
  long: { color: '#787B86', width: 1, textColor: '#FFFFFF', fontSize: 12, prices: true, leverage: 10000 }, // TradingView's own default, display only
  short: { color: '#787B86', width: 1, textColor: '#FFFFFF', fontSize: 12, prices: true },
}
export const STYLE_KEYS = Object.keys(FACTORY) as StyleKey[]
export const factory = (k: StyleKey): Style => ({ ...BASE, ...FACTORY[k] })

/** Our drawing kinds -> TradingView's tool names (templates) and settings keys (lowercase). */
export const TV_TOOL: Record<StyleKey, string | null> = {
  trend: 'LineToolTrendLine', ray: 'LineToolRay', hline: 'LineToolHorzLine', hray: 'LineToolHorzRay', rect: 'LineToolRectangle',
  circle: 'LineToolCircle', fib: 'LineToolFibRetracement', channel: 'LineToolParallelChannel', path: 'LineToolPath', brush: 'LineToolBrush',
  elliott5: 'LineToolElliottImpulse', elliottabc: 'LineToolElliottCorrection', prange: 'LineToolPriceRange', text: 'LineToolText',
  emoji: null, long: 'LineToolRiskRewardLong', short: 'LineToolRiskRewardShort',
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
    const raw = p[`level${i + 1}`]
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
  const line = key === 'text' ? undefined : pick(p, key === 'rect' || key === 'circle' || key.startsWith('elliott') ? ['color', 'linecolor'] : ['linecolor', 'lineColor', 'color'], isColor)
  set(o, 'color', line)
  set(o, 'width', widthOf(pick(p, ['linewidth', 'lineWidth'], isFin)))
  set(o, 'dash', dashOf(pick(p, ['linestyle', 'lineStyle'], isFin)))
  const l = pick(p, key === 'fib' ? ['extendLinesLeft'] : ['extendLeft'], isBool), r = pick(p, key === 'fib' ? ['extendLines'] : ['extendRight'], isBool)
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
  set(o, 'textColor', pick(p, key === 'text' ? ['color'] : key === 'channel' ? ['labelTextColor'] : ['textcolor', 'textColor'], isColor) ?? (key.startsWith('elliott') ? line : undefined))
  set(o, 'fontSize', sizeOf(pick(p, key === 'fib' || key === 'channel' ? ['labelFontSize'] : ['fontsize', 'fontSize'], isFin)))
  set(o, 'bold', pick(p, ['bold', 'labelBold'], isBool))
  set(o, 'italic', pick(p, ['italic', 'labelItalic'], isBool))
  set(o, 'hAlign', hOf(p.horzLabelsAlign ?? p.labelHorzAlign))
  set(o, 'vAlign', vOf(p.vertLabelsAlign ?? p.labelVertAlign))
  if (key === 'fib' || key === 'channel') {
    o.levels = levelsOf(p, base.levels, key === 'fib' ? 24 : 7)
    if (key === 'channel') { // the rails' look is the first visible level's
      const first = o.levels.find((x) => x.on)
      if (first) { o.color = first.color; if (first.width) o.width = first.width; if (first.dash) o.dash = first.dash }
    }
  }
  if (key === 'fib') {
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
const COLORS: (keyof Style)[] = ['color', 'midColor', 'fillColor', 'textColor', 'trendColor', 'stopColor', 'targetColor']
const WIDTHS: (keyof Style)[] = ['width', 'midWidth', 'trendWidth']
const BOOLS: (keyof Style)[] = ['middle', 'prices', 'statsAlways', 'fill', 'bold', 'italic', 'trend', 'reverse', 'levelLabels', 'log', 'textOn', 'compact']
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

const SHAPE_TOOLS: ShapeTool[] = ['rect', 'circle', 'fib', 'channel', 'ray', 'hray', 'brush', 'path', 'elliott5', 'elliottabc', 'text', 'prange', 'emoji']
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
  return o
}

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
export const CAPS = (k: StyleKey) => ({
  line: k !== 'text' && k !== 'emoji',
  text: k === 'trend' || k === 'ray' || k === 'hray' || k === 'hline' || k === 'rect' || k === 'text' || k === 'channel',
  label: k === 'elliott5' || k === 'elliottabc', // wave labels: colour, size, bold, italic
  fill: k === 'rect' || k === 'circle' || k === 'channel' || k === 'prange',
  extend: k === 'trend' || k === 'rect' || k === 'channel' || k === 'fib',
  coords: k !== 'brush',
})
