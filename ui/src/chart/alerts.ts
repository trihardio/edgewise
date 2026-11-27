// Price alerts, the pure part: what an alert is, how a saved list is cleaned, and when one fires.
// The store, the price polling and the dialogs live in AlertDialog.tsx. Local only: nothing here is sent anywhere.

export type AlertCond = 'cross' | 'up' | 'down' | 'gt' | 'lt'
export const CONDS: { id: AlertCond; label: string }[] = [
  { id: 'cross', label: 'Crossing' }, { id: 'up', label: 'Crossing up' }, { id: 'down', label: 'Crossing down' },
  { id: 'gt', label: 'Greater than' }, { id: 'lt', label: 'Less than' },
]

export interface Alert {
  id: string
  symbol: string
  cond: AlertCond
  price: number // the level; for a line alert, the line's price when last seen
  lineId: string | null // a horizontal-line drawing the level follows
  message: string
  once: boolean // false: every time (re-arms after firing)
  expires: number | null // unix ms, null = open-ended
  status: 'active' | 'triggered' | 'expired'
  created: number // unix ms
  last: number | null // the last price checked against it, for crossings (kept across reloads)
  fired: number[] // unix ms of each trigger, newest last (at most 20)
  seen: boolean // the newest trigger was looked at (the avatar's badge)
}

const isNum = (v: unknown): v is number => typeof v === 'number' && Number.isFinite(v)

/** A saved list with anything malformed dropped. */
export function cleanAlerts(raw: unknown): Alert[] {
  if (!Array.isArray(raw)) return []
  return raw.flatMap((r): Alert[] => {
    const a = r as Partial<Alert> | null
    if (!a || typeof a.id !== 'string' || typeof a.symbol !== 'string' || !a.symbol || !isNum(a.price)) return []
    if (!CONDS.some((c) => c.id === a.cond)) return []
    return [{
      id: a.id, symbol: a.symbol, cond: a.cond!, price: a.price,
      lineId: typeof a.lineId === 'string' ? a.lineId : null,
      message: typeof a.message === 'string' ? a.message.slice(0, 500) : '',
      once: a.once !== false,
      expires: isNum(a.expires) ? a.expires : null,
      status: a.status === 'triggered' || a.status === 'expired' ? a.status : 'active',
      created: isNum(a.created) ? a.created : 0,
      last: isNum(a.last) ? a.last : null,
      fired: Array.isArray(a.fired) ? a.fired.filter(isNum).slice(-20) : [],
      seen: a.seen !== false,
    }]
  })
}

/** Is the condition met between the previous price and this one? Crossings need a previous price; touching the level counts. */
export function meets(cond: AlertCond, prev: number | null, cur: number, level: number): boolean {
  const up = prev !== null && prev < level && cur >= level
  const down = prev !== null && prev > level && cur <= level
  switch (cond) {
    case 'up': return up
    case 'down': return down
    case 'cross': return up || down
    case 'gt': return cur > level
    case 'lt': return cur < level
  }
}

/** One price check. "Every time" greater / less than fires on entering the zone, not on every tick inside it. */
export function checkAlert(a: Alert, cur: number, now: number, level = a.price): { alert: Alert; fired: boolean } {
  if (a.status !== 'active') return { alert: a, fired: false }
  if (a.expires !== null && now > a.expires) return { alert: { ...a, status: 'expired' }, fired: false }
  let fired = meets(a.cond, a.last, cur, level)
  if (fired && !a.once && (a.cond === 'gt' || a.cond === 'lt') && a.last !== null && meets(a.cond, null, a.last, level)) fired = false
  const next: Alert = { ...a, price: level, last: cur }
  if (!fired) return { alert: next, fired }
  return { alert: { ...next, status: a.once ? 'triggered' : 'active', fired: [...a.fired, now].slice(-20), seen: false }, fired }
}

const fmt = (n: number) => String(+n.toPrecision(10))
export const condText = (a: Pick<Alert, 'cond' | 'price' | 'lineId'>) =>
  `${CONDS.find((c) => c.id === a.cond)!.label} ${a.lineId ? 'line ' : ''}${fmt(a.price)}`
