// The Desk scene: a monochrome ASCII landscape with the bots from /api/bots standing on it in two rows.
import { Workflow } from 'lucide-react'
import { useLayoutEffect, useRef, useState, type CSSProperties, type ReactNode } from 'react'
import type { Bot } from '../api'
import { AsciiBackdrop } from './AsciiBackdrop'
import { Sprite } from './Sprite'
import { current, prettySub } from './live'
import { stopRun, useElapsed, type Run } from './runs'

// back row first; ids not listed here (a new bot) go after them
const ORDER = ['research', 'news', 'insider', 'screener', 'strategy-lab', 'backtest', 'trade-planner', 'portfolio']
const HORIZON = 0.46 // where the floor starts, as a fraction of the stage height
const FEET = { back: 0.6, front: 0.86 } // where each row's feet touch the floor

export function arrange(bots: Bot[]) {
  const rank = (id: string) => { const i = ORDER.indexOf(id); return i < 0 ? ORDER.length : i }
  const list = [...bots].sort((a, b) => rank(a.id) - rank(b.id))
  const back = Math.ceil(list.length / 2)
  return { back: list.slice(0, back), front: list.slice(back) }
}

/** Whole-number sprite scales so the pixels stay square: the back row is one step smaller than the front. */
function scalesFor(w: number, h: number, backCount: number) {
  const byH = Math.floor(h / 190)
  const byW = Math.floor((w / Math.max(1, backCount) - 16) / 32)
  const back = Math.max(2, Math.min(5, byH, byW))
  return { back, front: back + 1 }
}

function RunningNote({ run }: { run: Run }) {
  const t = useElapsed(run.started)
  const now = current(run.steps)
  return <>{run.botName}: {now ? <>{now.sub ? `${prettySub(now.sub)}, ` : ''}{now.label.toLowerCase()}{now.detail && now.kind !== 'delegate' ? ` · ${now.detail}` : ''}</> : 'getting started'} · <span className="num">{t}</span>. A run uses your Claude subscription.{' '}
    <button type="button" className="sc-stop" onClick={() => stopRun(run.key)} disabled={!run.runId || run.stopping}>{run.stopping ? 'Stopping…' : 'Stop run'}</button></>
}

export function Scene({ bots, selected, running, avatars, onPick, onMap, children }: {
  bots: Bot[]
  selected: string | null
  running: Run | undefined
  avatars: Record<string, string>
  onPick: (id: string) => void
  onMap: () => void
  children?: ReactNode // notices and skeletons while the bots load
}) {
  const stage = useRef<HTMLDivElement>(null)
  const [size, setSize] = useState({ w: 1200, h: 800 })
  useLayoutEffect(() => {
    const el = stage.current
    if (!el) return
    const measure = () => setSize({ w: el.clientWidth, h: el.clientHeight })
    measure()
    const ro = new ResizeObserver(measure)
    ro.observe(el)
    return () => ro.disconnect()
  }, [])

  const { back, front } = arrange(bots)
  const scale = scalesFor(size.w, size.h, back.length)

  const row = (list: Bot[], which: 'back' | 'front') => list.map((b, i) => {
    const s = scale[which]
    const x = which === 'back' ? (i + 0.5) / list.length : (i + 1) / (list.length + 1)
    const slot = size.w / (which === 'back' ? list.length : list.length + 1)
    const style = {
      left: `${x * 100}%`,
      '--pill-max': `${Math.max(80, Math.min(148, Math.floor(slot) - 12))}px`,
      top: Math.round(size.h * FEET[which] - 32 * s),
      '--phase': `${-((which === 'back' ? i : i + 3) * 0.55).toFixed(2)}s`,
    } as CSSProperties
    const isRunning = running?.bot === b.id
    return (
      <button key={b.id} type="button" className="sc-bot" style={style} data-row={which}
        data-active={b.id === selected || undefined} data-running={isRunning || undefined}
        aria-pressed={b.id === selected} title={b.role}
        onClick={() => onPick(b.id)}>
        <span className="sc-fig"><Sprite id={b.id} scale={s} avatar={avatars[b.id]} /></span>
        <span className="sc-pill">{isRunning && <i className="sc-dot" aria-hidden="true" />}{b.name.replace(/-/g, '\u2011')}{isRunning && <span className="sr-only">, running</span>}</span>
      </button>
    )
  })

  return (
    <div className="sc-stage" ref={stage} style={{ '--horizon': `${HORIZON * 100}%` } as CSSProperties}>
      <AsciiBackdrop />
      {bots.length > 0 && <p className="sc-hint" aria-live="polite">{running ? <RunningNote run={running} /> : 'Your bots. Pick one to give it a task.'}</p>}
      <button type="button" className="sc-map" onClick={onMap}><Workflow size={16} strokeWidth={1.6} aria-hidden="true" />Workflow map</button>
      {row(back, 'back')}
      {row(front, 'front')}
      {children}
    </div>
  )
}
