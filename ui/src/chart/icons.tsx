// Icons lucide does not have: the drawing toolbar's and the OHLC-bars chart type, all currentColor.
// The toolbar set is 28px with a 1px stroke, drawn to match the TradingView left toolbar screenshot (2026-11-23).
import type { ReactNode } from 'react'

const Svg = ({ children }: { children: ReactNode }) => (
  <svg width="20" height="20" viewBox="0 0 20 20" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
    {children}
  </svg>
)
const Svg28 = ({ children }: { children: ReactNode }) => (
  <svg width="28" height="28" viewBox="0 0 28 28" fill="none" stroke="currentColor" strokeWidth="1" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
    {children}
  </svg>
)

export const BarsIcon = () => (
  <Svg><path d="M6 3.5v13M6 7H3.5M6 13h2.5M14 3.5v13M14 6h-2.5M14 12h2.5" /></Svg>
)

// ── drawing toolbar ──
export const CrossIcon = () => <Svg28><path d="M14 4.5v7M14 16.5v7M4.5 14h7M16.5 14h7" /></Svg28>
export const TrendLineIcon = () => (
  <Svg28><path d="M8 20 20 8" /><circle cx="6.5" cy="21.5" r="2" /><circle cx="21.5" cy="6.5" r="2" /></Svg28>
)
export const HLineIcon = () => <Svg28><path d="M4 14h7.5M16.5 14H24" /><circle cx="14" cy="14" r="2.5" /></Svg28>
// four levels, the anchors on the third (right) and fourth (left), like TradingView's
export const FibIcon = () => (
  <Svg28>
    <path d="M4 5.5h20M4 11h20M4 16.5h15.5M8.5 22H24" />
    <circle cx="21.5" cy="16.5" r="2" /><circle cx="6.5" cy="22" r="2" />
  </Svg28>
)
export const PatternsIcon = () => (
  <Svg28>
    <path d="M3.5 7.5q1.5 10 5 10.5M10.5 18Q14 17.5 14 9.5q0 8 3.5 8.5M19.5 18q3.5-.5 5-10.5" />
    <circle cx="8.5" cy="20" r="2" /><circle cx="19.5" cy="20" r="2" />
  </Svg28>
)
// a position: target and stop lines with their handles on the left, the side's letter between them
const Letter = ({ x, y, size = 8, children }: { x: number; y: number; size?: number; children: string }) => (
  <text x={x} y={y} fontSize={size} fontWeight="600" textAnchor="middle" stroke="none" fill="currentColor">{children}</text>
)
export const LongIcon = () => (
  <Svg28>
    <path d="M8.5 6.5H24M8.5 21.5H24" />
    <circle cx="6.5" cy="6.5" r="2" /><circle cx="6.5" cy="21.5" r="2" />
    <Letter x={16} y={17}>L</Letter>
  </Svg28>
)
export const ShortIcon = () => (
  <Svg28>
    <path d="M8.5 6.5H24M8.5 21.5H24" />
    <circle cx="6.5" cy="6.5" r="2" /><circle cx="6.5" cy="21.5" r="2" />
    <Letter x={16} y={17}>S</Letter>
  </Svg28>
)
export const ShapesIcon = () => (
  <Svg28>
    <path d="M8.5 6.5h11M8.5 21.5h11M6.5 8.5v11M21.5 8.5v11" />
    <circle cx="6.5" cy="6.5" r="2" /><circle cx="21.5" cy="6.5" r="2" /><circle cx="6.5" cy="21.5" r="2" /><circle cx="21.5" cy="21.5" r="2" />
  </Svg28>
)
export const TextIcon = () => <Svg28><path d="M7.5 9.5v-3h13v3M14 6.5v16M11.5 22.5h5" /></Svg28>
export const EmojiIcon = () => (
  <Svg28>
    <circle cx="14" cy="14" r="9.5" /><path d="M10 16.5q4 3.5 8 0" />
    <circle cx="10.75" cy="11.75" r=".75" fill="currentColor" /><circle cx="17.25" cy="11.75" r=".75" fill="currentColor" />
  </Svg28>
)
export const SparkIcon = () => (
  <Svg28>
    <path d="M5.5 5v18M22.5 5v18" />
    <path d="M14 8.5q.6 4.9 5.5 5.5-4.9.6-5.5 5.5-.6-4.9-5.5-5.5 4.9-.6 5.5-5.5z" />
  </Svg28>
)
export const RulerIcon = () => (
  <Svg28>
    <path d="m4.5 19 14.5-14.5 4.5 4.5L9 23.5z" />
    <path d="m8 15.5 2 2M10.5 13l1.5 1.5M13 10.5l2 2M15.5 8l1.5 1.5" />
  </Svg28>
)
export const ZoomInIcon = () => (
  <Svg28><circle cx="12.5" cy="12.5" r="7" /><path d="M12.5 9.5v6M9.5 12.5h6M17.5 17.5l5.5 5.5" /></Svg28>
)
export const MagnetIcon = () => (
  <Svg28>
    <path d="M7.5 23V13a6.5 6.5 0 0 1 13 0v10h-4V13a2.5 2.5 0 0 0-5 0v10z" />
    <path d="M7.5 19.5h4M16.5 19.5h4" />
  </Svg28>
)
/** TradingView's strong magnet: the magnet with two sparks under its poles. */
export const StrongMagnetIcon = () => (
  <Svg28>
    <path d="M7.5 19V9a6.5 6.5 0 0 1 13 0v10h-4V9a2.5 2.5 0 0 0-5 0v10z" />
    <path d="M7.5 15.5h4M16.5 15.5h4M10 21l-1 1.5h2l-1 1.5M18 21l-1 1.5h2l-1 1.5" />
  </Svg28>
)
export const StayIcon = () => (
  <Svg28>
    <path d="m17.5 5 3.5 3.5-10.5 10.5-4.5 1 1-4.5zM15.5 7l3.5 3.5" />
    <rect x="17.5" y="19.5" width="7" height="5" rx="1" /><path d="M19 19.5V18a2 2 0 0 1 4-.5" />
  </Svg28>
)
/** Open when the drawings can be moved, shut when they are locked. */
export const LockIcon = ({ shut }: { shut: boolean }) => (
  <Svg28>
    <rect x="8.5" y="13.5" width="11" height="9" rx="1.5" /><path d="M14 17v2" />
    <path d={shut ? 'M10.5 13.5V10a3.5 3.5 0 0 1 7 0v3.5' : 'M10.5 13.5V9.5a3.5 3.5 0 0 1 7 0v.5'} />
  </Svg28>
)
/** Struck through while the drawings are hidden. */
export const HideIcon = ({ off }: { off: boolean }) => (
  <Svg28>
    <path d="M3.5 13.5S7.5 7.5 14 7.5s10.5 6 10.5 6S20.5 19.5 14 19.5 3.5 13.5 3.5 13.5z" /><circle cx="14" cy="13.5" r="3" />
    <path d="m17.5 24 .75-2.25 4-4 1.5 1.5-4 4z" />
    {off && <path d="M5 23 23 5" />}
  </Svg28>
)
export const TrashIcon = () => (
  <Svg28><path d="M5.5 8.5h17M11 8.5v-2.5h6v2.5M8 8.5l1 15h10l1-15" /></Svg28>
)
export const FlyoutIcon = () => (
  <svg width="6" height="8" viewBox="0 0 6 8" fill="none" stroke="currentColor" strokeWidth="1" aria-hidden="true"><path d="m1.5 1 3 3-3 3" /></svg>
)

