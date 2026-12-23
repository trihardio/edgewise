// Section switching shared by every screen: the function strip under the command line, and the ☰ menu the chart toolbar uses
// (TradingView's chart page has no site navigation, only its top-left menu).
import { Activity, Brain, BriefcaseBusiness, ChartCandlestick, ClipboardList, Compass, FlaskConical, Globe, Keyboard, ListFilter, Menu, Newspaper, Orbit, Radar, Sigma, Target, type LucideIcon } from 'lucide-react'
import { CODES } from '../lib/command'
import { startTour } from '../tour/go'
import { setState, useStore, type View } from '../lib/store'

/** `hint` is what the screen is for, in the words of someone who has never seen it. */
export interface Section { view: View; label: string; short: string; hint: string; icon: LucideIcon }
export interface SectionGroup { id: string; name: string; items: Section[] }
/** The landing screen: what matters today. The name in the top bar opens it too. */
export const HUB: Section = { view: 'hub', label: 'Today', short: 'Today', hint: 'What matters right now, and where to look next', icon: Orbit }
/** The screens in their four groups, in order. */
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
      <b className="fn-code" aria-hidden="true">{CODES[s.view]}</b>
    </button>
  )
}

/** The function strip: every screen one click away, in its group, with the code the command line takes. */
export function FunctionStrip() {
  const view = useStore((s) => s.view)
  return (
    <nav className="fn-strip" aria-label="Screens">
      {[{ id: 'hub', name: HUB.label, items: [HUB] }, ...GROUPS].map((g) => (
        <div key={g.id} role="group" aria-label={g.name} style={{ flexGrow: g.items.length }}>
          {g.items.map((s) => (
            <button key={s.view} type="button" aria-current={s.view === view ? 'page' : undefined} title={s.hint} onClick={() => setState({ view: s.view })}>
              <b className="fn-code" aria-hidden="true">{CODES[s.view]}</b><span>{s.short}</span>
            </button>
          ))}
        </div>
      ))}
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
        <button type="button" role="menuitem" className="nav-item" onClick={() => { document.getElementById('app-menu')?.hidePopover(); startTour() }}>
          <Compass size={18} strokeWidth={1.6} aria-hidden="true" />
          <span><b>Show me around</b></span>
        </button>
        <button type="button" role="menuitem" className="nav-item" onClick={() => { document.getElementById('app-menu')?.hidePopover(); setState({ shortcutsOpen: true }) }}>
          <Keyboard size={18} strokeWidth={1.6} aria-hidden="true" />
          <span><b>Keyboard shortcuts</b></span> <kbd>⌘/</kbd>
        </button>
      </div>
    </>
  )
}
