// TradingView's emoji picker for the Icons tool: search, eight category tabs with a sliding underline, one scrolling list.
// Built to sit inside <Menu> (a native popover that is mounted while closed), so the ~1900 buttons render on first open.
import { Flag, Heart, Lightbulb, PawPrint, Pizza, Rocket, Search, Smile, Volleyball, type LucideIcon } from 'lucide-react'
import { useEffect, useMemo, useRef, useState, type KeyboardEvent } from 'react'
import './emoji.css'
import { EMOJI_GROUPS, EMOJI_NAMES } from './emojiData'

const COLS = 9
const CELL = 40
const HEAD = 32
const ICONS: Record<string, LucideIcon> = {
  smiles: Smile, animals: PawPrint, food: Pizza, activity: Volleyball, travel: Rocket, objects: Lightbulb, symbols: Heart, flags: Flag,
}
const rows = (n: number) => Math.ceil(n / COLS)

export function EmojiPicker({ onPick, onClose }: { onPick: (emoji: string) => void; onClose: () => void }) {
  const root = useRef<HTMLDivElement>(null)
  const scroller = useRef<HTMLDivElement>(null)
  const search = useRef<HTMLInputElement>(null)
  const lock = useRef(0) // a tab click owns `active` until its smooth scroll ends
  const [seen, setSeen] = useState(false)
  const [query, setQuery] = useState('')
  const [active, setActive] = useState(EMOJI_GROUPS[0].id)
  const [cur, setCur] = useState('0:0') // roving tabindex: the one grid button in the Tab order, "section:index"

  const shown = useMemo(() => {
    const words = query.toLowerCase().split(/\s+/).filter(Boolean)
    return EMOJI_GROUPS.map((g) => ({ ...g, emoji: words.length ? g.emoji.filter((e) => words.every((w) => EMOJI_NAMES[e].toLowerCase().includes(w))) : g.emoji }))
      .filter((g) => g.emoji.length)
  }, [query])

  // The popover is mounted while closed: build the list and focus the search box when it becomes visible.
  useEffect(() => {
    const io = new IntersectionObserver((es) => { if (es.some((e) => e.isIntersecting)) { setSeen(true); search.current?.focus() } })
    io.observe(root.current!)
    return () => io.disconnect()
  }, [])

  // Scrolling updates the active tab: the section crossing the top band of the list.
  useEffect(() => {
    if (!seen) return
    const box = scroller.current!
    const io = new IntersectionObserver((es) => {
      if (Date.now() < lock.current) return
      for (const e of es) if (e.isIntersecting) setActive((e.target as HTMLElement).dataset.id!)
    }, { root: box, rootMargin: '0px 0px -85% 0px' })
    box.querySelectorAll('section').forEach((s) => io.observe(s))
    return () => io.disconnect()
  }, [seen, shown])

  const go = (id: string) => {
    const el = scroller.current?.querySelector<HTMLElement>(`section[data-id="${id}"]`)
    if (!el) return
    setActive(id)
    lock.current = Date.now() + 600
    scroller.current!.scrollTo({ top: el.offsetTop, behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' })
  }

  const focusCell = (g: number, i: number) => {
    const el = root.current?.querySelector<HTMLElement>(`[data-k="${g}:${i}"]`)
    if (!el) return
    setCur(`${g}:${i}`)
    el.focus()
  }

  const onGridKey = (e: KeyboardEvent, g: number, i: number) => {
    const d = { ArrowLeft: -1, ArrowRight: 1, ArrowUp: -COLS, ArrowDown: COLS }[e.key]
    if (!d) return
    e.preventDefault()
    const len = shown[g].emoji.length
    let ng = g, ni = i + d
    if (Math.abs(d) === 1) {
      if (ni < 0) { ng--; ni = (shown[ng]?.emoji.length ?? 1) - 1 } else if (ni >= len) { ng++; ni = 0 }
    } else if (ni < 0) { // up out of the first row: same column in the last row of the section above
      ng--
      if (ng >= 0) { const last = shown[ng].emoji.length - 1; ni = Math.min(Math.floor(last / COLS) * COLS + (i % COLS), last) }
    } else if (ni >= len) { // down out of the section: a partial last row below goes to its end, else same column in the next section
      if (rows(len) > Math.floor(i / COLS) + 1) ni = len - 1
      else { ng++; ni = Math.min(i % COLS, (shown[ng]?.emoji.length ?? 1) - 1) }
    }
    if (ng >= 0 && ng < shown.length) focusCell(ng, ni)
  }

  const onRootKey = (e: KeyboardEvent) => { if (e.key === 'Escape') { e.stopPropagation(); onClose() } }
  const activeIdx = Math.max(0, EMOJI_GROUPS.findIndex((g) => g.id === active))

  return (
    <div ref={root} className="emo" onKeyDown={onRootKey}>
      <div className="emo-search">
        <Search size={15} strokeWidth={1.6} aria-hidden="true" />
        <input ref={search} className="emo-q" type="search" placeholder="Search" aria-label="Search emoji" value={query}
          onChange={(e) => { setQuery(e.target.value); setCur('0:0'); scroller.current?.scrollTo({ top: 0 }) }}
          onKeyDown={(e) => { if (e.key === 'ArrowDown') { e.preventDefault(); focusCell(0, 0) } }} />
      </div>
      <div className="emo-tabs" role="tablist" aria-label="Emoji categories">
        {EMOJI_GROUPS.map((g) => {
          const Icon = ICONS[g.id]
          return (
            <button key={g.id} type="button" role="tab" className="emo-tab" aria-selected={g.id === active} aria-label={g.label} title={g.label}
              disabled={!shown.some((s) => s.id === g.id)} onClick={() => go(g.id)}>
              <Icon size={20} strokeWidth={1.5} aria-hidden="true" />
            </button>
          )
        })}
        <span className="emo-ink" style={{ transform: `translateX(${activeIdx * 100}%)` }} aria-hidden="true" />
      </div>
      <div ref={scroller} className="emo-scroll">
        {seen && !shown.length && <p className="emo-none">No emoji match "{query}".</p>}
        {seen && shown.map((g, gi) => (
          <section key={g.id} data-id={g.id} className="emo-sec" style={{ containIntrinsicSize: `auto ${HEAD + rows(g.emoji.length) * CELL}px` }}>
            <h3 className="emo-h">{g.label}</h3>
            <div className="emo-grid">
              {g.emoji.map((e, i) => {
                const k = `${gi}:${i}`
                return (
                  <button key={e} type="button" className="emo-cell" data-k={k} tabIndex={k === cur ? 0 : -1} aria-label={EMOJI_NAMES[e]} title={EMOJI_NAMES[e]}
                    onFocus={() => setCur(k)} onClick={() => onPick(e)} onKeyDown={(ev) => onGridKey(ev, gi, i)}>{e}</button>
                )
              })}
            </div>
          </section>
        ))}
      </div>
    </div>
  )
}
