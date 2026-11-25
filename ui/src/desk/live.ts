// What a running bot is doing, as the Desk shows it: the backend's events (POST /api/bots/<id>/stream) folded into a list
// of steps. Pure functions, no React, so they are tested on their own (tests/live.test.ts).
export type LiveKind = 'search' | 'crawl' | 'read' | 'scan' | 'write' | 'delegate' | 'plan' | 'compute' | 'tool'
export type StepKind = LiveKind | 'think' | 'say'

export type LiveEvent =
  | { type: 'start'; bot: string; model: string; team: string[]; run_id?: string }
  | { type: 'step'; id: string; tool: string; kind: LiveKind; label: string; detail: string; sub: string | null }
  | { type: 'step_done'; id: string; ok: boolean; detail?: string }
  | { type: 'think'; sub: string | null }
  | { type: 'say'; chars: number; sub: string | null }
  | { type: 'result'; ok: boolean; result: string; duration_s: number; cost_usd: number | null }
  | { type: 'error'; status: number; message: string }

export interface Step {
  id: string
  kind: StepKind
  label: string
  detail: string
  sub: string | null // the teammate doing it, when it is not the bot itself
  status: 'running' | 'done' | 'failed'
  at: number
  end?: number
}

const quiet = (k: StepKind) => k === 'think' || k === 'say'

/** Closes the trailing "thinking" or "writing" step, since a tool call (or the other of the two) takes over. */
function settle(steps: Step[], now: number): Step[] {
  const last = steps[steps.length - 1]
  return last && quiet(last.kind) && last.status === 'running' ? [...steps.slice(0, -1), { ...last, status: 'done', end: now }] : steps
}

export function applyEvent(steps: Step[], ev: LiveEvent, now: number): Step[] {
  switch (ev.type) {
    case 'step':
      return [...settle(steps, now), { id: ev.id, kind: ev.kind, label: ev.label, detail: ev.detail, sub: ev.sub, status: 'running', at: now }]
    case 'step_done':
      return steps.map((s) => (s.id === ev.id && s.status === 'running'
        ? { ...s, status: ev.ok ? 'done' : 'failed', end: now, ...(ev.detail ? { detail: ev.detail } : {}) } : s))
    case 'think':
    case 'say': {
      const kind: StepKind = ev.type === 'think' ? 'think' : 'say'
      const last = steps[steps.length - 1]
      if (last && last.kind === kind && last.status === 'running' && last.sub === ev.sub) {
        return ev.type === 'say' ? [...steps.slice(0, -1), { ...last, detail: `${ev.chars} characters` }] : steps
      }
      return [...settle(steps, now), {
        id: `${kind}-${steps.length}`, kind, label: kind === 'think' ? 'Thinking it through' : 'Writing the answer',
        detail: ev.type === 'say' ? `${ev.chars} characters` : '', sub: ev.sub, status: 'running', at: now,
      }]
    }
    default:
      return steps
  }
}

/** The run is over: nothing is still in progress. */
export const finishAll = (steps: Step[], now: number): Step[] =>
  steps.map((s) => (s.status === 'running' ? { ...s, status: 'done', end: s.end ?? now } : s))

/** What the stage shows: the latest step still running, else the last one that ran, else thinking. */
export function current(steps: Step[]): Step | null {
  for (let i = steps.length - 1; i >= 0; i--) if (steps[i].status === 'running') return steps[i]
  return steps[steps.length - 1] ?? null
}

/** "research-technicals" as shown to a person. */
export const prettySub = (name: string) => name.replace(/[-_]/g, ' ')

// ── the run at a glance: tallies, one lane per teammate, the phases ─────────

export interface Tally { search: number; crawl: number; read: number; compute: number; write: number; failed: number }

/** How much work of each kind the steps did (searches, pages fetched, notes read, commands, notes written, refusals). */
export function tally(steps: Step[]): Tally {
  const t: Tally = { search: 0, crawl: 0, read: 0, compute: 0, write: 0, failed: 0 }
  for (const s of steps) {
    if (s.id === 'pack') continue
    if (s.kind === 'search') t.search++
    else if (s.kind === 'crawl') t.crawl++
    else if (s.kind === 'read' || s.kind === 'scan') t.read++
    else if (s.kind === 'compute') t.compute++
    else if (s.kind === 'write') t.write++
    if (s.status === 'failed') t.failed++
  }
  return t
}

