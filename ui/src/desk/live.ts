// What a running bot is doing, as the Desk shows it: the backend's events (POST /api/bots/<id>/stream) folded into a list
// of steps. Pure functions, no React, so they are tested on their own (tests/live.test.ts).
export type LiveKind = 'search' | 'crawl' | 'read' | 'scan' | 'write' | 'delegate' | 'plan' | 'compute' | 'tool'
export type StepKind = LiveKind | 'think' | 'say'

export type LiveEvent =
  | { type: 'start'; bot: string; model: string; team: string[] }
  | { type: 'step'; id: string; tool: string; kind: LiveKind; label: string; detail: string; sub: string | null }
  | { type: 'step_done'; id: string; ok: boolean }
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
      return steps.map((s) => (s.id === ev.id && s.status === 'running' ? { ...s, status: ev.ok ? 'done' : 'failed', end: now } : s))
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
