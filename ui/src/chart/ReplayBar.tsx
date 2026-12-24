// Bar replay, like TradingView's: pick a start bar on the chart, then play, step or change speed; "Jump to real time"
// leaves replay. PriceChart cuts the candles at `replay.at` (cutAt in replay.ts) and calls pickReplayStart on a click
// while `picking`. Paper only: there are no buy or sell buttons, and nothing is simulated as an order.
import { ChevronsRight, FastForward, Pause, Play, X } from 'lucide-react'
import { useEffect } from 'react'
import { usePresence } from '../components/ui'
import { Menu } from './Menu'
import { createStore } from './mini'
import { delayMs, nextTime, SPEEDS } from './replay'
import { toast } from './state'

export interface ReplayState {
  on: boolean
  picking: boolean // waiting for the start-bar click
  at: number | null // when the replay bar closed (unix s); bars that close later are hidden
  playing: boolean
  speed: number // bars per second
}
export const replay = createStore<ReplayState>({ on: false, picking: false, at: null, playing: false, speed: 1 })

let times: number[] = []
/** PriceChart passes the loaded bars' closing times (oldest first) whenever they change, so steps land on real bars. */
export const setReplayTimes = (t: number[]) => { times = t }

export const startReplay = () => {
  replay.set({ on: true, picking: true, at: null, playing: false })
  toast('Replay: click a bar on the chart to start from it')
}
export const pickReplayStart = (t: number) => replay.set({ at: t, picking: false })
export const exitReplay = () => replay.set({ on: false, picking: false, at: null, playing: false })

/** One bar forward; false when replay already shows the newest bar. */
export function replayStep(): boolean {
  const { at } = replay.get()
  if (at === null) return false
  const next = nextTime(times, at)
  if (next === null) { replay.set({ playing: false }); toast('Replay reached the latest bar'); return false }
  replay.set({ at: next })
  return true
}

export function ReplayBar() {
  const s = replay.use((r) => r)
  const shown = usePresence(s.on) // grows in from the bottom edge, leaves faster (base.css .float-in)
  useEffect(() => {
    if (!s.playing) return
    const id = setInterval(() => { if (!replayStep()) clearInterval(id) }, delayMs(s.speed))
    return () => clearInterval(id)
  }, [s.playing, s.speed])
  if (!shown) return null
  const ready = s.at !== null
  return (
    <div className="rp-bar float-in" role="toolbar" aria-label="Bar replay" data-leaving={shown === 'leaving' || undefined}>
      {s.picking
        ? <span className="rp-hint">Click a bar to start replay</span>
        : <span className="rp-hint num">Replay</span>}
      <button type="button" className="tb-btn tb-icon" disabled={!ready} onClick={() => replay.set({ playing: !s.playing })}
        aria-label={s.playing ? 'Pause' : 'Play'} title={s.playing ? 'Pause' : 'Play'}>
        {s.playing ? <Pause size={17} strokeWidth={1.6} /> : <Play size={17} strokeWidth={1.6} />}
      </button>
      <button type="button" className="tb-btn tb-icon" disabled={!ready || s.playing} onClick={() => replayStep()} aria-label="Forward one bar" title="Forward one bar">
        <ChevronsRight size={18} strokeWidth={1.6} />
      </button>
      <Menu label="Replay speed" title="Replay speed" trigger={<><FastForward size={16} strokeWidth={1.6} aria-hidden="true" /><span className="num">{s.speed}x</span></>}>
        {(close) => SPEEDS.map((x) => (
          <button key={x} type="button" role="menuitemradio" aria-checked={x === s.speed} onClick={() => { replay.set({ speed: x }); close() }}>
            <span className="num">{x}x</span><span className="mute">{x} bar{x > 1 ? 's' : ''} a second</span>
          </button>
        ))}
      </Menu>
      <button type="button" className="tb-btn" onClick={() => { replay.set({ picking: true, playing: false }) }} disabled={s.picking} title="Pick another start bar">Select bar</button>
      <span className="tb-sep" />
      <button type="button" className="tb-btn" onClick={exitReplay} title="Leave replay and show the live chart">Jump to real time</button>
      <button type="button" className="tb-btn tb-icon" onClick={exitReplay} aria-label="Close replay" title="Close replay"><X size={16} strokeWidth={1.6} /></button>
    </div>
  )
}
