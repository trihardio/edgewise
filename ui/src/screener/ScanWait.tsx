// What you watch while a scan runs (Rassam, 2026-12-25): the Screener's person searching beside a wall with one small chart for
// each symbol. The lines are the real prices of the Screener's table. The first pass, loading the bars, draws them in sand; the passes after it
// give each line its colour, up or down. The frame moves as fast as the scan reports; which symbol it is on right now the scan
// does not say, so no name is shown.
import { useEffect, useRef } from 'react'
import { api, useQuery, type ScanJob, type ScreenerGroup } from '../api'
import { Actor } from '../desk/Sprite'

const TRAIL = 14 // charts behind the frame that still glow

export function ScanWait({ market, p }: { market: ScreenerGroup; p: ScanJob['progress'] }) {
  const table = useQuery(`screener:${market}`, () => api.screener(market))
  const lines = table.data?.rows
  const first = !p.total || p.stage === 'loading bars'
  const share = p.total ? p.done / p.total : 0
  return (
    <div className="scn-wait">
      <div className="scn-show" aria-hidden="true">
        <Actor id="screener" move="search" size={224} />
        <Wall lines={lines?.map((r) => r.spark)} n={p.total || lines?.length || 300} done={p.done} first={first} />
      </div>
      <p role="status">{p.total ? `Checked ${p.done} of ${p.total} symbols` : 'Loading bars'}{p.total ? <span className="mute"> · {p.stage}</span> : null}</p>
      <div className="scn-progress" role="progressbar" aria-label="Scan progress" aria-valuemin={0} aria-valuemax={100} aria-valuenow={Math.round(share * 100)}><i style={{ transform: `scaleX(${share})` }} /></div>
    </div>
  )
}

function Wall(props: { lines?: number[][]; n: number; done: number; first: boolean }) {
  const ref = useRef<HTMLCanvasElement>(null)
  const now = useRef(props)
  now.current = props
  const { lines, n } = props
  useEffect(() => {
    const canvas = ref.current!, g = canvas.getContext('2d')!, css = getComputedStyle(canvas), ink = (v: string) => css.getPropertyValue(v).trim()
    const C = { wait: ink('--line-strong'), sand: ink('--data'), up: ink('--up'), down: ink('--down'), white: ink('--text-1') }
    const calm = matchMedia('(prefers-reduced-motion: reduce)').matches
    const back = document.createElement('canvas'), b = back.getContext('2d')! // the charts as they are; only a changed one is drawn again
    let w = 0, h = 0, cols = 1, cw = 1, ch = 1, dpr = 1, drawn = 0, shown = 0, first = true, frame = 0, last = performance.now()

    const line = (c: CanvasRenderingContext2D, i: number, color: string, alpha: number, width: number) => {
      const v = lines?.[i]
      const x = (i % cols) * cw + cw * 0.12, y = Math.floor(i / cols) * ch + ch * 0.18, W = cw * 0.76, H = ch * 0.64
      c.strokeStyle = color; c.globalAlpha = alpha; c.lineWidth = width; c.beginPath()
      if (!v || v.length < 2) { c.moveTo(x, y + H / 2); c.lineTo(x + W, y + H / 2) } // a symbol without a line in the table
      else {
        let lo = Infinity, hi = -Infinity
        for (const q of v) { if (q < lo) lo = q; if (q > hi) hi = q }
        v.forEach((q, k) => { const X = x + (W * k) / (v.length - 1), Y = y + H - (H * (q - lo)) / (hi - lo || 1); if (k) c.lineTo(X, Y); else c.moveTo(X, Y) })
      }
      c.stroke()
    }
    const lit = (i: number): [string, number] => {
      if (first) return [C.sand, 0.5]
      const v = lines?.[i]
      return [!v || v.length < 2 ? C.sand : v[v.length - 1] >= v[0] ? C.up : C.down, 0.75]
    }
    const cell = (i: number, checked: boolean) => {
      b.clearRect((i % cols) * cw, Math.floor(i / cols) * ch, cw, ch)
      const [color, alpha] = checked ? lit(i) : first ? [C.wait, 0.8] as const : [C.sand, 0.4] as const
      line(b, i, color, alpha, 1)
    }
    const fit = () => {
      const r = canvas.getBoundingClientRect()
      dpr = Math.min(2, devicePixelRatio); w = r.width; h = r.height
      if (!w || !h) return
      cols = Math.max(1, Math.ceil(Math.sqrt((n * w) / h / 1.7))) // charts a bit wider than high
      cw = w / cols; ch = h / Math.ceil(n / cols)
      for (const c of [canvas, back]) { c.width = w * dpr; c.height = h * dpr }
      g.setTransform(dpr, 0, 0, dpr, 0, 0); b.setTransform(dpr, 0, 0, dpr, 0, 0)
      for (let i = 0; i < n; i++) cell(i, i < drawn)
    }
    const paint = (t: number) => {
      const dt = Math.min(0.1, (t - last) / 1000), { done, first: pass } = now.current
      last = t
      if (!w) return
      if (pass !== first || done < shown - 1) { first = pass; shown = drawn = 0; for (let i = 0; i < n; i++) cell(i, false) } // the next pass over the same wall
      shown = calm ? done : shown + (done - shown) * (1 - Math.exp(-dt * 1.1)) // the scan reports every second or two: move on evenly
      const to = Math.min(n, Math.floor(shown + 0.02))
      for (; drawn < to; drawn++) cell(drawn, true)
      g.clearRect(0, 0, w, h)
      g.globalAlpha = 1
      g.drawImage(back, 0, 0, w, h)
      if (calm) return
      for (let k = 1; k <= TRAIL; k++) if (to - k >= 0) line(g, to - k, C.white, 0.9 * (1 - k / (TRAIL + 1)) ** 2, 1.4)
      if (to < n) { // the frame on the chart being looked at, with a pulse so a slow moment still lives
        const x = (to % cols) * cw, y = Math.floor(to / cols) * ch, open = 1.5 + 1.5 * Math.sin(t / 260)
        g.globalAlpha = 1; g.strokeStyle = C.white; g.lineWidth = 1.5
        g.strokeRect(x - open, y - open, cw + 2 * open, ch + 2 * open)
        line(g, to, C.white, 1, 1.5)
      }
    }
    const loop = (t: number) => { frame = requestAnimationFrame(loop); paint(t) }
    fit()
    const ro = new ResizeObserver(() => { fit(); paint(performance.now()) })
    ro.observe(canvas)
    frame = requestAnimationFrame(loop)
    return () => { ro.disconnect(); cancelAnimationFrame(frame) }
  }, [lines === undefined, n]) // eslint-disable-line react-hooks/exhaustive-deps -- the table refreshes every minute; the wall keeps the lines it began with
  return <canvas ref={ref} className="scn-wall" />
}