// ── the starred tools (Rassam's TradingView favourites) ──
const Dot = ({ x, y }: { x: number; y: number }) => <circle cx={x} cy={y} r="2" />
export const RectIcon = () => (
  <Svg28><path d="M8.5 6.5h11M8.5 21.5h11M6.5 8.5v11M21.5 8.5v11" /><Dot x={6.5} y={6.5} /><Dot x={21.5} y={6.5} /><Dot x={6.5} y={21.5} /><Dot x={21.5} y={21.5} /></Svg28>
)
export const CircleIcon = () => (
  <Svg28><circle cx="14" cy="14" r="8.5" /><circle cx="14" cy="14" r="0.8" /><Dot x={22.5} y={14} /></Svg28>
)
// a paint brush: the bristle tuft at the bottom left, the handle ending in a hook (TradingView's, not a pencil)
export const BrushIcon = () => (
  <Svg28>
    {/* TradingView's brush (its toolbar SVG, 2026-11-27): a teardrop tuft from the bottom left, a hooked handle top right */}
    <path d="M2.5 22.5c1.9-1.9 4.1-4.6 5.2-7.6 1.1-3.2 5.3-4.1 7.9-1.1 2.9 3.4-.1 8.7-4.9 8.7z" />
    <path d="M18.5 6.4l-1.4 1.3c-.8.8-.8 2 0 2.8l1.9 1.9c.8.8 2 .8 2.8 0l5.6-5.9" />
  </Svg28>
)
// parallel channel, TradingView's geometry: one rail between two anchors, the other broken by the width anchor
export const ChannelIcon = () => (
  <Svg28><path d="M8 18 18 8M12 25l5-5M20 17l5-5" /><Dot x={6.5} y={19.5} /><Dot x={19.5} y={6.5} /><Dot x={18.5} y={18.5} /></Svg28>
)
export const RayIcon = () => (
  <Svg28><path d="m8.5 19.5 4-4M16 12l8-7.5" /><Dot x={6.5} y={21.5} /><Dot x={14.25} y={13.75} /></Svg28>
)
export const HRayIcon = () => (
  <Svg28><path d="M11.5 14H24" /><Dot x={9.5} y={14} /></Svg28>
)
export const PathIcon = () => (
  <Svg28><path d="M4.5 19.5 10 12.5l5.5 5 8-9" /><path d="m19 8.5 4.5-.5-.5 4.5" /></Svg28>
)
// Elliott waves, TradingView's geometry: a zigzag through four anchors, the wave labels above the 2nd and 4th
const ZIGZAG = <><path d="M5 18 9 14M12 14l4 4M19 18l4-4" /><Dot x={3.5} y={19.5} /><Dot x={10.5} y={12.5} /><Dot x={17.5} y={19.5} /><Dot x={24.5} y={12.5} /></>
export const Elliott5Icon = () => (
  <Svg28>{ZIGZAG}<Letter x={10.5} y={7.5} size={7.5}>1</Letter><Letter x={24.5} y={7.5} size={7.5}>5</Letter></Svg28>
)
export const ElliottABCIcon = () => (
  <Svg28>{ZIGZAG}<Letter x={10.5} y={7.5} size={7.5}>A</Letter><Letter x={24.5} y={7.5} size={7.5}>C</Letter></Svg28>
)
export const PriceRangeIcon = () => (
  <Svg28><path d="M6 5.5h13.5M8.5 22.5H22M14 21V8M11 11l3-3.5 3 3.5" /><Dot x={21.5} y={5.5} /><Dot x={6.5} y={22.5} /></Svg28>
)

