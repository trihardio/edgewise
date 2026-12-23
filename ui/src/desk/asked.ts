// The Desk's question history: what the backend kept (GET /api/bots/runs) joined with the runs of this visit.
import type { SavedRun } from '../api'
import type { Run } from './runs'

export interface Row { id: string; bot: string; botName: string; question: string; started: number; status: SavedRun['status']; duration: number; run?: Run; saved?: SavedRun }

/** Newest first, each question once. A run of this visit wins over its saved copy: it is ahead of it and holds the steps. */
export function rowsOf(saved: SavedRun[], runs: Run[]): Row[] {
  const mine = new Map(runs.filter((r) => r.runId).map((r) => [r.runId, r]))
  const rows: Row[] = saved.map((s) => {
    const run = s.run_id ? mine.get(s.run_id) : undefined
    if (run) mine.delete(run.runId)
    const status = run && !(run.status === 'error' && s.status !== 'running') ? run.status : s.status // the saved copy knows why there is no answer
    return { id: s.id, bot: s.bot, botName: s.bot_name, question: s.question, started: s.started * 1000, status, duration: run?.duration ?? s.duration_s, run, saved: s }
  })
  for (const r of runs) if (!r.runId || mine.has(r.runId)) rows.push({ id: String(r.key), bot: r.bot, botName: r.botName, question: r.task, started: r.started, status: r.status, duration: r.duration ?? 0, run: r })
  return rows.sort((a, b) => b.started - a.started)
}

/** Rows holding every word typed, in the question or the bot's name. */
export function search(rows: Row[], text: string): Row[] {
  const words = text.toLowerCase().split(/\s+/).filter(Boolean)
  return words.length ? rows.filter((r) => { const t = `${r.question} ${r.botName}`.toLowerCase(); return words.every((w) => t.includes(w)) }) : rows
}

const dayStart = (t: number) => new Date(t).setHours(0, 0, 0, 0)
export const clock = (t: number) => new Date(t).toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' })
export function dayName(t: number, now: number): string {
  const days = Math.round((dayStart(now) - dayStart(t)) / 86_400_000)
  if (days <= 0) return 'Today'
  if (days === 1) return 'Yesterday'
  const sameYear = new Date(t).getFullYear() === new Date(now).getFullYear()
  return new Date(t).toLocaleDateString('en-GB', { day: 'numeric', month: 'long', ...(sameYear ? {} : { year: 'numeric' }) })
}

export function byDay(rows: Row[], now: number): { day: string; rows: Row[] }[] {
  const out: { day: string; rows: Row[] }[] = []
  for (const r of rows) {
    const day = dayName(r.started, now)
    if (out[out.length - 1]?.day === day) out[out.length - 1].rows.push(r)
    else out.push({ day, rows: [r] })
  }
  return out
}
