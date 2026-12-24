// The picked strategy in plain words, with the two ways to make it better: Tune (free parameter search, no AI) and
// Improve with AI (the Strategy Lab writes a -vN file and backtests old against new).
import { Pencil, Sparkles, SlidersHorizontal, Trash2 } from 'lucide-react'
import { useEffect, useRef, useState } from 'react'
import { api, ApiError, type Bot, type ImproveJob, type Strategy } from '../api'
import { Collapse, Term } from '../components/ui'
import { startRun, useTagged } from '../desk/runs'
import { fmtDate, fmtNum, fmtSigned, verdictWord } from '../lib/format'
import { BotRun } from './BotRun'
import { DeleteStrategy } from './DeleteStrategy'
import { EditStrategy } from './EditStrategy'
import { batchWords } from './groups'
import { getJobs, openBatch, setJobs, useJob, useJobs } from './jobs'
import { FORECAST, IMPROVE_BOT, improveTask } from './tasks'

function Best({ job }: { job: ImproveJob }) {
  const b = job.best as null | {
    combo?: Record<string, unknown>; is_expectancy_r?: number | null; is_trades?: number | null
    oos?: { trades?: number | null; win_rate_pct?: number | null; expectancy_r?: number | null; profit_factor?: number | null }
    verdict?: string; gates_passed?: number; gates_total?: number
    walk_forward?: { folds?: number; positive?: number }; monte_carlo?: { pass?: boolean }
  }
  if (!b) return <p>No setting had enough in-sample trades (30) to rank. The file stays as it is.</p>
  const r = (v: number | null | undefined) => (v === null || v === undefined ? '—' : fmtSigned(v, 2) + 'R')
  return (
    <div className="ts-tune-out">
      {b.combo && Object.keys(b.combo).length > 0 && <p>Most stable settings: {Object.entries(b.combo).map(([k, v]) => <code key={k}>{k} = {String(v)}</code>)}</p>}
      <dl className="ts-kv num">
        <div><dt>In-sample</dt><dd>{r(b.is_expectancy_r)}{b.is_trades != null && <span className="mute"> · {fmtNum(b.is_trades, 0)} trades</span>}</dd></div>
        <div><dt>Out-of-sample</dt><dd>{r(b.oos?.expectancy_r)}{b.oos?.trades != null && <span className="mute"> · {fmtNum(b.oos.trades, 0)} trades</span>}</dd></div>
        {b.oos?.win_rate_pct != null && <div><dt>OOS win rate</dt><dd>{fmtNum(b.oos.win_rate_pct, 1)}%</dd></div>}
        {b.walk_forward?.folds != null && <div><dt><Term k="walkforward">Walk-forward</Term></dt><dd>{b.walk_forward.positive ?? 0}/{b.walk_forward.folds} folds positive</dd></div>}
        {b.monte_carlo?.pass != null && <div><dt><Term k="montecarlo">Monte Carlo</Term> drawdown</dt><dd>{b.monte_carlo.pass ? 'within limit' : 'over limit'}</dd></div>}
        {b.gates_total != null && <div><dt>Gates</dt><dd>{b.gates_passed}/{b.gates_total}{b.verdict ? ` · ${b.verdict}` : ''}</dd></div>}
      </dl>
      {job.report && <p className="mute selectable">Report: {job.report}</p>}
    </div>
  )
}

