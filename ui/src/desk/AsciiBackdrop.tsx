// Animated ASCII landscape for the Desk: snowy peaks, a mist band and firs (Rassam's photo, 2026-11-24), drawn with
// code characters. The picture is baked into mountainArt.ts (ui/assets/desk/gen_mountains.py); each cell holds a density
// level 0-5 that picks a glyph set and one of the three grey inks. Glyphs shimmer in place and a little snow drifts down.
// Each frame only redraws the cells that changed. Static under prefers-reduced-motion; paused while the tab is hidden.
import { useLayoutEffect, useRef } from 'react'
import { MOUNTAIN_ART } from './mountainArt'

const FPS = 12
const MAIN = ['', '.', ':', '/', '+', '#'] // by density level: one glyph per level keeps the shapes readable
const GLYPHS = ['', '\'`', ';,', '\\|', '=*', '%&@'] // rare variants that shimmer in
const TONE = [0, 0, 0, 1, 2, 2] // level -> ink (--asc-1 faint, --asc-2, --asc-3)
const SNOW = '.*+\'`'
const ART_ASPECT = (MOUNTAIN_ART[0].length * 11 * 0.62) / (MOUNTAIN_ART.length * 11 * 1.05) // width / height in pixels

type Cell = { ch: string; tone: number; kind: number } // kind = density level, 0 empty

function rng(seed: number) {
  let s = seed
  return () => (s = (s * 16807) % 2147483647) / 2147483647
}

