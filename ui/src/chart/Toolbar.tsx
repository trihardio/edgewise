// The chart's top bar, laid out like Rassam's TradingView bar. Left: menu, avatar (notifications), symbol with compare,
// add symbol, interval (favourites row + all intervals), chart type, indicators and templates, alert, replay, undo / redo.
// Right: layout name and save, quick search, settings, full screen, snapshot, shortcuts. No buy, sell or order buttons:
// nothing here sends an order, and replay is paper only.
import {
  Activity, AlarmClock, Camera, ChartArea, ChartCandlestick, ChartLine, ChartSpline, Check, GitCompareArrows, Keyboard,
  Ellipsis, Maximize, Minimize, Plus, Redo2, Rewind, Search, Settings, Star, Undo2, Zap,
} from 'lucide-react'
import { useEffect, useRef, useState, useSyncExternalStore, type ReactNode } from 'react'
import { api, useQuery, type Meta } from '../api'
import { AppMenu } from '../components/AppMenu'
import { Notifications } from '../components/Notifications'
import { ago, tfLabel, tickerOf } from '../lib/format'
import { setState, useStore } from '../lib/store'
import { AlertDialog, alerts, AlertsPanel, markAlertsSeen, openAlertDialog, openAlertsPanel, unseenAlerts } from './AlertDialog'
import { condText } from './alerts'
import { ChartSettingsDialog, openChartSettings } from './SettingsDialog'
import { CompareDialog, openCompare } from './Compare'
import { DeltaFlowDialog } from './DeltaFlowDialog'
import { draw, redo, redoAt, undo, undoAt } from './drawings'
import { BarsIcon } from './icons'
import { IndicatorDialog } from './IndicatorDialog'
import { LayoutMenu, NameDialog, TemplatesMenu } from './LayoutMenu'
import { Menu } from './Menu'
import { createStore, readJson, writeJson } from './mini'
import { CHART_TYPES, INDICATORS, PANES, prefs, setDfp, setSmc, setVp, toggleIndicator, togglePane, type ChartType } from './prefs'
import { openQuickSearch, QuickSearch } from './QuickSearch'
import { replay, ReplayBar, exitReplay, startReplay } from './ReplayBar'
import { SmcDialog } from './SmcDialog'
import { StructureDialog } from './StructureDialog'
import { chartHandle, setUi, toast, useUi } from './state'
import { VolumeProfileDialog } from './VolumeProfileDialog'
import './topbar.css'

const TYPE_ICON: Record<ChartType, ReactNode> = {
  candles: <ChartCandlestick size={18} strokeWidth={1.6} />, bars: <BarsIcon />, line: <ChartLine size={18} strokeWidth={1.6} />,
  area: <ChartArea size={18} strokeWidth={1.6} />, baseline: <ChartSpline size={18} strokeWidth={1.6} />,
}
// the favourites row before any star is changed; the full 11-interval row pushed the right-hand buttons off a 1440 px bar
const DEFAULT_FAVS = ['1m', '5m', '15m', '1h', '4h', '1d', '1w']
const USER_INITIAL = 'R' // Rassam

// favourite intervals (the stars in the interval menu), saved; null = the default row
const FAV_KEY = 'terminal.favtfs.v1'
const savedFavs = readJson(FAV_KEY)
const favs = createStore<{ tfs: string[] | null }>(
  { tfs: Array.isArray(savedFavs) ? savedFavs.filter((x): x is string => typeof x === 'string') : null },
  (s) => writeJson(FAV_KEY, s.tfs),
)

function Check1({ on }: { on: boolean }) {
  return <span className="mi-check" aria-hidden="true">{on && <Check size={14} strokeWidth={2} />}</span>
}

function useFullscreen() {
  const [on, setOn] = useState(!!document.fullscreenElement)
  useEffect(() => {
    const f = () => setOn(!!document.fullscreenElement)
    document.addEventListener('fullscreenchange', f)
    return () => document.removeEventListener('fullscreenchange', f)
  }, [])
  const flip = () => {
    const p = document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen()
    p.catch((e: unknown) => toast(`Couldn't change full screen: ${e instanceof Error ? e.message : String(e)}`))
  }
  return [on, flip] as const
}

