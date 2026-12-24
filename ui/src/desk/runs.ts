// Bot runs live here, outside React, so a run survives leaving the screen (and the Desk switching between scene and map).
import { useEffect, useState, useSyncExternalStore } from 'react'
import { api, ApiError, type Bot, type SavedRun } from '../api'
import { applyEvent, finishAll, type LiveEvent, type Step } from './live'

const PIP = 'lemma' // the assistant's bot id

export interface Run {
  key: number
  bot: string
  botName: string
  task: string
  started: number
  status: 'running' | 'done' | 'error'
  steps: Step[] // what the bot did, as it did it (desk/live.ts)
  result?: string
  duration?: number
  error?: string
  hint?: string
  runId?: string // the backend's id for the live run, which the Stop button needs
  live?: string // the key that picks this run up again after a reload
  tag?: string // what it was started for ("news", "improve:<file>"), so the screen that asked finds it again; undefined for the Desk's own
  lastAt?: number // when the last event arrived: a long silence shows as "no new activity"
  stopping?: boolean
}

const KEEP = 6 // finished results kept for the session
const kept = (runs: Run[]) => runs.filter((r, i) => i < KEEP || r.status === 'running') // a running one is never dropped
// past: the question opened from the history (desk/History.tsx); it is not a run of this visit, so it never pushes one out
// report: the run whose report window is open (it opens when a run starts and fills in when the answer lands)
let desk = { runs: [] as Run[], past: null as Run | null, bot: null as string | null, shown: null as number | null, report: null as number | null, drafts: {} as Record<string, string> }
const listeners = new Set<() => void>()
export const update = (patch: Partial<typeof desk>) => { desk = { ...desk, ...patch }; listeners.forEach((l) => l()) }
/** For code outside React (a saved-answer store): called after every change; returns the unsubscribe. */
export const subscribe = (l: () => void) => { listeners.add(l); return () => { listeners.delete(l) } }
export const getDesk = () => desk
export const useDesk = () => useSyncExternalStore((l) => { listeners.add(l); return () => listeners.delete(l) }, () => desk)

function hintFor(e: unknown): string {
  if (!(e instanceof ApiError)) return 'Try again. If it repeats, check the backend log.'
  if (e.status === 0) return 'Start the backend with `make api`, then run it again.'
  if (e.status === 404) return 'This bot is no longer in agents/. Reload the screen to refresh the list.'
  if (e.status === 499 || e.status === 410) return ''
  if (e.status === 504) return e.message.startsWith('No progress') ? 'Run it again. If it sticks at the same step, tell Claude which step it was.' : 'The run passed 30 minutes and was stopped. Ask a narrower question.'
  return 'Check that the `claude` command is installed and logged in (run `claude` once in Terminal), then try again.'
}

// The tags outlive the page (the backend knows a run only by its key): the newest 20, by that key.
const TAGS = 'lemma.run-tags'
const tags = (): Record<string, string> => { try { return JSON.parse(localStorage.getItem(TAGS) ?? '{}') ?? {} } catch { return {} } }
function saveTag(live: string, tag: string) {
  try { localStorage.setItem(TAGS, JSON.stringify(Object.fromEntries([...Object.entries({ ...tags(), [live]: tag })].slice(-20)))) } catch { /* the run stays on the Desk */ }
}

/** The key of the newest run started with `tag`, also one picked up after a reload; null when there is none. */
export const useTagged = (tag: string) => useSyncExternalStore(subscribe, () => desk.runs.find((r) => r.tag === tag)?.key ?? null)

/** Starts a bot run and returns its key. The Desk and the Strategy Tester both start runs here, so each shows the other's. */
export function startRun(bot: Bot, task: string, tag?: string): number {
  const run: Run = { key: Date.now(), bot: bot.id, botName: bot.name, task, started: Date.now(), status: 'running', steps: [], lastAt: Date.now(), tag }
  update({ runs: kept([run, ...desk.runs]), shown: run.key, report: run.key })
  track(run, (on) => api.runBotStream(bot.id, task, on))
  return run.key
}

/** After a reload: the runs still going on the backend come back with everything they did so far. Pip's own are its panel's. */
export async function resumeRuns() {
  const { runs } = await api.liveRuns()
  runs.filter((r) => r.bot !== PIP).forEach((r, i) => {
    const started = Math.round(r.started * 1000)
    if (desk.runs.some((d) => d.live === r.key || (d.status === 'running' && d.task === r.task))) return
    const run: Run = { key: started + i, bot: r.bot, botName: r.bot_name, task: r.task, started, status: 'running', steps: [], lastAt: Date.now(), live: r.key, tag: tags()[r.key] }
    update({ runs: kept([run, ...desk.runs]), shown: desk.shown ?? run.key })
    track(run, (on) => api.followRun(r.key, on))
  })
}

