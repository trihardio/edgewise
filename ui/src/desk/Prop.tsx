// What the bot holds while it works, in the sprites' pixel style and palette: a book for a note, a quill for writing, a
// magnifier for a web search, a globe for a page, a brain for a vault search, a thought bubble over its head, a
// terminal, a letter for a teammate, a checklist, a wrench. Every bot gets the same props (avatars included).
import { useEffect, useRef } from 'react'
import type { StepKind } from './live'
import { PROP_OF, PROPS } from './props'
import { PALETTE } from './sprites'

export function Prop({ kind, scale = 3 }: { kind: StepKind; scale?: number }) { // 3: the sprites' pixel size
  const name = PROP_OF[kind]
  const rows = PROPS[name]
  const ref = useRef<HTMLCanvasElement>(null)
  useEffect(() => {
    const ctx = ref.current?.getContext('2d')
    if (!ctx) return
    ctx.clearRect(0, 0, 16 * scale, rows.length * scale)
    rows.forEach((row, y) => [...row].forEach((ch, x) => {
      const c = PALETTE[ch]
      if (c) { ctx.fillStyle = c; ctx.fillRect(x * scale, y * scale, scale, scale) }
    }))
  }, [rows, scale])
  return <canvas ref={ref} className="act-prop" data-prop={name} width={16 * scale} height={rows.length * scale} aria-hidden="true" />
}
