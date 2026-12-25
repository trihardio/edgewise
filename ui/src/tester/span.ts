import type { PlanCheck } from '../api'
import { fmtDate, fmtNum, fmtPct } from '../lib/format.ts'

/** What a tested return covers: "a year", or the days of a test shorter than a year, whose figure is a total ("the total of 176 days"). */
export const testSpan = (window: string): string => {
  const days = /\btotal of (\d+) days/i.exec(window)?.[1]
  return days ? `in ${days} days` : 'a year'
}

/** Why a paper account sits still although nothing is broken, or null: it missed its time to decide, or its data is not in yet. */
export const waitLine = (b: { waits: string | null; next_try: number | null; missed: boolean }, clock: (unixS: number) => string, now = Date.now() / 1000): string | null =>
  b.missed ? 'It was too late to decide for the last session: its data came late, or the Mac was asleep. It placed no new orders and decides again after the next session.'
    : b.waits ? `Waiting for data: ${b.waits}. It tries again by itself${b.next_try && b.next_try > now ? `, next at ${clock(b.next_try)}` : ''}.`
    : null

export const planDay = (iso: string): string => fmtDate(Date.parse(iso) / 1000, 'UTC')

/** Where a paper account stands against its pass and drop rules, in one line. A passed check is never called proof. */
export const planLine = (p: PlanCheck): string => {
  const last = p.checks.find((c) => c.verdict === 'ended' || c.verdict === 'kept')
  const ahead = last ? undefined : p.checks.find((c) => c.verdict === null), next = ahead ? ` Next check ${planDay(ahead.day)}.` : ''
  if (p.state === 'ended') {
    return p.why === 'check' && last
      ? `Ended by its check of ${planDay(last.day)}: ${fmtPct(last.result_pct, 1)}, its line was ${fmtPct(last.ends_pct, 1)}.`
      : `Ended: it fell too far. Its limit is ${fmtNum(p.fall_pct, 0)}% from its top.`
  }
  if (p.state === 'early') {
    const short = (['days', 'trades', 'weekends'] as const).filter((k) => p.enough[k] && p.enough[k][0] < p.enough[k][1])
    return `Not enough ${short.join(' or ')} yet: ${short.map((k) => `${p.enough[k]![0]} of ${p.enough[k]![1]}${short.length > 1 ? ` ${k}` : ''}`).join(', ')}.${next}`
  }
  if (p.state === 'waiting') return `Not judged yet: its latest days or its market's prices are missing.`
  if (p.state === 'below') return `Below its line: ${fmtPct(p.result_pct, 1)}, the line is ${fmtPct(p.line_pct, 1)} today.${next}`
  return `On plan so far: ${fmtPct(p.result_pct, 1)}.${last ? ` It passed its check of ${planDay(last.day)}, which is not proof.` : next || ' Its last check settled nothing.'}`
}
