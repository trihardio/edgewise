// The drawing tools beyond trend line and horizontal: how many clicks each takes, how it looks (TradingView's defaults, so
// a drawing made here looks like one imported from there), and where the pointer can grab it. A shape is stored as
// anchors (bar time and price); at paint time it becomes the same record the TradingView import uses (see tvdrawings.ts).
import type { TvShape } from '../api'
import type { Anchor, Drawing, ShapeTool } from './drawings'
import { extendSeg, factory, fibPrice, isElliott, isFibLike, isNote, isPattern, isPitchfork, isVolumeProfile, mapTv, STYLE_KEYS, TV_DASH, TV_TOOL, type Style, type StyleKey } from './drawstyle'
import { anchoredVwap, circleThrough, fanPoints, gannPoint, levelList, pitchfork, rayTo, stretchRay, zoneXs, type Bar, type PtFn, type ShapeLike } from './paint'

export interface Px { x: number; y: number }
export type ShapeDrawing = Extract<Drawing, { kind: 'shape' }>

/** Clicks needed to finish a shape; 0 means freehand (brush) or open-ended (path: double-click to finish). */
export const SHAPE_POINTS: Record<ShapeTool, number> = {
  rect: 2, circle: 2, fib: 2, channel: 3, ray: 2, hray: 1, brush: 0, path: 0, elliott5: 6, elliottabc: 4, text: 1, prange: 2, emoji: 1,
  xabcd: 5, cypher: 5, hs: 7, abcd: 4, tripattern: 4, threedrives: 7, elliotttri: 6, elliottwxy: 4, elliottwxyxz: 6, cyclic: 2, timecycles: 2, sine: 2,
  trendangle: 2, vline: 1, crossline: 1, regression: 2, flatbottom: 3, disjoint: 3, pitchfork: 3, schiff: 3, modschiff: 3, insidepf: 3,
  fibext: 3, fibchannel: 3, fibtimezone: 2, fibfan: 2, fibtime: 3, fibcircles: 2, fibspiral: 2, fibarcs: 2, fibwedge: 3, pitchfan: 3,
  gannbox: 2, gannfixed: 2, gannsquare: 2, gannfan: 2, forecast: 2, barspattern: 2, ghostfeed: 0, sector: 3, avwap: 1, frvp: 2, avp: 1,
  daterange: 2, dprange: 2, highlighter: 0, arrowmarker: 2, arrow: 2, arrowup: 1, arrowdown: 1,
  rotrect: 3, ellipse: 3, polyline: 0, triangle: 3, arc: 3, curve: 3, doublecurve: 4,
  note: 1, pricenote: 2, pin: 1, table: 1, callout: 2, comment: 1, pricelabel: 1, signpost: 1, flagmark: 1, image: 2, post: 1, idea: 1,
}
/** Freehand tools: hold and draw. */
export const FREEHAND: ShapeTool[] = ['brush', 'highlighter']
/** Open-ended tools: click each point, double-click to finish. */
export const OPEN: ShapeTool[] = ['path', 'polyline', 'ghostfeed']
export const isShapeTool = (t: string): t is ShapeTool => t in SHAPE_POINTS

