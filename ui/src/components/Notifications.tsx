// The bell at the top left: setups the Setup Watch found in the background (GET /api/watch, src/lemma/screener/
// watch.py) and the price alerts that fired (chart/AlertDialog.tsx, local). A setup opens the Screener's scan popup on
// its row, where the chart button draws it. The gear sets what is alerted. Polled once a minute, no AI. Paper only.
import { AlarmClock, Bell, Crosshair, Settings2 } from 'lucide-react'
import { useEffect, useRef, useState, type CSSProperties } from 'react'
import { api, useQuery, type SetupNote, type WatchFeed, type WatchSettings } from '../api'
import { alerts, markAlertsSeen, openAlertsPanel } from '../chart/AlertDialog'
import { condText } from '../chart/alerts'
import { ago, fmtPrice, tickerOf } from '../lib/format'
import { setState } from '../lib/store'
import { bigMode, setBigMode, tryBigMoment } from './BigMoment'
import { Collapse, Info, Segmented } from './ui'
import { Splitter } from './Splitter'
import '../tester/tester.css' // .ts-grade
import '../screener/scan.css' // .scn-risk
import './notifications.css'

const SCAN_LABEL: Record<string, string> = {
  'idx:swing': 'IDX swing', 'idx:intraday': 'IDX intraday',
  'crypto:swing': 'Crypto swing', 'crypto:intraday': 'Crypto intraday (when a strategy is live)',
  'us:swing': 'US swing', 'us:intraday': 'US intraday',
}
const BIG = { 'Pop-up and ding': 'ding', 'Pop-up only': 'silent', Off: 'off' } as const
const ON = { 'Fired only': true, 'Fired + setting up': false }

function desktop(n: SetupNote) {
  try {
    if ('Notification' in window && Notification.permission === 'granted') {
      new Notification(`Setup · ${tickerOf(n.symbol)} ${n.side}`, { body: `${n.strategy} · trade ${n.grade} · ${n.fired ? 'fired' : 'setting up'}`, tag: n.id })
    }
  } catch { /* no desktop notifications in this shell: the badge still shows it */ }
}

