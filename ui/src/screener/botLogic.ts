// The Screener's forward bot panel: the words and rules that can go wrong, kept apart from ForwardBot.tsx so node can test them.
import type { BotKind, BotMarket, BotPick, BotRunRow, BotScan, BotStage, ForwardBotState } from '../api'

export const KINDS: BotKind[] = ['intraday', 'swing']

/** "Haiku" from "claude-haiku-4-5": the family word, or the server's own string when it has none. */
export const modelName = (model: string) => /haiku/i.test(model) ? 'Haiku' : /sonnet/i.test(model) ? 'Sonnet' : /opus/i.test(model) ? 'Opus' : model

/** The line shown before Play: it uses the Claude plan, and how many calls a day. Always the server's number. */
export function callsLine(ai: ForwardBotState['ai']): string {
  const n = ai.calls_per_day
  return `Uses your Claude plan: up to ${n} small ${modelName(ai.model)} ${n === 1 ? 'call' : 'calls'} a day`
}

export const callsToday = (ai: ForwardBotState['ai']) => `${ai.calls_today} made today`

const STAGES: Record<BotStage, { label: string; working: boolean }> = {
  paused: { label: 'Paused', working: false },
  waiting: { label: 'Waiting for the next check', working: false },
  scanning: { label: 'Scanning the screener', working: true },
  picking: { label: 'The agent is picking coins', working: true },
  placing: { label: 'Placing paper orders', working: true },
}
/** An unknown stage from a newer server is shown as its own name, never hidden. The IDX bot picks stocks. */
export function stageView(stage: string, market: BotMarket = 'crypto') {
  const view = STAGES[stage as BotStage] ?? { label: stage, working: false }
  return market === 'idx' && stage === 'picking' ? { ...view, label: 'The agent is picking stocks' } : view
}

/** About 5 s while a check is running, otherwise 30 s. */
export const refreshMs = (bot: ForwardBotState | undefined) => (bot && stageView(bot.stage).working ? 5_000 : 30_000)

/** "in 12 min", "in 45 s", "due now", "overdue" past 5 minutes, or hours past 90 minutes (the IDX bot waits overnight for the open); null when no
 * check is planned. */
export function countdown(nextAt: number | null, nowMs: number): string | null {
  if (nextAt === null) return null
  const s = Math.round(nextAt - nowMs / 1000)
  return s < -300 ? 'overdue' : s <= 0 ? 'due now' : s < 90 ? `in ${s} s` : s < 5400 ? `in ${Math.round(s / 60)} min` : `in ${Math.round(s / 3600)} h`
}

/** Toggle a kind; null when that would turn both off (at least one stays on). Order is fixed. */
export function toggleKind(kinds: readonly string[], kind: BotKind): BotKind[] | null {
  const on = new Set(kinds)
  if (on.has(kind)) on.delete(kind); else on.add(kind)
  const next = KINDS.filter((k) => on.has(k))
  return next.length ? next : null
}

export type PickState = 'placed' | 'refused'
export const pickState = (p: BotPick): PickState => (p.ok ? 'placed' : 'refused')

export const WATCH_WORDS = 'No strategy of this kind has passed testing'

/** "6/8" or a dash when the pick has no points to count. */
export const confluenceText = (p: Pick<BotPick, 'confluence' | 'confluence_of'>) => (p.confluence_of > 0 ? `${p.confluence}/${p.confluence_of}` : '—')

export function runCounts(run: BotRunRow) {
  const placed = run.picks.filter((p) => p.ok).length
  return { found: run.found, candidates: run.candidates, picked: run.picks.length, placed, refused: run.picks.length - placed }
}

/** One scan of a check: its coins and strategies, what triggered and why some was left out, and its limit plans
 * (crypto only: IDX scans make none). */
export function scanLine(s: BotScan, market: BotMarket = 'crypto'): string {
  if (s.error) return s.error
  const n = (v: number | undefined, one: string) => `${v ?? 0} ${one}${v === 1 ? '' : 's'}`
  const why = Object.entries(s.dropped ?? {}).map(([reason, k]) => `${k}, ${reason}`).join('; ')
  return (`${s.kind.charAt(0).toUpperCase() + s.kind.slice(1)}: ${s.scanned ?? '?'} of ${s.universe ?? '?'} ${market === 'idx' ? 'stocks' : 'coins'}, `
    + (s.strategies
      ? `${s.strategies} live ${s.strategies === 1 ? 'strategy' : 'strategies'}. ${n(s.fired, 'setup')} triggered, ${s.offered ?? 0} offered`
        + `${s.near_misses ? `, ${s.near_misses} of them ${s.near_misses === 1 ? 'a near-miss' : 'near-misses'}` : ''}${why ? ` (left out: ${why})` : ''}. `
      : 'no live strategy, so no setups. ')
    + (market === 'idx' ? '' : `${n(s.plans, 'limit plan')}, ${s.plans_offered ?? 0} offered.`)).trimEnd()
}

/** Instead of picks. With no candidates the agent is never called, so it did not "pick nothing". */
export const emptyText = (run: Pick<BotRunRow, 'finished' | 'candidates'>) =>
  run.finished === null ? 'No picks yet.'
    : run.candidates === 0 ? 'Nothing new to offer, so the agent was not asked.' : 'The agent picked nothing from this check.'

const pickKey = (runId: string, p: BotPick) => [runId, p.symbol, p.side, p.kind, p.strategy].join('|')

/** The orders the bot has placed, as keys. `fresh`: some are new since `prev` (null on the first read: nothing is new then). */
export function placedSince(prev: ReadonlySet<string> | null, bot: ForwardBotState): { keys: Set<string>; fresh: boolean } {
  const keys = new Set<string>()
  for (const r of bot.runs) for (const p of r.picks) if (p.ok) keys.add(pickKey(r.id, p))
  return { keys, fresh: prev !== null && [...keys].some((k) => !prev.has(k)) }
}

/** The line beside the early-exit switch: off, no measured rule yet, or how many trades it has closed. */
export function earlyLine(e: NonNullable<ForwardBotState['early']>): string {
  if (!e.on) return 'Off: only the stop, the target and the protect rules close a trade.'
  if (!e.rules.length) return 'On, but no rule has passed its test yet, so none closes a trade early.'
  return `${e.closed} ${e.closed === 1 ? 'trade' : 'trades'} closed early so far.`
}
