// Side panel for the picked bot: who it is, its subagents, the task form, the latest run in short and this session's
// results. The full answer opens in the report window (desk/Report.tsx).
import { ArrowUpRight, Play, X } from 'lucide-react'
import { useMemo, type CSSProperties } from 'react'
import type { Bot } from '../api'
import { inline } from '../components/DeskMarkdown'
import { Notice } from '../components/ui'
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
        <div className="desk-sum">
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

export function BotPanel({ bot, avatar, onClose }: { bot: Bot; avatar?: string; onClose: () => void }) {
  const { runs, shown, drafts } = useDesk()
  const task = drafts[bot.id] ?? ''
  const running = runs.find((r) => r.status === 'running')
  const current = runs.find((r) => r.key === shown && r.bot === bot.id) ?? runs.find((r) => r.bot === bot.id)
  const go = () => { if (task.trim() && !running) startRun(bot, task.trim()) }

  return (
    <aside className="bp" aria-label={bot.name} style={{ '--pill': `var(--pill-${bot.id}, var(--pill-default))` } as CSSProperties}>
      <header className="bp-head">
        <span className="bp-face"><Sprite id={bot.id} scale={2} avatar={avatar} /></span>
        <div className="bp-who">
          <h2>{bot.name}</h2>
          <p className="mute">{bot.role}</p>
        </div>
        <button type="button" className="tb-btn tb-icon" aria-label="Close panel" onClick={onClose}><X size={18} strokeWidth={1.6} aria-hidden="true" /></button>
      </header>

      <div className="bp-scroll">
        <details className="bp-subs" open>
          <summary className="label">Subagents <span className="num">{bot.subagents.length}</span></summary>
          {bot.subagents.length ? (
            <dl>
              {bot.subagents.map((s) => (
                <div key={s.name}><dt className="num">{s.name}</dt><dd className="mute">{s.description}</dd></div>
              ))}
            </dl>
          ) : <p className="mute">This bot works alone, with no subagents.</p>}
        </details>

        <form className="desk-ask" onSubmit={(e) => { e.preventDefault(); go() }}>
          <label className="field">
            <span>Task for {bot.name}</span>
            <textarea className="input" rows={4} value={task} placeholder="What should it find out? Name the symbol, the timeframe and what you want back."
              onChange={(e) => update({ drafts: { ...drafts, [bot.id]: e.target.value } })}
              onKeyDown={(e) => { if (e.key === 'Enter' && (e.metaKey || e.ctrlKey)) { e.preventDefault(); go() } }} />
          </label>
          <p className="mute">
            {running && running.bot !== bot.id
              ? <>{running.botName} is still running. One run at a time.</>
              : <>A run uses your Claude subscription and can take several minutes. <kbd>⌘</kbd> <kbd>Enter</kbd> runs it.</>}
          </p>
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
        </form>

        <div className="desk-out">
          {current ? <RunOutput run={current} /> : (
            <Notice title={`No answer from ${bot.name} yet`}>
              Write a task above and run it. The answer stays here for this session, even if you switch screens.
            </Notice>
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
      </div>
    </aside>
  )
}
