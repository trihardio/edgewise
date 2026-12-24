// The Research Analyst's answer per stock, kept so it outlives the tab that asked for it. The run itself lives in the
// Desk's store (desk/runs.ts, in memory, last 6 runs), tagged stock:<ticker>:<session>, also after a reload; when one
// finishes, its answer is saved in localStorage per ticker (newest 30 stocks), so switching tabs, screens or reloading
// the app shows it again.
import type { Bot } from '../api'
import { getDesk, startRun, subscribe, type Run } from '../desk/runs'

export interface SavedAnswer { result: string; finished: number; duration?: number; as_of: string; task: string }
const KEY = 'lemma.stock-research'
const MAX = 30
function all(): Record<string, SavedAnswer> {
  try { return JSON.parse(localStorage.getItem(KEY) ?? '{}') ?? {} } catch { return {} }
}

export const savedAnswer = (ticker: string): SavedAnswer | null => all()[ticker] ?? null
export const liveRun = (runs: Run[], ticker: string) => runs.find((r) => r.tag?.startsWith(`stock:${ticker}:`))

function save(ticker: string, a: SavedAnswer) {
  const keep = Object.entries({ ...all(), [ticker]: a }).sort((x, y) => y[1].finished - x[1].finished).slice(0, MAX)
  try { localStorage.setItem(KEY, JSON.stringify(Object.fromEntries(keep))) } catch { /* full storage: the run stays on the Desk */ }
}

export const startAnalyst = (bot: Bot, ticker: string, task: string, asOf: string) => startRun(bot, task, `stock:${ticker}:${asOf}`)

const done = new Set<number>()
/** Saves each finished answer once, whichever screen is open then; also one that landed before this file was loaded. */
function saveAnswers() {
  for (const r of getDesk().runs) {
    const [kind, ticker, asOf] = r.tag?.split(':') ?? []
    if (kind !== 'stock' || r.status !== 'done' || !r.result || done.has(r.key)) continue
    done.add(r.key)
    save(ticker, { result: r.result, finished: r.lastAt ?? Date.now(), duration: r.duration, as_of: asOf, task: r.task })
  }
}
saveAnswers()
subscribe(saveAnswers)
