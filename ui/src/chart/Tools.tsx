// The left drawing toolbar, laid out like TradingView's (Rassam's screenshot, 2026-11-23): same slots, order and groups.
// Slots with nothing built behind them yet are disabled and say so. Long and short draw the trade plan, never an order.
import { useState, type ReactNode } from 'react'
import { ATLAS } from '../components/AppMenu'
import { UsageMeter } from '../components/UsageMeter'
import { setState } from '../lib/store'
import { DrawingBar } from './DrawingBar'
import { EmojiPicker } from './EmojiPicker'
import { DrawingDialog } from './DrawingDialog'
import { clearDrawings, draw, restoreTv, setMagnetMode, setTool, toggleHidden, toggleLocked, toggleMagnet, toggleStay, type Tool } from './drawings'
import { fav, toggleFav } from './FavBar'
import {
  FavStarIcon, FlyoutIcon, HideIcon, LockIcon, MagnetIcon, StarIcon, StayIcon, StrongMagnetIcon, TrashIcon, ZoomInIcon,
} from './icons'
import { Menu } from './Menu'
import { HIDE_MODES, NO_RANGES, prefs, rangeKey, setIndAllOff, setRanges, type HideMode } from './prefs'
import { chartHandle, toast } from './state'
import { useStore } from '../lib/store'
import {
  ABCD, BRUSH, CHANNEL, CIRCLE, CROSS, CYCLIC, CYPHER, ELLIOTT5, ELLIOTTABC, ELLIOTTTRI, ELLIOTTWXY, ELLIOTTWXYXZ, FIB, HLINE, HRAY, HS, LONG,
  MEASURE, PATH, PRANGE, RANGE, RAY, RECT, SHORT, SINE, TEXT, THREEDRIVES, TIMECYCLES, TREND, TRIPATTERN, XABCD, INFOLINE, EXTENDED, TRENDANGLE,
  VLINE, CROSSLINE, REGRESSION, FLATBOTTOM, DISJOINT, PITCHFORK, SCHIFF, MODSCHIFF, INSIDEPF, type Item,
  FIBEXT, FIBCHANNEL, FIBTIMEZONE, FIBFAN, FIBTIME, FIBCIRCLES, FIBSPIRAL, FIBARCS, FIBWEDGE, PITCHFAN, GANNBOX, GANNFIXED, GANNSQUARE, GANNFAN,
  FORECAST, BARSPATTERN, GHOSTFEED, SECTOR, AVWAP, FRVP, AVP, DATERANGE, DPRANGE, HIGHLIGHTER, ARROWMARKER, ARROW, ARROWUP, ARROWDOWN,
  ROTRECT, ELLIPSE, POLYLINE, TRIANGLE, ARC, CURVE, DOUBLECURVE, NOTE, PRICENOTE, PIN, TABLE, CALLOUT, COMMENT, PRICELABEL, SIGNPOST, FLAGMARK,
  IMAGE, POST, IDEA, favTools, toggleFavTool,
} from './toolitems'

