// Every drawing tool as a toolbar item (label, icon, shortcut), shared by the left toolbar and the floating favourites bar.
import type { ReactNode } from 'react'
import type { Tool } from './drawings'
import {
  AbcdIcon, BrushIcon, ChannelIcon, CircleIcon, CrossIcon, CyclicLinesIcon, CypherIcon, Elliott5Icon, ElliottABCIcon, ElliottDoubleIcon,
  ElliottTriangleIcon, ElliottTripleIcon, FibIcon, HeadShouldersIcon, HLineIcon, HRayIcon, LongIcon, PathIcon, PriceRangeIcon, RayIcon, RectIcon,
  RulerIcon, ShortIcon, SineLineIcon, SparkIcon, TextIcon, ThreeDrivesIcon, TimeCyclesIcon, TrendLineIcon, TrianglePatternIcon, XabcdIcon,
} from './icons'
import {
  CrossLineIcon, DisjointIcon, ExtendedLineIcon, FlatBottomIcon, InfoLineIcon, InsidePitchforkIcon, ModSchiffIcon, PitchforkIcon, RegressionIcon,
  SchiffIcon, TrendAngleIcon, VLineIcon,
} from './icons'
import {
  ArcIcon, ArrowDownIcon, ArrowIcon, ArrowMarkerIcon, ArrowUpIcon, AvpIcon, AvwapIcon, BarsPatternIcon, CalloutIcon, CommentIcon, CurveIcon,
  DatePriceRangeIcon, DateRangeIcon, DoubleCurveIcon, EllipseIcon, FibArcsIcon, FibChannelIcon, FibCirclesIcon, FibExtIcon, FibFanIcon, FibSpiralIcon,
  FibTimeIcon, FibTimeZoneIcon, FibWedgeIcon, FlagIcon, ForecastIcon, FrvpIcon, GannBoxIcon, GannFanIcon, GannFixedIcon, GannSquareIcon, GhostFeedIcon,
  HighlighterIcon, IdeaIcon, ImageIcon, NoteIcon, PinIcon, PitchfanIcon, PolylineIcon, PostIcon, PriceLabelIcon, PriceNoteIcon, RotRectIcon, SectorIcon,
  SignpostIcon, TableIcon, TriangleIcon,
} from './icons'
import { cleanFavs, toggleFavIn } from './drawstyle'
import { createStore, readJson, writeJson } from './mini'

export interface Item { id: Tool; label: string; keys?: string; icon: ReactNode }
const it = (id: Tool, label: string, icon: ReactNode, keys?: string): Item => ({ id, label, icon, keys })

