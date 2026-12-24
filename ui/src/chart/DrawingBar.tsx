// The floating bar over the chart when a drawing is selected, like TradingView's: grip (drag it anywhere), templates,
// line colour, text colour, width, line style, settings, lock, delete and more (clone, order, hide). It goes away
// when nothing is selected. Where it was dragged to is remembered. Nothing here places an order.
import { Copy, Ellipsis, GripVertical, LayoutTemplate, Lock, LockOpen, Pencil, Settings, Trash2, Type } from 'lucide-react'
import { useRef } from 'react'
import { getState, useStore } from '../lib/store'
import { ColorButton, LineButton, TemplateMenu } from './DrawControls'
import { CAPS, isFibLike, type Style } from './drawstyle'
import {
  cloneDrawing, deleteSelected, draw, findDrawing, hideDrawing, isShown, openEditor, POSITION, reorder, selectedRange, setStyle, styleKey, styleOf,
  toggleDrawingLock, updateDrawing,
} from './drawings'
import { clamp, useDragBox } from './FavBar'
import { openRangeSettings } from './input'
import { Menu } from './Menu'
import { createStore, isNum, readJson } from './mini'
import { prefs } from './prefs'
import { toast } from './state'

const KEY = 'terminal.drawbar.v1'
const saved = readJson(KEY) as { x?: unknown; y?: unknown } | null
const place = createStore<{ x: number | null; y: number | null }>(
  { x: isNum(saved?.x) ? saved.x : null, y: isNum(saved?.y) ? saved.y : null }, { key: KEY, pick: (s) => s },
)

/** Until it is dragged, the bar sits centred near the top of the chart pane. */
function home(): { left: number; top: number; bottom: string; translate: string } {
  const r = document.querySelector('.pc-canvas')?.getBoundingClientRect()
  const fav = document.querySelector('.fav:not(.dw-bar-box)')?.getBoundingClientRect() // the favourites bar: sit under it, not on it
  const top = (r?.top ?? 56) + 8
  return { left: r ? r.left + r.width / 2 : window.innerWidth / 2, top: fav && fav.top < top + 46 && fav.bottom > top ? fav.bottom + 6 : top, bottom: 'auto', translate: '-50% 0' } // auto: .fav hangs from the bottom, and both ends set stretch the bar over the chart
}

export function DrawingBar() {
  const selected = draw.use((s) => s.selected)
  draw.use((s) => s.drawings) // re-render when any drawing changes
  const hiddenAll = draw.use((s) => s.hidden)
  const editing = draw.use((s) => s.edit !== null)
  const symbol = useStore((s) => s.symbol)
  const tf = useStore((s) => s.tf)
  const x = place.use((s) => s.x), y = place.use((s) => s.y)
  const box = useRef<HTMLDivElement>(null)
  const { moving, down } = useDragBox(box, (p) => place.set(p))

  const d = selected && selected !== POSITION ? findDrawing(selected, symbol) : null
  const plan = selected === POSITION ? getState().plans[symbol] : null
  const range = prefs.use(() => selectedRange(selected)) // belongs to a profile, so Hide drawings leaves it
  if (editing || (!range && (hiddenAll || (!d && !plan) || (d && !isShown(d, tf))))) return null

  const at = moving ?? (x !== null && y !== null ? { x: clamp(x, 0, window.innerWidth - 40), y: clamp(y, 0, window.innerHeight - 40) } : null)
  const style = at ? { left: at.x, top: at.y, bottom: 'auto', translate: 'none' } : home()

  return (
    <div ref={box} className="fav dw-bar-box" role="toolbar" aria-label={range ? 'Candle range toolbar' : d ? 'Drawing toolbar' : 'Position toolbar'} data-moving={moving ? '' : undefined} style={style}
      onKeyDown={(e) => { if (e.key === 'Escape') e.stopPropagation() /* Esc closes a popover; it shouldn't also drop the selection */ }}>
      <span className="fav-grip" title="Drag to move" aria-label="Drag to move the toolbar" onPointerDown={down}>
        <GripVertical size={16} strokeWidth={1.6} aria-hidden="true" />
      </span>
      {d ? <DrawingControls id={d.id} /> : (
        <>
          <button type="button" className="tb-btn tl-btn" aria-label={range ? 'Profile settings' : 'Position settings'} title="Settings" onClick={() => (range ? openRangeSettings() : openEditor(POSITION))}><Settings size={18} strokeWidth={1.6} aria-hidden="true" /></button>
          <button type="button" className="tb-btn tl-btn" aria-label={range ? 'Remove this range' : 'Clear the plan levels'} title={range ? 'Remove' : 'Remove (clears the plan levels)'} onClick={() => { const m = deleteSelected(); if (m) toast(m) }}><Trash2 size={18} strokeWidth={1.6} aria-hidden="true" /></button>
        </>
      )}
    </div>
  )
}

