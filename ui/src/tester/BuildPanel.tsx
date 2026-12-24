// Build a strategy with the Strategy Lab: from a sentence, or starting from one already built. Starting from one, Rassam
// picks how to save it (replace: the next -vN takes the old file's place; new: a separate strategy, the old file kept)
// and ticks which of its saved runs the Lab should learn from. A paid run, so the forecast line shows before the go.
import { Hammer } from 'lucide-react'
import { useMemo, useRef, useState } from 'react'
import { api, useQuery, type Bot, type Strategy } from '../api'
import { Collapse, Info } from '../components/ui'
import { startRun, useTagged } from '../desk/runs'
import { verdictWord } from '../lib/format'
import { BotRun } from './BotRun'
import { BOOK_KEY } from './groups'
import { StrategySelect } from './StrategySelect'
import { BUILD_BOT, FORECAST, buildTask, codedTask, nextVersion, reworkTask, type RunRef, type SaveMode } from './tasks'

const EXAMPLES = [
  'Build me a strategy using ICT with a high win rate on BTC in a lower time frame',
  'A London-open liquidity sweep on EURUSD, 15m, with a 2R target',
  'IDX daily swing: buy pullbacks to the 50 EMA in an uptrend, hold up to 2 months',
]

interface RunRow extends RunRef { label: string; detail: string; at: number }

const day = (unixS: number) => new Date(unixS * 1000).toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric' })

