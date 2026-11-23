// Every drawing tool as a toolbar item (label, icon, shortcut), shared by the left toolbar and the floating favourites bar.
import type { ReactNode } from 'react'
import type { Tool } from './drawings'
import {
  BrushIcon, ChannelIcon, CircleIcon, CrossIcon, Elliott5Icon, ElliottABCIcon, FibIcon, HLineIcon, HRayIcon, LongIcon, PathIcon, PriceRangeIcon,
  RayIcon, RectIcon, RulerIcon, ShortIcon, TextIcon, TrendLineIcon,
} from './icons'

export interface Item { id: Tool; label: string; keys?: string; icon: ReactNode }
const it = (id: Tool, label: string, icon: ReactNode, keys?: string): Item => ({ id, label, icon, keys })

export const CROSS = it('cursor', 'Cross', <CrossIcon />)
export const TREND = it('trend', 'Trend line', <TrendLineIcon />, '⌥T')
export const RAY = it('ray', 'Ray', <RayIcon />)
export const HLINE = it('hline', 'Horizontal line', <HLineIcon />, '⌥H')
export const HRAY = it('hray', 'Horizontal ray', <HRayIcon />)
export const CHANNEL = it('channel', 'Parallel channel', <ChannelIcon />)
export const FIB = it('fib', 'Fib retracement', <FibIcon />)
export const ELLIOTT5 = it('elliott5', 'Elliott impulse wave (12345)', <Elliott5Icon />)
export const ELLIOTTABC = it('elliottabc', 'Elliott correction wave (ABC)', <ElliottABCIcon />)
export const RECT = it('rect', 'Rectangle', <RectIcon />)
export const CIRCLE = it('circle', 'Circle', <CircleIcon />)
export const BRUSH = it('brush', 'Brush: hold and draw', <BrushIcon />)
export const PATH = it('path', 'Path: click each point, double-click to finish', <PathIcon />)
export const TEXT = it('text', 'Text', <TextIcon />)
export const MEASURE = it('measure', 'Measure', <RulerIcon />)
export const PRANGE = it('prange', 'Price range', <PriceRangeIcon />)
export const LONG = it('long', 'Long position: draws the trade plan', <LongIcon />)
export const SHORT = it('short', 'Short position: draws the trade plan', <ShortIcon />)

/** Rassam's starred tools in TradingView, in his order (config/tradingview/README.md). */
export const FAVOURITES: Item[] = [RECT, TREND, FIB, BRUSH, CHANNEL, RAY, PATH, LONG, SHORT, ELLIOTT5, TEXT, ELLIOTTABC, HLINE, CIRCLE, HRAY, PRANGE]
