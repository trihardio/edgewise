// Select: a dropdown in the app's own look instead of the operating system's. The options live in a native popover
// (top layer, click-outside and Esc come free, as in chart/Menu.tsx); the button keeps focus and drives the list with
// the arrow keys, Home, End, Enter, Space and typing a letter (the ARIA "select-only combobox"). A long list can have a
// search box on top (`search`): it takes the focus while the list is open, and typing narrows the list.
import { Check, ChevronDown, Search } from 'lucide-react'
import { useEffect, useId, useRef, useState, type KeyboardEvent } from 'react'
import { hasWords } from '../lib/match'
import './select.css'

/** `group`: options that share one are listed together under a header (keep them adjacent in `options`). */
export interface SelectOption { value: string; label: string; hint?: string; group?: string }

/** `search`: what the search box says before anything is typed; without it there is no box. */
export function Select({ value, options: every, onChange, placeholder = 'Select', disabled, className, search, 'aria-label': ariaLabel }: {
  value: string; options: SelectOption[]; onChange: (value: string) => void
  placeholder?: string; disabled?: boolean; className?: string; search?: string; 'aria-label': string
}) {
  const [query, setQuery] = useState('')
  const options = query ? every.filter((o) => hasWords(`${o.label} ${o.group ?? ''} ${o.hint ?? ''}`, query)) : every
  const box = useRef<HTMLInputElement>(null)
  const seed = useRef('')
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
      p.style.maxHeight = `${Math.min(search ? 420 : 320, Math.max(below, above))}px`
      p.style.width = ''
      if (search) p.style.width = `${p.offsetWidth}px` // it keeps its width while the list gets shorter
      const h = p.offsetHeight
      const flip = h > below && above > below
      const left = Math.max(4, Math.min(r.left, window.innerWidth - p.offsetWidth - 4))
      p.style.top = flip ? 'auto' : `${r.bottom + 4}px`
      p.style.bottom = flip ? `${window.innerHeight - r.top + 4}px` : 'auto' // held at the field, also when the list gets shorter
      p.style.left = `${left}px`
      // it grows out of the field it belongs to: from the field's centre line, on the side it faces
      p.style.transformOrigin = `${Math.min(r.left + r.width / 2 - left, p.offsetWidth)}px ${flip ? '100%' : '0'}`
      box.current?.focus()
    }
    // each opening starts with the whole list, or with the letter that opened it
    const onBefore = (e: Event) => { if ((e as ToggleEvent).newState === 'open') { setQuery(seed.current); seed.current = '' } }
    p.addEventListener('beforetoggle', onBefore)
    p.addEventListener('toggle', onToggle)
    return () => { p.removeEventListener('beforetoggle', onBefore); p.removeEventListener('toggle', onToggle) }
  }, [sel, search])

  useEffect(() => { if (disabled) pop.current?.hidePopover() }, [disabled])
  useEffect(() => {
    if (open) pop.current?.querySelector('[data-active="true"]')?.scrollIntoView({ block: 'nearest' })
  }, [open, active])

  function pick(i: number) {
    if (options[i]) onChange(options[i].value)
    pop.current?.hidePopover()
    btn.current?.focus()
  }

  const find = (text: string) => { setQuery(text); setActive(0) }

  function onKeyDown(e: KeyboardEvent<HTMLElement>) {
    const p = pop.current!
    const isOpen = p.matches(':popover-open')
    const n = options.length
    const typing = e.target === box.current
    if (typing && ['Home', 'End', ' '].includes(e.key)) return // these belong to the text
    if (typing && e.key === 'Enter') e.preventDefault() // never the form around it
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
    if (typing || e.key.length !== 1 || e.ctrlKey || e.metaKey || e.altKey) return
    if (search) { // the first letters land on the field before the box has the focus
      e.preventDefault()
      if (isOpen) find(query + e.key)
      else { seed.current = e.key; p.showPopover() }
      return
    }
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
        <span className="sel-value">{every.find((o) => o.value === value)?.label ?? placeholder}</span>
        <ChevronDown size={14} strokeWidth={1.6} aria-hidden="true" />
      </button>
      {/* the list sits inside the field's <label>: cancelling the click stops the label from clicking the button again */}
      <div ref={pop} id={id} popover="auto" role={search ? undefined : 'listbox'} aria-label={search ? undefined : ariaLabel} className="sel-list"
        onMouseDown={(e) => { if (e.target !== box.current) e.preventDefault() }} onClick={(e) => e.preventDefault()}>
        {search && (
          <div className="sel-search">
            <Search size={14} strokeWidth={1.8} aria-hidden="true" />
            <input ref={box} value={query} placeholder={search} aria-label={search} role="combobox" aria-expanded={open} aria-controls={`${id}-l`} aria-autocomplete="list"
              aria-activedescendant={open && options[active] ? `${id}-o${active}` : undefined} autoComplete="off" spellCheck={false}
              onChange={(e) => find(e.target.value)} onKeyDown={onKeyDown} />
          </div>
        )}
        <div {...(search ? { role: 'listbox', id: `${id}-l`, 'aria-label': ariaLabel } : { role: 'presentation' })}>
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
        {!options.length && <p className="sel-none">Nothing matches "{query}".</p>}
      </div>
    </>
  )
}
