// The Strategy Tester's right column, "Strategy" tab: the picked strategy in order of what has to happen, each step
// opening its concept card (sketch, what it is, a real chart where the same detector fired). Content comes from the
// strategy file's `explain:` list and config/concepts.yaml (GET /api/strategies/explain); no AI, no network at runtime.
import { useState } from 'react'
import { api, useQuery, type Concept, type ExplainRole, type ExplainStep } from '../api'
import { BriefChart } from '../brief/BriefChart'
import { inline } from '../components/DeskMarkdown'
import { Notice, Skeleton, usePresence } from '../components/ui'
import { ConceptSketch } from './ConceptSketch'

const NONE: (number | null)[] = [] // stable, so the chart is not rebuilt on every render
const ROLE: Record<ExplainRole, string> = { rule: 'Must happen', filter: 'Filter', confluence: 'Adds score', entry: 'Entry', exit: 'Exit' }

export function StrategyExplain({ spec }: { spec: string | undefined }) {
  const q = useQuery(spec ? 'explain:' + spec : null, () => api.strategyExplain(spec!))
  const x = q.data
  if (!spec) return <p className="side-note mute">Pick a strategy to see how it works.</p>
  if (!x && q.error) return <Notice title="The explanation did not load" action={<button type="button" className="btn btn-quiet btn-sm" onClick={q.refresh}>Try again</button>}>{q.error.message}</Notice>
  if (!x) return <div className="tests-skel"><Skeleton h={18} /><Skeleton h={60} /><Skeleton h={34} /><Skeleton h={34} /></div>

  const first = new Map<string, number>() // a concept used twice gets its card once
  x.steps.forEach((s, i) => { if (s.concept && x.concepts[s.concept] && !first.has(s.concept)) first.set(s.concept, i) })
  return (
    <>
      <section className="sx-head">
        <b className="sx-name">{x.name}</b>
        {x.summary && <p className="side-note">{x.summary}</p>}
        {!x.written && <p className="side-note mute">No step-by-step written for this file yet. These are the ideas its rules use.</p>}
      </section>
      <ol className="sx-steps" aria-label="What has to happen">
        {x.steps.map((s, i) => {
          const c = s.concept ? x.concepts[s.concept] : undefined
          const at = s.concept ? first.get(s.concept) : undefined
          return (
            <li key={i} className="sx-step">
              {c && at === i
                ? <Card n={i + 1} step={s} c={c} />
                : <Head n={i + 1} step={s} name={c?.name} also={at !== undefined && at !== i ? at + 1 : undefined} />}
            </li>
          )
        })}
      </ol>
    </>
  )
}

function Head({ n, step, name, also }: { n: number; step: ExplainStep; name?: string; also?: number }) {
  return (
    <span className="sx-sum">
      <span className="sx-n num" aria-hidden="true">{n}</span>
      <span className="sx-what">
        <span className="sx-title"><b>{name ?? ROLE[step.role]}</b>{name && <span className="sx-role" data-role={step.role}>{ROLE[step.role]}</span>}</span>
        {step.text && <span className="sx-text clamp-3" title={String(step.text).replace(/[*`]/g, '')}>{inline(String(step.text))}</span>}
        {also && <span className="sx-text mute">Explained in step {also}.</span>}
      </span>
    </span>
  )
}

function Card({ n, step, c }: { n: number; step: ExplainStep; c: Concept }) {
  const [open, setOpen] = useState(false)
  const shown = usePresence(open, 180) // the body stays mounted while the card folds shut (--dur-pop)
  const ex = c.example
  return (
    <details className="sx-card" onToggle={(e) => setOpen(e.currentTarget.open)}>
      <summary><Head n={n} step={step} name={c.name} /></summary>
      {shown && ( // the chart mounts only when the card opens and leaves after it has shut: a closed card costs nothing
        <div className="sx-body">
          <ConceptSketch sketch={c.sketch} name={c.name} />
          <h3 className="label sx-h">What it is</h3>
          <p className="sx-p">{inline(String(c.brief))}</p>
          <h3 className="label sx-h">Real example</h3>
          {ex ? (
            <>
              <BriefChart candles={ex.candles} ma20={ex.lines[0] ?? NONE} ma50={ex.lines[1] ?? NONE} shapes={ex.shapes} tick={null}
                symbol={ex.symbol} height={200} rightBars={4} timeVisible={!/[dw]$/.test(ex.tf)}
                label={`${c.name} on ${ex.symbol} ${ex.tf}: ${ex.caption}`} />
              {ex.line_names.length > 0 && (
                <p className="sx-lines">{ex.line_names.map((l, i) => <span key={l} data-line={i}>{l}</span>)}</p>
              )}
              <p className="sx-p mute">{ex.caption}</p>
            </>
          ) : <p className="sx-p mute">No real example saved yet (make concepts).</p>}
          {c.note && <p className="sx-p mute">Long version: vault, Concepts/{c.note}</p>}
        </div>
      )}
    </details>
  )
}