/** A run the backend started by its own key (the week's thesis): taken up here, so the Desk shows it too. */
export async function followLive(key: string) {
  if (!desk.runs.some((r) => r.live === key)) await resumeRuns()
}

function track(run: Run, stream: (on: (ev: LiveEvent) => void) => Promise<void>) {
  const settle = (patch: Partial<Run>) => update({ runs: desk.runs.map((r) => (r.key === run.key ? { ...r, ...patch } : r)) })
  const steps = (f: (s: Step[]) => Step[], now: number) =>
    update({ runs: desk.runs.map((r) => (r.key === run.key ? { ...r, steps: f(r.steps), lastAt: now } : r)) })
  let ended = false // a result or an error event settles the run; the stream closing without either is a failure
  stream((ev) => {
    const now = ev.t ?? Date.now() // the backend's time: a run picked up again keeps its real step times
    if (ev.type === 'live') {
      settle({ live: ev.key })
      if (run.tag) saveTag(ev.key, run.tag)
    } else if (ev.type === 'start') {
      settle({ runId: ev.run_id, lastAt: now })
    } else if (ev.type === 'result') {
      ended = true
      steps((s) => finishAll(s, now), now)
      settle(ev.ok ? { status: 'done', result: ev.result, duration: ev.duration_s } : { status: 'error', error: ev.result || 'The bot finished without an answer.', hint: hintFor(null) })
    } else if (ev.type === 'error') {
      ended = true
      steps((s) => finishAll(s, now), now)
      settle({ status: 'error', error: ev.message, hint: hintFor(new ApiError(ev.message, ev.status)) })
    } else steps((s) => applyEvent(s, ev, now), now)
  }).then(
    () => { if (!ended) { steps((s) => finishAll(s, Date.now()), Date.now()); settle({ status: 'error', error: 'The run ended before the bot gave an answer.', hint: hintFor(null) }) } },
    (e) => { steps((s) => finishAll(s, Date.now()), Date.now()); settle({ status: 'error', error: e instanceof Error ? e.message : String(e), hint: hintFor(e) }) },
  )
}

/** Opens a kept question with its answer and returns its key. The question shows at once, the answer when it is read. */
export function openSaved(s: SavedRun): number {
  const key = Math.round(s.started * 1000)
  if (desk.past?.key === key && desk.past.status === 'done' && desk.past.result) return key
  const past: Run = { key, bot: s.bot, botName: s.bot_name, task: s.question, started: key, status: 'done', steps: [], duration: s.duration_s }
  const settle = (patch: Partial<Run>) => { if (desk.past?.key === key) update({ past: { ...desk.past, ...patch } }) } // another one may be open by now
  update({ past })
  api.botRun(s.id).then(
    (a) => settle(a.status === 'done' ? { task: a.question, result: a.result ?? '' } : { task: a.question, status: 'error', error: a.error ?? 'The bot gave no answer.' }),
    (e) => settle({ status: 'error', error: e instanceof Error ? e.message : String(e), hint: 'The question is still kept. Open it again in a moment.' }),
  )
  return key
}

/** A run of this visit or the one opened from the history. */
export const runOf = (d: typeof desk, key: number | null) => d.runs.find((r) => r.key === key) ?? (d.past && d.past.key === key ? d.past : undefined)

/** The Stop button: asks the backend to end the run; the stream then closes with "You stopped the run." */
export function stopRun(key: number) {
  const run = desk.runs.find((r) => r.key === key)
  if (!run?.runId || run.status !== 'running' || run.stopping) return
  const mark = (patch: Partial<Run>) => update({ runs: desk.runs.map((r) => (r.key === key ? { ...r, ...patch } : r)) })
  mark({ stopping: true })
  api.stopBotRun(run.runId).catch(() => mark({ stopping: false })) // 404: it had already finished; its own events settle it
}

export const fmtDuration = (secs: number) => { const s = Math.round(secs); return s < 60 ? `${s}s` : `${Math.floor(s / 60)}m ${String(s % 60).padStart(2, '0')}s` }

/** Date.now(), re-read every second while the component is shown. */
export function useNow() {
  const [now, setNow] = useState(() => Date.now())
  useEffect(() => {
    const id = setInterval(() => setNow(Date.now()), 1000)
    return () => clearInterval(id)
  }, [])
  return now
}

export function useElapsed(since: number) {
  return fmtDuration(Math.max(0, (useNow() - since) / 1000))
}