function Fullscreen() {
  const [on, flip] = useFullscreen()
  return (
    <button type="button" className="tb-btn tb-icon" aria-pressed={on} onClick={flip} aria-label="Full screen" title="Full screen">
      {on ? <Minimize size={18} strokeWidth={1.6} /> : <Maximize size={18} strokeWidth={1.6} />}
    </button>
  )
}

const snapshot = () => void chartHandle.current?.snapshot()
const openShortcuts = () => setState({ shortcutsOpen: true })

/** At 1280 px and narrower the bar (1100 px at the least, the Mac app's minimum window) would scroll, so its rarely used buttons (compare, quick search, full screen, snapshot, shortcuts) fold into one menu, as in TradingView. */
const NARROW = '(max-width: 1280px)'
const useNarrow = () => useSyncExternalStore(
  (cb) => { const m = matchMedia(NARROW); m.addEventListener('change', cb); return () => m.removeEventListener('change', cb) },
  () => matchMedia(NARROW).matches,
)

function MoreMenu() {
  const [full, flip] = useFullscreen()
  return (
    <Menu label="More" title="More: quick search, compare symbol, full screen, snapshot, shortcuts" caret={false} className="tb-icon" trigger={<Ellipsis size={18} strokeWidth={1.6} aria-hidden="true" />}>
      {(close) => (
        <>
          <button type="button" role="menuitem" onClick={() => { close(); openQuickSearch() }}><Zap size={16} strokeWidth={1.6} aria-hidden="true" />Quick search</button>
          <button type="button" role="menuitem" onClick={() => { close(); openCompare() }}><GitCompareArrows size={16} strokeWidth={1.6} aria-hidden="true" />Compare symbol</button>
          <button type="button" role="menuitem" onClick={() => { close(); flip() }}>
            {full ? <Minimize size={16} strokeWidth={1.6} aria-hidden="true" /> : <Maximize size={16} strokeWidth={1.6} aria-hidden="true" />}{full ? 'Exit full screen' : 'Full screen'}
          </button>
          <button type="button" role="menuitem" onClick={() => { close(); snapshot() }}><Camera size={16} strokeWidth={1.6} aria-hidden="true" />Snapshot: copy the chart<kbd>⌥S</kbd></button>
          <button type="button" role="menuitem" onClick={() => { close(); openShortcuts() }}><Keyboard size={16} strokeWidth={1.6} aria-hidden="true" />Keyboard shortcuts<kbd>⌘/</kbd></button>
        </>
      )}
    </Menu>
  )
}