function Settings({ feed, onSaved }: { feed: WatchFeed; onSaved: () => void }) {
  const [s, setS] = useState<WatchSettings>(feed.settings)
  const [big, setBig] = useState(bigMode)
  const [err, setErr] = useState<string | null>(null)
  useEffect(() => setS(feed.settings), [feed.settings])
  const save = (patch: Partial<WatchSettings>) => {
    setS({ ...s, ...patch, scans: { ...s.scans, ...patch.scans } }); setErr(null)
    api.watchSettings(patch).then(onSaved).catch((e: Error) => setErr(e.message))
  }
  const [perm, setPerm] = useState(() => ('Notification' in window ? Notification.permission : 'denied'))
  const fmt = (t: number | null) => (t ? new Date(t * 1000).toLocaleString('en-GB', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' }) : 'not yet')
  return (
    <div className="nt-set">
      <label className="nt-row"><input type="checkbox" checked={s.enabled} onChange={(e) => save({ enabled: e.target.checked })} /> Watch for setups in the background</label>
      <fieldset disabled={!s.enabled}>
        <legend>Scans</legend>
        <div className="nt-scans">
          {feed.scans.map((k) => {
            const st = feed.status[k]
            return (
              <label key={k} className="nt-row" title={st ? `Last run ${fmt(st.started)}${st.error ? ` · ${st.error}` : st.found != null ? ` · ${st.found} new` : ''}` : 'Not run yet'}>
                <input type="checkbox" checked={Boolean(s.scans[k])} onChange={(e) => save({ scans: { [k]: e.target.checked } })} />
                {SCAN_LABEL[k] ?? k}{st?.error ? <span className="dn"> · error</span> : null}
              </label>
            )
          })}
        </div>
        <div className="nt-field"><span>Lowest trade grade</span>
          <Segmented options={['A', 'B', 'C', 'D']} value={s.min_grade} onChange={(g) => save({ min_grade: g as WatchSettings['min_grade'] })} label="Lowest trade grade" />
        </div>
        <div className="nt-field"><span>Alert when</span>
          <Segmented options={Object.keys(ON)} value={s.fired_only ? 'Fired only' : 'Fired + setting up'} onChange={(v) => save({ fired_only: ON[v as keyof typeof ON] })} label="Alert when" />
        </div>
        <div className="nt-field"><span>Sides</span>
          {(['long', 'short'] as const).map((side) => (
            <label key={side} className="nt-row"><input type="checkbox" checked={s.sides.includes(side)}
              onChange={(e) => save({ sides: e.target.checked ? [...s.sides, side] : s.sides.filter((x) => x !== side) })} /> {side === 'long' ? 'Long' : 'Short'}</label>
          ))}
          <Info label="About sides">IDX is long only (retail cannot short); short rows come from crypto and US strategies.</Info>
        </div>
        <div className="nt-field"><span>At most per scan</span>
          <Segmented options={['3', '5', '8', '15']} value={String(s.max_per_scan)} onChange={(v) => save({ max_per_scan: Number(v) })} label="At most per scan" />
        </div>
      </fieldset>
      <div className="nt-field"><span>Big moments</span>
        <Segmented options={Object.keys(BIG)} value={Object.keys(BIG).find((k) => BIG[k as keyof typeof BIG] === big)!}
          onChange={(k) => { const m = BIG[k as keyof typeof BIG]; setBigMode(m); setBig(m) }} label="Big moments" />
        <button type="button" className="btn btn-quiet btn-sm" onClick={tryBigMoment}>Try it</button>
        <Info label="About big moments">
          Ten minutes before CPI, PPI, PCE, the US jobs report, a Fed or Bank of Japan rate decision or a Fed chair speech. And when the Insider
          feeds see $50M or more go to or from a known exchange, or a top trader change a position by $20M or more, at most once an hour.
          The feeds watch while this app is in view. An insider move is a hint, not a signal.
        </Info>
      </div>
      <div className="nt-field">
        {perm === 'default'
          ? <button type="button" className="btn btn-quiet" onClick={() => { void Notification.requestPermission().then(setPerm) }}>Allow desktop notifications</button>
          : <span className="mute">Desktop notifications {perm === 'granted' ? 'on' : 'blocked by the browser'}</span>}
        <Info label="How the watch works">
          The Screener's scan runs on its own when a bar can have closed: crypto after each bar of its strategies, IDX and US
          after the close (swing) and hourly in the session (intraday). A setup is new when its symbol, strategy and side
          were not listed by the scan before, or it went from setting up to fired. No AI, free data, paper only.
        </Info>
      </div>
      {err ? <p className="dn nt-err">{err}</p> : null}
    </div>
  )
}

export function Notifications() {
  const q = useQuery('watch', api.watch, 60_000)
  const pop = useRef<HTMLDivElement>(null)
  const bell = useRef<HTMLButtonElement>(null)
  const [gear, setGear] = useState(false)
  // Opens directly under the bell, on the side that keeps it on screen; the free edge is the width handle.
  const [anchor, setAnchor] = useState<{ side: 'left' | 'right'; style: CSSProperties }>({ side: 'left', style: {} })
  const place = () => {
    const r = bell.current?.getBoundingClientRect()
    if (!r) return
    const top = r.bottom + 6
    const maxHeight = Math.max(160, window.innerHeight - top - 12) // the saved height may not run off the window
    // the popover grows out of the corner that hangs from the bell (transform-origin)
    setAnchor(r.left > window.innerWidth / 2
      ? { side: 'right', style: { top, right: Math.max(8, window.innerWidth - r.right), left: 'auto', maxHeight, transformOrigin: 'top right' } }
      : { side: 'left', style: { top, left: Math.max(8, r.left), maxHeight, transformOrigin: 'top left' } })
  }
  const fired = alerts.use((s) => s.list).filter((a) => !a.seen)
  const items = q.data?.items ?? []
  const unread = (q.data?.unread ?? 0) + fired.length

  // a desktop notification for setups that arrived since the last poll (not for the backlog on first load)
  const known = useRef<Set<string> | null>(null)
  useEffect(() => {
    if (!q.data) return
    if (known.current) q.data.items.filter((n) => !n.read && !known.current!.has(n.id)).slice(0, 3).forEach(desktop)
    known.current = new Set(q.data.items.map((n) => n.id))
  }, [q.data])

  const close = () => pop.current?.hidePopover()
  const openSetup = (n: SetupNote) => {
    close()
    if (!n.read) api.watchRead([n.id]).then(q.refresh).catch(() => {})
    setState({ view: 'screener', scanOpen: true, scanFocus: { market: n.market, kind: n.kind, symbol: n.symbol,
      spec: n.spec, side: n.side, tf: n.tf, plan: { entry: n.entry, stop: n.stop, targets: n.targets } } })
  }
  const readAll = () => { markAlertsSeen(); api.watchRead().then(q.refresh).catch(() => {}) }
  const now = Date.now()

  return (
    <>
      <button ref={bell} type="button" className="nt-btn" popoverTarget="nt-pop" onClick={place} aria-label={`Notifications${unread ? `, ${unread} new` : ''}`}
        title="Your alerts: setups found and price alerts">
        <Bell size={17} strokeWidth={1.6} aria-hidden="true" />
        {unread > 0 && <b className="nt-badge num" aria-hidden="true">{unread > 9 ? '9+' : unread}</b>}
      </button>
      <div id="nt-pop" ref={pop} popover="auto" className="nt-pop" role="dialog" aria-label="Notifications" style={anchor.style}>
        <Splitter container={pop} pane={() => pop.current} edge={anchor.side === 'right' ? 'left' : 'right'} name="--nt-w" min={320} max={900} label="Notifications width" />
        <Splitter container={pop} pane={() => pop.current} edge="bottom" name="--nt-h" min={160} max={900} label="Notifications height" />
        <header className="nt-head">
          <h2>Your alerts</h2>
          <span className="nt-tools">
            {unread > 0 && <button type="button" className="btn btn-quiet btn-sm" onClick={readAll}>Mark all read</button>}
            <button type="button" className="nt-icon" aria-pressed={gear} onClick={() => setGear(!gear)} title="What is alerted" aria-label="What is alerted">
              <Settings2 size={15} strokeWidth={1.6} aria-hidden="true" />
            </button>
          </span>
        </header>
        <Collapse open={gear && !!q.data} className="nt-collapse">{q.data ? <Settings feed={q.data} onSaved={q.refresh} /> : null}</Collapse>
        {q.error && !q.data ? <p className="nt-empty">Could not read the setup watch: {q.error.message}</p> : null}
        {q.data && !items.length && !fired.length
          ? <p className="nt-empty mute">{q.data.settings.enabled ? 'No setups found yet. The watch scans when bars close.' : 'The setup watch is off. Turn it on with the gear.'}</p>
          : null}
        <ul className="nt-list">
          {fired.map((a) => (
            <li key={a.id}>
              <button type="button" data-fresh onClick={() => { close(); setState({ view: 'chart', symbol: a.symbol }); openAlertsPanel() }}>
                <AlarmClock size={15} strokeWidth={1.6} aria-hidden="true" />
                <span className="nt-text"><b className="num">{tickerOf(a.symbol)}</b> {condText(a)}{a.message ? ` · ${a.message}` : ''}</span>
                <span className="mute num">{ago((a.fired.at(-1) ?? now) / 1000, now)}</span>
              </button>
            </li>
          ))}
          {items.map((n) => (
            <li key={n.id}>
              <button type="button" data-fresh={!n.read || undefined} onClick={() => openSetup(n)}>
                <Crosshair size={15} strokeWidth={1.6} aria-hidden="true" />
                <span className="nt-text">
                  <span className="nt-line">
                    <b className="num">{tickerOf(n.symbol)}</b>
                    <span className={n.side === 'long' ? 'up' : 'dn'}>{n.side === 'long' ? 'Long' : 'Short'}</span>
                    <span className="ts-grade nt-grade" data-grade={n.grade} title="Trade grade">{n.grade}</span>
                    <span>{n.fired ? 'Fired' : `Setting up ${n.met}/${n.total}`}</span>
                    <span className="scn-risk" data-risk={n.risk}>{n.risk} risk</span>
                  </span>
                  <span className="nt-sub mute">
                    {n.strategy} · {n.tf}{n.entry != null ? ` · entry ${fmtPrice(n.symbol, n.entry)}` : ''}{n.stop != null ? ` · stop ${fmtPrice(n.symbol, n.stop)}` : ''}
                  </span>
                </span>
                <span className="mute num">{ago(n.time, now)}</span>
              </button>
            </li>
          ))}
        </ul>
        {items.length ? <p className="nt-foot mute">A setup opens in the Screener's scan, where the chart button draws it.</p> : null}
      </div>
    </>
  )
}
