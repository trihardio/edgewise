// Whether each market's regular session is open right now.
// shortcut: weekday regular hours only; exchange holidays, half days and the IDX lunch break
// are not known here (config/markets.yaml marks IDX sessions VERIFY). Upgrade when the data layer
// carries a real exchange calendar.
import { fmtClock } from './format'
import { fxCmeOpen, localParts } from './hours'

interface Hours { tz: string; open: [number, number]; close: [number, number] }

const HOURS: Record<'idx' | 'us', Hours> = {
  idx: { tz: 'Asia/Jakarta', open: [9, 0], close: [16, 0] },
  us: { tz: 'America/New_York', open: [9, 30], close: [16, 0] },
}

export interface Session { label: string; open: boolean; state: string }

/** `displayTz` is the trader's own timezone; the next open is shown in it. */
export function sessions(displayTz: string, now = new Date()): Session[] {
  const out: Session[] = (['idx', 'us'] as const).map((m) => {
    const h = HOURS[m]
    const { weekday, minutes } = localParts(h.tz, now)
    const openAt = h.open[0] * 60 + h.open[1], closeAt = h.close[0] * 60 + h.close[1]
    const weekdayOpen = weekday !== 'Sat' && weekday !== 'Sun'
    const open = weekdayOpen && minutes >= openAt && minutes < closeAt
    let state = 'closed'
    if (open) state = 'open'
    else if (weekdayOpen && minutes < openAt) {
      // opens later today: say when, in the trader's timezone
      state = 'opens ' + fmtClock(displayTz, new Date(now.getTime() + (openAt - minutes) * 60_000))
    }
    return { label: m === 'idx' ? 'IDX' : 'NYSE', open, state }
  })
  out.push(...cme(displayTz, now))
  out.push({ label: 'Crypto', open: true, state: 'open' })
  return out
}

const hhmm = (m: number) => `${String(Math.floor(m / 60)).padStart(2, '0')}:${String(m % 60).padStart(2, '0')}`

/**
 * FX (Sun 17:00 to Fri 17:00, New York) and CME metals and energy (Sun 18:00 to Fri 17:00, halt 17:00-18:00 daily).
 * shortcut: holidays are not known, same as above.
 */
export function cme(displayTz: string, now = new Date()): Session[] {
  const { m, halt, fx, cme } = fxCmeOpen(now)
  // closed: a weekday halt reopens today (shown in the trader's timezone); the weekend, "Sun 17:00" in New York time.
  const state = (open: boolean, sunAt: number, halted: boolean) =>
    open ? 'open' : halted ? 'opens ' + fmtClock(displayTz, new Date(now.getTime() + (18 * 60 - m) * 60_000)) : `opens Sun ${hhmm(sunAt)} NY`
  return [
    { label: 'FX', open: fx, state: state(fx, 17 * 60, false) },
    { label: 'CME', open: cme, state: state(cme, 18 * 60, halt) },
  ]
}
