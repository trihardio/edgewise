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
    <path d="M12 16.5c-1.8-1.6-4.6-.9-5.4 1.6-.6 1.8-.9 3-2.6 4.4 3 .4 5.6.2 7.2-1 1.4-1 1.8-3.4.8-5z" />
    <path d="M12 16.5 19.5 9.5M17.5 8.5q1 3 3.5 2.5 2.5-.5 2.5-4" />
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
