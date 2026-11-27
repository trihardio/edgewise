// A button that opens a menu in the native popover layer (light dismiss and Esc come free), placed from the
// button's own position. The same look as the ☰ menu: .app-menu in app.css.
import { ChevronDown } from 'lucide-react'
import { useEffect, useId, useRef, type ReactNode } from 'react'

export function Menu({ trigger, label, title, side = 'below', caret = true, className, children }: {
  trigger: ReactNode; label: string; title?: string; side?: 'below' | 'right'; caret?: boolean; className?: string
  children: (close: () => void) => ReactNode
}) {
  const id = useId()
  const btn = useRef<HTMLButtonElement>(null)
  const pop = useRef<HTMLDivElement>(null)

  useEffect(() => {
    const p = pop.current!
    const place = (e: Event) => {
      if ((e as ToggleEvent).newState !== 'open') return
      const r = btn.current!.getBoundingClientRect()
      const left = side === 'right' ? r.right + 4 : r.left
      const top = side === 'right' ? r.top : r.bottom + 2
      p.style.top = `${Math.max(4, Math.min(top, window.innerHeight - p.offsetHeight - 4))}px` // a tall menu (the emoji picker) stays in the window
      p.style.left = `${Math.max(4, Math.min(left, window.innerWidth - p.offsetWidth - 4))}px`
    }
    p.addEventListener('toggle', place)
    return () => p.removeEventListener('toggle', place)
  }, [side])

  return (
    <>
      <button ref={btn} type="button" className={'tb-btn ' + (className ?? '')} popoverTarget={id} aria-label={label} title={title ?? label}>
        {trigger}
        {caret && <ChevronDown size={14} strokeWidth={1.6} aria-hidden="true" />}
      </button>
      <div ref={pop} id={id} popover="auto" className="app-menu cv-menu" role="menu" aria-label={label}>
        {children(() => pop.current?.hidePopover())}
      </div>
    </>
  )
}