export const SHAPE_LABEL: Record<ShapeTool, string> = {
  rect: 'Rectangle', circle: 'Circle', fib: 'Fib retracement', channel: 'Parallel channel', ray: 'Ray', hray: 'Horizontal ray',
  brush: 'Brush', path: 'Path (double-click to finish)', elliott5: 'Elliott impulse wave (12345)', elliottabc: 'Elliott correction wave (ABC)',
  text: 'Text', prange: 'Price range', emoji: 'Icon',
  xabcd: 'XABCD pattern', cypher: 'Cypher pattern', hs: 'Head and shoulders', abcd: 'ABCD pattern', tripattern: 'Triangle pattern',
  threedrives: 'Three drives pattern', elliotttri: 'Elliott triangle wave (ABCDE)', elliottwxy: 'Elliott double combo wave (WXY)',
  elliottwxyxz: 'Elliott triple combo wave (WXYXZ)', cyclic: 'Cyclic lines', timecycles: 'Time cycles', sine: 'Sine line',
  trendangle: 'Trend angle', vline: 'Vertical line', crossline: 'Cross line', regression: 'Regression trend', flatbottom: 'Flat top/bottom',
  disjoint: 'Disjoint channel', pitchfork: 'Pitchfork', schiff: 'Schiff pitchfork', modschiff: 'Modified Schiff pitchfork', insidepf: 'Inside pitchfork',
  fibext: 'Trend-based fib extension', fibchannel: 'Fib channel', fibtimezone: 'Fib time zone', fibfan: 'Fib speed resistance fan',
  fibtime: 'Trend-based fib time', fibcircles: 'Fib circles', fibspiral: 'Fib spiral', fibarcs: 'Fib speed resistance arcs', fibwedge: 'Fib wedge',
  pitchfan: 'Pitchfan', gannbox: 'Gann box', gannfixed: 'Gann square fixed', gannsquare: 'Gann square', gannfan: 'Gann fan',
  forecast: 'Position forecast', barspattern: 'Bars pattern', ghostfeed: 'Ghost feed', sector: 'Sector', avwap: 'Anchored VWAP',
  frvp: 'Fixed range volume profile', avp: 'Anchored volume profile', daterange: 'Date range', dprange: 'Date and price range',
  highlighter: 'Highlighter', arrowmarker: 'Arrow marker', arrow: 'Arrow', arrowup: 'Arrow mark up', arrowdown: 'Arrow mark down',
  rotrect: 'Rotated rectangle', ellipse: 'Ellipse', polyline: 'Polyline', triangle: 'Triangle', arc: 'Arc', curve: 'Curve', doublecurve: 'Double curve',
  note: 'Note', pricenote: 'Price note', pin: 'Pin', table: 'Table', callout: 'Callout', comment: 'Comment', pricelabel: 'Price label',
  signpost: 'Signpost', flagmark: 'Flag mark', image: 'Image', post: 'Post', idea: 'Idea',
}

const MORE = ['fibext', 'fibchannel', 'fibtimezone', 'fibfan', 'fibtime', 'fibcircles', 'fibspiral', 'fibarcs', 'fibwedge', 'pitchfan',
  'gannbox', 'gannfixed', 'gannsquare', 'gannfan', 'forecast', 'barspattern', 'ghostfeed', 'sector', 'avwap', 'frvp', 'avp', 'daterange', 'dprange',
  'highlighter', 'arrowmarker', 'arrow', 'arrowup', 'arrowdown', 'rotrect', 'ellipse', 'polyline', 'triangle', 'arc', 'curve', 'doublecurve',
  'note', 'pricenote', 'pin', 'table', 'callout', 'comment', 'pricelabel', 'signpost', 'flagmark', 'image', 'post', 'idea'] as const satisfies readonly ShapeTool[]
const BLUE = '#2962FF'
const level = (coeff: number, color: string) => ({ coeff, color, visible: true, lineWidth: 1, lineStyle: 0 })
const FIB: [number, string][] = [[0, '#787b86'], [0.236, '#f23645'], [0.382, '#ff9800'], [0.5, '#4caf50'], [0.618, '#089981'], [0.786, '#00bcd4'], [1, '#787b86'], [1.618, '#2962ff']]

