// Desk, "How they work": every bot with its own steps and helpers, then every workflow as its list of steps.
// Read-only; the Workflow map has the canvas and the editor. Data: /api/bots (all bots) and /api/workflows.
import { api, useQuery, type Bot, type FlowStep } from '../api'
import { Notice, Skeleton } from '../components/ui'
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
  return sub ? `${bot.name}'s ${sub.replace(/-/g, ' ')} helper` : bot.name
}

/** The four checks in workflows/*.yaml as words. A new or edited check shows its own text until it is added here. */
const GATE: Record<string, string> = {
  "decide.move != 'add' or (decide.checks_ok and portfolio-fit.ok)": 'the answer is not to add, or the checks pass and it fits the portfolio',
  'plan.score >= risk.trade_plan.min_confluence_score and portfolio-fit.ok': 'the plan reaches the minimum score in the risk settings and fits the portfolio',
  "validate.verdict == 'forward-test'": 'the strategy passed its tests and can go on to paper trading',
  'challenge.unsourced_claims == [] and challenge.leans_as_forecast == []': 'every claim has a source and no opinion is written as a forecast',
}

/** Who does a step. A bot's own helpers share one phrase: "Its peers and sentiment helpers, at the same time". */
function doers(s: FlowStep, bots: Bot[], own?: Bot) {
  const mine = s.run.filter((r) => own?.subagents.some((h) => h.name === r))
  const helpers = mine.length ? [`its ${list.format(mine.map(helper))} helper${mine.length > 1 ? 's' : ''}`] : []
  return cap(list.format([...s.run.filter((r) => !mine.includes(r)).map((r) => who(r, bots, own)), ...helpers])) + (s.parallel ? ', at the same time' : '')
}

const list = new Intl.ListFormat('en', { type: 'conjunction' })
const cap = (s: string) => s.charAt(0).toUpperCase() + s.slice(1)
const helper = (name: string) => name.replace(/[-_.]/g, ' ').replace(/\b(idx|sec)\b/g, (m) => m.toUpperCase())
const words = (id: string) => cap(id.replace(/[-_]/g, ' ')).replace(/^(us|idx)\b/i, (m) => m.toUpperCase())

function Steps({ steps, bots, own }: { steps: FlowStep[]; bots: Bot[]; own?: Bot }) {
  return (
    <ol className="fl-steps">
      {steps.map((s, i) => {
        return (
          <li key={`${s.id}:${i}`} className="fl-step">
            <span className="fl-n num">{i + 1}</span>
            <span className="fl-id">{words(s.id)}</span>
            <span className="fl-run">
              {s.gate
                ? <>Goes on only if {GATE[s.gate] ?? s.gate}{s.on_fail ? `. If not, back to “${words(s.on_fail)}”.` : '. If not, it stops.'}</>
                : doers(s, bots, own)}
            </span>
            {s.when && <small className="fl-why mute">{onlyWhen(s.when)}</small>}
          </li>
        )
      })}
    </ol>
  )
}

/** The instruction behind each step, as it stands in the YAML. It is written for the bot, so it waits in the fold. */
const Notes = ({ steps }: { steps: FlowStep[] }) => {
  const noted = steps.filter((s) => s.note)
  return noted.length > 0 && <dl>{noted.map((s) => <div key={s.id}><dt>{words(s.id)}</dt><dd>{s.note!.replace(/`/g, '')}</dd></div>)}</dl>
}

export function Flows({ bots, onPick }: { bots: Bot[]; onPick: (id: string) => void }) {
  const flows = useQuery('workflows', api.workflows)
  return (
    <section className="fl page-body" aria-label="How the bots work">
      <h2 className="fl-h">The bots</h2>
      <p className="plain">Each bot follows the same steps every time you ask. Most hand parts of the work to helpers, then check and write the answer themselves.</p>
      <div className="fl-grid">
        {inOrder(bots).map((b) => (
          <article key={b.id} className="panel fl-card">
            <header>
              <Face id={b.id} />
              <div><h3 className="fl-name">{b.name}</h3><p className="fl-model mute">Runs on Claude {b.model.charAt(0).toUpperCase() + b.model.slice(1)}</p></div>
            </header>
            <p className="fl-role mute">{asksFor(b.id).what ?? b.role}</p>
            {b.steps.length > 0
              ? <Steps steps={b.steps} bots={bots} own={b} />
              : <p className="fl-none mute">No fixed steps: it works on the question directly.</p>}
            <div className="fl-foot">
              <details className="more">
                <summary>{b.subagents.length ? `In full, and its ${b.subagents.length} helper${b.subagents.length === 1 ? '' : 's'}` : 'In full'}</summary>
                <div className="more-body">
                  <p>{b.role}</p>
                  <Notes steps={b.steps} />
                  {b.subagents.length > 0 && <dl>{b.subagents.map((s) => <div key={s.name}><dt>{helper(s.name)}</dt><dd>{s.description}</dd></div>)}</dl>}
                </div>
              </details>
              {/* the Screener bot answers on its own screen, so there is no box for it here */}
              <button type="button" className="btn btn-quiet btn-sm" onClick={() => onPick(b.id)}>{b.id === 'screener' ? 'Open the Screener' : 'Ask it'}</button>
            </div>
          </article>
        ))}
      </div>

      <h2 className="fl-h">The workflows</h2>
      <p className="plain">A workflow is a fixed chain: one bot's answer goes to the next, with checks on the way.</p>
      {flows.error && !flows.data
        ? <Notice title="The workflows did not load" action={<button type="button" className="btn btn-quiet btn-sm" onClick={flows.refresh}>Try again</button>}>{flows.error.message}</Notice>
        : !flows.data
          ? <div className="fl-grid" aria-busy="true">{[0, 1, 2].map((i) => <div key={i} className="panel fl-card"><Skeleton w="50%" h={18} /><Skeleton h={90} /></div>)}</div>
          : (
            <div className="fl-grid">
              {flows.data.workflows.map((w) => (
                <article key={w.id} className="panel fl-card">
                  <header><div><h3 className="fl-name">{w.name}</h3><p className="fl-model mute">{w.trigger}</p></div></header>
                  <p className="fl-role mute">{w.description}</p>
                  <Steps steps={w.steps} bots={bots} />
                  {w.steps.some((s) => s.note) && <details className="more fl-foot"><summary>In full</summary><div className="more-body"><Notes steps={w.steps} /></div></details>}
                </article>
              ))}
            </div>
          )}
    </section>
  )
}