// ── avatar: triggered alerts and breaking news since last opened ─────────────────
const NEWS_SEEN = 'edgewise.breaking.seen' // shared with the site header's bell (components/BreakingNews.tsx)
function Avatar() {
  const q = useQuery('breaking', api.breaking, 60_000)
  const [seen, setSeen] = useState(() => Number(readJson(NEWS_SEEN)) || 0)
  const list = alerts.use((s) => s.list)
  const unseen = alerts.use(unseenAlerts)
  const pop = useRef<HTMLDivElement>(null)
  const items = q.data?.items ?? []
  const fresh = items.filter((i) => i.published > seen)
  const count = unseen + fresh.length
  const newest = Math.max(0, ...items.map((i) => i.published))
  useEffect(() => {
    const el = pop.current!
    const onToggle = (e: Event) => {
      if ((e as ToggleEvent).newState !== 'closed') return // marked seen on close, so this opening still shows what is new
      markAlertsSeen()
      if (newest) { writeJson(NEWS_SEEN, newest); setSeen(newest) }
    }
    el.addEventListener('toggle', onToggle)
    return () => el.removeEventListener('toggle', onToggle)
  }, [newest])
  const fired = list.filter((a) => !a.seen)
  const now = Date.now()
  const close = () => pop.current?.hidePopover()
  return (
    <>
      <button type="button" className="tb-btn tb-icon av-btn" popoverTarget="tb-avatar" aria-label={`Account and notifications${count ? `, ${count} new` : ''}`} title="Notifications">
        <span className="av" aria-hidden="true">{USER_INITIAL}</span>
        {count > 0 && <b className="av-badge num" aria-hidden="true">{count > 9 ? '9+' : count}</b>}
      </button>
      <div id="tb-avatar" ref={pop} popover="auto" className="app-menu cv-menu av-pop" role="menu" aria-label="Notifications">
        <p className="av-head">Notifications</p>
        {fired.map((a) => (
          <button key={a.id} type="button" onClick={() => { close(); openAlertsPanel() }}>
            <AlarmClock size={15} strokeWidth={1.6} aria-hidden="true" />
            <span className="av-text"><b className="num">{tickerOf(a.symbol)}</b> {condText(a)}{a.message ? ` · ${a.message}` : ''}</span>
            <span className="mute num">{ago((a.fired.at(-1) ?? now) / 1000, now)}</span>
          </button>
        ))}
        {fresh.slice(0, 6).map((i) => (
          <a key={i.id} className="av-news" href={i.url} target="_blank" rel="noopener noreferrer" role="menuitem">
            <span className="av-text">{i.title}</span><span className="mute num">{ago(i.published, now)}</span>
          </a>
        ))}
        {!fired.length && !fresh.length && <p className="mi-note mute">Nothing new. Triggered alerts and verified breaking news show here.</p>}
        <hr />
        <button type="button" onClick={() => { close(); openAlertsPanel() }}>Alerts list</button>
        <button type="button" onClick={() => { close(); setState({ view: 'news' }) }}>All news</button>
        <button type="button" onClick={() => { close(); setState({ shortcutsOpen: true }) }}>Keyboard shortcuts</button>
      </div>
    </>
  )
}

// ── interval: the favourites row, then a menu of every interval with stars ─────────
function Intervals({ tfs, tf }: { tfs: string[]; tf: string }) {
  const saved = favs.use((s) => s.tfs)
  const fav = (saved ?? DEFAULT_FAVS).filter((x) => tfs.includes(x))
  const row = tfs.filter((x) => fav.includes(x)) // in the app's order
  const star = (x: string) => favs.set({ tfs: fav.includes(x) ? fav.filter((y) => y !== x) : [...fav, x] })
  return (
    <>
      {row.map((x) => (
        <button key={x} type="button" className="tb-btn cv-tf num" aria-pressed={x === tf} onClick={() => setState({ tf: x })} title={`${x} bars`}>{tfLabel(x)}</button>
      ))}
      <Menu label="Interval" title={`Interval: ${tfLabel(tf)}`} className="cv-tf" trigger={!row.includes(tf) ? <span className="num tb-tfcur">{tfLabel(tf)}</span> : null}>
        {(close) => tfs.map((x) => (
          <div key={x} className="lo-row">
            <button type="button" role="menuitemradio" aria-checked={x === tf} onClick={() => { setState({ tf: x }); close() }}>
              <Check1 on={x === tf} /><span className="num">{tfLabel(x)}</span>
            </button>
            <button type="button" className="lo-del tf-star" aria-pressed={fav.includes(x)} onClick={() => star(x)}
              aria-label={`${fav.includes(x) ? 'Remove' : 'Add'} ${tfLabel(x)} ${fav.includes(x) ? 'from' : 'to'} favourites`} title={fav.includes(x) ? 'Remove from favourites' : 'Add to favourites'}>
              <Star size={14} strokeWidth={1.6} fill={fav.includes(x) ? 'currentColor' : 'none'} />
            </button>
          </div>
        ))}
      </Menu>
    </>
  )
}

