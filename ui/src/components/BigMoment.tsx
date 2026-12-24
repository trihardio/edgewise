// The pop-up with a ding, over any screen, for the few moments worth looking up for: "CPI in 10 minutes", or a very large
// insider move (GET /api/top-alerts, src/lemma/top_alerts.py). It leaves by itself; the pointer on it holds it.
// A native manual popover, so it also lies over open dialogs. The bell's gear sets it (Notifications.tsx).
import { AlarmClock, Radar, X } from 'lucide-react'
import { useEffect, useRef, useState } from 'react'
import { api, type BigMoment as Moment } from '../api'
import { readJson, writeJson } from '../chart/mini'
import { cleanMode, cleanSeen, headline, pick, remember, SHOW_MS, type BigMode } from '../lib/bigmoment'
import { ding, readyDing } from '../lib/ding'
import { setState } from '../lib/store'
import './bigmoment.css'

const SEEN = 'lemma.bigmoment.seen'
const MODE = 'lemma.bigmoment.mode'
const TRY = 'lemma:bigmoment-try'
export const bigMode = () => cleanMode(readJson(MODE))
export const setBigMode = (m: BigMode) => writeJson(MODE, m)
/** The gear's "Try it": an example, marked as one. */
export const tryBigMoment = () => dispatchEvent(new Event(TRY))

export function BigMoment() {
  const [shown, setShown] = useState<{ m: Moment; text: string } | null>(null)
  const box = useRef<HTMLDivElement>(null)
  const bar = useRef<HTMLSpanElement>(null)
  const clock = useRef<Animation | null>(null)
  const items = useRef<Moment[]>([])
  const busy = useRef(false)

  const show = (m: Moment) => {
    const text = headline(m, Date.now())
    busy.current = true
    setShown({ m, text })
    if (bigMode() !== 'silent') ding()
    if (document.hidden || !document.hasFocus()) {
      try {
        if ('Notification' in window && Notification.permission === 'granted') new Notification(text, { body: m.note, tag: m.id, silent: true })
      } catch { /* no desktop notifications in this shell */ }
    }
  }
  const next = () => {
    if (busy.current || bigMode() === 'off') return
    const seen = cleanSeen(readJson(SEEN)) // read each time: another window may have shown it already
    const m = pick(items.current, seen, Date.now())
    if (!m) return
    writeJson(SEEN, remember(seen, m, Date.now()))
    show(m)
  }
  const close = () => {
    clock.current?.pause() // the bar stays where it is while the box leaves
    clock.current = null // the pointer leaving a closed box must not start it again
    box.current?.hidePopover()
    busy.current = false
    window.setTimeout(next, 600) // a second moment waits for the first to leave
  }
  const live = useRef({ next, show, close })
  live.current = { next, show, close }

  useEffect(() => {
    readyDing()
    // its own timer, not useQuery: this one also asks while the app is behind other windows
    let asking = false // one question at a time: unanswered ones would take the browser's six connections from the rest of the app
    const poll = () => {
      if (asking) return
      asking = true
      api.topAlerts(!document.hidden).then((r) => { items.current = r.items; live.current.next() }).catch(() => { /* asked again in 30 s */ }).finally(() => { asking = false })
    }
    poll()
    const id = setInterval(poll, 30_000)
    const example = () => { if (!busy.current) live.current.show({ id: 'try', kind: 'event', title: 'Example: CPI', note: 'US consumer prices. Every market can jump in both directions.', start: Date.now() / 1000 + 600 }) }
    addEventListener(TRY, example)
    return () => { clearInterval(id); removeEventListener(TRY, example) }
  }, [])

  useEffect(() => {
    if (!shown) return
    box.current?.showPopover()
    // one clock for the bar and the closing; a script animation, because reduced motion cuts CSS ones to 1 ms
    const a = bar.current?.animate([{ transform: 'scaleX(1)' }, { transform: 'scaleX(0)' }], { duration: SHOW_MS, fill: 'forwards' })
    if (!a) return
    a.onfinish = () => live.current.close()
    clock.current = a
    return () => a.cancel()
  }, [shown])

  const Icon = shown?.m.kind === 'insider' ? Radar : AlarmClock
  return (
    <div ref={box} popover="manual" className="bm" role="alert" onPointerEnter={() => clock.current?.pause()} onPointerLeave={() => clock.current?.play()}>
      {shown && (
        <>
          <span className="bm-mark"><Icon size={22} strokeWidth={1.8} aria-hidden="true" /></span>
          <button type="button" className="bm-body" title={shown.m.kind === 'insider' ? 'Open the Insider screen' : 'Open the hub, with everything coming up'}
            onClick={() => { close(); setState({ view: shown.m.kind === 'insider' ? 'insider' : 'hub' }) }}>
            <b>{shown.text}</b>
            {shown.m.note ? <span>{shown.m.note}</span> : null}
          </button>
          <button type="button" className="bm-x" onClick={close} aria-label="Close"><X size={16} strokeWidth={1.6} aria-hidden="true" /></button>
          <span ref={bar} className="bm-bar" aria-hidden="true" />
        </>
      )}
    </div>
  )
}
