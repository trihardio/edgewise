// Pure clock helpers for sessions.ts (no imports, so node:test can load them).

export function localParts(tz: string, d: Date) {
  const p = Object.fromEntries(
    new Intl.DateTimeFormat('en-US', { timeZone: tz, weekday: 'short', hour: '2-digit', minute: '2-digit', hour12: false })
      .formatToParts(d).map((x) => [x.type, x.value]),
  )
  return { weekday: p.weekday as string, minutes: (Number(p.hour) % 24) * 60 + Number(p.minute) }
}

const DAYS = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat']
/** Open flags from New York time (pure, no imports, so the tests can load it). */
export function fxCmeOpen(now: Date) {
  const { weekday, minutes: m } = localParts('America/New_York', now)
  const d = DAYS.indexOf(weekday), H17 = 17 * 60, H18 = 18 * 60
  const halt = d >= 1 && d <= 4 && m >= H17 && m < H18
  return {
    m, halt,
    fx: d === 6 ? false : d === 5 ? m < H17 : d === 0 ? m >= H17 : true,
    cme: d === 6 ? false : d === 5 ? m < H17 : d === 0 ? m >= H18 : !halt,
  }
}

