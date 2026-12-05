// Side panel for the picked bot: who it is, the task form (pickers, quick asks, the editable task), the latest run in
// short, this session's results and, folded away, its subagents. The full answer opens in the report window
// (desk/Report.tsx).
import { ArrowUpRight, Play, X } from 'lucide-react'
import { useMemo, useState, type CSSProperties } from 'react'
import type { Bot, Meta } from '../api'
import { inline } from '../components/DeskMarkdown'
import { SymbolInput } from '../components/SymbolInput'
import { Info, Notice, Segmented } from '../components/ui'
import { useStore } from '../lib/store'
import { asksFor, fillAsk, type Ask } from './asks'
import { parseBlocks } from '../lib/markdown'
import { parseAnswer } from './answer'
import { MetricTiles, VerdictChip } from './ReportVisuals'
import { Sprite } from './Sprite'
import { fmtDuration, startRun, stopRun, update, useDesk, useElapsed, type Run } from './runs'

function Elapsed({ since }: { since: number }) {
  return <span className="num">{useElapsed(since)}</span>
}

/** The latest run in short: status, then verdict, headline and the first figures. The full report opens in a window. */
function RunOutput({ run }: { run: Run }) {
  const parsed = useMemo(() => (run.result ? parseAnswer(run.result) : null), [run.result])
  const r = parsed?.report
  const lead = r?.headline ?? parseBlocks(parsed?.body ?? '').find((b) => b.kind === 'p')?.text
  const open = () => update({ report: run.key })

  return (
    <article className="desk-run" aria-live="polite" aria-busy={run.status === 'running'}>
      <header className="desk-run-head">
        <div>
          <b>{run.botName}</b>
          <span className="mute">
            {run.status === 'running' ? <>Running for <Elapsed since={run.started} /></>
              : run.status === 'done' ? <>Answered in <span className="num">{fmtDuration(run.duration ?? 0)}</span></>
              : 'Run failed'}
          </span>
        </div>
      </header>
      <p className="desk-task selectable">{run.task}</p>
      {run.status === 'error' && (
        <div className="desk-error" role="alert">
          <p className="selectable">{run.error}</p>
          <p className="mute">{run.hint}</p>
        </div>
      )}
      {run.status === 'done' && (
        <div className="desk-sum arrive-fade">
          {r?.verdict && <VerdictChip verdict={r.verdict} tone={r.tone} />}
          {lead ? <p className="desk-sum-lead">{inline(lead)}</p> : <p className="mute">The bot returned an empty answer.</p>}
          {r && r.metrics.length > 0 && <MetricTiles metrics={r.metrics.slice(0, 4)} compact />}
        </div>
      )}
      {run.status !== 'error' && (
        <button type="button" className="btn btn-primary btn-block" onClick={open}>
          {run.status === 'running' ? 'Watch the run' : 'Open report'}
          <ArrowUpRight size={14} strokeWidth={1.6} aria-hidden="true" />
        </button>
      )}
    </article>
  )
}

const FRAMES = ['15m', '1h', '4h', '1d', '1w']

