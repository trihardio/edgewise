// The Chart screen, laid out like TradingView's chart page: top toolbar, drawing tools on the left, the chart with
// its date-range bar, a widget panel (watchlist, trade plan, paper broker, evidence) and an icon strip on the right.
// No site header here: the toolbar is the top bar. Nothing on this screen sends a real order: the Paper panel's orders
// go to Lemma's own paper broker.
import { TheoButton } from '../theo/TheoButton'
import { Flame, FlaskConical, Keyboard, List, ScanSearch, Target, Wallet, type LucideIcon } from 'lucide-react'
import { useEffect, useMemo, useRef } from 'react'
import { Splitter } from '../components/Splitter'
import { api, useQuery, type Meta } from '../api'
import { withLast } from '../chart/binancelive'
import { BottomBar } from '../chart/BottomBar'
import { prefs, togglePanel, type PanelId } from '../chart/prefs'
import { inWatchlist, watchGroups } from '../chart/state'
import { FavBar } from '../chart/FavBar'
import { ChartDialogs } from '../chart/ChartDialogs'
import { exitReplay } from '../chart/ReplayBar'
import { TextDialog } from '../chart/TextDialog'
import { Tools } from '../chart/Tools'
import { TopBar } from '../chart/Toolbar'
import { EvidencePanel } from '../components/EvidencePanel'
import { LiqPanel } from '../components/LiqPanel'
import { PaperPanel } from '../components/PaperPanel'
import { PlanPanel } from '../components/PlanPanel'
import { PriceChart } from '../components/PriceChart'
import { SymbolDetails } from '../components/SymbolDetails'
import { Watchlist } from '../components/Watchlist'
import { useHeld } from '../lib/held'
import { useLiveLast } from '../lib/livefeed'
import { setState, useStore } from '../lib/store'
import './chart.css'

const STRIP: { id: PanelId; label: string; icon: LucideIcon }[] = [
  { id: 'watchlist', label: 'Watchlist', icon: List },
  { id: 'plan', label: 'Trade plan', icon: Target },
  { id: 'paper', label: 'Paper broker', icon: Wallet },
  { id: 'evidence', label: 'Evidence: backtests for this symbol', icon: FlaskConical },
  { id: 'liq', label: 'Liquidation map (crypto, estimated)', icon: Flame },
]

export default function ChartView({ meta }: { meta: Meta }) {
  const symbol = useStore((s) => s.symbol)
  const tf = useStore((s) => s.tf)
  const extras = useStore((s) => s.extraSymbols)
  const hidden = useStore((s) => s.hiddenSymbols)
  const panel = prefs.use((p) => p.panel)
  const groups = useMemo(() => watchGroups(meta, extras, hidden), [meta, extras, hidden])
  const listed = inWatchlist(symbol, meta, extras, hidden)

  const syms = groups.flatMap((g) => g.rows.map((r) => r.symbol))
  if (!listed) syms.push(symbol) // a symbol opened from search still gets a quote
  const polled = useHeld(useQuery('quotes:' + syms.join(','), () => api.quotes(syms), 60_000))
  // rows tick between the 60 s refreshes: BINANCE: from Binance's socket; US stocks, forex, futures and indices from the
  // LSE relay when LSE_API_KEY is set (lib/livefeed.ts)
  const live = useLiveLast(syms)
  const quotes = useMemo(() => (polled.data && Object.keys(live).length
    ? { ...polled, data: { ...polled.data, quotes: polled.data.quotes.map((q) => (live[q.symbol] !== undefined && !q.error ? withLast(q, live[q.symbol]) : q)) } }
    : polled), [polled, live])
  const quote = quotes.data?.quotes.find((q) => q.symbol === symbol)

  useEffect(() => exitReplay, []) // its bar is only here: the Watchlist's chart would stay cut with no way out
  const cv = useRef<HTMLDivElement>(null)
  return (
    <div className="cv" ref={cv} data-panel={panel ? 'on' : 'off'}>
      <TopBar meta={meta} symbol={symbol} tf={tf} />
      <Tools />
      <FavBar />
      <TextDialog />
      <ChartDialogs meta={meta} symbol={symbol} tf={tf} />
      <section className="cv-chart" aria-label="Chart">
        <PriceChart meta={meta} symbol={symbol} tf={tf} />
        <BottomBar meta={meta} tf={tf} />
      </section>
      {panel && (
        <aside className="cv-panel" aria-label={STRIP.find((s) => s.id === panel)?.label}>
          {/* keyed by the panel, so choosing another one fades it in (the old one has already gone) */}
          <div className="cv-panel-in arrive-fade" key={panel}>
            {panel === 'watchlist' && (
              <>
                <Watchlist meta={meta} groups={groups} quotes={quotes} />
                <SymbolDetails meta={meta} symbol={symbol} quote={quote} listed={listed} />
              </>
            )}
            {panel === 'plan' && <div className="pn-scroll"><PlanPanel symbol={symbol} /></div>}
            {panel === 'paper' && <div className="pn-scroll"><PaperPanel symbol={symbol} tz={meta.display_timezone} /></div>}
            {panel === 'evidence' && <div className="pn-scroll"><EvidencePanel meta={meta} symbol={symbol} tf={tf} /></div>}
            {panel === 'liq' && <div className="pn-scroll"><LiqPanel symbol={symbol} /></div>}
          </div>
        </aside>
      )}
      <nav className="cv-strip" aria-label="Side panels">
        {STRIP.map(({ id, label, icon: Icon }) => (
          <button key={id} type="button" className="tb-btn tl-btn" aria-pressed={panel === id} onClick={() => togglePanel(id)}
            aria-label={label} title={panel === id ? `${label} (click to collapse)` : label}>
            <Icon size={20} strokeWidth={1.6} aria-hidden="true" />
          </button>
        ))}
        <button type="button" className="tb-btn tl-btn" aria-haspopup="dialog" onClick={() => setState({ scanOpen: true })} aria-label="Screener" title="Screener (⌘J)">
          <ScanSearch size={20} strokeWidth={1.6} aria-hidden="true" />
        </button>
        <TheoButton strip />
        <div className="tl-spacer" />
        <button type="button" className="tb-btn tl-btn" onClick={() => setState({ shortcutsOpen: true })} aria-label="Keyboard shortcuts" title="Keyboard shortcuts (⌘/)">
          <Keyboard size={20} strokeWidth={1.6} aria-hidden="true" />
        </button>
      </nav>
      {panel && <Splitter container={cv} pane={() => cv.current?.querySelector('.cv-panel') as HTMLElement | null} edge="left" name="--panel-w" min={220} max={720} label="Side panel width" />}
      {panel === 'watchlist' && <Splitter container={cv} pane={() => cv.current?.querySelector('.wl') as HTMLElement | null} edge="bottom" name="--wl-h" min={150} max={640} label="Watchlist height" />}
    </div>
  )
}