const STYLE: Record<ShapeTool, { tool: string; props: Record<string, unknown> }> = {
  rect: { tool: 'LineToolRectangle', props: { color: BLUE, linewidth: 1, fillBackground: true, backgroundColor: 'rgba(41, 98, 255, 0.2)' } },
  circle: { tool: 'LineToolCircle', props: { color: BLUE, linewidth: 1, fillBackground: true, backgroundColor: 'rgba(41, 98, 255, 0.2)' } },
  fib: {
    tool: 'LineToolFibRetracement',
    props: { trendline: { color: '#787b86', visible: true, linewidth: 1, linestyle: 2 }, showText: true, showPrices: true,
      ...Object.fromEntries(FIB.map(([c, col], i) => [`level${i + 1}`, [c, col, true, '']])) },
  },
  channel: { tool: 'LineToolParallelChannel', props: { level1: level(0, BLUE), level2: level(1, BLUE), fillBackground: true, backgroundColor: 'rgba(41, 98, 255, 0.1)' } },
  ray: { tool: 'LineToolRay', props: { linecolor: BLUE, linewidth: 2, extendRight: true } },
  hray: { tool: 'LineToolHorzRay', props: { linecolor: BLUE, linewidth: 2 } },
  brush: { tool: 'LineToolBrush', props: { linecolor: '#ff9800', linewidth: 2 } },
  path: { tool: 'LineToolPath', props: { lineColor: BLUE, lineWidth: 2 } },
  elliott5: { tool: 'LineToolElliottImpulse', props: { color: '#3d85c6', linewidth: 2 } },
  elliottabc: { tool: 'LineToolElliottCorrection', props: { color: '#3d85c6', linewidth: 2 } },
  text: { tool: 'LineToolText', props: { color: '#e6eaf3', fontsize: 14 } },
  prange: { tool: 'LineToolPriceRange', props: { linecolor: BLUE, textcolor: '#e6eaf3', fillBackground: true, backgroundColor: 'rgba(41, 98, 255, 0.15)', linewidth: 1 } },
  emoji: { tool: 'LineToolText', props: { color: '#ffffff', fontsize: 28 } },
  xabcd: { tool: 'LineTool5PointsPattern', props: {} }, cypher: { tool: 'LineToolCypherPattern', props: {} },
  hs: { tool: 'LineToolHeadAndShoulders', props: {} }, abcd: { tool: 'LineToolABCD', props: {} },
  tripattern: { tool: 'LineToolTrianglePattern', props: {} }, threedrives: { tool: 'LineToolThreeDrivers', props: {} },
  elliotttri: { tool: 'LineToolElliottTriangle', props: {} }, elliottwxy: { tool: 'LineToolElliottDoubleCombo', props: {} },
  elliottwxyxz: { tool: 'LineToolElliottTripleCombo', props: {} }, cyclic: { tool: 'LineToolCircleLines', props: {} },
  timecycles: { tool: 'LineToolTimeCycles', props: {} }, sine: { tool: 'LineToolSineLine', props: {} },
  trendangle: { tool: 'LineToolTrendAngle', props: {} }, vline: { tool: 'LineToolVertLine', props: {} }, crossline: { tool: 'LineToolCrossLine', props: {} },
  regression: { tool: 'LineToolRegressionTrend', props: {} }, flatbottom: { tool: 'LineToolFlatBottom', props: {} },
  disjoint: { tool: 'LineToolDisjointAngle', props: {} }, pitchfork: { tool: 'LineToolPitchfork', props: {} },
  schiff: { tool: 'LineToolSchiffPitchfork', props: {} }, modschiff: { tool: 'LineToolSchiffPitchfork2', props: {} },
  insidepf: { tool: 'LineToolInsidePitchfork', props: {} },
  // the rest take their TradingView name from drawstyle.ts TV_TOOL and all their look from the style (toShape)
  ...(Object.fromEntries(MORE.map((k) => [k, { tool: TV_TOOL[k]!, props: {} }])) as Record<(typeof MORE)[number], { tool: string; props: Record<string, unknown> }>),
}

/**
 * A shape as the record paint.ts paints, in its style (drawstyle.ts; callers pass the resolved style, the default is TradingView's factory look).
 * A half-drawn shape is drawn as what it will be once it has enough points; a channel with two points is just its first line.
 * Text on rectangles, rays and channels, the Text tool's text and fib levels are painted by primitive.ts, not here.
 */