export function BotPanel({ bot, meta, avatar, leaving, onClose }: { bot: Bot; meta: Meta; avatar?: string; leaving?: boolean; onClose: () => void }) {
  const { runs, shown, drafts } = useDesk()
  const task = drafts[bot.id] ?? ''
  const set = asksFor(bot.id)
  const frames = FRAMES.filter((f) => meta.timeframes.includes(f))
  const chartSymbol = useStore((s) => s.symbol), chartTf = useStore((s) => s.tf)
  const [symbol, setSymbol] = useState(chartSymbol) // starts on the symbol open in the app
  const [tf, setTf] = useState(frames.includes(chartTf) ? chartTf : '1d')
  const [picked, setPicked] = useState<Ask | null>(null)
  const setTask = (t: string) => update({ drafts: { ...drafts, [bot.id]: t } })
  const pick = (a: Ask) => { setPicked(a); setTask(fillAsk(a, symbol, tf)) }
  // a new symbol or timeframe rewrites the task only while it is still the quick ask as written
  const retarget = (sym: string, frame: string) => { if (picked && task === fillAsk(picked, symbol, tf)) setTask(fillAsk(picked, sym, frame)) }
  const running = runs.find((r) => r.status === 'running')
  const current = runs.find((r) => r.key === shown && r.bot === bot.id) ?? runs.find((r) => r.bot === bot.id)
  const go = () => { if (task.trim() && !running) startRun(bot, task.trim()) }

  return (
    <aside className="bp" data-leaving={leaving || undefined} inert={leaving} aria-label={bot.name} style={{ '--pill': `var(--pill-${bot.id}, var(--pill-default))` } as CSSProperties}>
      <header className="bp-head">
        <span className="bp-face"><Sprite id={bot.id} scale={2} avatar={avatar} /></span>
        <div className="bp-who">
          <h2>{bot.name} <Info label={`What ${bot.name} does`}>{bot.role}</Info></h2>
          <p className="mute clamp-2">{bot.role}</p>
        </div>
        <button type="button" className="tb-btn tb-icon" aria-label="Close panel" onClick={onClose}><X size={18} strokeWidth={1.6} aria-hidden="true" /></button>
      </header>

      <div className="bp-scroll">
        <form className="desk-ask" onSubmit={(e) => { e.preventDefault(); go() }}>
          {set.target && (
            <div className="desk-target">
              <label className="field" htmlFor={`ask-sym-${bot.id}`}>
                <span>Symbol</span>
                <SymbolInput id={`ask-sym-${bot.id}`} meta={meta} value={symbol} disabled={!!running} onChange={(s) => { retarget(s, tf); setSymbol(s) }} />
              </label>
              <div className="field">
                <span>Timeframe</span>
                <Segmented options={frames} value={tf} label="Timeframe" onChange={(f) => { retarget(symbol, f); setTf(f) }} />
              </div>
            </div>
          )}
          <div className="field">
            <span>Quick asks</span>
            <div className="desk-asks">
              {set.asks.map((a) => (
                <button key={a.label} type="button" className="desk-chip" aria-pressed={picked === a && task === fillAsk(a, symbol, tf)} onClick={() => pick(a)}>{a.label}</button>
              ))}
            </div>
          </div>
          <label className="field">
            <span>Task</span>
            <textarea className="input" rows={4} value={task} placeholder="Pick a quick ask, or write your own task."
              onChange={(e) => setTask(e.target.value)}
              onKeyDown={(e) => { if (e.key === 'Enter' && (e.metaKey || e.ctrlKey)) { e.preventDefault(); go() } }} />
          </label>
          <div className="desk-go">
            <button type="submit" className="btn btn-primary btn-block" disabled={!task.trim() || !!running}>
              <Play size={14} strokeWidth={1.6} aria-hidden="true" />
              {running ? <>Running <Elapsed since={running.started} /></> : `Run ${bot.name}`}
            </button>
            {running && (
              <button type="button" className="btn btn-quiet" onClick={() => stopRun(running.key)} disabled={!running.runId || running.stopping}>
                <X size={14} strokeWidth={2} aria-hidden="true" />{running.stopping ? 'Stopping…' : 'Stop'}
              </button>
            )}
          </div>
          <p className="mute desk-ask-note">
            {running && running.bot !== bot.id ? <>{running.botName} is still running. One run at a time.</> : <><kbd>⌘</kbd> <kbd>Enter</kbd> runs it</>}
            <Info label="What a run costs">A run uses your Claude subscription and can take several minutes. One run at a time. The answer stays here for this session.</Info>
          </p>
        </form>

        <div className="desk-out">
          {current ? <RunOutput run={current} /> : (
            <Notice title={`No answer from ${bot.name} yet`}>Pick a quick ask and run it.</Notice>
          )}
          {runs.length > 0 && (
            <section className="desk-history" aria-label="Earlier results">
              <h3 className="label panel-title">This session</h3>
              <ul>
                {runs.map((r) => (
                  <li key={r.key}>
                    <button type="button" className="desk-hist" aria-current={r.key === current?.key ? 'true' : undefined} onClick={() => update({ shown: r.key, bot: r.bot })}>
                      <b>{r.botName}</b>
                      <span className="mute">{r.task}</span>
                      <span className="num mute">{r.status === 'running' ? 'running' : r.status === 'error' ? 'failed' : fmtDuration(r.duration ?? 0)}</span>
                    </button>
                  </li>
                ))}
              </ul>
            </section>
          )}
        </div>

        <details className="bp-subs more">
          <summary>Who does the work <span className="num">{bot.subagents.length}</span></summary>
          {bot.subagents.length ? (
            <dl>
              {bot.subagents.map((s) => (
                <div key={s.name}><dt className="num">{s.name}</dt><dd className="mute">{s.description}</dd></div>
              ))}
            </dl>
          ) : <p className="mute">This bot works alone, with no subagents.</p>}
        </details>
      </div>
    </aside>
  )
}
