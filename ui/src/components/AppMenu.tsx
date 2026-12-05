// Section switching shared by every screen: the tabs in the site header, and the ☰ menu the chart toolbar uses
// (TradingView's chart page has no site navigation, only its top-left menu).
import { Activity, Brain, BriefcaseBusiness, ChartCandlestick, ClipboardList, FlaskConical, Globe, Keyboard, ListFilter, Menu, Newspaper, Orbit, Radar, Sigma, Target, type LucideIcon } from 'lucide-react'
import { setState, useStore, type View } from '../lib/store'

export interface Section { view: View; label: string; short: string; icon: LucideIcon }
/** The landing screen: every section as a tile over the world map. The name in the top bar opens it. */
export const HUB: Section = { view: 'hub', label: 'Hub', short: 'Hub', icon: Orbit }
export const SECTIONS: Section[] = [
  { view: 'home', label: 'Markets: the watchlist with a quick chart', short: 'Markets', icon: Activity }, // the id predates the hub, when this was Home
  { view: 'chart', label: 'Chart', short: 'Chart', icon: ChartCandlestick },
  { view: 'screener', label: 'Screener', short: 'Screener', icon: ListFilter },
  { view: 'brief', label: 'Brief', short: 'Brief', icon: ClipboardList },
  { view: 'heatmap', label: 'Quant', short: 'Quant', icon: Sigma }, // the id predates the Quant section; the treemap is its last group
  { view: 'world', label: 'World: countries and the data calendar on a map', short: 'World', icon: Globe },
  { view: 'news', label: 'News', short: 'News', icon: Newspaper },
  { view: 'insider', label: 'Insider: on-chain whales, exchange flows and smart money, live', short: 'Insider', icon: Radar },
  { view: 'tests', label: 'Strategy Tester', short: 'Tester', icon: FlaskConical },
  { view: 'plan', label: 'Trade Plan', short: 'Plan', icon: Target },
  { view: 'desk', label: 'Desk', short: 'Desk', icon: BriefcaseBusiness },
]
/** The Brain Atlas: everything the app knows as one map. Also at the bottom-left of the chart toolbar (Rassam, 2026-11-25). */
export const ATLAS: Section = { view: 'atlas', label: 'Brain Atlas', short: 'Atlas', icon: Brain }
/** The top bar's sections, in order. */
export const NAV: Section[] = [...SECTIONS, ATLAS]

/** The product mark. The name lives in config (meta.name) and is still undecided, so the mark carries no letter. */
export function AppMark() {
  return <span className="app-mark" aria-hidden="true" />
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
      <div id="app-menu" popover="auto" className="app-menu" role="menu" style={{ transformOrigin: 'top left' }}>
        {[HUB, ...NAV].map(({ view: v, short, icon: Icon }) => (
          <button key={v} type="button" role="menuitem" aria-current={v === view ? 'page' : undefined} onClick={() => go(v)}>
            <Icon size={16} strokeWidth={1.6} aria-hidden="true" />
            {short}
          </button>
        ))}
        <hr />
        <button type="button" role="menuitem" onClick={() => { document.getElementById('app-menu')?.hidePopover(); setState({ shortcutsOpen: true }) }}>
          <Keyboard size={16} strokeWidth={1.6} aria-hidden="true" />
          Keyboard shortcuts <kbd>⌘/</kbd>
        </button>
      </div>
    </>
  )
}