// ── TradingView's patterns flyout: chart patterns, the other Elliott waves, cycles ──
type XY = [number, number]
const cut = (p: XY, q: XY, k: number) => { // the segment p-q, stopped k px short of both ends (the anchor circles)
  const len = Math.hypot(q[0] - p[0], q[1] - p[1]) || 1, ux = (q[0] - p[0]) / len, uy = (q[1] - p[1]) / len
  return `M${+(p[0] + ux * k).toFixed(2)} ${+(p[1] + uy * k).toFixed(2)}L${+(q[0] - ux * k).toFixed(2)} ${+(q[1] - uy * k).toFixed(2)}`
}
/** Legs through anchors, TradingView's way: each leg stops at the small circle on each anchor. */
const Legs = ({ pts, r = 1.5 }: { pts: XY[]; r?: number }) => (
  <>
    <path d={pts.slice(1).map((q, i) => cut(pts[i], q, r + 0.5)).join('')} />
    {pts.map(([x, y], i) => <circle key={i} cx={x} cy={y} r={r} />)}
  </>
)
const Dashed = ({ d }: { d: string }) => <path d={d} strokeDasharray="1.5 2" />
const Tint = ({ d }: { d: string }) => <path d={d} fill="currentColor" fillOpacity=".18" stroke="none" />