export function toShape(d: { shape: ShapeTool; pts: Anchor[]; text?: string; src?: string }, partial = false, st: Style = factory(d.shape)): ShapeLike {
  const base = STYLE[d.shape]
  const tool = partial && d.shape === 'channel' && d.pts.length < 3 ? 'LineToolTrendLine' : base.tool
  const points = d.pts.map((a) => ({ t: a.t, price: a.p }))
  const line = { color: st.color, linecolor: st.color, lineColor: st.color, linewidth: st.width, lineWidth: st.width, linestyle: TV_DASH[st.dash] }
  if (tool === 'LineToolTrendLine') return { tool, points, props: line }
  const props: Record<string, unknown> = { ...base.props, ...line, fillBackground: st.fill, backgroundColor: st.fillColor, textcolor: st.textColor }
  if (d.shape === 'rect' || d.shape === 'channel' || d.shape === 'fib') { props.extendLeft = st.extend === 'left' || st.extend === 'both'; props.extendRight = st.extend === 'right' || st.extend === 'both' }
  if (d.shape === 'channel') {
    st.levels.forEach((l, i) => { props[`level${i + 1}`] = { coeff: l.v, visible: l.on, color: st.color, lineWidth: st.width, lineStyle: TV_DASH[l.dash ?? st.dash] } })
  }
  if (d.shape === 'fib' && points.length >= 2) { // only for hit testing: each level as the plain coefficient its price sits at
    const [p1, p2] = [points[0].price, points[1].price]
    st.levels.forEach((l, i) => {
      const price = fibPrice(p1, p2, l.v, st.log, st.reverse)
      props[`level${i + 1}`] = [p1 === p2 ? l.v : (price - p2) / (p1 - p2), l.color, l.on]
    })
  }
  if (d.shape === 'text' || d.shape === 'emoji') { props.color = st.textColor; props.fontsize = st.fontSize }
  if (isPattern(d.shape)) Object.assign(props, { fontsize: st.fontSize, bold: st.bold, italic: st.italic })
  if (isElliott(d.shape)) Object.assign(props, { degree: st.degree, showWave: st.wave })
  const k = d.shape, alpha = Math.round((1 - st.bgAlpha) * 100), L = st.extend === 'left' || st.extend === 'both', R = st.extend === 'right' || st.extend === 'both'
  const arrays = () => st.levels.forEach((l, i) => { props[`level${i + 1}`] = [l.v, l.color, l.on, TV_DASH[l.dash ?? st.dash], l.width ?? st.width] })
  if (isFibLike(k) && k !== 'fib') { // TradingView's fib record: levels as arrays, the trend line, labels
    arrays()
    Object.assign(props, {
      trendline: { visible: st.trend, color: st.trendColor, linewidth: st.trendWidth, linestyle: TV_DASH[st.trendDash] }, levelsStyle: { linewidth: st.width, linestyle: TV_DASH[st.dash] },
      showCoeffs: st.levelLabels, showPrices: st.prices, coeffsAsPercents: st.levelMode === 'percents', reverse: st.reverse, fillBackground: st.fill, transparency: alpha,
      extendLinesLeft: L, extendLines: R, horzLabelsAlign: st.hAlign, labelFontSize: st.fontSize,
    })
  }
  if (k === 'fibfan') {
    st.levels.forEach((l, i) => { props[`hlevel${i + 1}`] = { coeff: l.v, color: l.color, visible: l.on }; props[`vlevel${i + 1}`] = { coeff: l.v, color: l.color, visible: l.on } })
    Object.assign(props, { grid: { visible: true, color: st.midColor, linewidth: st.midWidth, linestyle: 0 }, reverse: st.reverse, fillBackground: st.fill, transparency: alpha })
  }
  if (k.startsWith('gann') || k === 'avwap') { arrays(); Object.assign(props, { fillBackground: st.fill, transparency: alpha, gridColor: st.midColor, showLabels: st.levelLabels }) }
  if (isVolumeProfile(k)) Object.assign(props, { rows: st.rows, valueAreaVolume: st.va, rowWidth: st.rowWidth, upColor: st.upColor, downColor: st.downColor, showPoc: st.prices, fillBackground: st.fill })
  if (k === 'barspattern' || k === 'ghostfeed') props.transparency = alpha
  if (k === 'arrowup' || k === 'arrowdown') Object.assign(props, { arrowColor: st.color, color: st.textColor, showLabel: true })
  if (k === 'arrow' || k === 'curve' || k === 'doublecurve') Object.assign(props, { leftEnd: st.leftEnd === 'arrow' ? 1 : 0, rightEnd: st.rightEnd === 'arrow' ? 1 : 0, horzLabelsAlign: st.hAlign, vertLabelsAlign: st.vAlign, extendLeft: L, extendRight: R })
  if (k === 'ray') props.leftEnd = st.leftEnd === 'arrow' ? 1 : 0 // its other end runs on
  if (isNote(k) || k === 'pricenote' || k === 'pricelabel') Object.assign(props, { markerColor: st.color, fontsize: st.fontSize, bold: st.bold, italic: st.italic })
  if (k === 'arrowup' || k === 'arrowdown' || k === 'arrow' || k === 'arrowmarker') Object.assign(props, { fontsize: st.fontSize, bold: st.bold, italic: st.italic })
  if (k === 'image' && d.src) props.src = d.src
  if (d.text !== undefined && (isNote(k) || k === 'arrow' || k === 'arrowup' || k === 'arrowdown' || k === 'pricenote' || k === 'pricelabel')) props.text = d.text
  if (isPitchfork(d.shape) || k === 'pitchfan') { // TradingView's record: levels as [coeff, colour, visible, linestyle, linewidth], the median on its own
    st.levels.forEach((l, i) => { props[`level${i}`] = [l.v, l.color, l.on, TV_DASH[l.dash ?? 'solid'], l.width ?? 1] })
    Object.assign(props, { median: { visible: true, color: st.midColor, linewidth: st.midWidth, linestyle: TV_DASH[st.midDash] }, transparency: Math.round((1 - st.bgAlpha) * 100), extendLines: st.extend !== 'none' })
  }
  if (d.shape === 'regression') {
    const band = { color: st.color, linewidth: st.width, linestyle: TV_DASH[st.dash] }
    Object.assign(props, {
      inputs: { 'upper diviation': st.devUp, 'lower diviation': st.devLow, 'use upper diviation': st.useUp, 'use lower diviation': st.useLow },
      styles: { upLine: band, downLine: band, baseLine: { color: st.midColor, linewidth: st.midWidth, linestyle: TV_DASH[st.midDash] }, extendLines: st.extend !== 'none', showPearsons: st.pearson, transparency: Math.round((1 - st.bgAlpha) * 100) },
    })
  }
  if (d.shape === 'emoji') props.color = '#FFFFFF'
  if (d.text !== undefined && (d.shape === 'text' || d.shape === 'emoji')) props.text = d.text
  return { tool, points, props }
}

