// One bot run as a conversation (RunView): the question, what the bot is doing now, then the answer: verdict and headline,
// the figures, the price chart, the case for and against, then the rest folded by section. The Desk shows it in its main
// panel and the report window (Report) shows the same thing larger; the window opens when a run starts and fills in.
import { Check, Copy, X } from 'lucide-react'
import { useEffect, useMemo, useState, type ReactNode } from 'react'
import type { Bot } from '../api'
import { DeskMarkdown, FoldedMarkdown } from '../components/DeskMarkdown'
import { Activity, Behind } from './Activity'
import { ResearchPackView } from '../research/ResearchPack'
import { parseAnswer, sayVerdict } from './answer'
import { BarChart, CaseCard, Checklist, GradeCard, LevelsChart, MetricTiles, ScoreCard, Timeline, ValuationChart, VerdictChip } from './ReportVisuals'
import { fmtDuration, useElapsed, type Run } from './runs'
import { Face } from './Sprite'
import './report.css'

function Elapsed({ since }: { since: number }) {
  return <span className="num">{useElapsed(since)}</span>
}

export function CopyButton({ text }: { text: string }) {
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

/** Detail under the answer, closed until asked for; `gist` says what is inside. */
function Fold({ title, gist, children }: { title: string; gist?: ReactNode; children: ReactNode }) {
  return <details className="ans-fold"><summary><b>{title}</b>{gist && <span>{gist}</span>}</summary><div className="rep-grid">{children}</div></details>
}

/** A finished run's answer: verdict and headline (unless the caller draws them), tiles, the research pack, the chart and
 * both cases from the ```lemma block, then comparisons, scores, dates and the written answer in folds. The Desk, Pip
 * and the Strategy Tester all draw answers with this, so a bot's answer reads the same everywhere. */
/** `pack: false` leaves the research pack out where the page already shows it (Brief → Stock analysis → Technical).
 * `fold` closes the written answer under its graphics (Brief → Stock analysis: "way too much text", 2026-12-04). */
export function AnswerView({ run, lead = true, pack = true, fold = false }: { run: Run; lead?: boolean; pack?: boolean; fold?: boolean }) {
  const parsed = useMemo(() => (run.result ? parseAnswer(run.result) : null), [run.result])
  if (!parsed) return null
  const r = parsed.report
  const empty = <p className="mute">The bot returned an empty answer.</p>
  // the research pack (numbers from code) goes with a Research Analyst answer; older answers only named the chart symbol
  const packSymbol = r?.research?.symbol ?? (run.bot === 'research' ? r?.chart?.symbol : undefined)
  const passed = r?.checks.filter((c) => c.pass).length ?? 0
  return (
    <div className="ans">
      {lead && (r?.verdict || r?.headline) && (
        <section className="rep-lead">
          {r?.verdict && <VerdictChip verdict={sayVerdict(r.verdict)} tone={r.tone} />}
          {r?.headline && <p className="rep-headline selectable">{r.headline}</p>}
        </section>
      )}
      {r && r.metrics.length > 0 && <MetricTiles metrics={r.metrics} />}
      {pack && packSymbol && <ResearchPackView symbol={packSymbol} />}
      {r?.chart && <LevelsChart symbol={r.chart.symbol} tf={r.chart.tf} levels={r.chart.levels} />}
      {r?.cases && <CaseCard cases={r.cases} />}
      {r?.valuation && <ValuationChart v={r.valuation} />}
      {r && (r.bars.length > 0 || r.grades || r.scores || r.checks.length > 0 || r.timeline) && (
        <div className="ans-folds">
          {r.bars.length > 0 && <Fold title="Comparisons" gist={r.bars.map((b) => b.title).join(', ')}>{r.bars.map((b, i) => <BarChart key={i} bars={b} />)}</Fold>}
          {r.grades && <Fold title="Part by part" gist={r.grades.map((g) => g.label).join(', ')}><GradeCard grades={r.grades} /></Fold>}
          {(r.scores || r.checks.length > 0) && (
            <Fold title={r.scores ? 'Score and checks' : 'Checks'} gist={r.checks.length > 0 ? `${passed} of ${r.checks.length} passed` : r.scores?.title}>
              {r.scores && <ScoreCard scores={r.scores} />}
              {r.checks.length > 0 && <Checklist checks={r.checks} />}
            </Fold>
          )}
          {r.timeline && <Fold title="Dates to know" gist={`${r.timeline.length} date${r.timeline.length === 1 ? '' : 's'}`}><Timeline items={r.timeline} /></Fold>}
        </div>
      )}
      {parsed.problem && <p className="rep-problem mute" role="note">{parsed.problem} The written answer is below.</p>}
      {!r && !parsed.problem && <p className="rep-problem mute" role="note">This answer came without figures, so only the written answer is shown.</p>}
      {fold ? (
        <details className="rep-card sa-more">
          <summary>Written answer <span className="mute num">{parsed.body.split(/\s+/).filter(Boolean).length} words</span></summary>
          <section className="rep-text" aria-label="Written answer">{parsed.body ? <DeskMarkdown source={parsed.body} /> : empty}</section>
        </details>
      ) : (
        <section className="rep-text" aria-label="Written answer">
          {parsed.body ? <FoldedMarkdown source={parsed.body} open={!r} /> : empty}
        </section>
      )}
    </div>
  )
}

/** One line on where a run stands, for the head of the conversation and of the report window. */
export function RunState({ run }: { run: Run }) {
  if (run.status === 'running') return <>Working for <Elapsed since={run.started} /></>
  if (run.status === 'done') return <>Answered in <span className="num">{fmtDuration(run.duration ?? 0)}</span></>
  const why = run.error ?? ''
  return <>{why.startsWith('You stopped') ? 'You stopped it' : why.startsWith('The app was closed') ? 'Cut off before it answered' : 'No answer: the run failed'}</>
}

/** The question, then the work while it runs, then the answer (or what went wrong), and how it got there in a fold. */
export function RunView({ run, bot, here }: { run: Run; bot?: Bot; here?: boolean }) {
  return (
    <>
      <p className="run-q selectable"><span className="sr-only">Your question: </span>{run.task}</p>
      {run.status === 'running' && <Activity run={run} bot={bot} here={here} />}
      {run.status === 'error' && (
        <div className="desk-error" role="alert">
          <p className="selectable">{run.error}</p>
          {run.hint && <p className="mute">{run.hint}</p>}
        </div>
      )}
      {run.status === 'done' && <div className="arrive-fade"><AnswerView run={run} /></div>}
      {run.status !== 'running' && run.steps.length > 0 && <Behind run={run} bot={bot} />}
    </>
  )
}

export function Report({ run, bot, avatar, onClose }: { run: Run; bot?: Bot; avatar?: string; onClose: () => void }) {
  return (
    <div className="rep-box">
      <header className="rep-head">
        <Face id={run.bot} avatar={avatar} />
        <div className="rep-who">
          <h2>{run.botName}</h2>
          <p className="mute"><RunState run={run} /></p>
        </div>
        {run.status === 'done' && run.result && <CopyButton text={run.result} />}
        <button type="button" className="tb-btn tb-icon" aria-label="Close report" onClick={onClose}><X size={18} strokeWidth={1.6} aria-hidden="true" /></button>
      </header>
      <div className="rep-scroll" aria-busy={run.status === 'running'}>
        <RunView run={run} bot={bot} />
        {run.status === 'running' && <p className="mute rep-close">You can close this window. The bot keeps working and its answer waits on the Desk.</p>}
      </div>
    </div>
  )
}
