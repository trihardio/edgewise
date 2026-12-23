// The team as people standing in a row (Lineup): press one to ask them. And this session's answers (Answers).
import { PenLine } from 'lucide-react'
import type { CSSProperties } from 'react'
import type { Bot } from '../api'
import { Panel } from '../components/ui'
import { asksFor } from './asks'
import { fmtDuration, useElapsed, type Run } from './runs'
import { Sprite } from './Sprite'

// Pip first, for anyone who is not sure; then research, trading, checking your own work. A new bot goes last.
const ORDER = ['lemma', 'research', 'news', 'insider', 'world', 'pump-review', 'trade-planner', 'average-down', 'portfolio', 'strategy-lab', 'backtest']
export const rank = (id: string) => { const i = ORDER.indexOf(id); return i < 0 ? ORDER.length : i }
export const inOrder = (bots: Bot[]) => [...bots].sort((a, b) => rank(a.id) - rank(b.id))

function Working({ run }: { run: Run }) {
  return <span className="ln-busy"><i aria-hidden="true" /><span className="ln-word">Working</span> <span className="num">{useElapsed(run.started)}</span></span>
}

/** `small`: a strip of heads, while an answer needs the height. */
export function Lineup({ bots, picked, running, avatars, small, onPick }: {
  bots: Bot[]; picked: string | null; running: Run | undefined; avatars: Record<string, string>; small: boolean; onPick: (id: string) => void
}) {
  return (
    <nav className="panel ln" aria-label="The team" data-small={small || undefined} data-picked={picked !== null || undefined}>
      <ul style={{ '--n': bots.length } as CSSProperties}>
        {bots.map((b, i) => (
          <li key={b.id}>
            {/* each breathes at its own moment, so the row looks like people and not like a pattern */}
            <button type="button" className="ln-bot" aria-pressed={b.id === picked} title={b.role} onClick={() => onPick(b.id)} style={{ '--phase': `${-((i * 0.97) % 2.6)}s` } as CSSProperties}>
              <span className="ln-body"><Sprite id={b.id} scale={4} avatar={avatars[b.id]} /></span>
              <span className="ln-text">
                <b>{small ? b.name : b.name.replace(/-/g, '\u2011')}</b>{/* a hyphen that does not break: never "On-" over "chain" */}
                {running?.bot === b.id ? <Working run={running} /> : <small>{asksFor(b.id).what ?? b.role}</small>}
              </span>
            </button>
          </li>
        ))}
      </ul>
    </nav>
  )
}

export function Answers({ runs, shown, onShow, onNew }: { runs: Run[]; shown: number | undefined; onShow: (run: Run) => void; onNew: () => void }) {
  return (
    <Panel title="Your answers" className="an" note={<button type="button" className="desk-link" onClick={onNew}><PenLine size={13} strokeWidth={1.8} aria-hidden="true" />New question</button>}>
      <ul>
        {runs.map((r) => (
          <li key={r.key}>
            <button type="button" className="an-row" aria-current={r.key === shown || undefined} title={r.task} onClick={() => onShow(r)}>
              <b>{r.task}</b>
              <small>{r.botName}<span className="num">{r.status === 'running' ? <Working run={r} /> : r.status === 'error' ? 'No answer' : fmtDuration(r.duration ?? 0)}</span></small>
            </button>
          </li>
        ))}
      </ul>
      <p className="an-note">Answers stay here until you close or reload the app.</p>
    </Panel>
  )
}
