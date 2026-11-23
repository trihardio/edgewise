// Bot runs live here, outside React, so a run survives leaving the screen (and the Desk switching between scene and map).
import { useEffect, useState, useSyncExternalStore } from 'react'
import { api, ApiError, type Bot } from '../api'
import { applyEvent, finishAll, type Step } from './live'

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
}

const KEEP = 6 // finished results kept for the session
// report: the run whose report window is open (it opens when a run starts and fills in when the answer lands)
let desk = { runs: [] as Run[], bot: null as string | null, shown: null as number | null, report: null as number | null, drafts: {} as Record<string, string> }
const listeners = new Set<() => void>()
export const update = (patch: Partial<typeof desk>) => { desk = { ...desk, ...patch }; listeners.forEach((l) => l()) }
export const useDesk = () => useSyncExternalStore((l) => { listeners.add(l); return () => listeners.delete(l) }, () => desk)

function hintFor(e: unknown): string {
  if (!(e instanceof ApiError)) return 'Try again. If it repeats, check the backend log.'
  if (e.status === 0) return 'Start the backend with `make api`, then run it again.'
  if (e.status === 404) return 'This bot is no longer in agents/. Reload the screen to refresh the list.'
  if (e.status === 504) return 'The run passed 30 minutes and was stopped. Ask a narrower question.'
  return 'Check that the `claude` command is installed and logged in (run `claude` once in Terminal), then try again.'
}

export function startRun(bot: Bot, task: string) {
  const run: Run = { key: Date.now(), bot: bot.id, botName: bot.name, task, started: Date.now(), status: 'running', steps: [] }
  update({ runs: [run, ...desk.runs].slice(0, KEEP), shown: run.key, report: run.key })
  const settle = (patch: Partial<Run>) => update({ runs: desk.runs.map((r) => (r.key === run.key ? { ...r, ...patch } : r)) })
  const steps = (f: (s: Step[]) => Step[]) => update({ runs: desk.runs.map((r) => (r.key === run.key ? { ...r, steps: f(r.steps) } : r)) })
  let ended = false // a result or an error event settles the run; the stream closing without either is a failure
  api.runBotStream(bot.id, task, (ev) => {
    const now = Date.now()
    if (ev.type === 'result') {
      ended = true
      steps((s) => finishAll(s, now))
      settle(ev.ok ? { status: 'done', result: ev.result, duration: ev.duration_s } : { status: 'error', error: ev.result || 'The bot finished without an answer.', hint: hintFor(null) })
    } else if (ev.type === 'error') {
      ended = true
      steps((s) => finishAll(s, now))
      settle({ status: 'error', error: ev.message, hint: hintFor(new ApiError(ev.message, ev.status)) })
    } else steps((s) => applyEvent(s, ev, now))
  }).then(
    () => { if (!ended) settle({ status: 'error', error: 'The run ended before the bot gave an answer.', hint: hintFor(null) }) },
    (e) => settle({ status: 'error', error: e instanceof Error ? e.message : String(e), hint: hintFor(e) }),
  )
}

export const fmtDuration = (s: number) => (s < 60 ? `${Math.round(s)}s` : `${Math.floor(s / 60)}m ${String(Math.round(s % 60)).padStart(2, '0')}s`)

export function useElapsed(since: number) {
  const [now, setNow] = useState(() => Date.now())
  useEffect(() => {
    const id = setInterval(() => setNow(Date.now()), 1000)
    return () => clearInterval(id)
  }, [])
  return fmtDuration(Math.max(0, (now - since) / 1000))
}