export const XabcdIcon = () => (
  <Svg28><Tint d="M4 21 9 7l5 10zM14 17l5-8 5 13z" /><Dashed d="M5.5 20.4 12.5 17.5M15.5 17.4l7 4" /><Legs pts={[[4, 21], [9, 7], [14, 17], [19, 9], [24, 22]]} /></Svg28>
)
export const CypherIcon = () => (
  <Svg28><Tint d="M4 21 9 10l4 7zM13 17l6-12 5 13z" /><Dashed d="M5.5 20.4l6-3.4M14.5 17.2l8 .8" /><Legs pts={[[4, 21], [9, 10], [13, 17], [19, 5], [24, 18]]} /></Svg28>
)
export const HeadShouldersIcon = () => (
  <Svg28><Tint d="M5.5 17 8 10l3 7zM11 17l3-12 3 12zM17 17l3-7 2.5 7z" /><Dashed d="M3 17h22" /><Legs pts={[[3, 21], [8, 10], [11, 17], [14, 5], [17, 17], [20, 10], [25, 21]]} r={1.25} /></Svg28>
)
export const AbcdIcon = () => (
  <Svg28><Dashed d="M6.5 19.5 15.5 16.5M12.5 8.5l9-3" /><Legs pts={[[5, 20], [11, 8], [17, 16], [23, 5]]} /></Svg28>
)
export const TrianglePatternIcon = () => (
  <Svg28><Tint d="M4 6 25 13.5 4 22z" /><path d="M4 6 25 13.5 4 22" /><Legs pts={[[4, 6], [9, 20], [15, 9.5], [20, 15.5]]} /></Svg28>
)
export const ThreeDrivesIcon = () => (
  <Svg28><Legs pts={[[3, 23], [6.5, 16], [9.5, 20], [13.5, 11], [16.5, 15], [20.5, 5], [24.5, 11]]} r={1.25} /></Svg28>
)
const W6: XY[] = [[3.5, 6], [8, 21], [12, 9], [16, 18], [20, 11.5], [24.5, 16]]
export const ElliottTriangleIcon = () => <Svg28><Legs pts={W6} r={1.25} /></Svg28>
export const ElliottDoubleIcon = () => (
  <Svg28><Legs pts={[[4, 6], [11, 18], [17, 11], [24, 23]]} /><Letter x={11} y={25.5} size={7}>W</Letter><Letter x={17} y={7.5} size={7}>X</Letter></Svg28>
)
export const ElliottTripleIcon = () => (
  <Svg28><Legs pts={[[3.5, 5], [8, 16], [12, 10], [16, 20], [20, 14], [24.5, 24]]} r={1.25} /><Letter x={8} y={23} size={6.5}>W</Letter><Letter x={20} y={9.5} size={6.5}>Z</Letter></Svg28>
)
export const CyclicLinesIcon = () => (
  <Svg28><path d="M4.5 4v8M4.5 16v8M11 4v8M11 16v8M17.5 4v20M24 4v20" /><circle cx="4.5" cy="14" r="1.5" /><circle cx="11" cy="14" r="1.5" /></Svg28>
)
export const TimeCyclesIcon = () => (
  <Svg28><path d="M3 20a5 6 0 0 1 10 0M15 20a5 6 0 0 1 10 0" /><path d="M2.5 20h23" strokeDasharray="1.5 2" /><circle cx="3" cy="20" r="1.5" /><circle cx="13" cy="20" r="1.5" /></Svg28>
)
export const SineLineIcon = () => (
  <Svg28><path d="M2.5 14C4 9 6 6.5 8 6.5s4 3.5 6 7.5 4 7.5 6 7.5 4-2.5 5.5-7.5" /><circle cx="8" cy="6.5" r="1.5" /><circle cx="20" cy="21.5" r="1.5" /></Svg28>
)
/** TradingView's favourites star (outline), at the foot of the left toolbar. */
export const StarIcon = () => <Svg28><path d="m14 5 2.7 5.6 6.1.8-4.5 4.2 1.1 6.1L14 18.8l-5.4 2.9 1.1-6.1-4.5-4.2 6.1-.8z" /></Svg28>

