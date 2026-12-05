// Select: a dropdown in the app's own look instead of the operating system's. The options live in a native popover
// (top layer, click-outside and Esc come free, as in chart/Menu.tsx); the button keeps focus and drives the list with
// the arrow keys, Home, End, Enter, Space and typing a letter (the ARIA "select-only combobox").
import { Check, ChevronDown } from 'lucide-react'
import { useEffect, useId, useRef, useState, type KeyboardEvent } from 'react'
import './select.css'

/** `group`: options that share one are listed together under a header (keep them adjacent in `options`). */
export interface SelectOption { value: string; label: string; hint?: string; group?: string }

export function Select({ value, options, onChange, placeholder = 'Select', disabled, className, 'aria-label': ariaLabel }: {
  value: string; options: SelectOption[]; onChange: (value: string) => void
  placeholder?: string; disabled?: boolean; className?: string; 'aria-label': string
}) {
  const id = useId()
  const btn = useRef<HTMLButtonElement>(null)
  const pop = useRef<HTMLDivElement>(null)
  const typed = useRef({ text: '', at: 0 })
  const swallowSpace = useRef(false)
  const wanted = useRef<number | null>(null) // the row to highlight when the list opens (typing on a closed list)
  const [open, setOpen] = useState(false)
  const [active, setActive] = useState(-1)
  const sel = options.findIndex((o) => o.value === value)

  // place the list under the button (above it when there is no room), as wide as the button at least
  useEffect(() => {
    const p = pop.current!
    const onToggle = (e: Event) => {
      const isOpen = (e as ToggleEvent).newState === 'open'
      setOpen(isOpen)
      if (!isOpen) return
      setActive(wanted.current ?? Math.max(0, sel))
      wanted.current = null
      const r = btn.current!.getBoundingClientRect()
      const below = window.innerHeight - r.bottom - 8
      const above = r.top - 8
      p.style.minWidth = `${r.width}px`
      p.style.maxHeight = `${Math.min(320, Math.max(below, above))}px`
      const h = p.offsetHeight
      const flip = h > below && above > below
      const left = Math.max(4, Math.min(r.left, window.innerWidth - p.offsetWidth - 4))
      p.style.top = `${flip ? r.top - 4 - h : r.bottom + 4}px`
      p.style.left = `${left}px`
      // it grows out of the field it belongs to: from the field's centre line, on the side it faces
      p.style.transformOrigin = `${Math.min(r.left + r.width / 2 - left, p.offsetWidth)}px ${flip ? '100%' : '0'}`
    }
    p.addEventListener('toggle', onToggle)
    return () => p.removeEventListener('toggle', onToggle)
  }, [sel])

  useEffect(() => { if (disabled) pop.current?.hidePopover() }, [disabled])
  useEffect(() => {
    if (open) pop.current?.querySelector('[data-active="true"]')?.scrollIntoView({ block: 'nearest' })
  }, [open, active])

  function pick(i: number) {
    if (options[i]) onChange(options[i].value)
    pop.current?.hidePopover()
    btn.current?.focus()
  }

  function onKeyDown(e: KeyboardEvent<HTMLButtonElement>) {
    const p = pop.current!
    const isOpen = p.matches(':popover-open')
    const n = options.length
    if (!n) return
    const step = (next: number) => { e.preventDefault(); if (isOpen) setActive(Math.max(0, Math.min(n - 1, next))); else p.showPopover() }
    switch (e.key) {
      case 'ArrowDown': return step(active + 1)
      case 'ArrowUp': return step(active - 1)
      case 'Home': if (isOpen) step(0); return
      case 'End': if (isOpen) step(n - 1); return
      case 'Enter':
      case ' ':
        if (!isOpen) return // the button's own click opens the list
        e.preventDefault()
        swallowSpace.current = e.key === ' '
        return active >= 0 ? pick(active) : p.hidePopover()
      case 'Tab': if (isOpen) p.hidePopover(); return
    }
    if (e.key.length !== 1 || e.ctrlKey || e.metaKey || e.altKey) return
    const t = typed.current
    t.text = e.timeStamp - t.at > 700 ? e.key.toLowerCase() : t.text + e.key.toLowerCase()
    t.at = e.timeStamp
    const hit = options.findIndex((o) => o.label.toLowerCase().startsWith(t.text))
    if (hit < 0) return
    e.preventDefault()
    if (isOpen) setActive(hit)
    else { wanted.current = hit; p.showPopover() }
  }

  return (
    <>
      <button ref={btn} type="button" role="combobox" className={'input sel ' + (className ?? '')} disabled={disabled}
        popoverTarget={id} aria-label={ariaLabel} aria-haspopup="listbox" aria-expanded={open} aria-controls={id}
        aria-activedescendant={open && active >= 0 ? `${id}-o${active}` : undefined}
        onKeyDown={onKeyDown}
        onKeyUp={(e) => { if (swallowSpace.current && e.key === ' ') { e.preventDefault(); swallowSpace.current = false } }}>
        <span className="sel-value">{options[sel]?.label ?? placeholder}</span>
        <ChevronDown size={14} strokeWidth={1.6} aria-hidden="true" />
      </button>
      {/* the list sits inside the field's <label>: cancelling the click stops the label from clicking the button again */}
      <div ref={pop} id={id} popover="auto" role="listbox" aria-label={ariaLabel} className="sel-list"
        onMouseDown={(e) => e.preventDefault()} onClick={(e) => e.preventDefault()}>
        {options.map((o, i) => [
          o.group && o.group !== options[i - 1]?.group
            ? <div key={`g-${o.group}`} role="presentation" className="sel-group">{o.group}</div> : null,
          <div key={o.value} id={`${id}-o${i}`} role="option" aria-selected={i === sel} data-active={i === active}
            className="sel-opt" onPointerMove={() => setActive(i)} onClick={() => pick(i)}>
            <span className="sel-check">{i === sel && <Check size={13} strokeWidth={2} aria-hidden="true" />}</span>
            <span className="sel-label">{o.label}</span>
            {o.hint && <span className="sel-hint">{o.hint}</span>}
          </div>,
        ])}
      </div>
    </>
  )
}
