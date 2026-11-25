// The Research Analyst's answer per stock, kept so it outlives the tab that asked for it. The run itself lives in the
// Desk's store (desk/runs.ts, in memory, last 6 runs); when one started here finishes, its answer is saved in
// localStorage per ticker (newest 30 stocks), so switching tabs, screens or reloading the app shows it again.
import type { Bot } from '../api'
import { getDesk, startRun, subscribe } from '../desk/runs'

export interface SavedAnswer { result: string; finished: number; duration?: number; as_of: string; task: string }
const KEY = 'edgewise.stock-research'
const MAX = 30
const live = new Map<string, number>() // ticker -> run key, this session

function all(): Record<string, SavedAnswer> {
  try { return JSON.parse(localStorage.getItem(KEY) ?? '{}') ?? {} } catch { return {} }
}

export const savedAnswer = (ticker: string): SavedAnswer | null => all()[ticker] ?? null
export const liveRun = (ticker: string): number | undefined => live.get(ticker)

function save(ticker: string, a: SavedAnswer) {
  const keep = Object.entries({ ...all(), [ticker]: a }).sort((x, y) => y[1].finished - x[1].finished).slice(0, MAX)
  try { localStorage.setItem(KEY, JSON.stringify(Object.fromEntries(keep))) } catch { /* full storage: the run stays on the Desk */ }
}

/** Starts the run and saves its answer when it lands, whichever screen is open then. */
export function startAnalyst(bot: Bot, ticker: string, task: string, asOf: string): number {
  const key = startRun(bot, task)
  live.set(ticker, key)
  const off = subscribe(() => {
    const r = getDesk().runs.find((x) => x.key === key)
    if (!r || r.status === 'error') { off(); return }
    if (r.status === 'done' && r.result) {
      save(ticker, { result: r.result, finished: Date.now(), duration: r.duration, as_of: asOf, task })
      off()
    }
  })
  return key
}
