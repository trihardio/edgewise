import { useLayoutEffect, useRef } from 'react'
import { MOUNTAIN_ART } from './mountainArt'
import { inkAt, marbling, paintMarbling } from './marbling'

const GLYPHS = [' .', '.,', ':;', '/|', '+*', '#%']
const ART_ASPECT = (MOUNTAIN_ART[0].length * 0.62) / (MOUNTAIN_ART.length * 1.05)

type Cell = { glyph: string; glyphs: string; ink: string }

export function AsciiBackdrop() {
  const marbled = useRef<HTMLCanvasElement>(null)
  const glyphs = useRef<HTMLCanvasElement>(null)

  useLayoutEffect(() => {
    const plate = marbled.current
    const canvas = glyphs.current
    const host = canvas?.parentElement
    const ctx = canvas?.getContext('2d')
    if (!plate || !canvas || !host || !ctx) return

    const motion = window.matchMedia('(prefers-reduced-motion: reduce)')
    let animation = 0
    let last = 0
    let cols = 0, cellWidth = 0, cellHeight = 0
    let grid: Cell[] = []

    const draw = (index: number, clear = false) => {
      const cell = grid[index]
      const x = index % cols * cellWidth
      const y = Math.floor(index / cols) * cellHeight
      if (clear) ctx.clearRect(x, y, cellWidth, cellHeight)
      if (cell.glyph === ' ') return
      ctx.fillStyle = cell.ink
      ctx.fillText(cell.glyph, x + cellWidth / 2, y + cellHeight / 2)
    }

    const build = () => {
      const width = host.clientWidth
      const height = host.clientHeight
      if (!width || !height) return
      const dpr = Math.min(window.devicePixelRatio || 1, 2)
      paintMarbling(plate, width, height, dpr)
      canvas.width = Math.round(width * dpr)
      canvas.height = Math.round(height * dpr)
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0)
      const font = getComputedStyle(host).getPropertyValue('--sc-mono').trim() || 'monospace'
      ctx.font = `11px ${font}`
      ctx.textBaseline = 'middle'
      ctx.textAlign = 'center'
      cellWidth = Math.ceil(ctx.measureText('#').width) + 1
      cellHeight = 12
      cols = Math.ceil(width / cellWidth)
      const rows = Math.ceil(height / cellHeight)
      // Keep the lower slopes in frame while the ink covers the whole stage.
      const cover = (width / height) / ART_ASPECT
      grid = []
      let seed = 11
      const random = () => (seed = seed * 16807 % 2147483647) / 2147483647

      for (let row = 0; row < rows; row++) {
        const v = (row + 0.5) / rows
        const artV = cover > 1 ? 1 - (1 - v) / cover : v
        const ridge = MOUNTAIN_ART[Math.floor(artV * MOUNTAIN_ART.length)]
        for (let col = 0; col < cols; col++) {
          const u = (col + 0.5) / cols
          const artU = cover < 1 ? 0.5 + (u - 0.5) * cover : u
          const rock = Number(ridge[Math.floor(artU * ridge.length)])
          const field = marbling(u, v)
          const contour = Math.abs(Math.sin(field * 9 * Math.PI))
          const dust = random()
          const level = Math.max(rock, contour < 0.19 ? 2 : 0)
          const choices = GLYPHS[level]
          const glyph = dust < (level === 0 ? 0.82 : 0.08) ? ' ' : choices[Math.floor(random() * choices.length)]
          const tint = inkAt(field).map((channel) => Math.round(145 + channel * 0.65))
          const headerFade = Math.min(1, 0.24 + v * 4.7)
          const opacity = (0.10 + level * 0.052 + (contour < 0.19 ? 0.10 : 0)) * headerFade
          grid.push({ glyph, glyphs: glyph === ' ' ? ' ' : choices, ink: `rgba(${tint.join(',')},${opacity.toFixed(3)})` })
        }
      }
      grid.forEach((_, index) => draw(index))
    }

    const tick = (time: number) => {
      animation = requestAnimationFrame(tick)
      if (time - last < 100 || document.hidden) return
      last = time
      for (let i = 0; i < grid.length * 0.002; i++) {
        const index = Math.floor(Math.random() * grid.length)
        const cell = grid[index]
        if (cell.glyphs.length < 2) continue
        cell.glyph = cell.glyphs[Math.floor(Math.random() * cell.glyphs.length)]
        draw(index, true)
      }
    }

    const updateMotion = () => {
      cancelAnimationFrame(animation)
      if (!motion.matches) animation = requestAnimationFrame(tick)
      else build()
    }
    const observer = new ResizeObserver(build)
    observer.observe(host)
    updateMotion()
    motion.addEventListener('change', updateMotion)
    return () => {
      cancelAnimationFrame(animation)
      observer.disconnect()
      motion.removeEventListener('change', updateMotion)
    }
  }, [])

  return <>
    <canvas ref={marbled} className="sc-marbling" aria-hidden="true" />
    <canvas ref={glyphs} className="sc-ascii" aria-hidden="true" />
  </>
}
