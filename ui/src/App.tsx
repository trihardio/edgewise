import { Component, useEffect, useState, type ReactNode } from 'react'
import { api, useQuery, type Meta } from './api'
import { AppMark, ATLAS, SECTIONS } from './components/AppMenu'
import { UsageMeter } from './components/UsageMeter'
import { ShortcutSheet } from './components/ShortcutSheet'
import { TickerTape } from './components/TickerTape'
import { BreakingNews } from './components/BreakingNews'
import { UpNext } from './components/UpNext'
import { SymbolSearch } from './components/SymbolSearch'
import { Notice } from './components/ui'
import { fmtClock, tzAbbrev } from './lib/format'
import { GlobalKeys } from './lib/keymap'
import { sessions } from './lib/sessions'
import { setState, useStore, type View } from './lib/store'
import { Splash } from './splash/Splash'
import ChartView from './views/ChartView'
import DeskView from './views/DeskView'
import QuantView from './views/QuantView'
import ScreenerView from './views/ScreenerView'
import BriefView from './views/BriefView'
import HomeView from './views/HomeView'
import NewsView from './views/NewsView'
import PlanView from './views/PlanView'
import TestsView from './views/TestsView'
import AtlasView from './views/AtlasView'
import './app.css'

// The Mac app hides the title bar; whichever bar is on top leaves room for the window buttons (.drag-bar).
const isDesktop = navigator.userAgent.includes('Electron')

function useNow(everyMs: number) {
  const [now, setNow] = useState(() => new Date())
  useEffect(() => {
    const id = setInterval(() => setNow(new Date()), everyMs)
    return () => clearInterval(id)
  }, [everyMs])
  return now
}

/** Left sidebar on every screen except the chart (whose drawing toolbar takes this column): sections on top,
 *  the Brain Atlas and Claude plan usage pinned to the bottom-left corner. */
function Sidebar() {
  const view = useStore((s) => s.view)
  return (
    <nav className="side" aria-label="Sections">
      {SECTIONS.map(({ view: v, label, icon: Icon }) => (
        <button key={v} type="button" aria-current={v === view ? 'page' : undefined} onClick={() => setState({ view: v })} title={label}>
          <Icon size={20} strokeWidth={1.6} aria-hidden="true" />
          <span>{label.split(' ').pop()}</span>
        </button>
      ))}
      <button type="button" className="side-atlas" aria-current={view === ATLAS.view ? 'page' : undefined}
        onClick={() => setState({ view: ATLAS.view })} title={ATLAS.label}>
        <ATLAS.icon size={20} strokeWidth={1.6} aria-hidden="true" />
        <span>Atlas</span>
      </button>
      <div className="side-foot"><UsageMeter /></div>
    </nav>
  )
}

/** Site header on every screen except the chart, which has TradingView's chart toolbar instead. */
function SiteHeader({ meta }: { meta: Meta }) {
  const now = useNow(15_000)
  const tz = meta.display_timezone
  return (
    <header className="site drag-bar">
      <button type="button" className="site-brand" onClick={() => setState({ view: 'home' })} title="Home">
        <AppMark />
        <span>{meta.name}</span>
      </button>
      <UpNext tz={tz} />
      <BreakingNews />
      <ul className="site-sessions" title="Regular weekday hours. Holidays and the IDX lunch break are not accounted for.">
        {sessions(tz, now).map((s) => (
          <li key={s.label}>
            <i className="dot" data-on={s.open} aria-hidden="true" />
            {s.label} <b>{s.state}</b>
          </li>
        ))}
        <li className="num"><b>{fmtClock(tz, now)}</b> {tzAbbrev(tz, now)}</li>
      </ul>
      {!meta.execution.live_enabled && (
        <span className="site-paper" title="Live order execution is off. Nothing in this app sends an order.">Paper only</span>
      )}
    </header>
  )
}

/** A crash inside one view shows a message there instead of a blank window. */
class ViewBoundary extends Component<{ children: ReactNode; view: View }, { error: Error | null }> {
  state = { error: null as Error | null }
  static getDerivedStateFromError(error: Error) { return { error } }
  componentDidUpdate(prev: { view: View }) {
    if (prev.view !== this.props.view && this.state.error) this.setState({ error: null })
  }
  render() {
    if (!this.state.error) return this.props.children
    return (
      <Notice title="This screen hit an error" action={<button type="button" className="btn btn-quiet" onClick={() => location.reload()}>Reload</button>}>
        {this.state.error.message} Reloading usually clears it. If it comes back, the message above says what failed.
      </Notice>
    )
  }
}

export default function App() {
  const meta = useQuery('meta', api.meta)
  const view = useStore((s) => s.view)

  useEffect(() => { if (meta.data) document.title = meta.data.name }, [meta.data])

  // Sits over whichever screen is underneath while startup goes on; it removes itself (once per window load).
  const splash = <Splash ready={Boolean(meta.data || meta.error)} />

  if (!meta.data) {
    return (
      <>
        <div className={isDesktop ? 'boot is-desktop' : 'boot'}>
          {meta.error
            ? <Notice title="Can't reach the backend" action={<button type="button" className="btn btn-primary" onClick={meta.refresh}>Try again</button>}>{meta.error.message}</Notice>
            : null}
        </div>
        {splash}
      </>
    )
  }

  const m = meta.data
  const chart = view === 'chart'
  return (
    <>
    <div className={['app', chart ? 'is-chart' : '', isDesktop ? 'is-desktop' : ''].filter(Boolean).join(' ')}>
      {!chart && <SiteHeader meta={m} />}
      {!chart && <Sidebar />}
      <main className="view">
        <ViewBoundary view={view}>
          {view === 'home' && <HomeView meta={m} />}
          {view === 'chart' && <ChartView meta={m} />}
          {view === 'heatmap' && <QuantView meta={m} />}
          {view === 'screener' && <ScreenerView meta={m} />}
          {view === 'brief' && <BriefView />}
          {view === 'news' && <NewsView meta={m} />}
          {view === 'tests' && <TestsView meta={m} />}
          {view === 'plan' && <PlanView meta={m} />}
          {view === 'desk' && <DeskView meta={m} />}
          {view === 'atlas' && <AtlasView />}
        </ViewBoundary>
      </main>
      <TickerTape />
      <SymbolSearch meta={m} />
      <ShortcutSheet />
      <GlobalKeys meta={m} />
    </div>
    {splash}
    </>
  )
}