export const CROSS = it('cursor', 'Cross', <CrossIcon />)
export const TREND = it('trend', 'Trend line', <TrendLineIcon />, '⌥T')
export const RAY = it('ray', 'Ray', <RayIcon />)
export const HLINE = it('hline', 'Horizontal line', <HLineIcon />, '⌥H')
export const HRAY = it('hray', 'Horizontal ray', <HRayIcon />, '⌥J')
export const INFOLINE = it('infoline', 'Info line', <InfoLineIcon />)
export const EXTENDED = it('extended', 'Extended line', <ExtendedLineIcon />)
export const TRENDANGLE = it('trendangle', 'Trend angle', <TrendAngleIcon />)
export const VLINE = it('vline', 'Vertical line', <VLineIcon />, '⌥V')
export const CROSSLINE = it('crossline', 'Cross line', <CrossLineIcon />, '⌥C')
export const REGRESSION = it('regression', 'Regression trend', <RegressionIcon />)
export const FLATBOTTOM = it('flatbottom', 'Flat top/bottom', <FlatBottomIcon />)
export const DISJOINT = it('disjoint', 'Disjoint channel', <DisjointIcon />)
export const PITCHFORK = it('pitchfork', 'Pitchfork', <PitchforkIcon />)
export const SCHIFF = it('schiff', 'Schiff pitchfork', <SchiffIcon />)
export const MODSCHIFF = it('modschiff', 'Modified Schiff pitchfork', <ModSchiffIcon />)
export const INSIDEPF = it('insidepf', 'Inside pitchfork', <InsidePitchforkIcon />)
export const CHANNEL = it('channel', 'Parallel channel', <ChannelIcon />)
export const FIB = it('fib', 'Fib retracement', <FibIcon />, '⌥F')
export const ELLIOTT5 = it('elliott5', 'Elliott impulse wave (1·2·3·4·5)', <Elliott5Icon />)
export const ELLIOTTABC = it('elliottabc', 'Elliott correction wave (A·B·C)', <ElliottABCIcon />)
export const ELLIOTTTRI = it('elliotttri', 'Elliott triangle wave (A·B·C·D·E)', <ElliottTriangleIcon />)
export const ELLIOTTWXY = it('elliottwxy', 'Elliott double combo wave (W·X·Y)', <ElliottDoubleIcon />)
export const ELLIOTTWXYXZ = it('elliottwxyxz', 'Elliott triple combo wave (W·X·Y·X·Z)', <ElliottTripleIcon />)
export const XABCD = it('xabcd', 'XABCD pattern', <XabcdIcon />)
export const CYPHER = it('cypher', 'Cypher pattern', <CypherIcon />)
export const HS = it('hs', 'Head and shoulders', <HeadShouldersIcon />)
export const ABCD = it('abcd', 'ABCD pattern', <AbcdIcon />)
export const TRIPATTERN = it('tripattern', 'Triangle pattern', <TrianglePatternIcon />)
export const THREEDRIVES = it('threedrives', 'Three drives pattern', <ThreeDrivesIcon />)
export const CYCLIC = it('cyclic', 'Cyclic lines', <CyclicLinesIcon />)
export const TIMECYCLES = it('timecycles', 'Time cycles', <TimeCyclesIcon />)
export const SINE = it('sine', 'Sine line', <SineLineIcon />)
/** The fixed range for the volume and delta flow profiles: click the first candle, then the last (or drag). */
export const RANGE = it('range', 'Fixed range: the candles the profiles count', <SparkIcon />)
export const RECT = it('rect', 'Rectangle', <RectIcon />, '⇧⌥R')
export const CIRCLE = it('circle', 'Circle', <CircleIcon />)
export const BRUSH = it('brush', 'Brush: hold and draw', <BrushIcon />)
export const PATH = it('path', 'Path: click each point, double-click to finish', <PathIcon />)
export const TEXT = it('text', 'Text', <TextIcon />)
export const MEASURE = it('measure', 'Measure', <RulerIcon />, '⇧ + Click on the chart')
export const PRANGE = it('prange', 'Price range', <PriceRangeIcon />)
export const LONG = it('long', 'Long position: draws the trade plan', <LongIcon />)
export const SHORT = it('short', 'Short position: draws the trade plan', <ShortIcon />)

// Fibonacci and Gann
export const FIBEXT = it('fibext', 'Trend-based fib extension', <FibExtIcon />)
export const FIBCHANNEL = it('fibchannel', 'Fib channel', <FibChannelIcon />)
export const FIBTIMEZONE = it('fibtimezone', 'Fib time zone', <FibTimeZoneIcon />)
export const FIBFAN = it('fibfan', 'Fib speed resistance fan', <FibFanIcon />)
export const FIBTIME = it('fibtime', 'Trend-based fib time', <FibTimeIcon />)
export const FIBCIRCLES = it('fibcircles', 'Fib circles', <FibCirclesIcon />)
export const FIBSPIRAL = it('fibspiral', 'Fib spiral', <FibSpiralIcon />)
export const FIBARCS = it('fibarcs', 'Fib speed resistance arcs', <FibArcsIcon />)
export const FIBWEDGE = it('fibwedge', 'Fib wedge', <FibWedgeIcon />)
export const PITCHFAN = it('pitchfan', 'Pitchfan', <PitchfanIcon />)
export const GANNBOX = it('gannbox', 'Gann box', <GannBoxIcon />)
export const GANNFIXED = it('gannfixed', 'Gann square fixed', <GannFixedIcon />)
export const GANNSQUARE = it('gannsquare', 'Gann square', <GannSquareIcon />)
export const GANNFAN = it('gannfan', 'Gann fan', <GannFanIcon />)
// forecasting, volume-based, measurers
export const FORECAST = it('forecast', 'Position forecast', <ForecastIcon />)
export const BARSPATTERN = it('barspattern', 'Bars pattern: pick the bars, the copy goes just after them', <BarsPatternIcon />)
export const GHOSTFEED = it('ghostfeed', 'Ghost feed: click each point, double-click to finish', <GhostFeedIcon />)
export const SECTOR = it('sector', 'Sector', <SectorIcon />)
export const AVWAP = it('avwap', 'Anchored VWAP', <AvwapIcon />)
export const FRVP = it('frvp', 'Fixed range volume profile', <FrvpIcon />)
export const AVP = it('avp', 'Anchored volume profile', <AvpIcon />)
export const DATERANGE = it('daterange', 'Date range', <DateRangeIcon />)
export const DPRANGE = it('dprange', 'Date and price range', <DatePriceRangeIcon />)
// brushes, arrows, shapes
export const HIGHLIGHTER = it('highlighter', 'Highlighter: hold and draw', <HighlighterIcon />)
export const ARROWMARKER = it('arrowmarker', 'Arrow marker', <ArrowMarkerIcon />)
export const ARROW = it('arrow', 'Arrow', <ArrowIcon />)
export const ARROWUP = it('arrowup', 'Arrow mark up', <ArrowUpIcon />)
export const ARROWDOWN = it('arrowdown', 'Arrow mark down', <ArrowDownIcon />)
export const ROTRECT = it('rotrect', 'Rotated rectangle', <RotRectIcon />)
export const ELLIPSE = it('ellipse', 'Ellipse', <EllipseIcon />)
export const POLYLINE = it('polyline', 'Polyline: click each point, double-click to finish', <PolylineIcon />)
export const TRIANGLE = it('triangle', 'Triangle', <TriangleIcon />)
export const ARC = it('arc', 'Arc', <ArcIcon />)
export const CURVE = it('curve', 'Curve', <CurveIcon />)
export const DOUBLECURVE = it('doublecurve', 'Double curve', <DoubleCurveIcon />)
// text and notes, content
export const NOTE = it('note', 'Note', <NoteIcon />)
export const PRICENOTE = it('pricenote', 'Price note', <PriceNoteIcon />)
export const PIN = it('pin', 'Pin', <PinIcon />)
export const TABLE = it('table', 'Table', <TableIcon />)
export const CALLOUT = it('callout', 'Callout', <CalloutIcon />)
export const COMMENT = it('comment', 'Comment', <CommentIcon />)
export const PRICELABEL = it('pricelabel', 'Price label', <PriceLabelIcon />)
export const SIGNPOST = it('signpost', 'Signpost', <SignpostIcon />)
export const FLAGMARK = it('flagmark', 'Flag mark', <FlagIcon />)
export const IMAGE = it('image', 'Image: drag a box, then pick a picture from this computer', <ImageIcon />)
export const POST = it('post', 'Post: an X post link as a card (nothing is fetched)', <PostIcon />)
export const IDEA = it('idea', 'Idea', <IdeaIcon />)