/** The name a teammate runs under: "fundamentals" of bot "research" is "research-fundamentals"; a borrowed
 * "research.fundamentals" keeps its owner's name. Same rule as the backend (claude_cli._claude_name). */
export const laneKey = (botId: string, name: string) => (name.includes('.') ? name.replace('.', '-') : `${botId}-${name}`)

export interface Lane {
  key: string
  name: string
  status: 'waiting' | 'working' | 'done' | 'failed' | 'unused'
  at?: number
  end?: number
  doing: Step | null // its latest step still running, else its latest step
  tally: Tally
  steps: number
}

/** One lane per teammate: waiting until the bot briefs it, working, then done (or failed); a teammate never briefed in a
 * finished run was not used. Briefed teammates come first, in the order they were briefed. */
export function lanes(steps: Step[], botId: string, team: string[], running = true): Lane[] {
  const out: Lane[] = team.map((name) => {
    const key = laneKey(botId, name)
    const briefs = steps.filter((s) => s.kind === 'delegate' && s.detail === key) // briefed again: one lane, the whole span
    const last = briefs[briefs.length - 1]
    const busy = briefs.some((b) => b.status === 'running')
    const own = steps.filter((s) => s.sub === key)
    const live = [...own].reverse().find((s) => s.status === 'running')
    return {
      key, name: prettySub(name.replace('.', ' ')),
      status: !last ? (running ? 'waiting' : 'unused') : busy ? 'working' : last.status === 'failed' ? 'failed' : 'done',
      at: briefs[0]?.at, end: busy ? undefined : last?.end, doing: live ?? own[own.length - 1] ?? null, tally: tally(own), steps: own.length,
    }
  })
  return out.sort((a, b) => (a.at ?? Infinity) - (b.at ?? Infinity))
}

export interface Phase { id: 'pack' | 'plan' | 'team' | 'answer'; label: string; status: 'pending' | 'active' | 'done' | 'failed'; note: string }

/** Where the run is: the data pack (when there was one), planning, the team at work (bots with a team), the answer.
 * One phase is current; the ones before it are done, the ones after pending. */
export function phases(steps: Step[], status: 'running' | 'done' | 'error', hasTeam: boolean): Phase[] {
  const running = status !== 'done' // a failed run keeps the phase it failed in
  const pack = steps.find((s) => s.id === 'pack')
  const briefs = steps.filter((s) => s.kind === 'delegate' && !s.sub)
  const done = briefs.filter((b) => b.status !== 'running').length
  const last = steps[steps.length - 1]
  const list: Omit<Phase, 'status'>[] = [
    ...(pack ? [{ id: 'pack' as const, label: 'Data pack', note: pack.status === 'failed' ? 'not available' : '' }] : []),
    { id: 'plan', label: hasTeam ? 'Planning' : 'Working', note: '' },
    ...(hasTeam ? [{ id: 'team' as const, label: 'Team at work', note: briefs.length ? `${done} of ${briefs.length} done` : '' }] : []),
    { id: 'answer', label: 'Writing the answer', note: '' },
  ]
  let cur: Phase['id'] | null = null
  if (running) {
    if (pack?.status === 'running') cur = 'pack'
    else if (hasTeam && done < briefs.length) cur = 'team'
    else if (hasTeam && briefs.length) cur = 'answer'
    else if (!hasTeam && last && !last.sub && last.kind === 'say' && last.status === 'running' && steps.some((s) => s.kind !== 'say' && s.kind !== 'think' && s.id !== 'pack')) cur = 'answer'
    else cur = 'plan'
  }
  const at = cur ? list.findIndex((p) => p.id === cur) : list.length
  return list.map((p, i): Phase => {
    if (p.id === 'pack' && pack?.status === 'failed') return { ...p, status: 'failed' }
    if (p.id === 'team' && status === 'done' && !briefs.length) return { ...p, status: 'pending', note: 'not used' }
    return { ...p, status: i < at ? 'done' : i > at ? 'pending' : status === 'error' ? 'failed' : 'active' }
  })
}
