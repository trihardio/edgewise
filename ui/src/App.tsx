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
import { resumeRuns } from './desk/runs'
import './app.css'

/** One more try after a moment: the backend may be restarting or busy. */
const twice = <T,>(load: () => Promise<T>) => () => load().catch(() => new Promise((r) => setTimeout(r, 1200)).then(load))
const Theo = lazy(twice(() => import('./theo/Theo'))) // the Lemma agent's chat panel, on every screen (D-202)

// Each screen is its own chunk: the window opens on the hub without waiting for the chart or the tables behind it, and a
// screen that fails to load shows its own message (ViewBoundary) instead of taking the app down.
type Screen = (p: { meta: Meta }) => ReactNode
const LOAD: Record<View, () => Promise<{ default: Screen }>> = {
  hub: () => import('./views/HubView'),
  home: () => import('./views/HomeView'),
  chart: () => import('./views/ChartView'),
  heatmap: () => import('./views/QuantView'),
  world: () => import('./views/WorldView'),
  screener: () => import('./views/ScreenerView'),
  brief: () => import('./views/BriefView'),
  news: () => import('./views/NewsView'),
  insider: () => import('./views/InsiderView'),
  tests: () => import('./views/TestsView'),
  plan: () => import('./views/PlanView'),
  desk: () => import('./views/DeskView'),
  atlas: () => import('./views/AtlasView'),
}
const VIEWS = Object.keys(LOAD) as View[]
const screen = (v: View) => lazy(twice(LOAD[v]))
const SCREENS = Object.fromEntries(VIEWS.map((v) => [v, screen(v)])) as Record<View, ReturnType<typeof screen>>

/** Fetches the other screens one by one once the first is up, so opening a tab later never waits for the backend. */
async function loadOtherScreens() {
  for (const v of VIEWS) {
    await new Promise<void>((r) => ('requestIdleCallback' in window ? requestIdleCallback(() => r(), { timeout: 2000 }) : setTimeout(r, 200)))
    await LOAD[v]().catch(() => {}) // opening the screen tries again and says what is wrong
  }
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
          <small className="sess-foot">Regular hours, exchange holidays included. The IDX lunch break counts as open, and CME can close early around a holiday.</small>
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

/** A crash inside one view shows a message there instead of a blank window. Try again opens that screen afresh and leaves
 *  the rest of the app, with whatever is running in it, alone. */
class ViewBoundary extends Component<{ view: View; meta: Meta }, { error: Error | null }> {
  state = { error: null as Error | null }
  static getDerivedStateFromError(error: Error) { return { error } }
  componentDidUpdate(prev: { view: View }) {
    if (prev.view !== this.props.view && this.state.error) this.retry(prev.view)
  }
  retry = (view = this.props.view) => {
    SCREENS[view] = screen(view) // React.lazy keeps a failed import for good
    this.setState({ error: null })
  }
  render() {
    const Screen = SCREENS[this.props.view] // picked here, so that a retry draws the new one
    if (!this.state.error) return <Screen meta={this.props.meta} />
    return (
      <Notice title="This screen could not open" action={
        <div className="notice-acts">
          <button type="button" className="btn btn-primary" onClick={() => this.retry()}>Try again</button>
          <button type="button" className="btn btn-quiet" onClick={() => location.reload()}>Reload the app</button>
        </div>}>
        {this.state.error.message} The other screens and anything running keep going.
      </Notice>
    )
  }
}

/** Around the parts beside the screen (the tape, the bell, Pip): one that crashes goes away until the next screen change
 *  instead of blanking the whole window. */
class Beside extends Component<{ view: View; children: ReactNode }, { broken: boolean }> {
  state = { broken: false }
  static getDerivedStateFromError() { return { broken: true } }
  componentDidUpdate(prev: { view: View }) {
    if (prev.view !== this.props.view && this.state.broken) this.setState({ broken: false })
  }
  render() { return this.state.broken ? null : this.props.children }
}

export default function App() {
  const meta = useQuery('meta', api.meta)
  const view = useStore((s) => s.view)

  const explain = useStore((s) => s.explain)
  useEffect(() => { if (meta.data) document.title = meta.data.name }, [meta.data])
  const up = Boolean(meta.data)
  useEffect(() => {
    if (!up) return
    void loadOtherScreens()
    resumeRuns().catch(() => {}) // an older backend has no list of live runs
  }, [up])
  useLayoutEffect(() => { document.documentElement.dataset.explain = explain ? 'on' : 'off' }, [explain])

  const { error, refresh } = meta
  useEffect(() => { // the backend is starting or was restarted: the app opens by itself once it answers
    if (up || !error) return
    const id = setTimeout(refresh, 3000)
    return () => clearTimeout(id)
  }, [up, error]) // eslint-disable-line react-hooks/exhaustive-deps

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
    <div className={['app', chart ? 'is-chart' : '', isDesktop ? 'is-desktop' : ''].filter(Boolean).join(' ')} data-view={view}>
      {!chart && <TopBar meta={m} />}
      <main className="view">
        <Suspense fallback={<div className="view-wait" aria-busy="true" />}>
          <ViewBoundary view={view} meta={m} />
        </Suspense>
      </main>
      <Beside view={view}><TickerTape /></Beside>
      <Beside view={view}><SymbolSearch meta={m} /></Beside>
      <Beside view={view}><ScanPopup meta={m} /></Beside>
      <Beside view={view}><BigMoment /></Beside>
      <Beside view={view}><ShortcutSheet /></Beside>
      <GlobalKeys meta={m} />
      <Beside view={view}><Tour /></Beside>
      <Beside view={view}><Suspense fallback={null}><Theo /></Suspense></Beside>
    </div>
    {splash}
    </>
  )
}
