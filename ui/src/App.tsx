import { Component, lazy, Suspense, useEffect, useLayoutEffect, useRef, useState, type ReactNode } from 'react'
import { api, useQuery, useSavedSince, type Meta } from './api'
import { BookOpen } from 'lucide-react'
import { AppMark, FunctionStrip, HUB } from './components/AppMenu'
import { CommandLine } from './components/CommandLine'
import { TheoButton } from './theo/TheoButton'
import { UsageMeter } from './components/UsageMeter'
import { ShortcutSheet } from './components/ShortcutSheet'
import { ScanDialog } from './screener/ScanDialog'
import { TickerTape } from './components/TickerTape'
import { BreakingNews } from './components/BreakingNews'
import { BigMoment } from './components/BigMoment'
import { Notifications } from './components/Notifications'
import { UpNext } from './components/UpNext'
import { SymbolSearch } from './components/SymbolSearch'
import { Tour } from './tour/Tour'
import { Notice, usePresence } from './components/ui'
import { fmtClock, tzAbbrev } from './lib/format'
import { GlobalKeys } from './lib/keymap'
import { sessions } from './lib/sessions'
import { setState, useStore, type View } from './lib/store'
import { Splash } from './splash/Splash'
import './app.css'

const Theo = lazy(() => import('./theo/Theo')) // the Lemma agent's chat panel, on every screen (D-202)

// Each screen is its own chunk: the window opens on the hub without loading the chart or the tables behind it,
// and a screen that fails to load shows its own message (ViewBoundary) instead of taking the app down.
const SCREENS: Record<View, ReturnType<typeof lazy<(p: { meta: Meta }) => ReactNode>>> = {
  hub: lazy(() => import('./views/HubView')),
  home: lazy(() => import('./views/HomeView')),
  chart: lazy(() => import('./views/ChartView')),
  heatmap: lazy(() => import('./views/QuantView')),
  world: lazy(() => import('./views/WorldView')),
  screener: lazy(() => import('./views/ScreenerView')),
  brief: lazy(() => import('./views/BriefView')),
  news: lazy(() => import('./views/NewsView')),
  insider: lazy(() => import('./views/InsiderView')),
  tests: lazy(() => import('./views/TestsView')),
  plan: lazy(() => import('./views/PlanView')),
  desk: lazy(() => import('./views/DeskView')),
  atlas: lazy(() => import('./views/AtlasView')),
}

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

// Regular hours as lib/sessions.ts models them (New York times for FX and CME).
const MARKET_INFO: Record<string, [name: string, hours: string]> = {
  IDX: ['Indonesia Stock Exchange', 'Mon–Fri 09:00–16:00 Jakarta'],
  NYSE: ['New York Stock Exchange', 'Mon–Fri 09:30–16:00 New York'],
  FX: ['Forex', 'Sun 17:00 to Fri 17:00 New York'],
  CME: ['CME metals and energy', 'Sun 18:00 to Fri 17:00 New York, halt 17:00–18:00'],
  Crypto: ['Crypto', 'Always open'],
}

/** The market dots and the clock. Hovering or focusing them opens a card naming each market, its state and its hours
 *  (fixed-position: the top bar clips overflow). */
function Sessions({ tz, now }: { tz: string; now: Date }) {
  const ul = useRef<HTMLUListElement>(null)
  const [pos, setPos] = useState<{ right: number; top: number }>({ right: 8, top: 52 })
  const [open, setOpen] = useState(false)
  const presence = usePresence(open)
  const show = () => {
    const r = ul.current?.getBoundingClientRect()
    if (r) { setPos({ right: Math.max(8, window.innerWidth - r.right), top: r.bottom + 8 }); setOpen(true) }
  }
  const list = sessions(tz, now)
  return (
    <>
      <ul ref={ul} className="site-sessions" tabIndex={0} aria-label="Market sessions"
        onMouseEnter={show} onMouseLeave={() => setOpen(false)} onFocus={show} onBlur={() => setOpen(false)}
        onKeyDown={(e) => { if (e.key === 'Escape') setOpen(false) }}>
        {list.map((s) => (
          <li key={s.label}>
            <i className="dot" data-on={s.open} aria-hidden="true" />
            <span>{s.label}</span><span className="sr-only"> {s.state}</span>
          </li>
        ))}
        <li className="num"><b>{fmtClock(tz, now)}</b> <span>{tzAbbrev(tz, now)}</span></li>
      </ul>
      {presence && (
        <div className="sess-card float-in" role="tooltip" style={pos} data-leaving={presence === 'leaving' || undefined}>
          {list.map((s) => (
            <div key={s.label} className="sess-row" data-on={s.open}>
              <i className="dot" data-on={s.open} aria-hidden="true" />
              <b>{s.label}</b>
              <span>{s.state}</span>
              <small>{MARKET_INFO[s.label]?.join(' · ')}</small>
            </div>
          ))}
          <small className="sess-foot">Regular weekday hours. Holidays and the IDX lunch break are not accounted for.</small>
        </div>
      )}
    </>
  )
}

