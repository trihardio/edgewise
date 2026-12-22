// Section switching shared by every screen: the menus in the site header, and the ☰ menu the chart toolbar uses
// (TradingView's chart page has no site navigation, only its top-left menu).
import { Activity, Brain, BriefcaseBusiness, ChartCandlestick, ChevronDown, ClipboardList, FlaskConical, Globe, Keyboard, ListFilter, Menu, Newspaper, Orbit, Radar, Sigma, Target, type LucideIcon } from 'lucide-react'
import { useEffect, useRef, useState, type KeyboardEvent } from 'react'
import { setState, useStore, type View } from '../lib/store'
import { usePresence } from './ui'

/** `hint` is what the screen is for, in the words of someone who has never seen it. */
export interface Section { view: View; label: string; short: string; hint: string; icon: LucideIcon }
export interface SectionGroup { id: string; name: string; items: Section[] }
/** The landing screen: what matters today. The name in the top bar opens it too. */
export const HUB: Section = { view: 'hub', label: 'Today', short: 'Today', hint: 'What matters right now, and where to look next', icon: Orbit }
/** The top bar's menus, in order (D-216: twelve bare words became four groups that say what each screen is for). */
export const GROUPS: SectionGroup[] = [
  { id: 'markets', name: 'Markets', items: [
    { view: 'home', label: 'Watchlist', short: 'Watchlist', hint: 'Your symbols, with prices, a quick chart and key levels', icon: Activity }, // the id predates the hub, when this was Home
    { view: 'chart', label: 'Chart', short: 'Chart', hint: 'The full chart: drawings, indicators, alerts and replay', icon: ChartCandlestick },
    { view: 'screener', label: 'Screener', short: 'Screener', hint: 'Search every stock and coin, and find trade setups', icon: ListFilter },
    { view: 'world', label: 'World', short: 'World', hint: 'Stock indexes, economies and data releases on a map', icon: Globe },
  ] },
  { id: 'research', name: 'Research', items: [
    { view: 'brief', label: 'Brief', short: 'Brief', hint: 'The daily read on Indonesia and crypto, and the week ahead', icon: ClipboardList },
    { view: 'news', label: 'News', short: 'News', hint: 'Headlines by market, with the important ones marked', icon: Newspaper },
    { view: 'heatmap', label: 'Quant', short: 'Quant', hint: 'Volatility, rates, risk, seasonality and models', icon: Sigma }, // the id predates the Quant section; the treemap is its last group
    { view: 'insider', label: 'Insider', short: 'Insider', hint: 'Large crypto wallets and exchange flows, live', icon: Radar },
  ] },
  { id: 'strategies', name: 'Strategies', items: [
    { view: 'tests', label: 'Strategy tester', short: 'Tester', hint: 'Try trading rules on past prices, then on paper', icon: FlaskConical },
    { view: 'plan', label: 'Trade plan', short: 'Plan', hint: 'Size a trade and check its risk before you take it', icon: Target },
  ] },
  { id: 'ai', name: 'AI desk', items: [
    { view: 'desk', label: 'Desk', short: 'Desk', hint: 'A team of AI analysts: ask one for a full report', icon: BriefcaseBusiness },
    { view: 'atlas', label: 'Brain Atlas', short: 'Atlas', hint: 'Everything the app knows, as one map', icon: Brain },
  ] },
]
/** Every screen but the hub, in menu order. */
export const NAV: Section[] = GROUPS.flatMap((g) => g.items)
/** Also at the bottom-left of the chart toolbar (Rassam, 2026-11-25). */
export const ATLAS = NAV.find((s) => s.view === 'atlas')!

/** The product mark: many paths that end in one point, which is what a lemma does for a proof. */
export function AppMark({ size = 22 }: { size?: number }) {
  return (
    <svg className="app-mark" width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" aria-hidden="true">
      <path d="M3 4.5C10 4.5 11 12 18 12" /><path d="M3 12h15" /><path d="M3 19.5C10 19.5 11 12 18 12" />
      <circle cx="19.2" cy="12" r="2.6" fill="currentColor" stroke="none" />
    </svg>
  )
}

/** One screen in a menu: its icon, its name and what it is for. */
function Item({ s, current, role, onPick }: { s: Section; current: boolean; role?: 'menuitem'; onPick: () => void }) {
  const Icon = s.icon
  return (
    <button type="button" role={role} className="nav-item" aria-current={current ? 'page' : undefined} onClick={onPick}>
      <Icon size={18} strokeWidth={1.6} aria-hidden="true" />
      <span><b>{s.label}</b><small>{s.hint}</small></span>
    </button>
  )
}

/** The sections in the top bar: Today, then one menu per group. Pointing opens a menu, so any screen is one click
 *  away; the keyboard opens it with Enter, moves with Tab or the arrows, and leaves with Esc. */
