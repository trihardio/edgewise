// The favourites bar, like TradingView's: the starred drawing tools (☆ on a flyout row; Rassam's TradingView set until he
// changes it, toolitems.tsx favTools) in a small bar that floats over the chart and can be dragged anywhere in the window.
// Where it sits, whether it is open and which tools it holds are remembered.
import { GripVertical } from 'lucide-react'
import { useEffect, useRef, useState, type PointerEvent as RPointerEvent, type RefObject } from 'react'
import { usePresence } from '../components/ui'
import { draw } from './drawings'
import { createStore, isNum, readJson } from './mini'
import { favItems, favTools } from './toolitems'
import { ToolButton } from './Tools'

interface Fav { open: boolean; x: number | null; y: number | null }
const KEY = 'terminal.favbar.v1'
const saved = readJson(KEY) as Partial<Fav> | null
export const fav = createStore<Fav>({ open: saved?.open !== false, x: isNum(saved?.x) ? saved.x : null, y: isNum(saved?.y) ? saved.y : null }, { key: KEY, pick: (s) => s })
export const toggleFav = () => fav.set({ open: !fav.get().open })

export const clamp = (v: number, lo: number, hi: number) => Math.max(lo, Math.min(hi, v))

/** Drag a floating bar by its grip, anywhere in the window. Window-level listeners while dragging, so the bar follows the
 * pointer even when it is faster than the bar; `save` gets the place on release. Shared with the drawing bar. */
export function useDragBox(box: RefObject<HTMLDivElement | null>, save: (p: { x: number; y: number }) => void) {
  const [moving, setMoving] = useState<{ x: number; y: number } | null>(null) // while dragging; saved on release
  const down = (e: RPointerEvent<HTMLElement>) => {
    if (e.button !== 0 || !box.current) return
    e.preventDefault()
    const r = box.current.getBoundingClientRect()
    const dx = e.clientX - r.left, dy = e.clientY - r.top
    let pos = { x: r.left, y: r.top }
    setMoving(pos)
    const move = (ev: PointerEvent) => {
      const b = box.current?.getBoundingClientRect()
      pos = { x: clamp(ev.clientX - dx, 0, Math.max(0, window.innerWidth - (b?.width ?? 0))), y: clamp(ev.clientY - dy, 0, Math.max(0, window.innerHeight - (b?.height ?? 0))) }
      setMoving(pos)
    }
    const up = () => {
      window.removeEventListener('pointermove', move)
      window.removeEventListener('pointerup', up)
      window.removeEventListener('pointercancel', up)
      save(pos)
      setMoving(null)
    }
    window.addEventListener('pointermove', move)
    window.addEventListener('pointerup', up)
    window.addEventListener('pointercancel', up)
  }
  return { moving, down }
}

export function FavBar() {
  const open = fav.use((s) => s.open)
  const x = fav.use((s) => s.x)
  const y = fav.use((s) => s.y)
  const tool = draw.use((s) => s.tool)
  const ids = favTools.use((s) => s.ids)
  const box = useRef<HTMLDivElement>(null)
  const { moving, down } = useDragBox(box, (p) => fav.set(p))
  const shown = usePresence(open) // grows in from its top edge and leaves faster (base.css .float-in)
  const first = useRef(open)
  const toggled = useRef(false) // only a click on the star animates it; a bar that is open when the screen loads is simply there
  if (open !== first.current) toggled.current = true

  // a window that got smaller must not leave the bar out of reach
  useEffect(() => {
    const keep = () => {
      const el = box.current, s = fav.get()
      if (!el || s.x === null || s.y === null) return
      const r = el.getBoundingClientRect()
      const nx = clamp(s.x, 0, Math.max(0, window.innerWidth - r.width)), ny = clamp(s.y, 0, Math.max(0, window.innerHeight - r.height))
      if (nx !== s.x || ny !== s.y) fav.set({ x: nx, y: ny })
    }
    keep()
    window.addEventListener('resize', keep)
    return () => window.removeEventListener('resize', keep)
  }, [open])

  if (!shown) return null

  const at = moving ?? (x !== null && y !== null ? { x, y } : null)
  return (
    <div ref={box} className={toggled.current ? 'fav float-in' : 'fav'} role="toolbar" aria-label="Favorite drawing tools" data-moving={moving ? '' : undefined}
      data-leaving={shown === 'leaving' || undefined} style={at ? { left: at.x, top: at.y, bottom: 'auto', translate: 'none' } : undefined}>
      <span className="fav-grip" title="Drag to move" aria-label="Drag to move the toolbar" onPointerDown={down}>
        <GripVertical size={16} strokeWidth={1.6} aria-hidden="true" />
      </span>
      {favItems(ids).map((item) => <ToolButton key={item.id} item={item} tool={tool} />)}
      {!ids.length && <span className="fav-empty mute">Star a tool in a toolbar flyout to add it here</span>}
    </div>
  )
}