export function AsciiBackdrop() {
  const ref = useRef<HTMLCanvasElement>(null)

  useLayoutEffect(() => {
    const cv = ref.current
    const host = cv?.parentElement
    if (!cv || !host) return
    const ctx = cv.getContext('2d')
    if (!ctx) return
    const still = window.matchMedia('(prefers-reduced-motion: reduce)')
    let raf = 0, last = 0
    let w = 0, h = 0, cols = 0, rows = 0, cw = 0, lh = 0
    let grid: Cell[] = []
    let drops: { col: number; row: number; speed: number; len: number }[] = []
    let ink: string[] = [], bg = ''
    let clear: (i: number) => boolean = () => false // cells kept empty: under the caption and along the left edge
    const r = rng(11)
    const pick = (set: string) => set[Math.floor(r() * set.length)]
    const glyph = (kind: number) => (r() < 0.88 ? MAIN[kind] : pick(GLYPHS[kind]))

    const drawCell = (i: number, override?: { ch: string; tone: number }) => {
      if (clear(i)) return
      const c = override ?? grid[i]
      const x = (i % cols) * cw, y = Math.floor(i / cols) * lh
      ctx.fillStyle = bg
      ctx.fillRect(x, y, cw, lh)
      if (c.ch !== ' ') { ctx.fillStyle = ink[c.tone]; ctx.fillText(c.ch, x, y) }
    }

    const build = () => {
      w = host.clientWidth; h = host.clientHeight
      const dpr = window.devicePixelRatio || 1
      cv.width = Math.round(w * dpr); cv.height = Math.round(h * dpr)
      const css = getComputedStyle(cv)
      ink = ['--asc-1', '--asc-2', '--asc-3'].map((v) => css.getPropertyValue(v).trim() || '#777')
      bg = getComputedStyle(host).backgroundColor || '#0e1424'
      const fs = 11; cw = fs * 0.62; lh = fs * 1.05
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0)
      ctx.font = `${fs}px ${css.getPropertyValue('--sc-mono') || 'monospace'}`
      ctx.textBaseline = 'top'
      cols = Math.ceil(w / cw); rows = Math.ceil(h / lh)
      // keep the caption legible: no glyphs inside its box (+12px) or within 16px of the left edge
      const cap = host.querySelector('.sc-hint')?.getBoundingClientRect(), box = host.getBoundingClientRect()
      // the caption renders after the bots load, so a box sized for it is kept clear even before it exists
      const capR = cap ? Math.max(cap.right - box.left + 12, 330) : Math.min(w * 0.62, 440), capB = cap ? Math.max(48, cap.bottom - box.top + 12) : 48
      clear = (i) => { const x = (i % cols) * cw, y = Math.floor(i / cols) * lh; return x < 16 || (y < capB && x < capR) }
      // cover the stage with the picture: a wide stage crops the sky (bottom kept), a narrow one crops the sides (centre kept)
      const k = (w / h) / ART_ASPECT
      const artRows = MOUNTAIN_ART.length, artCols = MOUNTAIN_ART[0].length
      grid = new Array(cols * rows)
      for (let row = 0; row < rows; row++) {
        const v = (row + 0.5) / rows
        const av = k > 1 ? 1 - (1 - v) / k : v
        const line = MOUNTAIN_ART[Math.min(artRows - 1, Math.max(0, Math.floor(av * artRows)))]
        for (let col = 0; col < cols; col++) {
          const u = (col + 0.5) / cols
          const au = k < 1 ? 0.5 + (u - 0.5) * k : u
          const kind = Number(line[Math.min(artCols - 1, Math.max(0, Math.floor(au * artCols)))])
          grid[row * cols + col] = kind ? { ch: glyph(kind), tone: TONE[kind], kind } : { ch: ' ', tone: 0, kind: 0 }
        }
      }
      drops = Array.from({ length: Math.max(8, Math.round(cols / 10)) }, () => ({
        col: Math.floor(r() * cols), row: Math.floor(r() * rows), speed: 0.12 + r() * 0.35, len: 1 + Math.floor(r() * 3),
      }))
      ctx.fillStyle = bg
      ctx.fillRect(0, 0, w, h)
      for (let i = 0; i < grid.length; i++) if (grid[i].ch !== ' ') drawCell(i)
    }

    const step = () => {
      // shimmer: a few cells per frame swap glyphs within their own density level
      const n = Math.round(grid.length * 0.004)
      for (let k = 0; k < n; k++) {
        const i = Math.floor(r() * grid.length), c = grid[i]
        if (c.kind === 0) continue
        c.ch = glyph(c.kind)
        drawCell(i)
      }
      // snow: each flake's head writes a glyph over sky and mist, its tail cell is restored to the landscape;
      // a flake lands (and is erased) when it meets rock or firs
      for (const d of drops) {
        const prev = Math.floor(d.row)
        d.row += d.speed
        const head = Math.floor(d.row)
        for (let row = prev + 1; row <= head; row++) {
          const i = row * cols + d.col
          if (row >= 0 && row < rows && grid[i].kind < 3) drawCell(i, { ch: pick(SNOW), tone: 2 })
          const tail = (row - d.len) * cols + d.col
          if (row - d.len >= 0 && row - d.len < rows) drawCell(tail)
        }
        const i = head * cols + d.col
        if (head >= rows || (grid[i] && grid[i].kind >= 3)) {
          for (let k = 0; k <= d.len; k++) { const t = (head - k) * cols + d.col; if (head - k >= 0 && head - k < rows) drawCell(t) }
          d.col = Math.floor(r() * cols); d.row = -d.len; d.speed = 0.12 + r() * 0.35
        }
      }
    }

    const loop = (t: number) => {
      raf = requestAnimationFrame(loop)
      if (document.hidden || t - last < 1000 / FPS) return
      last = t
      step()
    }

    build()
    if (!still.matches) raf = requestAnimationFrame(loop)
    const ro = new ResizeObserver(() => build())
    ro.observe(host)
    const onMotion = () => { cancelAnimationFrame(raf); build(); if (!still.matches) raf = requestAnimationFrame(loop) }
    still.addEventListener('change', onMotion)
    return () => { cancelAnimationFrame(raf); ro.disconnect(); still.removeEventListener('change', onMotion) }
  }, [])

  return <canvas ref={ref} className="sc-ascii" aria-hidden="true" />
}