/** Every tool the bars can show, by id (the favourites bar keeps ids). */
export const ITEMS: Partial<Record<Tool, Item>> = Object.fromEntries([
  TREND, RAY, HLINE, HRAY, INFOLINE, EXTENDED, TRENDANGLE, VLINE, CROSSLINE, REGRESSION, FLATBOTTOM, DISJOINT, PITCHFORK, SCHIFF, MODSCHIFF, INSIDEPF,
  CHANNEL, FIB, ELLIOTT5, ELLIOTTABC, ELLIOTTTRI, ELLIOTTWXY, ELLIOTTWXYXZ, XABCD, CYPHER, HS, ABCD, TRIPATTERN, THREEDRIVES, CYCLIC, TIMECYCLES, SINE,
  RANGE, RECT, CIRCLE, BRUSH, PATH, TEXT, MEASURE, PRANGE, LONG, SHORT, FIBEXT, FIBCHANNEL, FIBTIMEZONE, FIBFAN, FIBTIME, FIBCIRCLES, FIBSPIRAL, FIBARCS,
  FIBWEDGE, PITCHFAN, GANNBOX, GANNFIXED, GANNSQUARE, GANNFAN, FORECAST, BARSPATTERN, GHOSTFEED, SECTOR, AVWAP, FRVP, AVP, DATERANGE, DPRANGE, HIGHLIGHTER,
  ARROWMARKER, ARROW, ARROWUP, ARROWDOWN, ROTRECT, ELLIPSE, POLYLINE, TRIANGLE, ARC, CURVE, DOUBLECURVE, NOTE, PRICENOTE, PIN, TABLE, CALLOUT, COMMENT,
  PRICELABEL, SIGNPOST, FLAGMARK, IMAGE, POST, IDEA,
].map((x) => [x.id, x]))

// ── the favourites bar's tools: TradingView's ☆ on each flyout row adds or takes out one (saved in localStorage) ──
const FAV_KEY = 'terminal.favtools.v1'
export const favTools = createStore<{ ids: string[] }>({ ids: cleanFavs(readJson(FAV_KEY)) }, (s) => writeJson(FAV_KEY, s.ids)) // nothing saved: Rassam's TradingView set
export const toggleFavTool = (id: string) => favTools.set({ ids: toggleFavIn(favTools.get().ids, id) })
/** The favourites bar's items, in their order. */
export const favItems = (ids: string[]): Item[] => ids.flatMap((id) => ITEMS[id as Tool] ?? [])
