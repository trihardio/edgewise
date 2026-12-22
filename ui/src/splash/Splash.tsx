// Startup splash over the app. The film (fan.ts) is drawn by a worker on a canvas handed over to it, so it keeps
// playing while the app starts underneath; the fade to the app is a browser animation for the same reason.
// Plays once per window load. Under prefers-reduced-motion it shows the still mark and name and leaves when the app can render.
import { useEffect, useLayoutEffect, useRef, useState } from 'react'
import { AppMark } from '../components/AppMenu'
import { DURATION, FADE_AT, WORD } from './fan'
import './splash.css'

// Module scope: both of App's startup branches and StrictMode share one run, and a canvas can be handed over only once.
let started: number | null = null // when the worker began the film, on this page's clock
let played = false
let film: { worker: Worker; canvas: HTMLCanvasElement } | null = null

export function Splash({ ready }: { ready: boolean }) {
  const box = useRef<HTMLDivElement>(null)
  const stage = useRef<HTMLCanvasElement>(null)
  const [done, setDone] = useState(played)
  const [still] = useState(() => matchMedia('(prefers-reduced-motion: reduce)').matches || !('transferControlToOffscreen' in HTMLCanvasElement.prototype))
  const finish = () => { played = true; film?.worker.terminate(); film = null; setDone(true) }

  useLayoutEffect(() => {
    const el = box.current, canvas = stage.current
    if (still || done || !el || !canvas) return
    if (film?.canvas !== canvas) {
      film?.worker.terminate()
      const worker = new Worker(new URL('./splash.worker.ts', import.meta.url), { type: 'module' })
      const dpr = Math.min(window.devicePixelRatio || 1, 2)
      canvas.width = Math.round(canvas.clientWidth * dpr)
      canvas.height = Math.round(canvas.clientHeight * dpr)
      const surface = canvas.transferControlToOffscreen()
      const css = getComputedStyle(canvas), v = (name: string) => css.getPropertyValue(name).trim()
      const ink = { ground: v('--chrome'), text: v('--text-1'), brand: v('--brand'), data: v('--data'), data2: v('--data-2') }
      worker.postMessage({ canvas: surface, font: `system-ui, ${v('--font')}`, ink }, [surface])
      film = { worker, canvas }
    }
    let fade: Animation | null = null
    const begin = () => {
      if (started === null || fade) return
      fade = el.animate([{ opacity: 1 }, { opacity: 1, offset: FADE_AT / DURATION }, { opacity: 0 }], { duration: DURATION, fill: 'both' })
      fade.startTime = started
      fade.onfinish = finish
    }
    // The worker starts the film on its first frame after this window could paint, then reports when that was.
    film.worker.onmessage = (e: MessageEvent<{ epoch: number }>) => { started = e.data.epoch - performance.timeOrigin; begin() }
    film.worker.onerror = finish
    const request = requestAnimationFrame(() => film?.worker.postMessage({ go: true }))
    begin() // a remount after the film has started
    return () => {
      cancelAnimationFrame(request)
      if (fade) { fade.onfinish = null; fade.cancel() }
    }
  }, [still, done])

  useEffect(() => {
    if (!still || done) return
    if (ready) { finish(); return }
    const timer = window.setTimeout(finish, DURATION)
    return () => window.clearTimeout(timer)
  }, [still, ready, done])

  if (done) return null
  return (
    <div className="splash" ref={box} aria-hidden="true">
      {still ? <span className="splash-still"><AppMark size={60} />{WORD}</span> : <canvas ref={stage} />}
    </div>
  )
}
