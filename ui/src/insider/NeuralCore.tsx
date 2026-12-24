// The neural core (Rassam's reference: a "neural core" whose strings run from agents to assets, string density =
// completed runs). Lemma runs no AI here, so a string is an event one of the insider desks saw in the last 24 h:
// desks on the left, assets on the right, every string through one core. It lives (Rassam, 2026-12-25): the strings breathe
// around the core and sparks run from desk to asset, more of them where there were more events. A new event still stands out:
// one bigger light, once. Ends and string counts are the data and never move. It draws thirty times a second while it is on
// screen, not at all when it is not, and stands still with reduced motion.
import { useEffect, useMemo, useRef } from 'react'
import type { Onchain } from '../api'
import { bez, jitter, slot, slotCss, strands, sway } from './core'

type Core = Onchain['core']
const INKS = ['--ind-1', '--ind-2', '--ind-3', '--ind-4', '--data'] // one per desk, all from tokens.css
const PULSE_MS = 1400
const SPARK_S = 4.2 // from desk to asset
const TAIL = 0.07 // how much of the way its tail covers
const FRAME_MS = 32

export function NeuralCore({ core }: { core: Core }) {
  const box = useRef<HTMLDivElement>(null)
  const cv = useRef<HTMLCanvasElement>(null)
  const prev = useRef<Map<string, number> | null>(null)
  const pulses = useRef<{ desk: number; asset: number; at: number }[]>([])
  const frame = useRef(0)
  const desks = core.desks
  const assets = core.assets
  const deskIx = useMemo(() => new Map(desks.map((d, i) => [d.id, i])), [desks])
  const assetIx = useMemo(() => new Map(assets.map((a, i) => [a.id, i])), [assets])

  useEffect(() => {
    const el = box.current, c = cv.current
    if (!el || !c) return
    const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches
    const css = getComputedStyle(el)
    const ink = (v: string) => css.getPropertyValue(v).trim() || css.color
    const inks = INKS.map(ink)
    const glow = ink('--glow')

    const geometry = () => {
      const w = el.clientWidth, h = el.clientHeight
      return { w, h, x0: w * 0.2, x1: w * 0.8, cx: w * 0.5, cy: h * 0.5 }
    }
    // each end fans over most of its slot and the strands cross through a narrow waist, as in the reference
    const fan = (n: number, h: number) => Math.min(44, ((h - 56) / Math.max(1, n - 1)) * 0.7)
    const path = (g: ReturnType<typeof geometry>, d: number, a: number, k: number, s: number) => {
      const yd = slot(d, desks.length, g.h) + jitter(k, d) * fan(desks.length, g.h)
      const ya = slot(a, assets.length, g.h) + jitter(k, a + 7) * fan(assets.length, g.h)
      const mid = g.cy + (jitter(k, d + a) + sway(s, k, d * 3 + a) * 0.35) * g.h * 0.1
      return { yd, ya, mid }
    }
    const at = (g: ReturnType<typeof geometry>, q: ReturnType<typeof path>, t: number) => (t < 0.5
      ? [bez(t * 2, g.x0, g.x0 + (g.cx - g.x0) * 0.6, g.cx - (g.cx - g.x0) * 0.35, g.cx), bez(t * 2, q.yd, q.yd, q.mid, q.mid)]
      : [bez(t * 2 - 1, g.cx, g.cx + (g.x1 - g.cx) * 0.35, g.x1 - (g.x1 - g.cx) * 0.6, g.x1), bez(t * 2 - 1, q.mid, q.mid, q.ya, q.ya)])
    const paint = (now: number) => {
      const g = geometry(), s = reduce ? 0 : now / 1000
      const dpr = window.devicePixelRatio || 1
      if (c.width !== Math.round(g.w * dpr) || c.height !== Math.round(g.h * dpr)) {
        c.width = Math.round(g.w * dpr); c.height = Math.round(g.h * dpr)
      }
      const ctx = c.getContext('2d')
      if (!ctx) return
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0)
      ctx.clearRect(0, 0, g.w, g.h)
      ctx.globalCompositeOperation = 'lighter'
      ctx.lineWidth = 0.7
      for (const l of core.links) {
        const d = deskIx.get(l.desk), a = assetIx.get(l.asset)
        if (d === undefined || a === undefined) continue
        ctx.strokeStyle = inks[d % inks.length]
        ctx.globalAlpha = 0.18
        for (let k = 0; k < strands(l.n); k++) {
          const p = path(g, d, a, k, s)
          ctx.beginPath()
          ctx.moveTo(g.x0, p.yd)
          ctx.bezierCurveTo(g.x0 + (g.cx - g.x0) * 0.6, p.yd, g.cx - (g.cx - g.x0) * 0.35, p.mid, g.cx, p.mid)
          ctx.bezierCurveTo(g.cx + (g.x1 - g.cx) * 0.35, p.mid, g.x1 - (g.x1 - g.cx) * 0.6, p.ya, g.x1, p.ya)
          ctx.stroke()
        }
        if (reduce) continue
        // sparks: one for every six strings, each on its own string with its own start, bright through the core
        ctx.lineCap = 'round'
        ctx.lineWidth = 1.8
        for (let k = 0; k < strands(l.n); k += 6) {
          const t = (s / SPARK_S + jitter(k, d * 5 + a) + 1) % 1, q = path(g, d, a, k, s)
          let [x, y] = at(g, q, Math.max(0, t - TAIL))
          for (let i = 1; i <= 6; i++) { // a comet: each piece of the tail is brighter than the one behind it
            ctx.globalAlpha = Math.sin(Math.PI * t) * (i / 6) ** 1.5
            ctx.beginPath(); ctx.moveTo(x, y);
            [x, y] = at(g, q, Math.max(0, t - TAIL + (TAIL * i) / 6))
            ctx.lineTo(x, y); ctx.stroke()
          }
        }
        ctx.lineWidth = 0.7
      }
      const r = Math.min(g.w, g.h) * 0.16
      const grad = ctx.createRadialGradient(g.cx, g.cy, 0, g.cx, g.cy, r)
      grad.addColorStop(0, glow); grad.addColorStop(1, 'transparent')
      ctx.globalAlpha = core.links.length ? 0.35 + 0.07 * Math.sin(s * 0.9) : 0.12
      ctx.fillStyle = grad
      ctx.fillRect(g.cx - r, g.cy - r, 2 * r, 2 * r)
      // lights for new events: along the first strand of the link, left to right, once
      pulses.current = pulses.current.filter((p) => now - p.at < PULSE_MS)
      for (const p of pulses.current) {
        const t = (now - p.at) / PULSE_MS
        const [x, y] = at(g, path(g, p.desk, p.asset, 0, s), t)
        ctx.globalAlpha = 1 - t * 0.6
        ctx.fillStyle = inks[p.desk % inks.length]
        ctx.beginPath(); ctx.arc(x, y, 2.5, 0, Math.PI * 2); ctx.fill()
      }
      ctx.globalAlpha = 1
      ctx.globalCompositeOperation = 'source-over'
    }
    let last = 0, seen = true
    const tick = (now: number) => {
      frame.current = requestAnimationFrame(tick)
      if (now - last >= FRAME_MS) { last = now; paint(now) }
    }
    const run = () => { cancelAnimationFrame(frame.current); if (!reduce && seen && core.links.length) frame.current = requestAnimationFrame(tick) }

    // a link whose count grew since the last poll sends one light (not on the first paint: nothing is new yet)
    const counts = new Map(core.links.map((l) => [`${l.desk}|${l.asset}`, l.n]))
    if (prev.current && !reduce) {
      for (const l of core.links) {
        const was = prev.current.get(`${l.desk}|${l.asset}`) ?? 0
        const d = deskIx.get(l.desk), a = assetIx.get(l.asset)
        if (l.n > was && d !== undefined && a !== undefined) pulses.current.push({ desk: d, asset: a, at: performance.now() })
      }
    }
    prev.current = counts
    paint(performance.now())
    run()
    const ro = new ResizeObserver(() => paint(performance.now()))
    ro.observe(el)
    const io = new IntersectionObserver(([e]) => { seen = e.isIntersecting; run() })
    io.observe(el)
    return () => { ro.disconnect(); io.disconnect(); cancelAnimationFrame(frame.current) }
  }, [core, desks, assets, deskIx, assetIx])

  const summary = core.links.length
    ? core.links.map((l) => `${desks.find((d) => d.id === l.desk)?.name ?? l.desk} to ${l.asset}: ${l.n}`).join('; ')
    : 'No events yet'
  return (
    <div className="ins-core" ref={box}>
      <canvas ref={cv} role="img" aria-label={`Events in the last 24 hours by desk and asset. ${summary}`} />
      <ol className="ins-core-left" aria-hidden="true">
        {desks.map((d, i) => (
          <li key={d.id} style={{ top: slotCss(i, desks.length), ['--ink' as string]: `var(${INKS[i % INKS.length]})` }}
            className={d.events ? '' : 'is-quiet'}>
            <span className="ins-core-dot" />{d.name}<b className="num">{d.events}</b>
          </li>))}
      </ol>
      <ol className="ins-core-right" aria-hidden="true">
        {assets.map((a, i) => (
          <li key={a.id} style={{ top: slotCss(i, assets.length) }}><b className="num">{a.events}</b>{a.id}</li>))}
      </ol>
      {!core.links.length && <p className="ins-core-empty">Strings appear as the feeds see big moves and smart-money changes.</p>}
    </div>
  )
}
