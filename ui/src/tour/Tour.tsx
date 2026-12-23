// The walkthrough for someone who just installed the app (Rassam, 2026-12-24): screen by screen, a dark layer with a hole
// over the part it talks about, an arrow, and a card that says what it is and what to do with it. The same card points at
// one place when Pip is asked where something is. The stops and their words are in places.ts.
import { ArrowLeft, ArrowRight, X } from 'lucide-react'
import { useEffect, useRef } from 'react'
import { AppMark } from '../components/AppMenu'
import { CODES } from '../lib/command'
import { getState, setState, useStore } from '../lib/store'
import { endGuide, stopAt, useGuide } from './go'
import { isScreen, screenOf, STOPS, wayTo, type Place } from './places'
import './tour.css'

const PAD = 6, GAP = 52, EDGE = 12
const GIVE_UP_MS = 9_000 // a part that never shows (no data, a narrow window): the card stands alone in the middle
interface Rect { l: number; t: number; r: number; b: number }

const shown = (el: Element | null | undefined): el is HTMLElement => !!el && el.getClientRects().length > 0
const nameOf = (el: Element) => (el.getAttribute('aria-label') || (el as HTMLElement).innerText || '').replace(/\s+/g, ' ').trim().toLowerCase()
const starts = (sel: string, name: string) => [...document.querySelectorAll(sel)].find((el) => shown(el) && nameOf(el).startsWith(name.toLowerCase()))
const tabFor = (p: Place) => (p.tab ? starts('main [role="tab"], main [role="tablist"] button', p.tab) : undefined) as HTMLElement | undefined

/** The part of the page a place is about: one box, or a heading with the block under it. */
function partsOf(p: Place): HTMLElement[] {
  if (isScreen(p)) { const b = [...document.querySelectorAll<HTMLElement>('.fn-strip button')].find((el) => el.querySelector('.fn-code')?.textContent === CODES[p.view]); return b ? [b] : [] }
  if (!p.at) { const t = tabFor(p); return t ? [t] : [] }
  const el = starts('main .panel-head, main h1, main h2, main h3, main section[aria-label], main nav[aria-label], main [role="tablist"][aria-label], main aside[aria-label], main [role="toolbar"][aria-label], main div[aria-label]', p.at) as HTMLElement | undefined
  if (!el) return []
  if (!/^H\d$/.test(el.tagName)) return [el]
  const box = el.closest<HTMLElement>('.panel, section')
  if (box && box.querySelector('h1, h2, h3') === el) return [box]
  return [el, el.nextElementSibling].filter(shown)
}

function around(els: HTMLElement[]): Rect {
  const top = els[0].closest('main') ? document.querySelector('.site')?.getBoundingClientRect().bottom ?? 0 : 0
  const q = els.map((el) => el.getBoundingClientRect())
  return {
    l: Math.max(2, Math.min(...q.map((r) => r.left)) - PAD), t: Math.max(top + 2, Math.min(...q.map((r) => r.top)) - PAD),
    r: Math.min(innerWidth - 2, Math.max(...q.map((r) => r.right)) + PAD), b: Math.min(innerHeight - 2, Math.max(...q.map((r) => r.bottom)) + PAD),
  }
}

/** Where the card goes: the side with room for it and the arrow, else inside the lower right corner of the part. */
function beside(q: Rect, w: number, h: number): { x: number; y: number; side: 'below' | 'above' | 'right' | 'left' | null } {
  const cx = Math.max(EDGE, Math.min(innerWidth - w - EDGE, (q.l + q.r) / 2 - w / 2 + 60)), cy = Math.max(EDGE, Math.min(innerHeight - h - EDGE, (q.t + q.b) / 2 - h / 2))
  if (innerHeight - q.b > h + GAP + EDGE) return { x: cx, y: q.b + GAP, side: 'below' }
  if (innerWidth - q.r > w + GAP + EDGE) return { x: q.r + GAP, y: cy, side: 'right' }
  if (q.l > w + GAP + EDGE) return { x: q.l - GAP - w, y: cy, side: 'left' }
  if (q.t > h + GAP + EDGE) return { x: cx, y: q.t - GAP - h, side: 'above' }
  return { x: q.r - w - 20, y: q.b - h - 20, side: null }
}

export function Tour() {
  const guide = useGuide()
  return guide ? <Card key={guide.all ? 'tour' : guide.place?.id} place={guide.place} all={guide.all} /> : null
}

