// The Desk's room: a log cabin at night where the team sits around (Rassam, 2026-12-24). Press someone to ask them. Whoever
// has a question acts the work out where they are, and a bubble in their own colours says what it is in words. The people are drawn (cabin/), but
// every one of them is a real button with a name on the solid line under the picture.
import { useEffect, useMemo, useRef, useState, type CSSProperties } from 'react'
import { api, useQuery, type Bot, type Candles } from '../api'
import { cabin, place } from '../cabin/cabin'
import { app } from '../cabin/mesh'
import { blinks, type Move } from '../cabin/moves'
import { dots, sayAt, signOf } from '../cabin/signs'
import { sight, studio, type View } from '../cabin/studio'
import { asksFor } from './asks'
import { current, inWords } from './live'
import { useElapsed, type Run } from './runs'
import { useStopMotion } from './Sprite'
import './room.css'

const DOT = 2 // screen pixels to one of the picture's
const HALF = 9.75, BARS = 26, CHEER_MS = 2200
const DRESS = (id: string) => { const s = signOf(id); return { '--own': s.color, '--own-light': s.light, '--own-ground': s.ground, '--mark': dots(s.mark, s), '--trim': dots(s.trim, s) } }
const SHORT: Record<string, string> = { insider: 'Insider', backtest: 'Backtest', portfolio: 'Portfolio', 'average-down': 'Average-Down', research: 'Research', news: 'News', world: 'World', 'pump-review': 'Pumps' }
const NO_BARS = new Float32Array(BARS * 4)

function Busy({ run }: { run: Run }) { return <i className="rm-busy num">{useElapsed(run.started)}</i> }

/** `low`: only heads and shoulders, while an answer needs the height. `peek`: the bot a question under the pointer goes to. */
export function Room({ bots, picked, run, low, peek, target, onPick }: {
  bots: Bot[]; picked: string | null; run: Run | undefined; low: boolean; peek: string | null; target: { symbol: string; tf: string }; onPick: (id: string) => void
}) {
  const canvas = useRef<HTMLCanvasElement>(null), box = useRef<HTMLDivElement>(null)
  const [size, setSize] = useState({ w: 0, h: 0 })
  const [over, setOver] = useState<string | null>(null)
  const chart = useQuery<Candles>(`room-bars:${target.symbol}:${target.tf}`, () => api.candles(target.symbol, target.tf, 60))
  const bars = useMemo(() => { // the wall screen: the last bars of what the questions are about, stretched over its height
    const list = chart.data?.candles.slice(-BARS) ?? [], lo = Math.min(...list.map((b) => b.l)), hi = Math.max(...list.map((b) => b.h)), out = new Float32Array(BARS * 4), y = (v: number) => 0.08 + 0.84 * ((v - lo) / (hi - lo || 1))
    list.forEach((b, i) => out.set([y(b.o), y(b.h), y(b.l), y(b.c)], (BARS - list.length + i) * 4))
    return list.length ? out : NO_BARS
  }, [chart.data])

  useEffect(() => {
    const el = box.current!, fit = () => setSize({ w: el.clientWidth, h: el.clientHeight }), watch = new ResizeObserver(fit)
    fit(); watch.observe(el)
    return () => watch.disconnect()
  }, [])

  const seats = useMemo(() => bots.map((b, i) => ({ bot: b, ...place(b.id, i) })).sort((a, b) => a.seat.x - b.seat.x), [bots])
  const w = Math.max(1, Math.round(size.w / DOT)), h = Math.max(1, Math.round(size.h / DOT))
  const tall = (2 * HALF * h) / w // how much of the room's height is seen, in its own units
  const view: View = { eye: [0, 3.1, 24], aim: [0, low ? 1.72 : tall / 2 - 0.30, 0], half: HALF }
  const spots = useMemo(() => {
    const m = sight(view, w / h), at = (x: number, y: number, z: number) => { const p = [...app(m, [x, y, z]), m[3] * x + m[7] * y + m[11] * z + m[15]]; return [(p[0] / p[3] / 2 + 0.5) * 100, (0.5 - p[1] / p[3] / 2) * size.h] }
    return seats.map(({ seat }) => { const [x, top] = at(seat.x, seat.rest === 'stand' || seat.rest === 'hold' || seat.rest === 'lean' ? 2.55 : 2.25, seat.z); return { x, say: sayAt((x / 100) * size.w, top, ((at(seat.x + 0.62, 2, seat.z)[0] - x) / 100) * size.w, size.w, size.h) } })
  }, [seats, w, h, size.w, size.h, low]) // eslint-disable-line react-hooks/exhaustive-deps -- `view` is made of these

  const live = run && current(run.steps), busy = run?.status === 'running' ? run : undefined
  const ended = useRef<{ key: number; at: number } | null>(null)
  if (run && run.status !== 'running' && ended.current?.key !== run.key) ended.current = { key: run.key, at: performance.now() }
  const moveOf = (id: string, rest: Move): Move => {
    if (!run || run.bot !== id) return rest
    if (run.status === 'running') return live?.kind ?? 'think'
    return ended.current && performance.now() - ended.current.at < CHEER_MS ? (run.status === 'done' ? 'done' : 'failed') : rest
  }
  const act = useRef({ move: '' as string, t: 0 })
  useStopMotion((t) => {
    if (!canvas.current || !size.w || !size.h) return
    const guests = seats.map(({ bot, seat, at }, i) => ({ id: bot.id, move: moveOf(bot.id, seat.rest), at, phase: i, shut: blinks(t, i) }))
    const mine = guests.find((g) => g.id === run?.bot)
    if (mine && mine.move !== act.current.move) act.current = { move: mine.move, t }
    const n = (id: string | null) => seats.findIndex((s) => s.bot.id === id)
    studio()?.(canvas.current, view, guests, t, { key: 'cabin', build: cabin, bars }, n(picked), n(over ?? peek))
  })

  return (
    <nav className="panel rm" aria-label="The team" data-low={low || undefined} data-busy={!!busy || undefined}>
      <div className="rm-pic" ref={box}><canvas ref={canvas} width={w} height={h} aria-hidden="true" /></div>
      <ul>
        {seats.map(({ bot }, i) => {
          const what = asksFor(bot.id).what ?? bot.role, on = busy?.bot === bot.id, name = SHORT[bot.id] ?? bot.name, say = spots[i].say
          return (
            <li key={bot.id} style={{ left: `${spots[i].x}%` }}>
              <button type="button" aria-pressed={bot.id === picked} aria-label={`${bot.name}. ${what}`} onClick={() => onPick(bot.id)} data-peek={bot.id === peek || undefined}
                onPointerEnter={() => setOver(bot.id)} onPointerLeave={() => setOver(null)} onFocus={() => setOver(bot.id)} onBlur={() => setOver(null)}>
                <span>{name}{on && <Busy run={busy} />}</span>
              </button>
              {(over ? over === bot.id : on) && (
                <div className="rm-say" data-side={say.side} style={{ ...DRESS(bot.id), top: say.top, width: say.width, '--away': `${say.away}px` } as CSSProperties}>
                  <b><i aria-hidden="true" />{name}</b>
                  <p>{on ? (live ? inWords(live) : 'Getting started') : what}</p>
                </div>
              )}
            </li>
          )
        })}
      </ul>
    </nav>
  )
}