/** TradingView's lines flyout, its three sections in its order. */
const LINES: Section[] = [
  { title: 'Lines', items: [TREND, RAY, INFOLINE, EXTENDED, TRENDANGLE, HLINE, HRAY, VLINE, CROSSLINE] },
  { title: 'Channels', items: [CHANNEL, REGRESSION, FLATBOTTOM, DISJOINT] },
  { title: 'Pitchforks', items: [PITCHFORK, SCHIFF, MODSCHIFF, INSIDEPF] },
]
/** TradingView's Fibonacci flyout: Fibonacci, then Gann. */
const FIBS: Section[] = [
  { title: 'Fibonacci', items: [FIB, FIBEXT, FIBCHANNEL, FIBTIMEZONE, FIBFAN, FIBTIME, FIBCIRCLES, FIBSPIRAL, FIBARCS, FIBWEDGE, PITCHFAN] },
  { title: 'Gann', items: [GANNBOX, GANNFIXED, GANNSQUARE, GANNFAN] },
]
/** TradingView's patterns flyout, its three sections in its order. */
const PATTERNS: Section[] = [
  { title: 'Chart patterns', items: [XABCD, CYPHER, HS, ABCD, TRIPATTERN, THREEDRIVES] },
  { title: 'Elliott waves', items: [ELLIOTT5, ELLIOTTABC, ELLIOTTTRI, ELLIOTTWXY, ELLIOTTWXYXZ] },
  { title: 'Cycles', items: [CYCLIC, TIMECYCLES, SINE] },
]
/** TradingView's forecasting and measurement flyout. Long and short draw the trade plan, never an order. */
const POSITIONS: Section[] = [
  { title: 'Forecasting', items: [LONG, SHORT, FORECAST, BARSPATTERN, GHOSTFEED, SECTOR] },
  { title: 'Volume-based', items: [AVWAP, FRVP, AVP] },
  { title: 'Measurers', items: [PRANGE, DATERANGE, DPRANGE] },
]
/** TradingView's geometric shapes flyout. */
const SHAPES: Section[] = [
  { title: 'Brushes', items: [BRUSH, HIGHLIGHTER] },
  { title: 'Arrows', items: [ARROWMARKER, ARROW, ARROWUP, ARROWDOWN] },
  { title: 'Shapes', items: [RECT, ROTRECT, PATH, CIRCLE, ELLIPSE, POLYLINE, TRIANGLE, ARC, CURVE, DOUBLECURVE] },
]
/** TradingView's annotation flyout. */
const TEXTS: Section[] = [
  { title: 'Text and notes', items: [TEXT, NOTE, PRICENOTE, PIN, TABLE, CALLOUT, COMMENT, PRICELABEL, SIGNPOST, FLAGMARK] },
  { title: 'Content', items: [IMAGE, POST, IDEA] },
]
const MEASURES: Item[] = [MEASURE, PRANGE]

interface Section { title: string; items: Item[] }
const tip = (label: string, keys?: string) => (keys ? `${label} · ${keys}` : label)

export function ToolButton({ item, tool }: { item: Item; tool: Tool }) {
  return (
    <button type="button" className="tb-btn tl-btn" aria-pressed={tool === item.id} onClick={() => setTool(item.id === tool ? 'cursor' : item.id)}
      aria-label={item.label} title={tip(item.label, item.keys)}>
      {item.icon}
    </button>
  )
}

/** A slot holding several tools: shows the active or last picked one; the arrow on hover opens the rest, like TradingView.
 * `sections` gives the flyout TradingView's headers (Chart patterns, Elliott waves, Cycles). */
function GroupSlot({ items: flat, sections, tool }: { items?: Item[]; sections?: Section[]; tool: Tool }) {
  const groups: { title?: string; items: Item[] }[] = sections ?? [{ items: flat ?? [] }]
  const items = groups.flatMap((g) => g.items)
  const [last, setLast] = useState(items[0].id)
  const favs = favTools.use((s) => s.ids)
  const shown = items.find((t) => t.id === tool) ?? items.find((t) => t.id === last)!
  return (
    <div className="tl-slot">
      <ToolButton item={shown} tool={tool} />
      <Menu label={`All ${items.length} tools in this group`} caret={false} side="right" className="tl-more" trigger={<FlyoutIcon />}>
        {(close) => groups.map((g, i) => (
          <div key={g.title ?? i} role="group" aria-label={g.title}>
            {g.title && <p className="tl-sec" aria-hidden="true">{g.title}</p>}
            {g.items.map((t) => {
              const on = favs.includes(t.id)
              return (
                <div key={t.id} className="tl-row">
                  <button type="button" role="menuitem" aria-current={t.id === shown.id} onClick={() => { setLast(t.id); setTool(t.id); close() }}>
                    {t.icon}<span>{t.label}</span>{t.keys && <kbd>{t.keys}</kbd>}
                  </button>
                  {/* TradingView's star: adds the tool to the favourites bar, or takes it off */}
                  <button type="button" className="tl-fav" aria-pressed={on} onClick={() => toggleFavTool(t.id)}
                    aria-label={on ? `Remove ${t.label} from favorites` : `Add ${t.label} to favorites`} title={on ? 'Remove from favorites' : 'Add to favorites'}>
                    <FavStarIcon on={on} />
                  </button>
                </div>
              )
            })}
          </div>
        ))}
      </Menu>
    </div>
  )
}