/** Says when a screen is showing its last saved answer while the new one is on its way (api.ts useSavedSince). */
function SavedNote({ tz }: { tz: string }) {
  const at = useSavedSince()
  if (!at) return null
  const day = (t: number) => new Date(t).toLocaleDateString('en-GB', { timeZone: tz, day: 'numeric', month: 'short' })
  const time = new Date(at).toLocaleTimeString('en-GB', { timeZone: tz, hour: '2-digit', minute: '2-digit' })
  return <span className="site-saved" role="status" title="These figures were saved the last time this screen loaded. New ones replace them as soon as they arrive.">Saved {day(at) === day(Date.now()) ? '' : `${day(at)}, `}{time} · updating</span>
}

/** On every screen except the chart (which has TradingView's toolbar): the name (back to the hub), the command line,
 *  alerts, the markets' sessions, Explain mode and Pip; under them the function strip with every screen. */
function TopBar({ meta }: { meta: Meta }) {
  const view = useStore((s) => s.view)
  const explain = useStore((s) => s.explain)
  const now = useNow(15_000)
  const tz = meta.display_timezone
  return (
    <header className="site">
      <div className="site-top drag-bar">
      <button type="button" className="site-brand" aria-current={view === HUB.view ? 'page' : undefined} onClick={() => setState({ view: HUB.view })} title="Hub: every screen at a glance">
        <AppMark />
        <span>{meta.name}</span>
      </button>
      <CommandLine meta={meta} />
      <div className="site-end">
        <SavedNote tz={tz} />
        <UpNext tz={tz} />
        <BreakingNews />
        <Notifications />
        <Sessions tz={tz} now={now} />
        {!meta.execution.live_enabled && (
          <span className="site-paper" title="Live order execution is off. Nothing in this app sends an order.">Paper only</span>
        )}
        <button type="button" className="site-icon" aria-pressed={explain} onClick={() => setState({ explain: !explain })} aria-label="Explain mode"
          title={explain ? 'Explain mode is on: plain words under each heading. Click for the compact view.' : 'Explain mode is off. Click to add plain words under each heading.'}>
          <BookOpen size={18} strokeWidth={1.6} aria-hidden="true" />
        </button>
        <UsageMeter />
        <TheoButton />
      </div>
      </div>
      <FunctionStrip />
    </header>
  )
}

/** The Screener popup, over any screen: ⌘ J, the chart's Screener button, the Screener's Scan setups, or the bell. */
function ScanPopup({ meta }: { meta: Meta }) {
  const open = useStore((s) => s.scanOpen)
  const focus = useStore((s) => s.scanFocus) // a setup picked in the notification bell
  return <ScanDialog open={open} onClose={() => setState({ scanOpen: false, scanFocus: null })} meta={meta} focus={focus} />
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

  const explain = useStore((s) => s.explain)
  useEffect(() => { if (meta.data) document.title = meta.data.name }, [meta.data])
  useLayoutEffect(() => { document.documentElement.dataset.explain = explain ? 'on' : 'off' }, [explain])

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
  const Screen = SCREENS[view]
  return (
    <>
    <div className={['app', chart ? 'is-chart' : '', isDesktop ? 'is-desktop' : ''].filter(Boolean).join(' ')} data-view={view}>
      {!chart && <TopBar meta={m} />}
      <main className="view">
        <ViewBoundary view={view}>
          <Suspense fallback={<div className="view-wait" aria-busy="true" />}>
            <Screen meta={m} />
          </Suspense>
        </ViewBoundary>
      </main>
      <TickerTape />
      <SymbolSearch meta={m} />
      <ScanPopup meta={m} />
      <BigMoment />
      <ShortcutSheet />
      <GlobalKeys meta={m} />
      <Tour />
      <Suspense fallback={null}><Theo /></Suspense>
    </div>
    {splash}
    </>
  )
}
