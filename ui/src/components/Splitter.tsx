// A drag handle on one edge of a pane that resizes it by setting a CSS variable on its layout (remembered per name).
// It sits over the layout (position: absolute), placed at the pane's edge by measuring, so the layout's grid keeps its
// own children. Double-click puts the default back; arrow keys move it 16 px.
import { useEffect, useLayoutEffect, useRef, useState, type RefObject } from 'react'

const KEY = 'lemma.sizes.v1'
const read = (): Record<string, number> => { try { return JSON.parse(localStorage.getItem(KEY) || '{}') } catch { return {} } }
const write = (name: string, v: number | null) => {
  try { const s = read(); if (v === null) delete s[name]; else s[name] = v; localStorage.setItem(KEY, JSON.stringify(s)) } catch { /* storage off: still works this session */ }
}

export function Splitter({ container, pane, edge, name, min, max, label }: {
  container: RefObject<HTMLElement | null>; pane: () => HTMLElement | null; edge: 'left' | 'right' | 'top' | 'bottom'
  name: string; min: number; max: number; label: string
}) {
  const y = edge === 'top' || edge === 'bottom'
  const [box, setBox] = useState<{ left: number; top: number; width: number; height: number } | null>(null)
  const drag = useRef<{ x: number; y: number; size: number } | null>(null)

  const place = () => {
    const c = container.current, p = pane()
    if (!c || !p) { setBox((o) => (o === null ? o : null)); return }
    const cr = c.getBoundingClientRect(), r = p.getBoundingClientRect()
    const nb = y ? { left: r.left - cr.left, top: (edge === 'top' ? r.top : r.bottom) - cr.top - 4, width: r.width, height: 8 }
      : { left: (edge === 'right' ? r.right : r.left) - cr.left - 4, top: r.top - cr.top, width: 8, height: r.height }
    // only when it moved: placing runs after every render, and a new object each time would render forever
    setBox((o) => (o && Math.abs(o.left - nb.left) < 0.5 && Math.abs(o.top - nb.top) < 0.5 && Math.abs(o.width - nb.width) < 0.5 && Math.abs(o.height - nb.height) < 0.5 ? o : nb))
  }
  const set = (v: number) => {
    const n = Math.round(Math.min(max, Math.max(min, v)))
    container.current?.style.setProperty(name, `${n}px`)
    return n
  }

  useLayoutEffect(() => { const v = read()[name]; if (v) set(v) }, [name]) // eslint-disable-line react-hooks/exhaustive-deps
  useEffect(() => {
    place()
    const ro = new ResizeObserver(place), c = container.current, p = pane()
    if (c) ro.observe(c)
    if (p) ro.observe(p)
    return () => ro.disconnect()
  })

  const sizeNow = () => { const r = pane()?.getBoundingClientRect(); return r ? (y ? r.height : r.width) : 0 }
  const onDown = (e: React.PointerEvent) => {
    e.preventDefault(); (e.target as HTMLElement).setPointerCapture(e.pointerId)
    drag.current = { x: e.clientX, y: e.clientY, size: sizeNow() }
  }
  const onMove = (e: React.PointerEvent) => {
    const d = drag.current
    if (!d) return
    set(edge === 'right' ? d.size + (e.clientX - d.x) : edge === 'left' ? d.size - (e.clientX - d.x) : edge === 'bottom' ? d.size + (e.clientY - d.y) : d.size - (e.clientY - d.y))
  }
  const onUp = () => { if (drag.current) { write(name, sizeNow()); drag.current = null } }
  const onKey = (e: React.KeyboardEvent) => {
    const k: Record<string, number> = edge === 'top' ? { ArrowUp: 16, ArrowDown: -16 } : edge === 'bottom' ? { ArrowDown: 16, ArrowUp: -16 } : edge === 'right' ? { ArrowRight: 16, ArrowLeft: -16 } : { ArrowLeft: 16, ArrowRight: -16 }
    const step = k[e.key]
    if (step) { e.preventDefault(); write(name, set(sizeNow() + step)) }
  }
  const reset = () => { container.current?.style.removeProperty(name); write(name, null) }

  if (!box) return null
  return (
    <div className="split" data-axis={y ? 'y' : 'x'} role="separator" tabIndex={0} aria-label={label}
      aria-orientation={y ? 'horizontal' : 'vertical'} title={`${label}: drag to resize, double-click to reset`}
      style={box} onPointerDown={onDown} onPointerMove={onMove} onPointerUp={onUp} onPointerCancel={onUp} onDoubleClick={reset} onKeyDown={onKey} />
  )
}
