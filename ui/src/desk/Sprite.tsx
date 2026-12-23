// A bot as a person, outside the Desk's room: the face beside its name (a still), or the whole figure acting (cabin/).
import { useEffect, useRef } from 'react'
import { all, T, Y } from '../cabin/mesh'
import { blinks, type Move } from '../cabin/moves'
import { BODY_VIEW, still, studio } from '../cabin/studio'
import './sprite.css'

const FPS = 8 // stop-motion on purpose (cabin/moves.ts)
/** Calls `draw` with the seconds since it began, eight times a second while it is on screen; once under reduced motion. */
export function useStopMotion(draw: (t: number) => void) {
  const latest = useRef(draw)
  latest.current = draw
  const calm = typeof matchMedia === 'function' && matchMedia('(prefers-reduced-motion: reduce)').matches
  useEffect(() => { if (calm) latest.current(1.3) })
  useEffect(() => {
    if (calm) return
    let frame = 0, last = -1
    const begun = performance.now(), loop = (now: number) => {
      frame = requestAnimationFrame(loop)
      const n = Math.floor(((now - begun) / 1000) * FPS)
      if (n !== last) { last = n; latest.current(Math.max(0, n) / FPS) }
    }
    frame = requestAnimationFrame(loop)
    return () => cancelAnimationFrame(frame)
  }, [calm])
}

/** One bot from head to toe, doing `move`. `size` in screen pixels. */
export function Actor({ id, move, size = 128 }: { id: string; move: Move; size?: number }) {
  const ref = useRef<HTMLCanvasElement>(null)
  const since = useRef({ move, t: 0 })
  useStopMotion((t) => {
    if (since.current.move !== move) since.current = { move, t }
    if (ref.current) studio()?.(ref.current, BODY_VIEW, [{ id, move, at: all(T(-0.1, 0, 0), Y(0.3)), shut: blinks(t, 1) }], t - since.current.t)
  })
  return <canvas ref={ref} className="actor" width={size} height={size} aria-hidden="true" />
}

/** The bot's face in a tile. Always beside its name. `avatar`: a picture of your own (ui/assets/bots/<id>.png). */
export function Face({ id, avatar, small }: { id: string; avatar?: string; small?: boolean }) {
  return <span className="face" data-small={small || undefined}><img src={avatar ?? still(id, 'face')} alt="" draggable={false} /></span>
}
