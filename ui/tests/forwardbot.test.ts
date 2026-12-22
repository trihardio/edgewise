// The forward bot panel's rules (src/screener/botLogic.ts): the call count shown before Play, the stages, picks, the paper refresh.
import assert from 'node:assert/strict'
import { test } from 'node:test'
import type { BotPick, BotScan, ForwardBotState } from '../src/api.ts'
import { callsLine, confluenceText, countdown, earlyLine, emptyText, pickState, placedSince, refreshMs, runCounts, scanLine, stageView, toggleKind } from '../src/screener/botLogic.ts'

const ai = (n: number, model = 'claude-haiku-4-5') => ({ model, calls_per_day: n, calls_today: 3, cost_today_usd: null })
const pick = (o: Partial<BotPick> = {}): BotPick => ({
  symbol: 'BINANCE:SOLUSDT', side: 'long', kind: 'swing', strategy: 'crypto-trend-donchian', strategy_grade: 'C', tf: '1d', watch_only: false, rr: 2.4,
  confluence: 6, confluence_of: 8, points: [], confidence: 'high', size: 'medium', risk_pct: 0.5, why: 'w', against: 'a', ok: true, error: null, ...o,
})
const bot = (o: Partial<ForwardBotState> = {}): ForwardBotState => ({
  running: true, every_min: 30, kinds: ['intraday', 'swing'], stage: 'waiting', stage_note: null, next_at: null, ai: ai(48),
  sizes: { high: 1, medium: 0.5, low: 0.25, cap: 2 }, open: { positions: 0, orders: 0, risk_pct: null }, runs: [], ...o,
})

test('the line before Play uses the server number and names the Claude plan', () => {
  assert.equal(callsLine(ai(48)), 'Uses your Claude plan: up to 48 small Haiku calls a day')
  assert.equal(callsLine(ai(24)), 'Uses your Claude plan: up to 24 small Haiku calls a day') // 1 hour: half as many
  assert.equal(callsLine(ai(1)), 'Uses your Claude plan: up to 1 small Haiku call a day')
  assert.equal(callsLine(ai(0)), 'Uses your Claude plan: up to 0 small Haiku calls a day')
  assert.match(callsLine(ai(48, 'some-new-model')), /small some-new-model calls/)
})

test('stages: working ones refresh every 5 s, the rest every 30 s, an unknown stage is named not hidden', () => {
  for (const s of ['scanning', 'picking', 'placing'] as const) assert.equal(refreshMs(bot({ stage: s })), 5_000)
  for (const s of ['paused', 'waiting'] as const) assert.equal(refreshMs(bot({ stage: s })), 30_000)
  assert.equal(refreshMs(undefined), 30_000)
  assert.equal(stageView('paused').label, 'Paused')
  assert.equal(stageView('placing').working, true)
  assert.deepEqual(stageView('cooling'), { label: 'cooling', working: false })
})

test('countdown to the next check', () => {
  const now = 1_000_000 * 1000
  assert.equal(countdown(null, now), null)
  assert.equal(countdown(1_000_000 - 5, now), 'due now')
  assert.equal(countdown(1_000_000 - 301, now), 'overdue')
  assert.equal(countdown(1_000_000 + 45, now), 'in 45 s')
  assert.equal(countdown(1_000_000 + 12 * 60, now), 'in 12 min')
})

test('at least one kind stays on, and the order is fixed', () => {
  assert.equal(toggleKind(['intraday'], 'intraday'), null)
  assert.deepEqual(toggleKind(['swing'], 'intraday'), ['intraday', 'swing'])
  assert.deepEqual(toggleKind(['intraday', 'swing'], 'intraday'), ['swing'])
})

test('picks: refused keeps its reason state, watch-only is separate from placed or refused, confluence needs points', () => {
  assert.equal(pickState(pick()), 'placed')
  assert.equal(pickState(pick({ ok: false, error: 'Failed check: leverage' })), 'refused')
  assert.equal(pickState(pick({ watch_only: true, ok: false })), 'refused')
  assert.equal(confluenceText(pick()), '6/8')
  assert.equal(confluenceText(pick({ confluence: 0, confluence_of: 0 })), '—')
  const run = { id: 'r1', started: 1, finished: 2, kinds: ['swing'], found: 12, candidates: 9, market: null, note: null, error: null, picks: [pick(), pick({ ok: false }), pick()] }
  assert.deepEqual(runCounts(run), { found: 12, candidates: 9, picked: 3, placed: 2, refused: 1 })
})

