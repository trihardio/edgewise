// A bot's pixel-art person, drawn from the 32x32 grid in sprites.ts onto a canvas once per scale.
// An avatar PNG from the API (ui/assets/bots/<id>.png) replaces the code-drawn sprite when it exists.
import { useEffect, useRef } from 'react'
import { PALETTE, SPRITES } from './sprites'
import './sprite.css'

const SIZE = 32
const rowsOf = (id: string) => SPRITES[id] ?? SPRITES._generic

/** Frame 1 is the breath: head and shoulders sink one pixel; hands, torso and feet stay put. */
function paint(ctx: CanvasRenderingContext2D, rows: string[], scale: number, frame: 0 | 1) {
  ctx.clearRect(0, 0, SIZE * scale, SIZE * scale)
  for (let y = 0; y < SIZE; y++) {
    const row = frame === 1 && y >= 1 && y <= 14 ? rows[y - 1] : rows[y]
    for (let x = 0; x < SIZE; x++) {
      const c = PALETTE[row[x]]
      if (!c) continue
      ctx.fillStyle = c
      ctx.fillRect(x * scale, y * scale, scale, scale)
    }
  }
}

const urls = new Map<string, string>()
/** 32x32 PNG data URL of the rest frame, for SVG <image> (the workflow map). */
export function spriteURL(id: string): string {
  let url = urls.get(id)
  if (!url) {
    const canvas = document.createElement('canvas')
    canvas.width = canvas.height = SIZE
    paint(canvas.getContext('2d')!, rowsOf(id), 1, 0)
    url = canvas.toDataURL()
    urls.set(id, url)
  }
  return url
}

function Frame({ id, scale, frame }: { id: string; scale: number; frame: 0 | 1 }) {
  const ref = useRef<HTMLCanvasElement>(null)
  useEffect(() => {
    const ctx = ref.current?.getContext('2d')
    if (ctx) paint(ctx, rowsOf(id), scale, frame)
  }, [id, scale, frame])
  return <canvas ref={ref} width={SIZE * scale} height={SIZE * scale} className={frame ? 'sprite-b' : undefined} aria-hidden="true" />
}

export function Sprite({ id, scale, avatar, idle = true }: { id: string; scale: number; avatar?: string; idle?: boolean }) {
  const px = SIZE * scale
  return (
    <span className="sprite" data-idle={idle && !avatar || undefined} style={{ width: px, height: px }}>
      {avatar
        ? <img src={avatar} width={px} height={px} alt="" />
        : <><Frame id={id} scale={scale} frame={0} />{idle && <Frame id={id} scale={scale} frame={1} />}</>}
    </span>
  )
}

/** The bot's face in a round-cornered tile: the sprite at twice its size, cropped to head and shoulders. Always beside its name. */
export function Face({ id, avatar }: { id: string; avatar?: string }) {
  return <span className="face"><Sprite id={id} scale={2} avatar={avatar} idle={false} /></span>
}