export function BuildPanel({ bots, strategies, onChanged }: {
  bots: Bot[] | undefined; strategies: Strategy[] | undefined; onChanged: () => void
}) {
  const build = useTagged('build')
  const [from, setFrom] = useState('') // '' = describe a new strategy
  const [save, setSave] = useState<SaveMode>('replace')
  const [name, setName] = useState('')
  const [ticked, setTicked] = useState<string[] | null>(null) // null = the default: the newest run
  const [text, setText] = useState('')
  const [confirm, setConfirm] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const singles = useQuery('backtests', api.backtests)
  const batches = useQuery('batches', api.batchJobs)
  const bot = bots?.find((b) => b.id === BUILD_BOT)
  const base = strategies?.find((s) => s.path === from)
  const book = useQuery('paper-books', api.paperBooks).data?.books.find((b) => BOOK_KEY + b.rule === from) // code: only its idea can be built on
  const lastBase = useRef<Strategy | undefined>(undefined)
  if (base) lastBase.current = base
  const shownBase = base ?? lastBase.current // the "from a strategy" steps keep their words while they fold shut

  // every saved run of the picked file, newest first: single backtests and stock batches
  const runs = useMemo<RunRow[]>(() => {
    if (!shownBase) return []
    const one = (singles.data?.backtests ?? []).filter((b) => b.spec === shownBase.path).map((b) => ({
      kind: 'backtest' as const, id: b.id, at: b.ran_at,
      label: `${b.symbol} ${b.tf}${b.synthetic ? ' (synthetic data)' : ''}`,
      detail: `${verdictWord(b.verdict)} · ${b.gates_passed}/${b.gates_total} gates${b.grade ? ` · grade ${b.grade}` : ''} · ${day(b.ran_at)}`,
    }))
    const many = (batches.data?.jobs ?? []).filter((j) => j.spec === shownBase.path && j.status === 'done').map((j) => ({
      kind: 'batch' as const, id: j.job_id, at: j.started,
      label: `${j.universe} · ${j.mode}${j.filter && j.filter !== 'none' ? ` · ${j.filter} filter` : ''}`,
      detail: [j.verdict_word ? verdictWord(j.verdict_word) : null, j.gates_total ? `${j.gates_passed}/${j.gates_total} gates` : null,
        j.pooled_trades != null ? `${j.pooled_trades} trades` : null,
        j.pooled_expectancy_r != null ? `${j.pooled_expectancy_r >= 0 ? '+' : ''}${j.pooled_expectancy_r.toFixed(2)}R` : null, day(j.started)]
        .filter(Boolean).join(' · '),
    }))
    return [...one, ...many].sort((a, b) => b.at - a.at)
  }, [shownBase, singles.data, batches.data])

  const picked = ticked ?? runs.slice(0, 1).map((r) => r.id)
  const chosen = runs.filter((r) => picked.includes(r.id))
  const tooShort = !base && !book && text.trim().length < 12
  const toggle = (id: string) => setTicked(picked.includes(id) ? picked.filter((x) => x !== id) : [...picked, id])
  const nextV = shownBase ? nextVersion(shownBase.path, (strategies ?? []).map((s) => s.path)) : 2

  function go() {
    setConfirm(false); setError(null)
    if (!bot) { setError(`The ${BUILD_BOT} bot is not in agents/. Reload the screen.`); return }
    startRun(bot, base ? reworkTask(base, save, chosen, text, name) : book ? codedTask(book, text) : buildTask(text), 'build')
  }

  return (
    <div className="ts-build arrive">
      <form className="ts-build-form" onSubmit={(e) => { e.preventDefault(); if (!tooShort) setConfirm(true) }}>
        <div className="ts-step">
        <label className="field">
          <span>Start from</span>
          <StrategySelect label="Start from a strategy" none="Nothing: describe a new strategy" value={from} strategies={strategies}
            onChange={(v) => { setFrom(v); setTicked(null); setConfirm(false) }} />
        </label>
        </div>

        <Collapse open={!!base}>
          <div className="ts-build-form-in">
            <div className="ts-step">
            <fieldset className="ts-save">
              <legend>Save the result as</legend>
              <label><input type="radio" name="ts-save" checked={save === 'replace'} onChange={() => { setSave('replace'); setConfirm(false) }} />
                <span><b>Replace it</b> with v{nextV}. <Info label="What replace does">The old file moves to the archive (restorable under “Deleted strategies”); its saved runs stay.</Info></span></label>
              <label><input type="radio" name="ts-save" checked={save === 'new'} onChange={() => { setSave('new'); setConfirm(false) }} />
                <span><b>New strategy</b> built from it. {shownBase?.name} stays as it is.</span></label>
            </fieldset>
            </div>
            <Collapse open={save === 'new'}>
              <div className="ts-step ts-step-sub"><label className="field">
                <span>Name of the new strategy (optional)</span>
                <input className="input" value={name} maxLength={80} placeholder="The Lab picks one if empty"
                  onChange={(e) => { setName(e.target.value); setConfirm(false) }} />
              </label></div>
            </Collapse>
            <div className="ts-step">
            <fieldset className="ts-runs">
              <legend>
                Runs to learn from <span className="mute num">{chosen.length} of {runs.length}</span>
                {runs.length > 1 && (
                  <span className="ts-runs-all">
                    <button type="button" className="btn btn-quiet btn-sm" onClick={() => setTicked(runs.map((r) => r.id))}>All</button>
                    <button type="button" className="btn btn-quiet btn-sm" onClick={() => setTicked([])}>None</button>
                  </span>
                )}
              </legend>
              {singles.loading || batches.loading ? <p className="mute">Loading its saved runs…</p>
                : !runs.length ? <p className="mute">No saved run of this file yet. The Lab backtests it first.</p>
                : (
                  <ul>
                    {runs.map((r) => (
                      <li key={r.id}>
                        <label>
                          <input type="checkbox" checked={picked.includes(r.id)} onChange={() => toggle(r.id)} />
                          <span><b>{r.kind === 'batch' ? 'Stocks' : 'Backtest'}</b> {r.label}<span className="mute"> · {r.detail}</span></span>
                        </label>
                      </li>
                    ))}
                  </ul>
                )}
            </fieldset>
            </div>
          </div>
        </Collapse>

        <div className="ts-step">
        <label className="field">
          <span>{base || book ? 'What to change (optional)' : 'Describe the strategy'}</span>
          <textarea className="input" rows={4} value={text}
            placeholder={base ? 'Leave empty to let the Lab fix what the ticked runs show is failing…'
              : book ? 'Leave empty to stay as close to the original as a rule file can…'
              : 'Market, timeframe, the idea, and what matters to you (win rate, R:R, holding time)…'}
            onChange={(e) => { setText(e.target.value); setConfirm(false) }} />
        </label>
        </div>
        {book && <div className="ts-step-sub"><p className="mute ts-note">{book.name} is written in code, so it stays as it is. The Lab writes a new rule file from its idea and says what a rule file cannot do.</p></div>}
        <Collapse open={!base && !book}>
          <div className="ts-chips ts-step-sub" aria-label="Examples">
            {EXAMPLES.map((x) => <button key={x} type="button" className="ts-chip" onClick={() => { setText(x); setConfirm(false) }}>{x}</button>)}
          </div>
        </Collapse>
        <Collapse open={!confirm}>
          <div className="ts-step ts-step-sub ts-build-act">
            <button type="submit" className="btn btn-primary ts-build-go" disabled={tooShort}>
              <Hammer size={14} strokeWidth={1.6} aria-hidden="true" />
              {base ? (save === 'replace' ? `Build v${nextV} with the Strategy Lab` : 'Build a new strategy from it') : book ? 'Build a rule file from it' : 'Build with the Strategy Lab'}
            </button>
            <Info label="Where the result appears">The new or replaced strategy appears in the list on the left when the Strategy Lab finishes, with its backtests saved.</Info>
          </div>
        </Collapse>
        <Collapse open={confirm}>
          <div className="ts-confirm" role="dialog" aria-label="Start the Strategy Lab">
            <p>{base ? FORECAST.rework(save, chosen.length) : FORECAST.build}</p>
            <div className="ts-actions">
              <button type="button" className="btn btn-primary btn-sm" onClick={go}>Start the Strategy Lab</button>
              <button type="button" className="btn btn-quiet btn-sm" onClick={() => setConfirm(false)}>Cancel</button>
            </div>
          </div>
        </Collapse>
        {error && <p role="alert" className="ts-err">{error}</p>}
      </form>
      {build !== null
        ? <BotRun key={build} runKey={build} bots={bots} onDone={onChanged} />
        : null}
    </div>
  )
}