/** Icons: stamps the chosen emoji where the chart is clicked; the arrow opens the picker. */
function IconsSlot({ tool }: { tool: Tool }) {
  const emoji = draw.use((s) => s.emoji)
  return (
    <div className="tl-slot">
      <button type="button" className="tb-btn tl-btn" aria-pressed={tool === 'emoji'} onClick={() => setTool(tool === 'emoji' ? 'cursor' : 'emoji')}
        aria-label={`Icons: stamp ${emoji}`} title={`Icons: stamp ${emoji} on the chart`}>
        <span className="tl-emoji" aria-hidden="true">{emoji}</span>
      </button>
      <Menu label="Pick an icon" caret={false} side="right" className="tl-more" trigger={<FlyoutIcon />}>
        {(close) => (
          <EmojiPicker onClose={close} onPick={(e) => { draw.set({ emoji: e }); setTool('emoji'); close() }} />
        )}
      </Menu>
    </div>
  )
}

/** The magnet, TradingView's: the button turns it on and off, the arrow picks weak or strong. Holding ⌘ flips it while held. */
function MagnetSlot() {
  const on = draw.use((s) => s.magnet !== s.cmdMagnet)
  const mode = draw.use((s) => s.magnetMode)
  const label = `${mode === 'strong' ? 'Strong' : 'Weak'} magnet: snap to a wick end or body edge (hold ⌘ to flip it)`
  return (
    <div className="tl-slot">
      <button type="button" className="tb-btn tl-btn" aria-pressed={on} onClick={toggleMagnet} aria-label={label} title={label}>
        {mode === 'strong' ? <StrongMagnetIcon /> : <MagnetIcon />}
      </button>
      <Menu label="Magnet mode" caret={false} side="right" className="tl-more" trigger={<FlyoutIcon />}>
        {(close) => (
          <>
            <button type="button" role="menuitemradio" aria-checked={mode === 'weak'} onClick={() => { setMagnetMode('weak'); close() }}>
              <MagnetIcon /><span>Weak magnet</span>
            </button>
            <button type="button" role="menuitemradio" aria-checked={mode === 'strong'} onClick={() => { setMagnetMode('strong'); close() }}>
              <StrongMagnetIcon /><span>Strong magnet</span>
            </button>
            <p className="mi-note mute">Weak snaps only near an open, high, low or close; strong always snaps. Hold ⌘ while drawing to flip the magnet.</p>
          </>
        )}
      </Menu>
    </div>
  )
}

// TradingView's eye in the drawing toolbar: what it hides is picked from the menu beside it, the button toggles that
const HIDE_LABEL: Record<HideMode, string> = { drawings: 'drawings', indicators: 'indicators', all: 'all' }

function HideSlot() {
  const drawOff = draw.use((s) => s.hidden)
  const indOff = prefs.use((p) => p.indAllOff)
  const mode = prefs.use((p) => p.hideMode)
  const isOn = (m: HideMode) => (m === 'drawings' ? drawOff : m === 'indicators' ? indOff : drawOff && indOff)
  const apply = (m: HideMode, v: boolean) => {
    if (m !== 'indicators' && draw.get().hidden !== v) toggleHidden()
    if (m !== 'drawings') setIndAllOff(v)
  }
  const on = isOn(mode)
  const label = `${on ? 'Show' : 'Hide'} ${HIDE_LABEL[mode]}`
  return (
    <div className="tl-slot">
      <button type="button" className="tb-btn tl-btn" aria-pressed={on} onClick={() => apply(mode, !on)} aria-label={label}
        title={tip(label, mode === 'drawings' ? '⌘⌥H' : undefined)}>
        <HideIcon off={on} />
      </button>
      <Menu label="What the eye hides" caret={false} side="right" className="tl-more" trigger={<FlyoutIcon />}>
        {(close) => (
          <>
            {HIDE_MODES.map((m) => (
              <button key={m} type="button" role="menuitemradio" aria-checked={mode === m}
                onClick={() => { prefs.set({ hideMode: m }); apply(m, !isOn(m)); close() }}>
                <HideIcon off={isOn(m)} /><span>{isOn(m) ? 'Show' : 'Hide'} {HIDE_LABEL[m]}</span>
              </button>
            ))}
            <p className="mi-note mute">Hidden indicators keep their settings, and each one's eye in the legend still works.</p>
          </>
        )}
      </Menu>
    </div>
  )
}

