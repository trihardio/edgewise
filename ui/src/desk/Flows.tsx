// Under the Desk stage: every bot with its own steps and subagents, then every workflow as its list of steps.
// Read-only; the Workflow map has the canvas and the editor. Data: /api/bots (all bots) and /api/workflows.
import { api, useQuery, type Bot, type FlowStep } from '../api'
import { Notice, Skeleton } from '../components/ui'
import './flows.css'

/** A step's target as a name: "news" is a bot, "research.technicals" its subagent, "self" the bot, anything else the bot's own subagent. */
function who(ref: string, bots: Bot[], own?: Bot) {
  if (ref === 'self') return own ? `${own.name} itself` : 'itself'
  if (own?.subagents.some((s) => s.name === ref)) return ref
  const [id, sub] = ref.split('.')
  const bot = bots.find((b) => b.id === id)
  if (!bot) return ref
  return sub ? `${bot.name} · ${sub}` : bot.name
}

function Steps({ steps, bots, own }: { steps: FlowStep[]; bots: Bot[]; own?: Bot }) {
  return (
    <ol className="fl-steps">
      {steps.map((s, i) => {
        const why = [s.when && `when ${s.when}`, s.note].filter(Boolean).join(' · ')
        return (
          <li key={`${s.id}:${i}`} className="fl-step">
            <span className="fl-n num">{i + 1}</span>
            <span className="fl-id">{s.id}</span>
            <span className="fl-run">
              {s.gate
                ? <span className="fl-gate">Gate: {s.gate}{s.on_fail ? `. If it fails, go back to ${s.on_fail}.` : '. If it fails, stop.'}</span>
                : s.run.map((r) => <span key={r} className="fl-chip">{who(r, bots, own)}</span>)}
              {s.parallel && <small className="mute">at the same time</small>}
            </span>
            {why && <small className="fl-why mute">{why}</small>}
          </li>
        )
      })}
    </ol>
  )
}

export function Flows({ bots, onPick }: { bots: Bot[]; onPick: (id: string) => void }) {
  const flows = useQuery('workflows', api.workflows)
  return (
    <section className="fl" id="desk-flows" aria-label="Bots and workflows">
      <h2 className="fl-h">Bots</h2>
      <div className="fl-grid">
        {bots.map((b) => (
          <article key={b.id} className="fl-card">
            <header>
              <button type="button" className="fl-name" onClick={() => onPick(b.id)} title="Open this bot's task box">{b.name}</button>
              <span className="fl-model mute">{b.model}</span>
            </header>
            <p className="fl-role mute">{b.role}</p>
            {b.steps.length > 0
              ? <Steps steps={b.steps} bots={bots} own={b} />
              : <p className="fl-none mute">No fixed steps: it works on the task directly.</p>}
            {b.subagents.length > 0 && (
              <p className="fl-subs"><span className="mute">Subagents</span>{b.subagents.map((s) => <span key={s.name} className="fl-chip" title={s.description}>{s.name}</span>)}</p>
            )}
          </article>
        ))}
      </div>

      <h2 className="fl-h">Workflows</h2>
      {flows.error && !flows.data
        ? <Notice title="The workflows did not load" action={<button type="button" className="btn btn-quiet btn-sm" onClick={flows.refresh}>Try again</button>}>{flows.error.message}</Notice>
        : !flows.data
          ? <Skeleton h={80} />
          : (
            <div className="fl-grid">
              {flows.data.workflows.map((w) => (
                <article key={w.id} className="fl-card">
                  <header><b className="fl-name">{w.name}</b><span className="fl-model mute">{w.trigger}</span></header>
                  <p className="fl-role mute">{w.description}</p>
                  <Steps steps={w.steps} bots={bots} />
                </article>
              ))}
            </div>
          )}
    </section>
  )
}