test('new orders are told to the chart once: not on the first read, not on a repeat, not for refused picks', () => {
  const run = (id: string, picks: BotPick[]) => ({ id, started: 1, finished: 2, kinds: ['swing'], found: 1, candidates: 1, market: null, note: null, error: null, picks })
  const first = placedSince(null, bot({ runs: [run('a', [pick()])] }))
  assert.equal(first.fresh, false)
  assert.equal(first.keys.size, 1)
  assert.equal(placedSince(first.keys, bot({ runs: [run('a', [pick()])] })).fresh, false)
  assert.equal(placedSince(first.keys, bot({ runs: [run('a', [pick()]), run('b', [pick({ ok: false })])] })).fresh, false)
  assert.equal(placedSince(first.keys, bot({ runs: [run('b', [pick({ symbol: 'BINANCE:ETHUSDT' })]), run('a', [pick()])] })).fresh, true)
  // a pick that turns from unplaced to placed inside the same run counts as new
  const refused = placedSince(null, bot({ runs: [run('a', [pick({ ok: false })])] }))
  assert.equal(placedSince(refused.keys, bot({ runs: [run('a', [pick()])] })).fresh, true)
})

const scan = (o: Partial<BotScan> = {}): BotScan => ({
  kind: 'swing', scanned: 559, universe: 559, strategies: 4, fired: 5, offered: 0, dropped: { 'its strategy failed on coins of this size': 5 },
  plans: 564, plans_offered: 15, ...o,
})

test('each scan says what it covered, what triggered, what was offered and why the rest was left out', () => {
  assert.equal(scanLine(scan()), 'Swing: 559 of 559 coins, 4 live strategies. 5 setups triggered, 0 offered (left out: 5, its strategy failed on coins of this size). '
    + '564 limit plans, 15 offered.')
  assert.equal(scanLine(scan({ kind: 'intraday', strategies: 0, fired: 0, dropped: {}, plans: 825 })),
    'Intraday: 559 of 559 coins, no live strategy, so no setups. 825 limit plans, 15 offered.')
  assert.match(scanLine(scan({ strategies: 1, fired: 1, offered: 1, dropped: {} })), /1 live strategy\. 1 setup triggered, 1 offered\. /)
  assert.match(scanLine(scan({ dropped: { 'below 2R': 2, 'already offered on this candle': 3 } })), /left out: 2, below 2R; 3, already offered on this candle/)
  assert.equal(scanLine({ kind: 'swing', error: 'Swing scan failed: boom' }), 'Swing scan failed: boom')
})

test('the IDX bot speaks of stocks, has no limit plans, and counts a wait for the open in hours (D-163)', () => {
  assert.equal(scanLine(scan({ scanned: 120, universe: 150, offered: 5, dropped: {} }), 'idx'),
    'Swing: 120 of 150 stocks, 4 live strategies. 5 setups triggered, 5 offered.')
  assert.equal(scanLine(scan({ strategies: 0, fired: 0, dropped: {} }), 'idx'), 'Swing: 559 of 559 stocks, no live strategy, so no setups.')
  assert.equal(stageView('picking', 'idx').label, 'The agent is picking stocks')
  assert.equal(stageView('picking').label, 'The agent is picking coins')
  const now = 1_000_000 * 1000
  assert.equal(countdown(1_000_000 + 89 * 60, now), 'in 89 min')
  assert.equal(countdown(1_000_000 + 16 * 3600, now), 'in 16 h')
})

test('with no candidates the panel says the agent was not asked, not that it picked nothing', () => {
  assert.match(emptyText({ finished: 2, candidates: 0 }), /agent was not asked/)
  assert.match(emptyText({ finished: 2, candidates: 4 }), /agent picked nothing/)
  assert.equal(emptyText({ finished: null, candidates: 0 }), 'No picks yet.')
})

test('the early-exit line says when no measured rule runs', () => {
  assert.match(earlyLine({ on: false, closed: 0, rules: [] }), /^Off/)
  assert.match(earlyLine({ on: true, closed: 0, rules: [] }), /no rule has passed/)
  const rules = [{ id: 'stale', label: 'Stale trade', groups: ['limit:swing'], on: true }]
  assert.equal(earlyLine({ on: true, closed: 1, rules }), '1 trade closed early so far.')
  assert.equal(earlyLine({ on: true, closed: 3, rules }), '3 trades closed early so far.')
})