/** The other way: a copied TradingView drawing as one of the trader's own, holding only what differs from the tool's
 * default look. Null for what has no drawing of its own here (the long / short positions), too few points, or
 * a point with no time (one brush stroke in the export). */
export function fromShape(s: TvShape, defaults: Record<StyleKey, Style>): Drawing | null {
  const k = STYLE_KEYS.find((x) => TV_TOOL[x] === s.tool)
  if (!k || k === 'long' || k === 'short') return null
  const pts: Anchor[] = s.points.map((q) => ({ t: q.t, p: q.price })), need = k === 'hline' ? 1 : k === 'trend' ? 2 : SHAPE_POINTS[k] || 2
  if (pts.length < need || !pts.every((a) => Number.isFinite(a.t) && Number.isFinite(a.p))) return null
  const { style, text } = mapTv(k, s.props)
  // a copy's fib is painted with plain price levels (never log), thin solid lines and no background: it must not move or change
  if (k === 'fib') Object.assign(style, { log: false, fill: false, dash: 'solid', width: 1 } satisfies Partial<Style>)
  if (k === 'rect') style.middle = false // nor does a copy show a rectangle's middle line
  const own = Object.fromEntries(Object.entries(style).filter(([f, v]) => JSON.stringify(v) !== JSON.stringify(defaults[k][f as keyof Style]))) as Partial<Style>
  const extra = { ...(Object.keys(own).length ? { style: own } : {}), ...(text ? { text } : {}), ...(s.props.frozen === true ? { locked: true } : {}) }
  const id = `tv:${s.id}`
  if (k === 'trend') return { id, kind: 'trend', a: pts[0], b: pts[1], ...extra }
  if (k === 'hline') return { id, kind: 'hline', p: pts[0].p, ...extra }
  return { id, kind: 'shape', shape: k, pts, ...extra }
}

/** A long or short position copied from TradingView (LineToolRiskRewardLong / Short) as the plan it stands for: entry, stop and
 * first target from its distances in ticks (as paint.ts draws them), and the two times of its box. Null without a tick size,
 * without a stop and a target, or with a box that has no width. It has no drawing of its own: pressing it makes it the plan. */
export function positionOf(s: TvShape, tick: number | null): { side: 'long' | 'short'; entry: number; stop: number; target: number; t: number; end: number } | null {
  const long = s.tool === 'LineToolRiskRewardLong'
  if (!long && s.tool !== 'LineToolRiskRewardShort') return null
  const [a, b] = s.points, stopTicks = s.props.stopLevel, profitTicks = s.props.profitLevel
  if (!tick || !a || !b || typeof stopTicks !== 'number' || typeof profitTicks !== 'number' || !(stopTicks > 0) || !(profitTicks > 0)) return null
  const dir = long ? 1 : -1, entry = a.price, stop = entry - dir * stopTicks * tick, target = entry + dir * profitTicks * tick
  const t = Math.min(a.t, b.t), end = Math.max(a.t, b.t)
  if (![entry, stop, target, t, end].every(Number.isFinite) || end <= t || stop <= 0 || target <= 0) return null
  return { side: long ? 'long' : 'short', entry, stop, target, t, end }
}

// ── hit testing, in pane pixels ──────────────────────────────────────────────

const near = (a: number, b: number, tol: number) => Math.abs(a - b) <= tol
function segDist(p: Px, a: Px, b: Px) {
  const dx = b.x - a.x, dy = b.y - a.y, len = dx * dx + dy * dy
  const t = len ? Math.max(0, Math.min(1, ((p.x - a.x) * dx + (p.y - a.y) * dy) / len)) : 0
  return Math.hypot(p.x - (a.x + t * dx), p.y - (a.y + t * dy))
}
const onPolyline = (p: Px, pts: Px[], tol = 6) => pts.some((q, i) => i > 0 && segDist(p, pts[i - 1], q) <= tol)

