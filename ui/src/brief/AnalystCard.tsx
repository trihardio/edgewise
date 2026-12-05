// Brief → Stock analysis → Summary: the Research Analyst. A paid run (Rassam's Claude plan), so the forecast is shown
// and the click is the go. While it works: one status line, the live activity open under it (Rassam, 2026-12-04; it
// still folds). When it lands: its verdict and graphics, the written answer folded under them (Rassam, 2026-12-04:
// "way too much text"), without the research pack (the Technical tab already has it). The answer is saved per stock (brief/analyst.ts) and comes back after a tab switch or a reload,
// with its date.
import { useState } from 'react'
import type { Bot, StockAnalysis } from '../api'
import { Info } from '../components/ui'
import { Activity } from '../desk/Activity'
import { AnswerView } from '../desk/Report'
import { fmtDuration, stopRun, update, useDesk, useElapsed, type Run } from '../desk/runs'
import { setState } from '../lib/store'
import { liveRun, savedAnswer, startAnalyst } from './analyst'
import { longDate } from './fmt'
import { Chip, Section } from './parts'

const BOT = 'research'
const FORECAST = 'A lead analyst with fundamentals, technicals, sentiment and peers subagents: several model calls, a few minutes, '
  + 'on your Claude plan. It reads this page first, adds news, sector and peer context, and answers verdict first: '
  + 'expect a paper plan or "no trade", not a promise.'

function Working({ run, bots }: { run: Run; bots: Bot[] | undefined }) {
  const elapsed = useElapsed(run.started)
  const step = [...run.steps].reverse().find((s) => s.status === 'running') ?? run.steps[run.steps.length - 1]
  return (
    <div className="sa-ai-run" aria-live="polite">
      <p className="sa-ai-status">
        <i className="sa-ai-dot" aria-hidden="true" />
        <b>Working</b><span className="num mute">{elapsed}</span>
        {step ? <span className="mute bf-ellipsis">{step.sub ? `${step.sub}: ` : ''}{step.label}</span> : null}
        <button type="button" className="btn btn-quiet btn-sm" disabled={!run.runId || run.stopping} onClick={() => stopRun(run.key)}>
          {run.stopping ? 'Stopping…' : 'Stop'}
        </button>
      </p>
      <details className="sa-ai-live" open><summary>Live activity</summary><Activity run={run} bot={bots?.find((b) => b.id === run.bot)} /></details>
    </div>
  )
}

export function AnalystCard({ a, bots }: { a: StockAnalysis; bots: Bot[] | undefined }) {
  const { runs } = useDesk() // re-renders on every run update
  const [, bump] = useState(0)
  const bot = bots?.find((b) => b.id === BOT)
  const key = liveRun(a.ticker)
  const run = key == null ? undefined : runs.find((r) => r.key === key)
  const saved = savedAnswer(a.ticker)
  const task = `Analyse ${a.symbol} (${a.name}) thoroughly: company and background, fundamentals, technicals, flow, ownership, `
    + 'corporate actions, sector and anything else that can change the plan. Run `python -m edgewise stock ' + a.ticker
    + '` first and cite it; do not re-derive its numbers.'
  const start = () => { if (bot) { startAnalyst(bot, a.ticker, task, a.as_of); bump((n) => n + 1) } }
  const runBtn = (label: string, primary: boolean) => (
    <button type="button" className={`btn btn-sm ${primary ? 'btn-primary' : 'btn-quiet'}`} disabled={!bot} onClick={start}
      title={bot ? `Starts a paid run now. ${FORECAST}` : 'The Research Analyst bot is not loaded'}>{label}</button>
  )

  // what to show: the live run while it works or failed, else the newest answer (this run's, or the saved one)
  const answer: Run | null = run?.status === 'done' && run.result ? run
    : saved && run?.status !== 'running' ? { key: 0, bot: BOT, botName: 'Research Analyst', task: saved.task, started: saved.finished, status: 'done', steps: [], result: saved.result, duration: saved.duration }
    : null
  const when = run?.status === 'done' ? 'just now' : saved ? new Date(saved.finished).toLocaleString([], { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' }) : ''
  return (
    <Section title="Research Analyst" aside="AI · your Claude plan">
      {run?.status === 'running' ? <Working run={run} bots={bots} />
        : run?.status === 'error' ? (
          <div className="sa-ai-run">
            <p role="alert" className="ts-err">{run.error}{run.hint ? ` ${run.hint}` : ''}</p>
            {runBtn('Try again', true)}
          </div>
        ) : null}
      {answer ? (
        <>
          <div className="sa-ai-meta">
            <span className="mute num">
              Answer from {when}{saved && !run ? ` · data of session ${longDate(saved.as_of)}` : ''}
              {answer.duration ? ` · took ${fmtDuration(answer.duration)}` : ''}
            </span>
            {saved && saved.as_of !== a.as_of && !run ? <Chip tone="warn">newer session since</Chip> : null}
            <span className="sa-ai-actions">
              {run?.status === 'done' && (
                <button type="button" className="btn btn-quiet btn-sm" onClick={() => { update({ report: run.key }); setState({ view: 'desk' }) }}>Open on the Desk</button>
              )}
              {run?.status !== 'running' && runBtn('Run again', false)}
            </span>
          </div>
          <div className="sa-ai-answer"><AnswerView run={answer} pack={false} fold /></div>
        </>
      ) : !run ? (
        <div className="sa-ai-empty">
          <p className="mute selectable">Several model calls, a few minutes, on your Claude plan. <Info label="What the run does">{FORECAST}</Info></p>
          {runBtn(`Run the Research Analyst on ${a.ticker}`, true)}
        </div>
      ) : null}
    </Section>
  )
}
