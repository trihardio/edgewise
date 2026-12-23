// A wait long enough to watch (Rassam, 2026-12-24): whoever does that job in the Desk's room does it here, with why it takes a
// moment and the seconds, so a stuck backend shows. It fades in after half a second: a quick load never flashes it.
import { useState, type ReactNode } from 'react'
import type { Move } from '../cabin/moves'
import { useElapsed } from '../desk/runs'
import { Actor } from '../desk/Sprite'
import './botwait.css'

/** `sheets`: what goes into a paper file, landing page by page on a stack beside the bot. `tight`: inside a small pane. */
export function BotWait({ bot, move, title, children, sheets, tight }: { bot: string; move: Move; title: string; children?: ReactNode; sheets?: string[]; tight?: boolean }) {
  const [since] = useState(Date.now)
  const elapsed = useElapsed(since)
  return (
    <div className="bw" data-tight={tight || undefined} role="status" aria-busy="true">
      <div className="bw-stage" aria-hidden="true">
        <Actor id={bot} move={move} size={tight ? 128 : 192} />
        {sheets && <ul className="bw-sheets">{sheets.map((s, i) => <li key={s} style={{ animationDelay: `${i * 0.7}s`, animationDuration: `${sheets.length * 0.7 + 1.6}s`, rotate: `${((i * 37) % 7) - 3}deg`, bottom: i * 5 }}><b>{s}</b><i /><i /><i /><i /></li>)}</ul>}
      </div>
      <b>{title}</b>
      <p>{children} <span className="num" aria-hidden="true">{elapsed}</span></p>
    </div>
  )
}