function Card({ place, all }: { place: Place | null; all: boolean }) {
  const view = useStore((s) => s.view)
  const dim = useRef<HTMLDivElement>(null), ring = useRef<HTMLDivElement>(null), card = useRef<HTMLElement>(null), arrow = useRef<SVGPathElement>(null), next = useRef<HTMLButtonElement>(null)
  const i = place ? STOPS.indexOf(place) : -1
  const nav = !!place && all && isScreen(place) // "press this button": the hole lets the click through
  const last = all && i === STOPS.length - 1
  const chapter = place ? STOPS.filter((p) => p.view === place.view) : []

  // bring the place on screen, then keep the hole, the card and the arrow on it while the page loads and scrolls
  useEffect(() => {
    const still = matchMedia('(prefers-reduced-motion: reduce)').matches, from = performance.now()
    if (place && (!nav || !document.querySelector('.fn-strip')) && getState().view !== place.view) setState({ view: place.view }) // the chart hides the bar
    let frame = 0, pressed = false, scrolled = false, had: HTMLElement | undefined, before = 0, now: (Rect & { x: number; y: number }) | null = null
    const draw = (at: number) => {
      frame = requestAnimationFrame(draw)
      const el = card.current
      if (!el || !dim.current || !ring.current || !arrow.current) return
      if (place && !nav && !pressed && place.tab) { const t = tabFor(place); if (t) { pressed = true; if (t.getAttribute('aria-selected') !== 'true') t.click() } }
      const parts = place && (nav || !place.tab || pressed) ? partsOf(place) : []
      if (parts[0] && parts[0] !== had) { had = parts[0]; scrolled = false }
      if (parts[0] && !scrolled && !nav) { scrolled = true; const tall = parts[0].getBoundingClientRect().height > innerHeight * 0.6 || parts.length > 1; parts[0].scrollIntoView({ block: tall ? 'start' : 'center', behavior: still ? 'auto' : 'smooth' }) }
      const w = el.offsetWidth, h = el.offsetHeight
      const alone = !parts.length, mid = { l: innerWidth / 2, r: innerWidth / 2, t: innerHeight / 2, b: innerHeight / 2 }
      if (alone && place && at - from < GIVE_UP_MS && now) { el.dataset.wait = 'true'; before = at; return } // still loading: stay where it is
      delete el.dataset.wait
      const q = alone ? mid : around(parts), p = alone ? { x: (innerWidth - w) / 2, y: (innerHeight - h) / 2, side: null } : beside(q, w, h)
      const to = { ...q, x: p.x, y: p.y }, k = still || !now ? 1 : 1 - Math.exp(-Math.min(0.05, (at - before) / 1000) * 13)
      before = at
      const a = (now ??= to), keys = ['l', 't', 'r', 'b', 'x', 'y'] as const
      now = Object.fromEntries(keys.map((n) => [n, Math.abs(to[n] - a[n]) < 0.4 ? to[n] : a[n] + (to[n] - a[n]) * k])) as typeof to
      const { l, t, r, b, x, y } = now
      dim.current.style.clipPath = `polygon(evenodd, 0 0, 100% 0, 100% 100%, 0 100%, 0 0, ${l}px ${t}px, ${r}px ${t}px, ${r}px ${b}px, ${l}px ${b}px, ${l}px ${t}px)`
      Object.assign(ring.current.style, { transform: `translate(${l}px, ${t}px)`, width: `${r - l}px`, height: `${b - t}px`, opacity: alone ? '0' : '1' })
      el.style.transform = `translate(${Math.round(x)}px, ${Math.round(y)}px)`
      el.style.visibility = 'visible'
      // the arrow: from the card's near edge, in a bow, to the edge of the part
      const tx = Math.max(l + 10, Math.min(r - 10, x + w / 2)), ty = Math.max(t + 10, Math.min(b - 10, y + h / 2))
      const [sx, sy, ex, ey, bx, by] = p.side === 'below' ? [x + w / 2, y - 4, (l + r) / 2, b + 5, 18, 0] : p.side === 'above' ? [x + w / 2, y + h + 4, (l + r) / 2, t - 5, 18, 0]
        : p.side === 'right' ? [x - 4, y + h / 2, r + 5, ty, 0, -14] : [x + w + 4, y + h / 2, l - 5, ty, 0, -14]
      const px = p.side === 'below' || p.side === 'above' ? (r - l > w * 1.4 ? tx - 24 : ex) : ex, mx = (sx + px) / 2 + bx, my = (sy + ey) / 2 + by
      const dir = Math.atan2(ey - my, px - mx), wing = (d: number) => `${(px - Math.cos(dir + d) * 9).toFixed(1)} ${(ey - Math.sin(dir + d) * 9).toFixed(1)}`
      arrow.current.setAttribute('d', p.side ? `M${sx.toFixed(1)} ${sy.toFixed(1)}Q${mx.toFixed(1)} ${my.toFixed(1)} ${px.toFixed(1)} ${ey.toFixed(1)}M${wing(0.5)}L${px.toFixed(1)} ${ey.toFixed(1)}L${wing(-0.5)}` : '')
    }
    frame = requestAnimationFrame(draw)
    next.current?.focus({ preventScroll: true })
    return () => cancelAnimationFrame(frame)
  }, [place, nav])

  const open = nav && place && view !== place.view // its button still has to be pressed
  const armed = useRef(false)
  useEffect(() => { // they pressed the highlighted button themselves: that is the same as Next
    if (open) armed.current = !!document.querySelector('.fn-strip') // coming from the chart, the guide itself switched the screen
    else if (armed.current) { armed.current = false; if (nav) stopAt(i + 1) }
  }, [open, nav, i])

  const go = (n: number) => { armed.current = false; stopAt(n) }
  const onward = () => {
    if (!all || last) return endGuide()
    if (open) return setState({ view: place.view }) // the effect above moves on
    go(i + 1)
  }
  const nextScreen = STOPS.findIndex((p, n) => n > i && isScreen(p))
  useEffect(() => {
    const key = (e: KeyboardEvent) => {
      if (e.key === 'Escape') endGuide()
      else if (all && e.key === 'ArrowRight') onward()
      else if (all && e.key === 'ArrowLeft' && i >= 0) go(i - 1)
      else return
      e.preventDefault(); e.stopPropagation()
    }
    addEventListener('keydown', key, true)
    return () => removeEventListener('keydown', key, true)
  })

  const minutes = Math.round((STOPS.length * 5) / 60)
  return (
    <div className="tour">
      <div className="tour-dim" ref={dim} data-soft={(!!place && !nav && !place.at) || undefined} />
      <div className="tour-ring" ref={ring} data-press={nav || undefined} />
      <svg className="tour-arrow" aria-hidden="true"><path ref={arrow} /></svg>
      <section className="tour-card" ref={card} role="dialog" aria-label={all ? 'Walkthrough' : 'Here it is'} aria-describedby="tour-text">
        {!place ? (
          <>
            <h2 className="tour-hello"><AppMark />Welcome to Lemma</h2>
            <div id="tour-text" aria-live="polite">
              <p>New here? This shows you around: what every screen is for, one at a time. About {minutes} minutes, and you can stop whenever you like.</p>
              <p className="mute">Nothing in the app sends a real order, so you cannot break anything.</p>
            </div>
            <footer>
              <button type="button" className="btn btn-quiet" onClick={endGuide}>Skip the tour</button>
              <button type="button" className="btn btn-primary" ref={next} onClick={onward}>Show me around</button>
            </footer>
          </>
        ) : (
          <>
            <header>
              <span className="mute">{all ? <><b className="num">{CODES[place.view]}</b> {screenOf(place).name}, {chapter.indexOf(place) + 1} of {chapter.length}</> : 'Here it is'}</span>
              <button type="button" className="site-icon" onClick={endGuide} aria-label={all ? 'End the tour' : 'Close'} title={all ? 'End the tour (Esc)' : 'Close (Esc)'}><X size={16} strokeWidth={1.8} aria-hidden="true" /></button>
            </header>
            <div id="tour-text" key={place.id} className="arrive-fade" aria-live="polite">
              <h2>{place.name}</h2>
              {place.is && <p>{place.is}</p>}
              {place.use && <p>{place.use}</p>}
              {!all && <p className="mute">Next time: {wayTo(place)}</p>}
              {last && <p>That is everything. Lost later? Ask Pip, at the top right: "Where is the world week?"</p>}
            </div>
            <footer>
              {all && <button type="button" className="btn btn-quiet" onClick={() => go(i - 1)}><ArrowLeft size={14} strokeWidth={1.8} aria-hidden="true" />Back</button>}
              {all && nextScreen > 0 && nextScreen !== i + 1 && <button type="button" className="btn btn-quiet" onClick={() => go(nextScreen)}>Skip this screen</button>}
              <button type="button" className="btn btn-primary" ref={next} onClick={onward}>
                {!all ? 'Got it' : last ? 'Finish' : open ? `Open ${place.name}` : 'Next'}{all && !last && <ArrowRight size={14} strokeWidth={1.8} aria-hidden="true" />}
              </button>
            </footer>
            {all && <i className="tour-bar" aria-hidden="true" style={{ transform: `scaleX(${(i + 1) / STOPS.length})` }} />}
          </>
        )}
      </section>
    </div>
  )
}

