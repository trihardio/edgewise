// The picture to watch while a bot works (Rassam, 2026-12-23): sparks that fly from one scene to the next as the work changes
// (scenes.ts). It fills the stage's width; the text pane (StepView) covers its right side and the picture keeps to the
// rest. A scene stays at least HOLD_S, since helpers working side by side change step several times a second. For
// people who ask for reduced motion it draws one settled frame for each change.
import { useEffect, useRef } from 'react'
import { MAKE, N, PICTURE, type Frame, type Inks, type Picture, type Scene, type Spot } from './scenes'
import type { Catch, Lane, PageText, StepKind } from './live'

const HOLD_S = 3
const PANE = 0.4 // the text pane's share of the width (activity.css .act-view)
const NARROW = 760 // under this the pane sits below the picture instead (the @container rule)

interface Props { kind: StepKind; pane: boolean; catches: Catch[]; notes: string[]; helpers: Lane[]; words: string[]; page: PageText | null; still: boolean }

/** Opening a page shows that page once there is text to walk on; until then, and for searches, it is the web. */
const pictureFor = ({ kind, page }: Props): Picture => (kind === 'crawl' && page ? 'page' : PICTURE[kind])

export function Theatre(props: Props) {
  const ref = useRef<HTMLCanvasElement>(null)
  const latest = useRef(props)
  latest.current = props
  const redraw = useRef(() => {})
  const { still } = props

  useEffect(() => {
    const canvas = ref.current!, g = canvas.getContext('2d')!, css = getComputedStyle(canvas), ink = (n: string) => css.getPropertyValue(n).trim()
    const inks: Inks = { bg: ink('--bg'), line: ink('--line-strong'), text: ink('--text-1'), soft: ink('--text-2'), mute: ink('--mute'), sand: ink('--data'), teal: ink('--data-2'), brand: ink('--brand') }
    const color = [inks.sand, inks.teal, '#fff']
    const made = new Map<Picture, Scene>()
    const scene = (k: Picture) => { let s = made.get(k); if (!s) made.set(k, (s = MAKE[k]())); return s }
    let w = 0, h = 0, free = 0
    const P = new Float32Array(N * 4), pull = Float32Array.from({ length: N }, () => 0.014 + Math.random() * 0.034) // some arrive early, some late
    const haze = document.createElement('canvas'), hz = haze.getContext('2d')! // a small copy drawn back large: a soft glow for little work
    const room = () => (latest.current.pane && w >= NARROW ? w * (1 - PANE) : w)
    const fit = () => {
      const r = canvas.getBoundingClientRect(), dpr = Math.min(2, devicePixelRatio), first = !w
      w = r.width; h = r.height
      if (!w || !h) return
      canvas.width = w * dpr; canvas.height = h * dpr
      haze.width = Math.max(1, w >> 3); haze.height = Math.max(1, h >> 3)
      g.setTransform(dpr, 0, 0, dpr, 0, 0)
      if (first) { free = room(); for (let i = 0; i < N; i++) { P[i * 4] = Math.random() * w; P[i * 4 + 1] = Math.random() * h } }
      if (still) draw(0)
    }

    const mouse = { x: -999, y: 0 }
    const move = (e: PointerEvent) => { const r = canvas.getBoundingClientRect(); mouse.x = e.clientX - r.left; mouse.y = e.clientY - r.top }
    const leave = () => { mouse.x = -999 }

    const begun = performance.now(), o: Spot = { x: 0, y: 0, light: 0, ink: 0, size: 1 }
    let now: Picture = pictureFor(latest.current), was: Picture | null = null, since = 0, frame = 0, last = 0
    const draw = (stamp: number) => {
      if (!w || !h) return
      const t = still ? 5 : Math.max(0, stamp - begun) / 1000, dt = still ? 0 : Math.min(0.05, t - last), { kind, catches, notes, helpers, words, page } = latest.current
      last = t
      const want = pictureFor(latest.current)
      if (want !== now && (still || t - since > HOLD_S)) {
        was = still ? null : now; now = want; since = t
        if (!still) for (let i = 0; i < N; i++) { const a = Math.random() * 6.283, s = Math.random() * 7; P[i * 4 + 2] += Math.cos(a) * s; P[i * 4 + 3] += Math.sin(a) * s } // a burst between scenes
      }
      free += (room() - free) * (still ? 1 : 1 - Math.exp(-dt * 5))
      const f: Frame = { g, w, h, free, cx: free / 2, cy: h / 2, R: Math.min(h * 0.46, free * 0.36), t, dt, a: 1, ink: inks, still, catches, notes, helpers, words, page, scanning: kind === 'scan' }
      const age = t - since, fadeIn = still ? 1 : Math.min(1, Math.max(0, (age - 0.25) / 0.9)), fadeOut = 1 - Math.min(1, age / 0.4)
      const cur = scene(now), old = was && fadeOut > 0 ? scene(was) : null
      g.globalCompositeOperation = 'source-over'; g.globalAlpha = 1
      g.clearRect(0, 0, w, h)
      if (old) { f.a = fadeOut; old.before?.(f); old.under?.(f) }
      f.a = fadeIn
      cur.before?.(f); cur.under?.(f)

      g.globalCompositeOperation = 'lighter' // sparks that overlap glow
      const steps = Math.min(3, Math.max(1, Math.round(dt * 60)))
      for (let i = 0; i < N; i++) {
        cur.aim(i, f, o)
        const j = i * 4
        if (still) { P[j] = o.x; P[j + 1] = o.y } else for (let s = 0; s < steps; s++) {
          const dx = P[j] - mouse.x, dy = P[j + 1] - mouse.y, d = dx * dx + dy * dy
          if (d < 3600) { const push = (1 - d / 3600) * 0.045; P[j + 2] += dx * push; P[j + 3] += dy * push } // they shy from the pointer
          const k = Math.min(0.3, pull[i] * (1 + Math.max(0, age - 0.8) * 3)) // loose at first, then they keep up with a moving shape
          P[j + 2] = (P[j + 2] + (o.x - P[j]) * k) * 0.84
          P[j + 3] = (P[j + 3] + (o.y - P[j + 1]) * k) * 0.84
          P[j] += P[j + 2]; P[j + 1] += P[j + 3]
        }
        if (o.light < 0.03) continue
        g.globalAlpha = Math.min(1, o.light)
        g.fillStyle = age < 1.4 && Math.abs(P[j + 2]) + Math.abs(P[j + 3]) > 9 ? '#fff' : color[o.ink] // white-hot while it flies
        g.fillRect(P[j] - o.size / 2, P[j + 1] - o.size / 2, o.size, o.size)
      }
      hz.clearRect(0, 0, haze.width, haze.height)
      hz.drawImage(canvas, 0, 0, haze.width, haze.height)
      g.globalAlpha = 0.55
      g.drawImage(haze, 0, 0, w, h)
      g.globalCompositeOperation = 'source-over'
      if (old) { f.a = fadeOut; old.over?.(f) }
      f.a = fadeIn
      cur.over?.(f)
    }

    fit()
    const watch = new ResizeObserver(fit)
    watch.observe(canvas)
    redraw.current = () => { if (still) draw(0) }
    const loop = (stamp: number) => { frame = requestAnimationFrame(loop); draw(stamp) } // asks first: one bad frame must not end the picture
    if (!still) {
      frame = requestAnimationFrame(loop)
      canvas.addEventListener('pointermove', move)
      canvas.addEventListener('pointerleave', leave)
    }
    return () => { cancelAnimationFrame(frame); watch.disconnect(); canvas.removeEventListener('pointermove', move); canvas.removeEventListener('pointerleave', leave) }
  }, [still])

  useEffect(() => redraw.current())
  return <canvas ref={ref} className="act-canvas" aria-hidden="true" />
}
