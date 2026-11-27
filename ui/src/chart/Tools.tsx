// The left drawing toolbar, laid out like TradingView's (Rassam's screenshot, 2026-11-23): same slots, order and groups.
// Slots with nothing built behind them yet are disabled and say so. Long and short draw the trade plan, never an order.
import { useState, type ReactNode } from 'react'
import { ATLAS } from '../components/AppMenu'
import { UsageMeter } from '../components/UsageMeter'
import { setState } from '../lib/store'
import { DrawingBar } from './DrawingBar'
import { DrawingDialog } from './DrawingDialog'
import { clearDrawings, draw, setTool, toggleHidden, toggleLocked, toggleMagnet, toggleStay, type Tool } from './drawings'
import { fav, toggleFav } from './FavBar'
import {
  FlyoutIcon, HideIcon, LockIcon, MagnetIcon, SparkIcon, StayIcon, TrashIcon, ZoomInIcon,
} from './icons'
import { Menu } from './Menu'
import { chartHandle, toast } from './state'
import {
  BRUSH, CHANNEL, CIRCLE, CROSS, ELLIOTT5, ELLIOTTABC, FIB, HLINE, HRAY, LONG, MEASURE, PATH, PRANGE, RAY, RECT, SHORT, TEXT, TREND,
  type Item,
} from './toolitems'

const LINES: Item[] = [TREND, RAY, HLINE, HRAY, CHANNEL]
const FIBS: Item[] = [FIB]
const PATTERNS: Item[] = [ELLIOTT5, ELLIOTTABC]
const POSITIONS: Item[] = [LONG, SHORT]
const SHAPES: Item[] = [RECT, CIRCLE, BRUSH, PATH]
const MEASURES: Item[] = [MEASURE, PRANGE]
const EMOJIS = ['🙂', '😀', '😢', '😡', '👍', '👎', '🔥', '🚀', '💰', '⚠️', '✅', '❌', '⭐', '🎯', '📈', '📉']

const tip = (label: string, keys?: string) => (keys ? `${label} (${keys})` : label)

export function ToolButton({ item, tool }: { item: Item; tool: Tool }) {
  return (
    <button type="button" className="tb-btn tl-btn" aria-pressed={tool === item.id} onClick={() => setTool(item.id === tool ? 'cursor' : item.id)}
      aria-label={item.label} title={tip(item.label, item.keys)}>
      {item.icon}
    </button>
  )
}

/** A slot holding several tools: shows the active or last picked one; the arrow on hover opens the rest, like TradingView. */
function GroupSlot({ items, tool }: { items: Item[]; tool: Tool }) {
  const [last, setLast] = useState(items[0].id)
  const shown = items.find((t) => t.id === tool) ?? items.find((t) => t.id === last)!
  return (
    <div className="tl-slot">
      <ToolButton item={shown} tool={tool} />
      <Menu label={`All ${items.length} tools in this group`} caret={false} side="right" className="tl-more" trigger={<FlyoutIcon />}>
        {(close) => items.map((t) => (
          <button key={t.id} type="button" role="menuitem" aria-current={t.id === shown.id} onClick={() => { setLast(t.id); setTool(t.id); close() }}>
            {t.icon}<span>{t.label}</span>{t.keys && <kbd>{t.keys}</kbd>}
          </button>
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
          <div className="tl-emojis">
            {EMOJIS.map((e) => <button key={e} type="button" role="menuitem" aria-current={e === emoji} aria-label={e} onClick={() => { draw.set({ emoji: e }); setTool('emoji'); close() }}>{e}</button>)}
          </div>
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
  const magnet = draw.use((s) => s.magnet)
  const stay = draw.use((s) => s.stay)
  const locked = draw.use((s) => s.locked)
  const hidden = draw.use((s) => s.hidden)
  const favOpen = fav.use((s) => s.open)

  const remove = (withPlan: boolean) => {
    const n = clearDrawings(withPlan)
    const what = `${n} drawing${n === 1 ? '' : 's'}`
    toast(withPlan ? (n ? `Removed ${what} and the plan levels` : 'Plan levels cleared') : n ? `Removed ${what}` : 'No drawings to remove')
  }

  return (
    <>
    {/* the selected drawing's floating bar and its settings dialog float over the chart; mounted here with the tools */}
    <DrawingBar />
    <DrawingDialog />
    <nav className="cv-tools" aria-label="Drawing tools">
      <ToolButton item={CROSS} tool={tool} />
      <GroupSlot items={LINES} tool={tool} />
      <ToolButton item={FIBS[0]} tool={tool} />
      <GroupSlot items={PATTERNS} tool={tool} />
      <GroupSlot items={POSITIONS} tool={tool} />
      <GroupSlot items={SHAPES} tool={tool} />
      <ToolButton item={TEXT} tool={tool} />
      <IconsSlot tool={tool} />
      <hr className="tl-sep" />
      <Toggle on={favOpen} onClick={toggleFav} label="Favorite drawing tools toolbar" icon={<SparkIcon />} />
      <GroupSlot items={MEASURES} tool={tool} />
      <button type="button" className="tb-btn tl-btn" onClick={() => chartHandle.current?.zoom(0.8)} aria-label="Zoom in" title={tip('Zoom in', '⌘↑')}>
        <ZoomInIcon />
      </button>
      <hr className="tl-sep" />
      <Toggle on={magnet} onClick={toggleMagnet} label="Magnet: snap to open, high, low, close" icon={<MagnetIcon />} />
      <Toggle on={stay} onClick={toggleStay} label="Stay in drawing mode" icon={<StayIcon />} />
      <Toggle on={locked} onClick={toggleLocked} label={locked ? 'Unlock drawings' : 'Lock drawings'} icon={<LockIcon shut={locked} />} />
      <Toggle on={hidden} onClick={toggleHidden} label={hidden ? 'Show drawings' : 'Hide drawings'} keys="⌘⌥H" icon={<HideIcon off={hidden} />} />
      <hr className="tl-sep" />
      <Menu label="Remove drawings" caret={false} side="right" className="tl-btn" trigger={<TrashIcon />}>
        {(close) => (
          <>
            <button type="button" role="menuitem" onClick={() => { remove(false); close() }}>Remove drawings</button>
            <button type="button" role="menuitem" onClick={() => { remove(true); close() }}>Remove drawings and the plan levels</button>
            <p className="mi-note mute">Clearing the plan levels empties entry, stop and targets. The thesis and the rest of the plan stay.</p>
          </>
        )}
      </Menu>
      <div className="tl-spacer" />
      <button type="button" className="tb-btn tl-btn tl-atlas" onClick={() => setState({ view: ATLAS.view })} aria-label={ATLAS.label} title={ATLAS.label}>
        <ATLAS.icon size={20} strokeWidth={1.5} aria-hidden="true" />
      </button>
      <UsageMeter />
    </nav>
    </>
  )
}