export function SiteNav() {
  const view = useStore((s) => s.view)
  const [open, setOpen] = useState<string | null>(null)
  const [x, setX] = useState(0)
  const nav = useRef<HTMLElement>(null)
  const timer = useRef(0)
  const last = useRef(GROUPS[0])
  const group = GROUPS.find((g) => g.id === open)
  if (group) last.current = group
  const stage = usePresence(Boolean(open))
  useEffect(() => () => window.clearTimeout(timer.current), [])
  useEffect(() => { // a click anywhere else closes a menu that a tap or a click opened
    if (!open) return
    const away = (e: PointerEvent) => { if (!nav.current?.contains(e.target as Node)) setOpen(null) }
    document.addEventListener('pointerdown', away)
    return () => document.removeEventListener('pointerdown', away)
  }, [open])
  const show = (id: string, el: HTMLElement) => { window.clearTimeout(timer.current); setX(el.getBoundingClientRect().left); setOpen(id) }
  const later = (f: () => void, ms: number) => { window.clearTimeout(timer.current); timer.current = window.setTimeout(f, ms) }
  const go = (v: View) => { window.clearTimeout(timer.current); setOpen(null); setState({ view: v }) }
  const step = (e: KeyboardEvent<HTMLElement>) => {
    if (e.key === 'Escape' && open) { e.stopPropagation(); nav.current?.querySelector<HTMLElement>(`[data-group="${open}"]`)?.focus(); setOpen(null); return }
    if (e.key !== 'ArrowDown' && e.key !== 'ArrowUp') return
    const items = [...nav.current!.querySelectorAll<HTMLElement>('.nav-menu .nav-item')]
    if (!items.length) return
    e.preventDefault(); e.stopPropagation() // the watchlist listens for the arrows too
    const at = items.indexOf(document.activeElement as HTMLElement)
    items[(at + (e.key === 'ArrowDown' ? 1 : at < 0 ? 0 : -1) + items.length) % items.length].focus()
  }
  return (
    <nav ref={nav} className="site-nav" aria-label="Sections" onKeyDown={step}
      onPointerLeave={(e) => { if (e.pointerType === 'mouse') later(() => setOpen(null), 160) }}
      onBlur={(e) => { if (e.relatedTarget && !e.currentTarget.contains(e.relatedTarget as Node)) setOpen(null) }}>
      <button type="button" aria-current={view === 'hub' ? 'page' : undefined} onClick={() => go('hub')} onPointerEnter={() => later(() => setOpen(null), 60)}>{HUB.short}</button>
      {GROUPS.map((g) => {
        const here = g.items.find((i) => i.view === view)
        return (
          <button key={g.id} type="button" data-group={g.id} aria-current={here ? 'page' : undefined} aria-expanded={open === g.id} aria-haspopup="true"
            onPointerEnter={(e) => { if (e.pointerType !== 'mouse') return; const el = e.currentTarget; later(() => show(g.id, el), open ? 0 : 70) }}
            onClick={(e) => { if (open === g.id && e.detail === 0) setOpen(null); else show(g.id, e.currentTarget) }}>
            {g.name}{here && <span className="nav-here">{here.short}</span>}
            <ChevronDown size={14} strokeWidth={1.8} aria-hidden="true" />
          </button>
        )
      })}
      {stage && (
        <div className="nav-menu float-in" style={{ left: x }} data-leaving={stage === 'leaving' || undefined} inert={stage === 'leaving'}
          onPointerEnter={() => window.clearTimeout(timer.current)}>
          {last.current.items.map((s) => <Item key={s.view} s={s} current={s.view === view} onPick={() => go(s.view)} />)}
        </div>
      )}
    </nav>
  )
}

/** ☰ button + popover with the sections. Uses the native Popover API: light dismiss and Esc come free. */
export function AppMenu() {
  const view = useStore((s) => s.view)
  const go = (v: View) => {
    setState({ view: v })
    document.getElementById('app-menu')?.hidePopover()
  }
  return (
    <>
      <button type="button" className="tb-btn tb-icon" popoverTarget="app-menu" aria-label="Menu" title="Menu">
        <Menu size={18} strokeWidth={1.6} aria-hidden="true" />
      </button>
      <div id="app-menu" popover="auto" className="app-menu site-menu" role="menu" style={{ transformOrigin: 'top left' }}>
        <Item s={HUB} role="menuitem" current={view === 'hub'} onPick={() => go('hub')} />
        {GROUPS.map((g) => (
          <div key={g.id} role="group" aria-label={g.name}>
            <span className="nav-group" aria-hidden="true">{g.name}</span>
            {g.items.map((s) => <Item key={s.view} s={s} role="menuitem" current={s.view === view} onPick={() => go(s.view)} />)}
          </div>
        ))}
        <hr />
        <button type="button" role="menuitem" className="nav-item" onClick={() => { document.getElementById('app-menu')?.hidePopover(); setState({ shortcutsOpen: true }) }}>
          <Keyboard size={18} strokeWidth={1.6} aria-hidden="true" />
          <span><b>Keyboard shortcuts</b></span> <kbd>⌘/</kbd>
        </button>
      </div>
    </>
  )
}