// ── TradingView's lines flyout: the lines, channels and pitchforks it adds to trend line, ray, horizontals and channel ──
export const InfoLineIcon = () => (
  <Svg28><path d="M7.5 21 16 12.5" /><circle cx="6" cy="22.5" r="2" /><circle cx="17.5" cy="11" r="2" /><rect x="15.5" y="15.5" width="9" height="6" rx="1" /><path d="M17.5 18.5h5" /></Svg28>
)
export const ExtendedLineIcon = () => <Svg28><path d="M3 25 8.5 19.5M11.5 16.5l5-5M19.5 8.5 25 3" /><circle cx="10" cy="18" r="2" /><circle cx="18" cy="10" r="2" /></Svg28>
export const TrendAngleIcon = () => (
  <Svg28><path d="M7.5 20.5 20 8M8 22h16" /><path d="M14.5 22a8 8 0 0 0-2.2-5.6" /><circle cx="6" cy="22" r="2" /><circle cx="21.5" cy="6.5" r="2" /></Svg28>
)
export const VLineIcon = () => <Svg28><path d="M14 4v7.5M14 16.5V24" /><circle cx="14" cy="14" r="2.5" /></Svg28>
export const CrossLineIcon = () => <Svg28><path d="M14 4v7.5M14 16.5V24M4 14h7.5M16.5 14H24" /><circle cx="14" cy="14" r="2.5" /></Svg28>
export const RegressionIcon = () => (
  <Svg28><path d="M4 15 24 7M4 21l20-8" strokeDasharray="1.5 2" /><path d="M7.5 16.6 20.5 11.4" /><circle cx="5.5" cy="17.5" r="2" /><circle cx="22.5" cy="10.5" r="2" /></Svg28>
)
export const FlatBottomIcon = () => <Svg28><path d="M8 17.5 18 7.5M4 22h20" /><circle cx="6.5" cy="19" r="2" /><circle cx="19.5" cy="6" r="2" /><circle cx="21" cy="22" r="2" fill="none" /></Svg28>
export const DisjointIcon = () => <Svg28><path d="M7.5 9.5 22 4M7.5 18.5 22 24" /><circle cx="6" cy="10" r="2" /><circle cx="6" cy="18" r="2" /><path d="M22 4v20" strokeDasharray="1.5 2" /></Svg28>
const fork = (start: XY) => (
  <>
    <path d={`${cut(start, [14, 14], 2.5)}M14 14 25 14M10.5 7.5 25 7.5M10.5 20.5 25 20.5M10.5 9v10`} />
    <circle cx={start[0]} cy={start[1]} r="2" /><circle cx="10.5" cy="7" r="1.5" /><circle cx="10.5" cy="21" r="1.5" />
  </>
)
export const PitchforkIcon = () => <Svg28>{fork([3.5, 14])}</Svg28>
export const SchiffIcon = () => <Svg28>{fork([3.5, 20])}<path d="M3.5 22v3" strokeDasharray="1.5 2" /></Svg28>
export const ModSchiffIcon = () => <Svg28>{fork([6.5, 19])}</Svg28>
export const InsidePitchforkIcon = () => <Svg28>{fork([7.5, 14])}<path d="M3 14h2" /></Svg28>

