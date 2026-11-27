// Startup splash over the app: the timeline in prism.ts as one <span> per glyph, in the Desk's mono font and cell
// proportions (AsciiBackdrop). Each glyph's opacity is a browser animation, which keeps playing while the app
// underneath is busy starting up (a canvas redrawn from script froze for up to 417 ms there). Plays once per window
// load and removes itself at 900 ms. Under prefers-reduced-motion it shows the still `Lemma_` and leaves as soon as
// the app can render.
import { useEffect, useLayoutEffect, useRef, useState } from 'react'
import { COLS, DURATION, FADE_AT, GLYPHS, INK, ROWS, keyframes } from './prism'
import './splash.css'

const CW = 0.62, LH = 1.05 // the Desk's cell: width and line height in em

// Module scope, so a remount (StrictMode, a rerender higher up) continues the same run and never replays it.
let t0: number | null = null
let played = false

export function Splash({ ready }: { ready: boolean }) {
  const ref = useRef<HTMLDivElement>(null)
  const [done, setDone] = useState(played)
  const [still] = useState(() => window.matchMedia('(prefers-reduced-motion: reduce)').matches)
  const finish = () => { played = true; setDone(true) }

  useLayoutEffect(() => {
    const grid = ref.current, box = grid?.parentElement
    if (!grid || !box || still) return
    t0 ??= performance.now()
    const run = (el: Element, frames: Keyframe[]) => {
      const a = el.animate(frames, { duration: DURATION, fill: 'both' })
      a.currentTime = performance.now() - t0! // elapsed time since the first mount, not since this one
      return a
    }
    const glyphs = Array.from(grid.children, (el, i) => run(el, keyframes(GLYPHS[i])))
    const fade = run(box, [{ opacity: 1 }, { opacity: 1, offset: FADE_AT / DURATION }, { opacity: 0 }])
    fade.onfinish = finish
    return () => { fade.onfinish = null; fade.cancel(); glyphs.forEach((a) => a.cancel()) }
  }, [still])

  useEffect(() => { if (still && ready) finish() }, [still, ready])

  if (done) return null
  const cells = still ? GLYPHS.filter((g) => g.on === 0) : GLYPHS // reduced motion: the word only
  return (
    <div className="splash" aria-hidden="true">
      <div className="splash-grid" ref={ref} style={{ width: `${COLS * CW}em`, height: `${ROWS * LH}em` }}>
        {cells.map((g, i) => (
          <span key={i} className={g.glow ? 'is-glow' : undefined}
            style={{ left: `${g.col * CW}em`, top: `${g.row * LH}em`, color: INK[g.ink], opacity: g.on === 0 ? 1 : 0 }}>{g.ch}</span>
        ))}
      </div>
    </div>
  )
}
