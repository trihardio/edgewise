// Section switching shared by every screen: the tabs in the site header, and the ☰ menu the chart toolbar uses
// (TradingView's chart page has no site navigation, only its top-left menu).
import { BriefcaseBusiness, ChartCandlestick, FlaskConical, Home, Keyboard, LayoutGrid, ListFilter, Menu, Newspaper, Target, type LucideIcon } from 'lucide-react'
import { setState, useStore, type View } from '../lib/store'

export const SECTIONS: { view: View; label: string; icon: LucideIcon }[] = [
  { view: 'home', label: 'Home', icon: Home },
  { view: 'chart', label: 'Chart', icon: ChartCandlestick },
  { view: 'heatmap', label: 'Heatmap', icon: LayoutGrid },
  { view: 'screener', label: 'Screener', icon: ListFilter },
  { view: 'news', label: 'News', icon: Newspaper },
  { view: 'tests', label: 'Strategy Tester', icon: FlaskConical },
  { view: 'plan', label: 'Trade Plan', icon: Target },
  { view: 'desk', label: 'Desk', icon: BriefcaseBusiness },
]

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
      <div id="app-menu" popover="auto" className="app-menu" role="menu">
        {SECTIONS.map(({ view: v, label, icon: Icon }) => (
          <button key={v} type="button" role="menuitem" aria-current={v === view ? 'page' : undefined} onClick={() => go(v)}>
            <Icon size={16} strokeWidth={1.6} aria-hidden="true" />
            {label}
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