// ── TradingView's Fibonacci, Gann, forecasting, volume, measurer, brush, arrow, shape, note and content tools ──
// 28px, 1px stroke, anchors as r=2 circles (Dot), drawn after TradingView's icons by eye (2026-11-27)
export const FibExtIcon = () => <Svg28><path d="M4 6h20M4 10.5h20M4 15h20" /><path d="M7.5 22.5 12 18l4.5 3.5" strokeDasharray="2 2" /><Dot x={6} y={24} /><Dot x={13.5} y={16.5} /><Dot x={18} y={23} /></Svg28>
export const FibChannelIcon = () => <Svg28><path d="M4 13 20 5M4 18.5 24 8.5M8 22 24 14" /><Dot x={4.5} y={23.5} /><Dot x={22} y={4} /></Svg28>
export const FibTimeZoneIcon = () => <Svg28><path d="M5 4v20M8 4v20M11 4v20M15 4v20M21 4v20" /></Svg28>
export const FibFanIcon = () => <Svg28><path d="M6 22 24 5M6 22l18-7M6 22h18M6 22 13 4M6 22V4" /><Dot x={6} y={22} /></Svg28>
export const FibTimeIcon = () => <Svg28><path d="M12 4v20M17 4v20M24 4v20" /><path d="M4 20 8 10l4 6" strokeDasharray="2 2" /><Dot x={4} y={21} /><Dot x={8} y={9} /></Svg28>
export const FibCirclesIcon = () => <Svg28><circle cx="14" cy="14" r="3" /><circle cx="14" cy="14" r="6.5" /><circle cx="14" cy="14" r="10" /></Svg28>
export const FibSpiralIcon = () => <Svg28><path d="M14 14c1.5 0 2 1.5 1 2.5s-3.5.5-4-1.5 1-5 4-5 6 3 5 6.5-5 6-9 5-6.5-5-6-9.5S9.5 4 15 4s10 4.5 10 10" /></Svg28>
export const FibArcsIcon = () => <Svg28><path d="M10 22a4 4 0 0 1 8 0M6 22a8 8 0 0 1 16 0M2.5 22a11.5 11.5 0 0 1 23 0" /><Dot x={14} y={22} /></Svg28>
export const FibWedgeIcon = () => <Svg28><path d="M5 22 23 6M5 22h19" /><path d="M11 22a6 6 0 0 0-1.5-4M17 22a12 12 0 0 0-3-8" /><Dot x={5} y={22} /></Svg28>
export const PitchfanIcon = () => <Svg28><path d="M5 23 23 4M5 23 24 10M5 23l19 1M5 23 18 3" /><path d="M18 3l6 21" /><Dot x={5} y={23} /></Svg28>
export const GannBoxIcon = () => <Svg28><rect x="4" y="5" width="20" height="18" /><path d="M4 11h20M4 17h20M10.5 5v18M17.5 5v18" /></Svg28>
export const GannFixedIcon = () => <Svg28><rect x="5" y="5" width="18" height="18" /><path d="M5 23 23 5M5 13a10 10 0 0 1 10 10" /></Svg28>
export const GannSquareIcon = () => <Svg28><rect x="5" y="5" width="18" height="18" /><path d="M5 23 23 5M5 5l18 18M14 5v18M5 14h18" /></Svg28>
export const GannFanIcon = () => <Svg28><path d="M5 23 24 4M5 23l19-9M5 23l19-3M5 23 14 4M5 23l3-19" /><Dot x={5} y={23} /></Svg28>
export const ForecastIcon = () => <Svg28><path d="M6 21 18 10" /><path d="m14 10 4 0 0 4" /><rect x="18" y="5" width="7" height="5" rx="1" /><Dot x={5} y={22} /></Svg28>
export const BarsPatternIcon = () => <Svg28><path d="M6 8v12M10 6v10M14 10v12" /><rect x="5" y="11" width="2" height="5" /><rect x="9" y="8" width="2" height="5" /><rect x="13" y="13" width="2" height="6" /><path d="M18 8v12M22 6v10" strokeDasharray="2 2" /></Svg28>
export const GhostFeedIcon = () => <Svg28><path d="M5 20l5-8 5 4 8-10" /><path d="M8 13v8M13 11v9M18 9v8M22 5v9" strokeDasharray="2 2" /></Svg28>
export const SectorIcon = () => <Svg28><path d="M6 22 22 22A16 16 0 0 0 17.5 10.7Z" /><Dot x={6} y={22} /></Svg28>
export const AvwapIcon = () => <Svg28><path d="M5 20c4-1 5-8 9-8s5 5 9 3" /><path d="M5 15c4-1 5-8 9-8s5 5 9 3M5 25c4-1 5-8 9-8s5 5 9 3" strokeDasharray="2 2" /><Dot x={5} y={20} /></Svg28>
export const FrvpIcon = () => <Svg28><path d="M4 4v20M24 4v20" /><path d="M4 7h7M4 11h12M4 15h16M4 19h9M4 23h5" /></Svg28>
export const AvpIcon = () => <Svg28><path d="M6 4v20" /><path d="M6 8h8M6 12h13M6 16h17M6 20h10" /><Dot x={6} y={24} /></Svg28>
export const DateRangeIcon = () => <Svg28><path d="M5 5v18M23 5v18M7 14h14M18 11l3 3-3 3" /></Svg28>
export const DatePriceRangeIcon = () => <Svg28><rect x="5" y="5" width="18" height="18" /><path d="M7 14h14M18 11l3 3-3 3M14 21V7M11 10l3-3 3 3" /></Svg28>
export const HighlighterIcon = () => <Svg28><path d="m17 4 7 7-10 10H7v-7z" /><path d="M7 21 4 24M13 8l7 7" /></Svg28>
export const ArrowMarkerIcon = () => <Svg28><path d="M4 18 15 9l-1.5-2.5L24 5l-2 10.5L19.5 13 8.5 22z" /></Svg28>
export const ArrowIcon = () => <Svg28><path d="M6 22 22 6M14 6h8v8" /></Svg28>
export const ArrowUpIcon = () => <Svg28><path d="M14 5 21 13h-4v10h-6V13H7z" /></Svg28>
export const ArrowDownIcon = () => <Svg28><path d="M14 23 21 15h-4V5h-6v10H7z" /></Svg28>
export const RotRectIcon = () => <Svg28><path d="M13 3 25 13 15 25 3 15z" /><Dot x={13} y={3} /><Dot x={25} y={13} /></Svg28>
export const EllipseIcon = () => <Svg28><ellipse cx="14" cy="14" rx="10.5" ry="6.5" /></Svg28>
export const PolylineIcon = () => <Svg28><path d="M4 18 10 5l8 6 6-4-3 15H8z" /></Svg28>
export const TriangleIcon = () => <Svg28><path d="M14 4 25 23H3z" /></Svg28>
export const ArcIcon = () => <Svg28><path d="M4 21C6 10 22 10 24 21" /><Dot x={4} y={21} /><Dot x={24} y={21} /></Svg28>
export const CurveIcon = () => <Svg28><path d="M4 22Q10 2 24 18" /><Dot x={4} y={22} /><Dot x={24} y={18} /></Svg28>
export const DoubleCurveIcon = () => <Svg28><path d="M4 20C8 2 18 26 24 8" /><Dot x={4} y={20} /><Dot x={24} y={8} /></Svg28>
export const NoteIcon = () => <Svg28><path d="M5 5h14l4 4v14H5z" /><path d="M19 5v4h4M9 12h10M9 16h10M9 20h6" /></Svg28>
export const PriceNoteIcon = () => <Svg28><path d="m7 21 7-7" /><rect x="14" y="6" width="11" height="8" rx="1.5" /><Dot x={6} y={22} /></Svg28>
export const PinIcon = () => <Svg28><path d="M14 25s-7-7.5-7-13a7 7 0 0 1 14 0c0 5.5-7 13-7 13z" /><circle cx="14" cy="12" r="2.5" /></Svg28>
export const TableIcon = () => <Svg28><rect x="4" y="6" width="20" height="16" rx="1" /><path d="M4 11.5h20M4 16.8h20M11 6v16M17.5 6v16" /></Svg28>
export const CalloutIcon = () => <Svg28><rect x="9" y="4" width="16" height="11" rx="2" /><path d="M13 15 4 24l13-9" /></Svg28>
export const CommentIcon = () => <Svg28><path d="M5 6h18v12H12l-5 4v-4H5z" /></Svg28>
export const PriceLabelIcon = () => <Svg28><path d="M5 14 11 7h13v14H11z" /><circle cx="11" cy="14" r="1.5" /></Svg28>
export const SignpostIcon = () => <Svg28><path d="M14 13v12" /><rect x="5" y="4" width="18" height="9" rx="1.5" /></Svg28>
export const FlagIcon = () => <Svg28><path d="M8 25V4M8 5h14l-3 5 3 5H8" /></Svg28>
export const ImageIcon = () => <Svg28><rect x="4" y="6" width="20" height="16" rx="1.5" /><path d="m4 19 6-6 5 5 3-3 6 6" /><circle cx="18.5" cy="10.5" r="1.5" /></Svg28>
export const PostIcon = () => <Svg28><rect x="4" y="5" width="20" height="18" rx="2" /><path d="m8 9 6 10M14 9l-6 10M17 11h4M17 15h4" /></Svg28>
export const IdeaIcon = () => <Svg28><path d="M10.5 19.5c0-3-3.5-4.5-3.5-8.5a7 7 0 0 1 14 0c0 4-3.5 5.5-3.5 8.5zM11 23h6" /></Svg28>
/** The star on a flyout row: filled when the tool is on the favourites bar. */
export const FavStarIcon = ({ on }: { on: boolean }) => (
  <svg width="16" height="16" viewBox="0 0 28 28" fill={on ? 'currentColor' : 'none'} stroke="currentColor" strokeWidth="1.6" strokeLinejoin="round" aria-hidden="true">
    <path d="m14 5 2.7 5.6 6.1.8-4.5 4.2 1.1 6.1L14 18.8l-5.4 2.9 1.1-6.1-4.5-4.2 6.1-.8z" />
  </svg>
)