function DrawingControls({ id }: { id: string }) {
  const d = findDrawing(id)!
  const k = styleKey(d), st = styleOf(d), caps = CAPS(k)
  const set = (patch: Partial<Style>) => setStyle(id, patch)
  const fibColor = st.levels.find((l) => l.on)?.color ?? st.color
  const levelled = isFibLike(k) // the fib family colours its levels one by one: this button sets them all, as TradingView's does
  const lineColor = levelled ? fibColor : st.color
  const setLine = (c: string) => (levelled ? set({ levels: st.levels.map((l) => ({ ...l, color: c })) }) : set({ color: c }))
  const textual = caps.label || (caps.text && (k === 'text' || !!d.text))
  const icon = (I: typeof Pencil) => <I size={18} strokeWidth={1.6} aria-hidden="true" />
  return (
    <>
      <TemplateMenu k={k} current={st} text={d.text} icon={icon(LayoutTemplate)}
        apply={(style, text) => updateDrawing(getState().symbol, id, { style, ...(text ? { text } : {}) })} />
      {caps.line && <ColorButton label={levelled ? 'Levels colour' : 'Line colour'} value={lineColor} onChange={setLine} icon={icon(Pencil)} />}
      {textual && <ColorButton label="Text colour" value={st.textColor} onChange={(c) => set({ textColor: c })} icon={icon(Type)} />}
      {caps.line && <LineButton parts="width" width={st.width} dash={st.dash} onChange={(p) => set(p)} label="Line width" />}
      {caps.line && <LineButton parts="dash" width={st.width} dash={st.dash} onChange={(p) => set(p)} label="Line style" />}
      <button type="button" className="tb-btn tl-btn" aria-label="Settings" title="Settings" onClick={() => openEditor(id)}>{icon(Settings)}</button>
      <button type="button" className="tb-btn tl-btn" aria-pressed={!!d.locked} aria-label={d.locked ? 'Unlock this drawing' : 'Lock this drawing'} title={d.locked ? 'Unlock' : 'Lock'} onClick={() => toggleDrawingLock(id)}>
        {icon(d.locked ? Lock : LockOpen)}
      </button>
      <button type="button" className="tb-btn tl-btn" aria-label="Remove this drawing" title="Remove" onClick={() => { const m = deleteSelected(); if (m) toast(m) }}>{icon(Trash2)}</button>
      <Menu label="More" caret={false} className="tl-btn" trigger={icon(Ellipsis)}>
        {(close) => (
          <>
            <button type="button" role="menuitem" onClick={() => { cloneDrawing(id); close() }}><Copy size={16} aria-hidden="true" />Clone</button>
            <button type="button" role="menuitem" onClick={() => { reorder(id, true); close() }}>Bring to front</button>
            <button type="button" role="menuitem" onClick={() => { reorder(id, false); close() }}>Send to back</button>
            <button type="button" role="menuitem" onClick={() => { hideDrawing(id); close(); toast('Drawing hidden. Hide and show all drawings (⌘⌥H twice) to bring it back.') }}>Hide</button>
          </>
        )}
      </Menu>
    </>
  )
}