/** What part of a shape is under (x, y): "p<i>" for a point's handle, "body" for the shape itself, or null. */
export function shapeHit(shape: ShapeTool, like: ShapeLike, pts: Px[], project: PtFn, x: number, y: number, W: number, bars?: Bar[]): string | null {
  const p = { x, y }
  const handles = handlePoints(shape, pts)
  for (let i = 0; i < handles.length; i++) if (Math.hypot(x - handles[i].x, y - handles[i].y) <= 8) return `p${i}`
  const [a, b] = pts
  switch (shape) {
    case 'ray': {
      if (!a || !b) return null
      const [l, r] = stretchRay(a, b, W)
      return segDist(p, l, r) <= 6 ? 'body' : null
    }
    case 'hray': return a && near(y, a.y, 6) && x >= a.x - 6 ? 'body' : null
    case 'vline': return a && near(x, a.x, 6) ? 'body' : null
    case 'crossline': return a && (near(x, a.x, 6) || near(y, a.y, 6)) ? 'body' : null
    case 'rect': {
      if (!a || !b) return null
      const x0 = like.props.extendLeft === true ? -50 : Math.min(a.x, b.x), x1 = like.props.extendRight === true ? W + 50 : Math.max(a.x, b.x)
      const y0 = Math.min(a.y, b.y), y1 = Math.max(a.y, b.y)
      const inside = x >= x0 - 6 && x <= x1 + 6 && y >= y0 - 6 && y <= y1 + 6
      const inner = x > x0 + 6 && x < x1 - 6 && y > y0 + 6 && y < y1 - 6
      return inside && !inner ? 'body' : null // the border; the fill is left to the chart so dragging inside still pans
    }
    case 'circle': {
      if (!a || !b) return null
      const rx = Math.max(1, Math.abs(b.x - a.x)), ry = Math.max(1, Math.abs(b.y - a.y))
      return Math.abs(Math.hypot((x - a.x) / rx, (y - a.y) / ry) - 1) <= 6 / Math.min(rx, ry) ? 'body' : null
    }
    case 'fib': {
      if (!a || !b) return null
      if (segDist(p, a, b) <= 6) return 'body'
      const x0 = like.props.extendLeft === true ? -50 : Math.min(a.x, b.x) - 4, x1 = like.props.extendRight === true ? W + 50 : Math.max(a.x, b.x) + 4
      if (x < x0 || x > x1) return null
      const [p1, p2] = like.points
      for (const [k, v] of Object.entries(like.props)) {
        if (!/^level\d+$/.test(k) || !Array.isArray(v)) continue
        const ly = project({ t: p1.t, price: p2.price + (p1.price - p2.price) * (v[0] as number) })?.y
        if (ly !== undefined && near(y, ly, 5)) return 'body'
      }
      return null
    }
    case 'channel': {
      const c = pts[2]
      if (!a || !b || !c || b.x === a.x) return null
      const shift = c.y - (a.y + ((b.y - a.y) / (b.x - a.x)) * (c.x - a.x))
      const L = like.props.extendLeft === true, R = like.props.extendRight === true
      const [l, r] = extendSeg(a, b, L && R ? 'both' : L ? 'left' : R ? 'right' : 'none', W)
      return segDist(p, l, r) <= 6 || segDist(p, { x: l.x, y: l.y + shift }, { x: r.x, y: r.y + shift }) <= 6 ? 'body' : null
    }
    case 'prange': {
      if (!a || !b) return null
      const x0 = Math.min(a.x, b.x), x1 = Math.max(a.x, b.x), mid = (x0 + x1) / 2
      if (x >= x0 - 4 && x <= x1 + 4 && (near(y, a.y, 5) || near(y, b.y, 5))) return 'body'
      return near(x, mid, 5) && y >= Math.min(a.y, b.y) - 4 && y <= Math.max(a.y, b.y) + 4 ? 'body' : null
    }
    case 'text':
    case 'emoji': {
      if (!a) return null
      const size = Number(like.props.fontsize) || 14, lines = String(like.props.text ?? '').split('\n')
      const w = shape === 'emoji' ? size * 1.3 : Math.max(size, Math.max(...lines.map((l) => l.length)) * size * 0.62)
      const h = (lines.length - 1) * size * 1.25 // further lines run down from the first
      return x >= a.x - 4 && x <= a.x + w + 4 && y >= a.y - size / 2 - 4 && y <= a.y + h + size / 2 + 4 ? 'body' : null
    }
    default: return moreHit(shape, like, pts, project, p, W, bars) ?? (onPolyline(p, pts) ? 'body' : null) // brush, path, Elliott waves
  }
}