function UndoRedo() {
  draw.use((s) => s.drawings); draw.use((s) => s.boxes); useStore((s) => s.plans); useStore((s) => s.symbol) // the stacks move with drawings, the position and the symbol
  const canUndo = undoAt() > 0, canRedo = redoAt() > 0
  return (
    <>
      <button type="button" className="tb-btn tb-icon" disabled={!canUndo} onClick={() => undo()} aria-label="Undo" title="Undo the last drawing or symbol change (⌘Z)"><Undo2 size={18} strokeWidth={1.6} /></button>
      <button type="button" className="tb-btn tb-icon" disabled={!canRedo} onClick={() => redo()} aria-label="Redo" title="Redo (⌘⇧Z)"><Redo2 size={18} strokeWidth={1.6} /></button>
    </>
  )
}

export function TopBar({ meta, symbol, tf }: { meta: Meta; symbol: string; tf: string }) {
  const type = prefs.use((p) => p.type)
  const volume = prefs.use((p) => p.volume)
  const inds = prefs.use((p) => p.indicators)
  const dfpOn = prefs.use((p) => p.dfp.on)
  const vpOn = prefs.use((p) => p.vp.on)
  const dlg = useUi((u) => u.indDialog)
  const narrow = useNarrow()
  const smcOn = prefs.use((p) => p.smc.on)
  const panes = prefs.use((p) => p.panes)
  const replayOn = replay.use((r) => r.on)
  const active = inds.length + (volume ? 1 : 0) + (dfpOn ? 1 : 0) + (vpOn ? 1 : 0) + (smcOn ? 1 : 0) + panes.length

  return (
    <header className="cv-top drag-bar">
      <AppMenu />
      <Avatar />
      <Notifications />
      <span className="tb-pill">
        <button type="button" className="tb-btn cv-sym" onClick={() => setState({ searchOpen: true })} title="Search symbol (⌘K)" aria-label={`Symbol ${tickerOf(symbol)}. Search another`}>
          <Search size={16} strokeWidth={1.8} aria-hidden="true" />
          <b>{tickerOf(symbol)}</b>
        </button>
        {narrow ? null : (
          <button type="button" className="tb-btn tb-icon tb-cmp" onClick={openCompare} aria-label="Compare symbol" title="Compare symbol: draw another symbol over this chart">
            <GitCompareArrows size={16} strokeWidth={1.6} />
          </button>
        )}
      </span>
      <button type="button" className="tb-btn tb-icon" onClick={() => setState({ searchOpen: true, searchAdd: true })} aria-label="Add symbol to the watchlist" title="Add symbol to the watchlist">
        <Plus size={18} strokeWidth={1.6} />
      </button>
      <span className="tb-sep" />
      <Intervals tfs={meta.timeframes} tf={tf} />
      <span className="tb-sep" />
      <Menu label="Chart type" title={`Chart type: ${CHART_TYPES.find((t) => t.id === type)?.label}`} trigger={TYPE_ICON[type]}>
        {(close) => CHART_TYPES.map((t) => (
          <button key={t.id} type="button" role="menuitemradio" aria-checked={t.id === type} onClick={() => { prefs.set({ type: t.id }); close() }}>
            <Check1 on={t.id === type} />{TYPE_ICON[t.id]}{t.label}
          </button>
        ))}
      </Menu>
      <span className="tb-sep" />
      <Menu label="Indicators" title="Indicators" caret={false} trigger={<><Activity size={18} strokeWidth={1.6} aria-hidden="true" /><span className="cv-ind-label">Indicators</span>{active > 0 && <span className="cv-count num">{active}</span>}</>}>
        {() => (
          <>
            <button type="button" role="menuitemcheckbox" aria-checked={volume} onClick={() => prefs.set({ volume: !volume })}>
              <Check1 on={volume} />Volume
            </button>
            <hr />
            {INDICATORS.map((d) => (
              <button key={d.id} type="button" role="menuitemcheckbox" aria-checked={inds.includes(d.id)} onClick={() => toggleIndicator(d.id)}>
                <Check1 on={inds.includes(d.id)} />
                <i className="mi-swatch" style={{ background: `var(${d.color})` }} aria-hidden="true" />{d.label}
              </button>
            ))}
            <hr />
            {PANES.map((d) => (
              <button key={d.id} type="button" role="menuitemcheckbox" aria-checked={panes.includes(d.id)} onClick={() => togglePane(d.id)}>
                <Check1 on={panes.includes(d.id)} />{d.label}
              </button>
            ))}
            <hr />
            <button type="button" role="menuitemcheckbox" aria-checked={dfpOn} onClick={() => setDfp({ on: !dfpOn })}>
              <Check1 on={dfpOn} />Delta Flow Profile
            </button>
            <button type="button" role="menuitemcheckbox" aria-checked={smcOn} onClick={() => setSmc({ on: !smcOn })}>
              <Check1 on={smcOn} />Smart Money Concepts (LuxAlgo)
            </button>
            <button type="button" role="menuitemcheckbox" aria-checked={vpOn} onClick={() => setVp({ on: !vpOn })}>
              <Check1 on={vpOn} />Volume Profile / Fixed Range
            </button>
          </>
        )}
      </Menu>
      <TemplatesMenu />
      <span className="tb-sep" />
      <button type="button" className="tb-btn" onClick={() => openAlertDialog(symbol)} title="Create alert (⌥A)">
        <AlarmClock size={18} strokeWidth={1.6} aria-hidden="true" /><span className="tb-label">Alert</span>
      </button>
      <button type="button" className="tb-btn" aria-pressed={replayOn} onClick={() => (replayOn ? exitReplay() : startReplay())} title={replayOn ? 'Leave bar replay' : 'Bar replay'}>
        <Rewind size={18} strokeWidth={1.6} aria-hidden="true" /><span className="tb-label">Replay</span>
      </button>
      <span className="tb-sep" />
      <UndoRedo />
      <DeltaFlowDialog open={dlg === 'dfp'} onClose={() => setUi({ indDialog: null })} symbol={symbol} tf={tf} tz={meta.display_timezone} />
      <VolumeProfileDialog open={dlg === 'vp'} onClose={() => setUi({ indDialog: null })} symbol={symbol} tf={tf} tz={meta.display_timezone} />
      <SmcDialog open={dlg === 'smc'} onClose={() => setUi({ indDialog: null })} />
      <StructureDialog open={dlg === 'structure'} onClose={() => setUi({ indDialog: null })} />
      {/* every other indicator's settings: double-click its name in the chart legend */}
      <IndicatorDialog id={dlg} tfs={meta.timeframes} onClose={() => setUi({ indDialog: null })} />
      <AlertDialog />
      <AlertsPanel tz={meta.display_timezone} symbol={symbol} />
      <CompareDialog meta={meta} symbol={symbol} />
      <NameDialog />
      <ChartSettingsDialog />
      <QuickSearch meta={meta} symbol={symbol} />
      <ReplayBar />
      <span className="cv-grow" />
      <LayoutMenu tfs={meta.timeframes} />
      <span className="tb-sep" />
      {narrow ? null : (
        <button type="button" className="tb-btn tb-icon" onClick={openQuickSearch} aria-label="Quick search" title="Quick search: find any action">
          <Zap size={18} strokeWidth={1.6} />
        </button>
      )}
      <button type="button" className="tb-btn tb-icon" onClick={openChartSettings} aria-label="Chart settings" title="Chart settings">
        <Settings size={18} strokeWidth={1.6} />
      </button>
      {narrow ? <MoreMenu /> : (
        <>
          <Fullscreen />
          <button type="button" className="tb-btn tb-icon" onClick={snapshot} aria-label="Snapshot: copy the chart as an image" title="Snapshot: copy the chart as an image (⌥S)">
            <Camera size={18} strokeWidth={1.6} />
          </button>
          <button type="button" className="tb-btn tb-icon" onClick={openShortcuts} aria-label="Keyboard shortcuts" title="Keyboard shortcuts (⌘/)">
            <Keyboard size={18} strokeWidth={1.6} />
          </button>
        </>
      )}
    </header>
  )
}

