// What the Strategy Tester asks the bots to do. These runs use Rassam's Claude plan, so each button shows FORECAST first
// (CLAUDE.md: one line with the calls and the likely result before a paid run; pressing the button is the go).
// Task strings match agents/strategy-lab/prompt.md (BUILD and IMPROVE modes). Symbols are written with a dash
// (BINANCE-BTCUSDT): `EXCH:TICKER` in a task makes the bot runner fetch a research data pack this bot does not need.
import type { Strategy } from '../api'

export const BUILD_BOT = 'strategy-lab'
export const IMPROVE_BOT = 'strategy-lab'

export const FORECAST = {
  build: 'Runs the Strategy Lab on your Claude plan: an Opus lead with a Sonnet concept librarian, an Opus designer and an '
    + 'Opus critic. It writes the YAML and a vault note, validates, and backtests up to 3 versions, one change at a time. '
    + 'Expect an honest verdict, usually "iterate": most first drafts do not pass the gates.',
  improve: 'Runs the Strategy Lab on your Claude plan (same team). It reads the latest result, names what failed, changes at '
    + 'most 3 things in a new -vN file and backtests old and new on the same data. The original file is not changed.',
  rework: (save: 'replace' | 'new', runs: number) => 'Runs the Strategy Lab on your Claude plan (same team). It reads '
    + (runs ? `the ${runs} ticked run${runs === 1 ? '' : 's'}` : 'the newest saved run') + ', names what fails across them, '
    + 'changes at most 3 things and backtests old and new on the same data. '
    + (save === 'replace'
      ? 'The new version then takes the old file\'s place (the old one goes to the archive, restorable); if the new one passes '
        + 'fewer gates, both are kept and it says why.'
      : 'It saves a separate strategy with its own vault note; the old file is not changed.'),
  tune: 'Free, no AI: tries up to 48 settings on the first 70% of the bars (each needs 30 trades), keeps the most stable '
    + 'one, then tests it on the last 30% with 2× costs, a 4-fold walk-forward and a 2,000-run Monte Carlo. The YAML is '
    + 'not changed; the result is saved as "(tuned)".',
}

const dash = (symbol: string) => symbol.replace(':', '-')

export const buildTask = (request: string, symbol?: string, tf?: string) =>
  `Build a strategy: ${request.trim()}${symbol ? ` Symbol: ${dash(symbol)}.` : ''}${tf ? ` Timeframe: ${tf}.` : ''}`

export const improveTask = (s: Strategy, resultId: string | null) =>
  `Improve strategy: ${s.path} (latest result ${resultId ?? 'none'})`

/** One saved run the Strategy Lab may learn from: a single backtest (result id) or a stock batch (job id). */
export interface RunRef { kind: 'backtest' | 'batch'; id: string }
export type SaveMode = 'replace' | 'new'

/** `EXCH:TICKER` in a task makes the runner fetch a data pack this bot does not need: write symbols with a dash. */
const dashSymbols = (text: string) => text.replace(/\b([A-Z]{2,10}):([A-Z0-9.!]+)/g, '$1-$2')

/** The Build panel's "start from an existing strategy" task (agents/strategy-lab/prompt.md → IMPROVE, "From the Build
 *  panel"). `replace`: the new -vN takes the old file's place (the old one goes to the archive); `new`: a separate
 *  strategy, the old file untouched. `runs`: the saved runs to diagnose, newest first. */
export function reworkTask(s: Strategy, save: SaveMode, runs: RunRef[], request = '', name = '') {
  const latest = runs.find((r) => r.kind === 'backtest')?.id ?? 'none'
  const saveLine = save === 'replace'
    ? 'Save: replace (write the next -vN; archive the old file once the new one validates)'
    : `Save: new strategy${name.trim() ? ` named "${dashSymbols(name.trim())}"` : ''} (a new file; the old one stays)`
  const runsLine = runs.length ? runs.map((r) => `${r.kind} ${r.id}`).join('; ') : 'none ticked: use the newest saved run'
  const ask = dashSymbols(request.trim())
  return `Improve strategy: ${s.path} (latest result ${latest}). ${saveLine}. Runs to learn from: ${runsLine}.`
    + (ask ? ` Request: ${ask}` : '')
}

/** The Build panel, starting from a paper strategy that is code: the Lab writes a new rule file from its idea. */
export const codedTask = (b: { rule: string; name: string; what: string; warning: string }, request = '', name = '') =>
  `Build a strategy: a new rule file${name.trim() ? ` named "${dashSymbols(name.trim())}"` : ''} from the idea of the paper strategy "${b.name}", which is code (rule ${b.rule} in config/paper_books.yaml; leave that `
  + `code and its account alone). What it does: ${dashSymbols(b.what)} Known weakness: ${dashSymbols(b.warning)} If a rule file cannot say it (docs/strategy-dsl.md), build the nearest one that can and say what is left out.`
  + (request.trim() ? ` Request: ${dashSymbols(request.trim())}` : '')

/** From the forward-test brief (agents/strategy-lab/prompt.md → IMPROVE). The Lab takes its symbol and timeframe from the
 *  result it is given, so this is the brief's backtest on the traded market, never the file's newest result: that one can
 *  be another market's (a crypto strategy whose last run was SPY). A 12-hex id is a batch, anything else one backtest. */
export function forwardTask(spec: string, backtestId: string | null, market: string, tf: string, findings: string) {
  const batch = backtestId !== null && /^[0-9a-f]{12}$/.test(backtestId)
  return `Improve strategy: ${spec} (latest result ${backtestId && !batch ? backtestId : 'none'}).`
    + (batch ? ` Runs to learn from: batch ${backtestId}.` : '')
    + ` Request: Test only on ${market}, ${tf}. ${dashSymbols(findings)}`
}

/** "-v3" in the file name → 3; a file without one is version 1. */
const versionOf = (path: string) => Number(/-v(\d+)\.yaml$/.exec(path)?.[1] ?? 1)
const baseOf = (path: string) => path.replace(/(-v\d+)?\.yaml$/, '')
/** The Lab writes the next UNUSED -vN of the file's family (v3 picked while v4 exists → v5). */
export const nextVersion = (path: string, all: string[]) =>
  Math.max(...all.filter((p) => baseOf(p) === baseOf(path)).map(versionOf), versionOf(path)) + 1