export function StrategyCard({ s, bots, symbol, tf, tz, onOpenResult, onChanged }: {
  s: Strategy; bots: Bot[] | undefined; symbol: string; tf: string; tz: string
  onOpenResult: (id: string) => void; onChanged: () => void
}) {
  const { tune } = useJobs()
  const [confirm, setConfirm] = useState<null | 'tune' | 'ai'>(null)
  const [deleting, setDeleting] = useState(false)
  const [editing, setEditing] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const lastAsked = useRef<'tune' | 'ai'>('tune')
  if (confirm) lastAsked.current = confirm
  const asked = confirm ?? lastAsked.current // the question keeps its words while it folds shut
  useEffect(() => { setConfirm(null); setError(null) }, [s.path])
  const tuneId = tune[s.path] ?? null
  const job = useJob<ImproveJob>(tuneId ? 'tune:' + tuneId : null, () => api.improveJob(tuneId!))
  const gone = job.error?.status === 404 // tune jobs live in the backend's memory: a restart ends them
  const tuning = !gone && (job.data?.status === 'running' || (tuneId !== null && !job.data && !job.error))
  const tuneDone = job.data?.status === 'done'
  useEffect(() => { if (tuneDone) onChanged() }, [tuneDone, onChanged])
  const runKey = useTagged('improve:' + s.path)
  const bot = bots?.find((b) => b.id === IMPROVE_BOT)

  async function startTune() {
    setConfirm(null); setError(null)
    try {
      const { job_id } = await api.improveStrategy({ spec: s.path, symbol, tf })
      setJobs({ tune: { ...getJobs().tune, [s.path]: job_id } })
    } catch (e) { setError(e instanceof ApiError ? e.message : String(e)) }
  }
  function startAi() {
    setConfirm(null); setError(null)
    if (!bot) { setError(`The ${IMPROVE_BOT} bot is not in agents/. Reload the screen.`); return }
    startRun(bot, improveTask(s, s.latest?.id ?? null), 'improve:' + s.path)
  }

  return (
    <section className="ts-card" aria-label={`Strategy: ${s.name}`}>
      <header className="ts-card-head">
        <div>
          <h2>{s.name}</h2>
          <p className="mute num ts-sub ts-facts" title={`${s.market} · ${s.symbols.join(', ') || 'any symbol'} · ${s.timeframe} · ${s.status}`}><span>{s.symbols.join(', ') || 'any symbol'}</span><span>{s.market}</span><span>{s.timeframe}</span><span>{s.status}</span></p>
        </div>
        <div className="ts-actions">
          <button type="button" className="btn btn-quiet btn-sm" disabled={tuning || s.tunable === false} onClick={() => setConfirm('tune')}
            title={s.tunable === false ? 'This file has no params: grid, so there is nothing to tune. Improve with AI can add one.' : undefined}>
            <SlidersHorizontal size={14} strokeWidth={1.6} aria-hidden="true" />{tuning ? 'Tuning…' : 'Tune (free)'}
          </button>
          <button type="button" className="btn btn-quiet btn-sm" onClick={() => setConfirm('ai')}>
            <Sparkles size={14} strokeWidth={1.6} aria-hidden="true" />Improve with AI
          </button>
          <button type="button" className="btn btn-quiet btn-sm" onClick={() => setEditing(true)} title="Rename it or edit its rules">
            <Pencil size={14} strokeWidth={1.6} aria-hidden="true" />Edit
          </button>
          <button type="button" className="btn btn-quiet btn-sm" disabled={tuning} onClick={() => setDeleting(true)} title="Remove this strategy from the app (the file goes to a trash folder)">
            <Trash2 size={14} strokeWidth={1.6} aria-hidden="true" />Delete
          </button>
        </div>
      </header>
      {editing && <EditStrategy s={s} onClose={() => setEditing(false)} onSaved={onChanged} />}
      {deleting && <DeleteStrategy s={s} onClose={() => setDeleting(false)} onDeleted={onChanged} />}
      <p className="ts-summary selectable clamp-2" title={s.summary ?? undefined}>{s.summary ?? 'No summary yet.'}{s.summary_auto && <span className="mute"> (written from the rules)</span>}</p>
      <p className="ts-meta mute">
        <span className="ts-meta-test">
          {s.latest
            ? <>Latest test: <button type="button" className="linklike" onClick={() => onOpenResult(s.latest!.id)}>
                {s.latest.symbol} {s.latest.tf} · {verdictWord(s.latest.verdict)} · {s.latest.gates_passed}/{s.latest.gates_total} gates
              </button> · {fmtDate(s.latest.ran_at, tz, true)}</>
            : s.latest_batch
              ? <>Latest test: <button type="button" className="linklike" onClick={() => openBatch(s.latest_batch!)}>{batchWords(s.latest_batch)}</button>{s.latest_batch.pooled_trades ? ` · ${fmtNum(s.latest_batch.pooled_trades, 0)} trades` : ''} · {fmtDate(s.latest_batch.started, tz, true)}</>
              : 'Not tested yet: run a backtest below.'}
        </span>
        {s.note && <span className="ts-meta-note" title={s.note}>Why: <span className="selectable">{s.note}</span></span>}
      </p>

      <Collapse open={confirm !== null}>
        <div className="ts-confirm" role="dialog" aria-label={asked === 'tune' ? 'Tune settings' : 'Improve with AI'}>
          <p>{asked === 'tune' ? FORECAST.tune : FORECAST.improve}</p>
          <p className="mute num">On {symbol} {tf}.</p>
          <div className="ts-actions">
            <button type="button" className="btn btn-primary btn-sm" onClick={asked === 'tune' ? startTune : startAi}>
              {asked === 'tune' ? 'Start tuning' : 'Start the Strategy Lab'}
            </button>
            <button type="button" className="btn btn-quiet btn-sm" onClick={() => setConfirm(null)}>Cancel</button>
          </div>
        </div>
      </Collapse>
      {error && <p role="alert" className="ts-err">{error}</p>}

      {tuneId && (
        <div className="ts-tune arrive-fade" aria-live="polite">
          <h3 className="label">Tune (free)</h3>
          {gone && job.data?.status !== 'done' ? <p role="alert" className="ts-err">The backend restarted, and that ended this search. Start it again.</p>
            : job.error && !job.data ? <p role="alert" className="ts-err">{job.error.message}</p>
            : !job.data || job.data.status === 'running' ? <p className="mute">Searching settings on the in-sample part…</p>
            : job.data.status === 'error' ? <p role="alert" className="ts-err">{job.data.error ?? 'The tune job failed.'}</p>
            : <>
                <Best job={job.data} />
                {job.data.result_id && <button type="button" className="btn btn-quiet btn-sm" onClick={() => onOpenResult(job.data!.result_id!)}>Open the tuned result</button>}
              </>}
        </div>
      )}
      {runKey !== null && (
        <div className="ts-ai arrive-fade">
          <h3 className="label">Improve with AI</h3>
          <BotRun key={runKey} runKey={runKey} bots={bots} onDone={onChanged} />
        </div>
      )}
    </section>
  )
}
