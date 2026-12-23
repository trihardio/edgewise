// The rules of the pop-up with a ding (components/BigMoment.tsx): what to show next, and its words. The server already kept
// only the few top moments (GET /api/top-alerts, src/lemma/top_alerts.py); here each one is shown once.
import type { BigMoment } from '../api.ts'

export type BigMode = 'ding' | 'silent' | 'off'
export interface Seen { ids: string[]; insiderAt: number }

export const SHOW_MS = 14_000
const INSIDER_GAP_MS = 3_600_000 // a busy hour on-chain rings once, not ten times

export function headline(m: BigMoment, now: number): string {
  if (m.start === null) return m.title
  const min = Math.max(1, Math.round((m.start * 1000 - now) / 60_000))
  return `${m.title} in ${min} minute${min === 1 ? '' : 's'}`
}

/** The first moment not shown yet: a release that is still ahead, or an insider move when none rang in the last hour. */
export const pick = (items: BigMoment[], seen: Seen, now: number): BigMoment | null =>
  items.find((m) => !seen.ids.includes(m.id) && (m.start === null ? now - seen.insiderAt >= INSIDER_GAP_MS : m.start * 1000 > now)) ?? null

export const remember = (seen: Seen, m: BigMoment, now: number): Seen =>
  ({ ids: [...seen.ids, m.id].slice(-60), insiderAt: m.start === null ? now : seen.insiderAt })

/** What localStorage holds, or an empty record when it is missing or damaged. */
export function cleanSeen(v: unknown): Seen {
  const s = (v ?? {}) as Partial<Seen>
  return { ids: Array.isArray(s.ids) ? s.ids.filter((x) => typeof x === 'string') : [], insiderAt: Number(s.insiderAt) || 0 }
}
export const cleanMode = (v: unknown): BigMode => (v === 'silent' || v === 'off' ? v : 'ding')
