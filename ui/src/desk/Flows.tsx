// Desk, "How they work": one line per bot and per workflow, its steps from left to right (Track, also on a bot's own page).
// Read-only; the Workflow map has the canvas and the editor. Data: /api/bots (all bots) and /api/workflows.
import { api, useQuery, type Bot, type FlowStep } from '../api'
import { useState, type ReactNode } from 'react'
import { Collapse, Notice, Panel, Skeleton } from '../components/ui'
import { asksFor, onlyWhen } from './asks'
import { Face } from './Sprite'
import { inOrder } from './Team'
import './flows.css'

/** A step's target as a name: "news" is a bot, "research.technicals" its subagent, "self" the bot, anything else the bot's own subagent. */
function who(ref: string, bots: Bot[], own?: Bot) {
  if (ref === 'self') return own ? `${own.name} itself` : 'itself'
  const [id, sub] = ref.split('.')
  const bot = bots.find((b) => b.id === id)
  if (!bot) return ref
  return sub ? `${bot.name}'s ${helper(sub)} helper` : bot.name
}

/** The four checks in workflows/*.yaml as words. A new or edited check shows its own text until it is added here. */
const GATE: Record<string, string> = {
  "decide.move != 'add' or (decide.checks_ok and portfolio-fit.ok)": 'the answer is not to add, or the checks pass and it fits the portfolio',
  'plan.score >= risk.trade_plan.min_confluence_score and portfolio-fit.ok': 'the plan reaches the minimum score in the risk settings and fits the portfolio',
  "validate.verdict == 'forward-test'": 'the strategy passed its tests and can go on to paper trading',
  'challenge.unsourced_claims == [] and challenge.leans_as_forecast == []': 'every claim has a source and no opinion is written as a forecast',
}

/** Who does a step, by name. Its own helpers go by their job alone: "Peers and sentiment". */
const doers = (s: FlowStep, bots: Bot[], own?: Bot) =>
  cap(list.format(s.run.map((r) => (own?.subagents.some((h) => h.name === r) ? helper(r) : r === 'self' && own ? 'itself' : who(r, bots, own)))))

const list = new Intl.ListFormat('en', { type: 'conjunction' })
const cap = (s: string) => s.charAt(0).toUpperCase() + s.slice(1)
const helper = (name: string) => name.replace(/[-_.]/g, ' ').replace(/\b(idx|sec)\b/g, (m) => m.toUpperCase())
const words = (id: string) => cap(id.replace(/[-_]/g, ' ')).replace(/^(us|idx)\b/i, (m) => m.toUpperCase())

/** What the marks on a track mean. */
export const TrackKey = () => <span className="tk-key"><i className="tk-self" />the bot itself<i />a helper or another bot<i className="tk-gate" />a check</span>

/** The steps on one line, left to right. Each step has a mark for everyone who works on it, so work done at once shows. */
export function Track({ steps, bots, own }: { steps: FlowStep[]; bots: Bot[]; own?: Bot }) {
  return (
    <ol className="tk">
      {steps.map((s, i) => (
        <li key={`${s.id}:${i}`}>
          <span className="tk-marks" aria-hidden="true">{s.gate ? <i className="tk-gate" /> : s.run.map((r) => <i key={r} className={r === 'self' ? 'tk-self' : undefined} />)}</span>
          <b>{words(s.id)}</b>
          <span>{s.gate
            ? <>Goes on only if {GATE[s.gate] ?? s.gate}{s.on_fail ? `. If not, back to “${words(s.on_fail)}”.` : '. If not, it stops.'}</>
            : doers(s, bots, own)}</span>
          {(s.when || s.parallel) && <small>{[s.parallel && 'At the same time.', s.when && onlyWhen(s.when)].filter(Boolean).join(' ')}</small>}
        </li>
      ))}
    </ol>
  )
}

export const HelperList = ({ bot }: { bot: Bot }) => (
  <dl className="tk-list">{bot.subagents.map((s) => <div key={s.name}><dt>{cap(helper(s.name))}</dt><dd>{s.description}</dd></div>)}</dl>
)

/** The instruction behind each step, as it stands in the YAML. It is written for the bot, so it waits in the fold. */
const Notes = ({ steps }: { steps: FlowStep[] }) => {
  const noted = steps.filter((s) => s.note)
  return noted.length > 0 && <dl className="tk-list">{noted.map((s) => <div key={s.id}><dt>{words(s.id)}</dt><dd>{s.note!.replace(/`/g, '')}</dd></div>)}</dl>
}

/** One bot or workflow: who, its track, what you can do. `full` opens under it. */
function Row({ face, name, sub, say, full, action, children }: { face?: string; name: string; sub: string; say: string; full?: ReactNode; action?: ReactNode; children: ReactNode }) {
  const [open, setOpen] = useState(false)
  return (
    <article className="fl-row">
      <header>
        {face && <Face id={face} />}
        <div><h3>{name}</h3><small>{sub}</small></div>
      </header>
      <div className="fl-mid"><p>{say}</p>{children}</div>
      <div className="fl-act">
        {action}
        {full && <button type="button" className="desk-link" aria-expanded={open} onClick={() => setOpen(!open)}>{open ? 'Show less' : 'In full'}</button>}
      </div>
      {full && <Collapse open={open} className="fl-full">{full}</Collapse>}
    </article>
  )
}

export function Flows({ bots, onPick }: { bots: Bot[]; onPick: (id: string) => void }) {
  const flows = useQuery('workflows', api.workflows)
  return (
    <section className="fl page-body" aria-label="How the bots work">
      <Panel title="The bots" note={<TrackKey />} plain="Each bot follows the same steps every time you ask, from left to right. Most hand parts of the work to helpers, then check and write the answer themselves.">
        {inOrder(bots).map((b) => (
          <Row key={b.id} face={b.id} name={b.name} sub={`Runs on Claude ${b.model}`} say={asksFor(b.id).what ?? b.role}
            full={<><p>{b.role}</p><Notes steps={b.steps} />{b.subagents.length > 0 && <><h4>{b.subagents.length === 1 ? 'Its helper' : `Its ${b.subagents.length} helpers`}</h4><HelperList bot={b} /></>}</>}
            // the Screener bot answers on its own screen, so there is no box for it here
            action={<button type="button" className="btn btn-quiet btn-sm" onClick={() => onPick(b.id)}>{b.id === 'screener' ? 'Open the Screener' : 'Ask it'}</button>}>
            {b.steps.length > 0 ? <Track steps={b.steps} bots={bots} own={b} /> : <p className="mute">No fixed steps: it works on the question directly.</p>}
          </Row>
        ))}
      </Panel>
      <Panel title="The workflows" plain="A workflow is a fixed chain: one bot's answer goes to the next, with checks on the way.">
        {flows.error && !flows.data
          ? <Notice title="The workflows did not load" action={<button type="button" className="btn btn-quiet btn-sm" onClick={flows.refresh}>Try again</button>}>{flows.error.message}</Notice>
          : !flows.data
            ? <div className="desk-wait" aria-busy="true">{[0, 1, 2].map((i) => <Skeleton key={i} h={72} />)}</div>
            : flows.data.workflows.map((w) => (
              <Row key={w.id} name={w.name} sub={w.trigger} say={w.description} full={w.steps.some((s) => s.note) && <Notes steps={w.steps} />}>
                <Track steps={w.steps} bots={bots} />
              </Row>
            ))}
      </Panel>
    </section>
  )
}
