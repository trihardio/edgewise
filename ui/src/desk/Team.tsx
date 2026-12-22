// The Desk's left column: a way back to the first page, every bot by its face with one line on its job, and under them the
// answers of this session.
import { PenLine } from 'lucide-react'
import type { Bot } from '../api'
import { Panel } from '../components/ui'
import { asksFor } from './asks'
import { fmtDuration, useElapsed, type Run } from './runs'
import { Face } from './Sprite'

// Theo first, for anyone who is not sure; then research, trading, checking your own work. A new bot goes last.
const ORDER = ['lemma', 'research', 'news', 'insider', 'world', 'pump-review', 'trade-planner', 'average-down', 'portfolio', 'strategy-lab', 'backtest']
const rank = (id: string) => { const i = ORDER.indexOf(id); return i < 0 ? ORDER.length : i }
export const inOrder = (bots: Bot[]) => [...bots].sort((a, b) => rank(a.id) - rank(b.id))

function Working({ run }: { run: Run }) {
  return <><i className="tm-dot" aria-hidden="true" />Working <span className="num">{useElapsed(run.started)}</span></>
}

export function Team({ bots, picked, runs, shown, avatars, onPick, onShow, onNew }: {
  bots: Bot[]; picked: string | null; runs: Run[]; shown: number | undefined; avatars: Record<string, string>
  onPick: (id: string) => void; onShow: (run: Run) => void; onNew: () => void
}) {
  const running = runs.find((r) => r.status === 'running')
  return (
    <div className="tm">
      <Panel title="The team" className="tm-bots" plain="Each one is good at one job. Pick who to ask.">
        <ul>
          {bots.map((b) => (
            <li key={b.id}>
              <button type="button" className="tm-row" aria-pressed={b.id === picked} title={b.role} onClick={() => onPick(b.id)}>
                <Face id={b.id} avatar={avatars[b.id]} />
                <span>
                  <b>{b.name}</b>
                  <small>{running?.bot === b.id ? <Working run={running} /> : asksFor(b.id).what ?? b.role}</small>
                </span>
              </button>
            </li>
          ))}
        </ul>
      </Panel>
      <Panel title="Your answers" className="tm-past" note={runs.length > 0 && <button type="button" className="tm-new" onClick={onNew}><PenLine size={13} strokeWidth={1.8} aria-hidden="true" />New question</button>}>
        {runs.length === 0 ? <p className="tm-none">Answers land here and stay until you close or reload the app.</p> : (
          <ul>
            {runs.map((r) => (
              <li key={r.key}>
                <button type="button" className="tm-ans" aria-current={r.key === shown || undefined} title={r.task} onClick={() => onShow(r)}>
                  <b>{r.task}</b>
                  <small>{r.botName}<span className="num">{r.status === 'running' ? <Working run={r} /> : r.status === 'error' ? 'No answer' : fmtDuration(r.duration ?? 0)}</span></small>
                </button>
              </li>
            ))}
          </ul>
        )}
      </Panel>
    </div>
  )
}
