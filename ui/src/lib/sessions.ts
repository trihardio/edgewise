// Whether each market's regular session is open right now.
// shortcut: weekday regular hours only; exchange holidays, half days and the IDX lunch break
// are not known here (config/markets.yaml marks IDX sessions VERIFY). Upgrade when the data layer
// carries a real exchange calendar.
import { fmtClock } from './format'

interface Hours { tz: string; open: [number, number]; close: [number, number] }

const HOURS: Record<'idx' | 'us', Hours> = {
  idx: { tz: 'Asia/Jakarta', open: [9, 0], close: [16, 0] },
  us: { tz: 'America/New_York', open: [9, 30], close: [16, 0] },
}

export interface Session { label: string; open: boolean; state: string }

function localParts(tz: string, d: Date) {
  const p = Object.fromEntries(
    new Intl.DateTimeFormat('en-US', { timeZone: tz, weekday: 'short', hour: '2-digit', minute: '2-digit', hour12: false })
      .formatToParts(d).map((x) => [x.type, x.value]),
  )
  return { weekday: p.weekday as string, minutes: (Number(p.hour) % 24) * 60 + Number(p.minute) }
}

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
  out.push({ label: 'Crypto', open: true, state: 'open' })
  return out
}
