// Whether each market's regular session is open right now. Hours and holidays are in hours.ts.
import { fmtClock } from './format'
import { fxCmeOpen, stockSession } from './hours'

export interface Session { label: string; open: boolean; state: string }

/** `displayTz` is the trader's own timezone; the next open is shown in it. */
export function sessions(displayTz: string, now = new Date()): Session[] {
  const out: Session[] = (['idx', 'us'] as const).map((m) => {
    const { open, holiday, opensIn } = stockSession(m, now)
    // opens later today: say when, in the trader's timezone
    const state = open ? 'open' : holiday ? 'holiday' : opensIn !== null ? 'opens ' + fmtClock(displayTz, new Date(now.getTime() + opensIn * 60_000)) : 'closed'
    return { label: m === 'idx' ? 'IDX' : 'NYSE', open, state }
  })
  out.push(...cme(displayTz, now))
  out.push({ label: 'Crypto', open: true, state: 'open' })
  return out
}

const hhmm = (m: number) => `${String(Math.floor(m / 60)).padStart(2, '0')}:${String(m % 60).padStart(2, '0')}`

/**
 * FX (Sun 17:00 to Fri 17:00, New York) and CME metals and energy (Sun 18:00 to Fri 17:00, halt 17:00-18:00 daily).
 */
export function cme(displayTz: string, now = new Date()): Session[] {
  const { m, halt, fx, cme, fxHoliday, cmeHoliday } = fxCmeOpen(now)
  // closed: a weekday halt reopens today (shown in the trader's timezone); the weekend, "Sun 17:00" in New York time.
  const state = (open: boolean, sunAt: number, halted: boolean) =>
    open ? 'open' : halted ? 'opens ' + fmtClock(displayTz, new Date(now.getTime() + (18 * 60 - m) * 60_000)) : `opens Sun ${hhmm(sunAt)} NY`
  return [
    { label: 'FX', open: fx, state: fxHoliday ? 'holiday' : state(fx, 17 * 60, false) },
    { label: 'CME', open: cme, state: cmeHoliday ? 'holiday' : state(cme, 18 * 60, halt) },
  ]
}