const Toggle = ({ on, onClick, label, keys, icon }: { on: boolean; onClick: () => void; label: string; keys?: string; icon: ReactNode }) => (
  <button type="button" className="tb-btn tl-btn" aria-pressed={on} onClick={onClick} aria-label={label} title={tip(label, keys)}>{icon}</button>
)

export function Tools() {
  const tool = draw.use((s) => s.tool)
  const stay = draw.use((s) => s.stay)
  const locked = draw.use((s) => s.locked)
  const sym = useStore((s) => s.symbol)
  const tvGone = draw.use((s) => !!s.tvGone[sym])
  const key = rangeKey(sym, useStore((s) => s.tf)), ranges = prefs.use((p) => p.ranges[key]) ?? NO_RANGES
  const favOpen = fav.use((s) => s.open)

  const remove = (withPlan: boolean) => {
    const n = clearDrawings(withPlan)
    const what = `${n} drawing${n === 1 ? '' : 's'}`
    toast(withPlan ? `Removed ${what}, the TradingView copies and the plan levels` : `Removed ${what} and the TradingView copies`)
  }

  return (
    <>
    {/* the selected drawing's floating bar and its settings dialog float over the chart; mounted here with the tools */}
    <DrawingBar />
    <DrawingDialog />
    <nav className="cv-tools" aria-label="Drawing tools">
      <ToolButton item={CROSS} tool={tool} />
      <GroupSlot sections={LINES} tool={tool} />
      <GroupSlot sections={FIBS} tool={tool} />
      <GroupSlot sections={PATTERNS} tool={tool} />
      <GroupSlot sections={POSITIONS} tool={tool} />
      <GroupSlot sections={SHAPES} tool={tool} />
      <GroupSlot sections={TEXTS} tool={tool} />
      <IconsSlot tool={tool} />
      <hr className="tl-sep" />
      <ToolButton item={RANGE} tool={tool} />
      <GroupSlot items={MEASURES} tool={tool} />
      <button type="button" className="tb-btn tl-btn" onClick={() => chartHandle.current?.zoom(0.8)} aria-label="Zoom in" title={tip('Zoom in', '⌘↑')}>
        <ZoomInIcon />
      </button>
      <hr className="tl-sep" />
      <MagnetSlot />
      <Toggle on={stay} onClick={toggleStay} label="Stay in drawing mode" icon={<StayIcon />} />
      <Toggle on={locked} onClick={toggleLocked} label={locked ? 'Unlock drawings' : 'Lock drawings'} icon={<LockIcon shut={locked} />} />
      <HideSlot />
      <hr className="tl-sep" />
      <Menu label="Remove drawings" caret={false} side="right" className="tl-btn" trigger={<TrashIcon />}>
        {(close) => (
          <>
            <button type="button" role="menuitem" onClick={() => { remove(false); close() }}>Remove drawings</button>
            <button type="button" role="menuitem" onClick={() => { remove(true); close() }}>Remove drawings and the plan levels</button>
            {ranges.length > 0 && <button type="button" role="menuitem" onClick={() => { setRanges(key, []); toast('Candle ranges removed'); close() }}>Remove this timeframe’s candle ranges ({ranges.length})</button>}
            {tvGone && <button type="button" role="menuitem" onClick={() => { restoreTv(); toast('TradingView drawings are back'); close() }}>Bring back the TradingView drawings</button>}
            <p className="mi-note mute">Also takes off the drawings copied from TradingView (your TradingView is not touched). Clearing the plan levels empties entry, stop and targets; the thesis stays.</p>
          </>
        )}
      </Menu>
      <div className="tl-spacer" />
      {/* TradingView's star at the foot of the toolbar: shows or hides the favourite drawing tools bar */}
      <button type="button" className="tb-btn tl-btn tl-star" aria-pressed={favOpen} onClick={toggleFav} aria-label="Favorite drawing tools toolbar" title="Favorite drawing tools toolbar">
        <StarIcon />
      </button>
      <button type="button" className="tb-btn tl-btn tl-atlas" onClick={() => setState({ view: ATLAS.view })} aria-label={ATLAS.label} title={ATLAS.label}>
        <ATLAS.icon size={20} strokeWidth={1.5} aria-hidden="true" />
      </button>
      <UsageMeter />
    </nav>
    </>
  )
}
