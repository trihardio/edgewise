// The report window for one bot run. It opens when the run starts (the team at work), then fills in with the answer:
// verdict and headline, stat tiles, the price chart with levels, comparisons, scores, checks, then the written answer.
import { Check, Copy, X } from 'lucide-react'
import { useEffect, useMemo, useState } from 'react'
import type { Bot } from '../api'
import { DeskMarkdown } from '../components/DeskMarkdown'
import { Activity, StepList } from './Activity'
import { ResearchPackView } from '../research/ResearchPack'
import { parseAnswer } from './answer'
import { BarChart, Checklist, LevelsChart, MetricTiles, ScoreCard, VerdictChip } from './ReportVisuals'
import { fmtDuration, useElapsed, type Run } from './runs'
import { Sprite } from './Sprite'
import './report.css'

function Elapsed({ since }: { since: number }) {
  return <span className="num">{useElapsed(since)}</span>
}

function CopyButton({ text }: { text: string }) {
  const [copied, setCopied] = useState(false)
  useEffect(() => {
    if (!copied) return
    const id = setTimeout(() => setCopied(false), 2000)
    return () => clearTimeout(id)
  }, [copied])
  return (
    <button type="button" className="btn btn-quiet btn-sm" onClick={() => navigator.clipboard.writeText(text).then(() => setCopied(true), () => {})}>
      {copied ? <Check size={14} strokeWidth={1.6} aria-hidden="true" /> : <Copy size={14} strokeWidth={1.6} aria-hidden="true" />}
      {copied ? 'Copied' : 'Copy answer'}
    </button>
  )
}

/** A finished run's answer: verdict and headline (unless the caller draws them), the research pack, tiles, charts and
 * checklist from the ```edgewise block, then the written answer as Markdown. The Desk report and the Strategy Tester
 * both draw answers with this, so a bot's answer reads the same everywhere. */
/** `pack: false` leaves the research pack out where the page already shows it (Brief → Stock analysis → Technical). */
export function AnswerView({ run, lead = true, pack = true }: { run: Run; lead?: boolean; pack?: boolean }) {
  const parsed = useMemo(() => (run.result ? parseAnswer(run.result) : null), [run.result])
  if (!parsed) return null
  const r = parsed.report
  // the research pack (numbers from code) leads a Research Analyst answer; older answers only named the chart symbol
  const packSymbol = r?.research?.symbol ?? (run.bot === 'research' ? r?.chart?.symbol : undefined)
  return (
    <>
      {lead && (r?.verdict || r?.headline) && (
        <section className="rep-lead">
          {r?.verdict && <VerdictChip verdict={r.verdict} tone={r.tone} />}
          {r?.headline && <p className="rep-headline selectable">{r.headline}</p>}
        </section>
      )}
      {pack && packSymbol && <ResearchPackView symbol={packSymbol} />}
      {r && r.metrics.length > 0 && <MetricTiles metrics={r.metrics} />}
      {r?.chart && <LevelsChart symbol={r.chart.symbol} tf={r.chart.tf} levels={r.chart.levels} />}
      {r && (r.bars.length > 0 || r.scores || r.checks.length > 0) && (
        <div className="rep-grid">
          {r.bars.map((b, i) => <BarChart key={i} bars={b} />)}
          {r.scores && <ScoreCard scores={r.scores} />}
          {r.checks.length > 0 && <Checklist checks={r.checks} />}
        </div>
      )}
      {parsed.problem && <p className="rep-problem mute" role="note">{parsed.problem} The written answer is below.</p>}
      {!r && !parsed.problem && <p className="rep-problem mute" role="note">This answer came without chart data, so only the written answer is shown.</p>}
      <section className="rep-text" aria-label="Written answer">
        <h3 className="label">Written answer</h3>
        {parsed.body ? <DeskMarkdown source={parsed.body} /> : <p className="mute">The bot returned an empty answer.</p>}
      </section>
    </>
  )
}

export function Report({ run, bot, avatar, onClose }: { run: Run; bot?: Bot; avatar?: string; onClose: () => void }) {
  const parsed = useMemo(() => (run.result ? parseAnswer(run.result) : null), [run.result])
  const r = parsed?.report

  return (
    <div className="rep-box">
      <header className="rep-head">
        <span className="rep-face"><Sprite id={run.bot} scale={1} avatar={avatar} /></span>
        <div className="rep-who">
          <h2>{run.botName}</h2>
          <p className="mute">
            {run.status === 'running' ? <>Working for <Elapsed since={run.started} /></>
              : run.status === 'done' ? <>Answered in <span className="num">{fmtDuration(run.duration ?? 0)}</span></>
              : 'Run failed'}
          </p>
        </div>
        {run.status === 'done' && run.result && <CopyButton text={run.result} />}
        <button type="button" className="tb-btn tb-icon" aria-label="Close report" onClick={onClose}><X size={18} strokeWidth={1.6} aria-hidden="true" /></button>
      </header>

      <div className="rep-scroll" aria-live="polite" aria-busy={run.status === 'running'}>
        <section className="rep-lead">
          <p className="rep-task selectable"><span className="label">Task</span>{run.task}</p>
          {r?.verdict && <VerdictChip verdict={r.verdict} tone={r.tone} />}
          {r?.headline && <p className="rep-headline selectable">{r.headline}</p>}
        </section>

        {run.status === 'running' && (
          <div className="rep-wait">
            <Activity run={run} bot={bot} avatar={avatar} />
            <p className="mute">You can close this window. The run keeps going and the report fills in here when the answer lands.</p>
          </div>
        )}

        {run.status === 'error' && (
          <div className="desk-error" role="alert">
            <p className="selectable">{run.error}</p>
            <p className="mute">{run.hint}</p>
            {run.steps.length > 0 && <details className="rep-steps"><summary>What the bot did before it stopped · {run.steps.length} steps</summary><StepList steps={run.steps} /></details>}
          </div>
        )}

        {run.status === 'done' && parsed && (
          <>
            <AnswerView run={run} lead={false} />
            {run.steps.length > 0 && <details className="rep-steps"><summary>What the bot did · {run.steps.length} step{run.steps.length === 1 ? '' : 's'}</summary><StepList steps={run.steps} /></details>}
          </>
        )}
      </div>
    </div>
  )
}