const inBox = (p: Px, x0: number, y0: number, w: number, h: number, pad = 4) => p.x >= x0 - pad && p.x <= x0 + w + pad && p.y >= y0 - pad && p.y <= y0 + h + pad
/** A rough size of a text box as paint.ts draws it (it measures the text; here 0.6 em a character). */
function textSize(like: ShapeLike, fallback: string) {
  const size = Number(like.props.fontsize) || 12, lines = (String(like.props.text ?? '') || fallback).split('\n')
  return { w: Math.max(16, ...lines.map((l) => l.length * size * 0.6)) + 12, h: lines.length * size * 1.3 + 12 }
}
const sample = (f: (t: number) => Px, n = 24) => Array.from({ length: n + 1 }, (_, i) => f(i / n))

/** Hits for the Fibonacci, Gann, forecasting, volume, shape and note tools; null means "try the line through the points". */
function moreHit(shape: ShapeTool, like: ShapeLike, pts: Px[], project: PtFn, p: Px, W: number, bars?: Bar[]): string | null {
  const [a, b, c] = pts
  if (!a) return null
  const pr = like.props, body = (ok: boolean) => (ok ? 'body' : null)
  const rays = (ends: Px[]) => ends.some((q) => segDist(p, a, rayTo(a, q, W)) <= 6)
  const R = b ? Math.hypot(b.x - a.x, b.y - a.y) : 0
  switch (shape) {
    case 'fibtimezone': case 'fibtime': {
      const from = shape === 'fibtime' ? c : a
      if (!b || !from) return null
      return body(zoneXs(from.x, a.x, b.x, levelList(pr).map((l) => l.v)).some((v) => near(p.x, v, 5)) || segDist(p, a, b) <= 6)
    }
    case 'fibfan': return b ? body(rays(levelList(pr, 'hlevel').flatMap((l) => { const f = fanPoints(a, b, l.v, pr.reverse === true); return [f.price, f.time] }))) : null
    case 'gannfan': return b ? body(rays(levelList(pr).map((l) => gannPoint(a, b, l.v)))) : null
    case 'pitchfan': {
      if (!b || !c) return null
      const g = pitchfork(0, a, b, c)
      return body(rays([g.mid, ...levelList(pr).flatMap((l) => [g.left(l.v), g.right(l.v)])]) || segDist(p, b, c) <= 6)
    }
    case 'fibcircles': case 'fibarcs': case 'fibwedge':
      return R ? body(levelList(pr).some((l) => Math.abs(Math.hypot(p.x - a.x, p.y - a.y) - Math.abs(l.v) * R) <= 5) || segDist(p, a, b!) <= 6 || (!!c && segDist(p, a, c) <= 6)) : null
    case 'sector': return R ? body(Math.abs(Math.hypot(p.x - a.x, p.y - a.y) - R) <= 5 || segDist(p, a, b!) <= 6 || (!!c && segDist(p, a, c) <= 6)) : null
    case 'fibchannel': {
      if (!b || !c || b.x === a.x) return null
      const shift = c.y - (a.y + ((b.y - a.y) / (b.x - a.x)) * (c.x - a.x))
      return body(levelList(pr).some((l) => segDist(p, { x: a.x, y: a.y + shift * l.v }, { x: b.x, y: b.y + shift * l.v }) <= 6))
    }
    case 'gannbox': case 'gannsquare': case 'gannfixed': case 'daterange': case 'dprange': case 'image': {
      if (!b) return null
      const x0 = Math.min(a.x, b.x), y0 = Math.min(a.y, b.y), w = Math.abs(b.x - a.x), h = Math.abs(b.y - a.y)
      if (shape === 'image') return body(inBox(p, x0, y0, w, h, 2)) // a picture is grabbed anywhere on it
      return body(inBox(p, x0, y0, w, h, 6) && !inBox(p, x0 + 12, y0 + 12, w - 24, h - 24, 0))
    }
    case 'frvp': return b ? body((near(p.x, a.x, 5) || near(p.x, b.x, 5)) || segDist(p, a, b) <= 6) : null
    case 'avp': return body(near(p.x, a.x, 5))
    case 'avwap': {
      if (!bars?.length) return null
      const t0 = like.points[0].t
      return body(onPolyline(p, anchoredVwap(bars, t0).flatMap((v) => project({ t: v.t, price: v.vwap }) ?? [])))
    }
    case 'rotrect': {
      if (!b || !c) return null
      const len = Math.hypot(b.x - a.x, b.y - a.y) || 1, nx = -(b.y - a.y) / len, ny = (b.x - a.x) / len, d = (c.x - a.x) * nx + (c.y - a.y) * ny
      return body(onPolyline(p, [a, b, { x: b.x + nx * d, y: b.y + ny * d }, { x: a.x + nx * d, y: a.y + ny * d }, a]))
    }
    case 'ellipse': {
      if (!b || !c) return null
      const len = Math.hypot(b.x - a.x, b.y - a.y) || 1, ux = (b.x - a.x) / len, uy = (b.y - a.y) / len, r2 = Math.max(1, Math.abs((c.x - a.x) * -uy + (c.y - a.y) * ux))
      const mx = (a.x + b.x) / 2, my = (a.y + b.y) / 2, u = ((p.x - mx) * ux + (p.y - my) * uy) / (len / 2), v = ((p.x - mx) * -uy + (p.y - my) * ux) / r2
      return body(Math.abs(Math.hypot(u, v) - 1) <= 6 / Math.min(len / 2, r2))
    }
    case 'triangle': case 'polyline': return pts.length > 2 ? body(onPolyline(p, [...pts, a])) : null
    case 'arc': { const circ = b && c ? circleThrough(a, c, b) : null; return circ ? body(Math.abs(Math.hypot(p.x - circ.x, p.y - circ.y) - circ.r) <= 5) : null }
    case 'curve': return b && c ? body(onPolyline(p, sample((t) => ({ x: (1 - t) ** 2 * a.x + 2 * (1 - t) * t * c.x + t * t * b.x, y: (1 - t) ** 2 * a.y + 2 * (1 - t) * t * c.y + t * t * b.y })))) : null
    case 'doublecurve': {
      const d = pts[3]
      if (!b || !c || !d) return null
      const bz = (t: number, k: 'x' | 'y') => (1 - t) ** 3 * a[k] + 3 * (1 - t) ** 2 * t * c[k] + 3 * (1 - t) * t * t * d[k] + t ** 3 * b[k]
      return body(onPolyline(p, sample((t) => ({ x: bz(t, 'x'), y: bz(t, 'y') }))))
    }
    case 'arrowup': return body(p.x >= a.x - 10 && p.x <= a.x + 10 && p.y >= a.y - 2 && p.y <= a.y + 24)
    case 'arrowdown': return body(p.x >= a.x - 10 && p.x <= a.x + 10 && p.y >= a.y - 24 && p.y <= a.y + 2)
    case 'arrowmarker': return b ? body(segDist(p, a, b) <= 9) : null
    case 'note': case 'pin': return body(inBox(p, a.x - 10, a.y - 24, 20, 26, 0))
    case 'flagmark': return body(inBox(p, a.x - 4, a.y - 24, 20 + (String(pr.text ?? '').length * 8), 26, 0))
    case 'comment': { const t = textSize(like, 'Comment'); return body(inBox(p, a.x, a.y - 10 - t.h, t.w, t.h + 10)) }
    case 'pricelabel': { const t = textSize(like, '0000.00'); return body(inBox(p, a.x - 4, a.y - 8 - t.h, t.w, t.h + 8)) }
    case 'signpost': { const t = textSize(like, 'Signpost'); return body(inBox(p, a.x - t.w / 2, a.y - 46 - t.h, t.w, t.h + 46)) }
    case 'table': {
      const rows = (String(pr.text ?? '') || 'Cell | Cell\nCell | Cell').split('\n'), size = Number(pr.fontsize) || 12
      return body(inBox(p, a.x, a.y, Math.max(...rows.map((r) => r.length)) * size * 0.6 + 40, rows.length * (size * 1.3 + 6)))
    }
    case 'post': case 'idea': { const t = textSize(like, 'Write the idea in its settings'); return body(inBox(p, a.x, a.y, Math.max(t.w, 240), t.h + 40)) }
    case 'callout': case 'pricenote': {
      if (!b) return null
      const t = textSize(like, shape === 'callout' ? 'Callout' : '0000.00')
      return body(segDist(p, a, b) <= 6 || inBox(p, Math.min(b.x, b.x + (shape === 'pricenote' && b.x < a.x ? -t.w : 0)), b.y - t.h / 2, t.w, t.h))
    }
  }
  return null
}

/** Points that get a handle when the shape is selected. */
/** Where a shape's handles are drawn and picked up. A channel's third point is wherever the second rail was clicked, so its handle
 * is shown at that rail's right end, under the second point (input.ts drags it straight up and down). */
export function handlePoints(shape: ShapeTool, pts: Px[]): Px[] {
  if (FREEHAND.includes(shape)) return []
  if (shape !== 'channel' || pts.length < 3 || pts[1].x === pts[0].x) return pts
  const [a, b, c] = pts
  return [a, b, { x: b.x, y: b.y + (c.y - (a.y + ((b.y - a.y) / (b.x - a.x)) * (c.x - a.x))) }]
}
