// Pure clock helpers for sessions.ts (no imports, so node:test can load them).

export function localParts(tz: string, d: Date) {
  const p = Object.fromEntries(
    new Intl.DateTimeFormat('en-US', { timeZone: tz, weekday: 'short', year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', hour12: false })
      .formatToParts(d).map((x) => [x.type, x.value]),
  )
  return { weekday: p.weekday as string, date: `${p.year}-${p.month}-${p.day}`, minutes: (Number(p.hour) % 24) * 60 + Number(p.minute) }
}

/**
 * Weekdays an exchange stays shut, from its own calendar: IDX announcements Peng-00171/BEI.POP/09-2025 and
 * Peng-00169/BEI.POP/09-2026 (read in the news, not on idx.co.id), NYSE nyse.com/markets/hours-calendars.
 * shortcut: IDX is known to the end of 2027 and NYSE to the end of 2028; add IDX 2028 when it is announced (September 2027).
 */
const SHUT = {
  idx: '2026-12-24 2026-12-25 2026-12-31 2027-01-01 2027-01-05 2027-02-05 2027-03-08 2027-03-09 2027-03-10 2027-03-11 2027-03-12 2027-03-15 2027-03-25 2027-03-26 2027-05-06 2027-05-17 2027-05-18 2027-05-19 2027-05-20 2027-06-01 2027-08-17 2027-12-24 2027-12-31',
  us: '2026-12-25 2027-01-01 2027-01-18 2027-02-15 2027-03-26 2027-05-31 2027-06-18 2027-07-05 2027-09-06 2027-11-25 2027-12-24 2028-01-17 2028-02-21 2028-04-14 2028-05-29 2028-06-19 2028-07-04 2028-09-04 2028-11-23 2028-12-25',
}
/** NYSE closes at 13:00 on these days. */
const US_EARLY = '2026-12-24 2027-11-26 2028-07-03 2028-11-24'

const HOURS = {
  idx: { tz: 'Asia/Jakarta', openAt: 9 * 60, closeAt: 16 * 60 },
  us: { tz: 'America/New_York', openAt: 9 * 60 + 30, closeAt: 16 * 60 },
}

/** The regular session of a stock exchange at this moment. shortcut: the IDX lunch break is not known. */
export function stockSession(market: 'idx' | 'us', now: Date) {
  const h = HOURS[market], { weekday, date, minutes } = localParts(h.tz, now)
  const weekend = weekday === 'Sat' || weekday === 'Sun', holiday = !weekend && SHUT[market].includes(date)
  const closeAt = market === 'us' && US_EARLY.includes(date) ? 13 * 60 : h.closeAt
  const trades = !weekend && !holiday
  return { open: trades && minutes >= h.openAt && minutes < closeAt, holiday, opensIn: trades && minutes < h.openAt ? h.openAt - minutes : null }
}

const DAYS = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat']
/**
 * Open flags from New York time (pure, no imports, so the tests can load it). Both rest on Christmas and New Year's Day,
 * CME on Good Friday too. shortcut: the shorter days around other holidays are not known; CME fixes them two weeks ahead.
 */
export function fxCmeOpen(now: Date) {
  const { weekday, minutes: m } = localParts('America/New_York', now)
  const d = DAYS.indexOf(weekday), H17 = 17 * 60, H18 = 18 * 60
  const halt = d >= 1 && d <= 4 && m >= H17 && m < H18
  // from 17:00 on, trades (and CME's pause until 18:00) belong to the next day, so a holiday begins the evening before
  const day = localParts('America/New_York', new Date(now.getTime() + 7 * 3_600_000)).date
  const fxHoliday = /-(12-25|01-01)$/.test(day), cmeHoliday = fxHoliday || day === '2027-03-26' || day === '2028-04-14' // Good Friday
  return {
    m, halt, fxHoliday, cmeHoliday,
    fx: d === 6 || fxHoliday ? false : d === 5 ? m < H17 : d === 0 ? m >= H17 : true,
    cme: d === 6 || cmeHoliday ? false : d === 5 ? m < H17 : d === 0 ? m >= H18 : !halt,
  }
}

