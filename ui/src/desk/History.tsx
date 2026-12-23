// Every question sent to a bot, by day, from the files the backend keeps. Pressing one opens its answer again.
import { PenLine } from 'lucide-react'
import { useEffect, useMemo, useState } from 'react'
import { api, useQuery } from '../api'
import { Panel, Skeleton } from '../components/ui'
import { byDay, clock, rowsOf, search, type Row } from './asked'
import { fmtDuration, openSaved, useElapsed, type Run } from './runs'
import './history.css'

const FEW = 8 // a list this short needs no search box

function Working({ since }: { since: number }) {
  return <span className="ln-busy"><i aria-hidden="true" /><span className="ln-word">Working</span> <span className="num">{useElapsed(since)}</span></span>
}

function State({ row }: { row: Row }) {
  if (row.status === 'running') return <Working since={row.started} />
  if (row.status === 'done') return <span className="num">{fmtDuration(row.duration)}</span>
  return <span>{row.status === 'stopped' ? 'You stopped it' : row.status === 'cut' ? 'Cut off' : 'No answer'}</span>
}

export function History({ runs, shown, onShow, onOpened, onNew }: {
  runs: Run[]; shown: number | undefined; onShow: (run: Run) => void; onOpened: (key: number, bot: string) => void; onNew: () => void
}) {
  const [soon, setSoon] = useState(false)
  const saved = useQuery('bot-runs', api.botRuns, soon ? 5_000 : 60_000) // Pip and the other screens ask too, so it looks again by itself
  const [text, setText] = useState('')
  const states = runs.map((r) => `${r.runId}${r.status}`).join()
  useEffect(() => { if (states) saved.refresh() }, [states]) // eslint-disable-line react-hooks/exhaustive-deps -- a run began or ended
  const rows = useMemo(() => rowsOf(saved.data?.runs ?? [], runs), [saved.data, runs])
  const elsewhere = rows.some((r) => r.status === 'running' && !r.run)
  useEffect(() => setSoon(elsewhere), [elsewhere])
  const found = search(rows, text)
  const open = (r: Row) => {
    if (r.run) onShow(r.run)
    else if (r.saved) onOpened(openSaved(r.saved), r.bot)
  }
  return (
    <Panel title="Your questions" className="an" note={<button type="button" className="desk-link" onClick={onNew}><PenLine size={13} strokeWidth={1.8} aria-hidden="true" />New question</button>}>
      {rows.length > FEW && <input className="hq-find" type="search" placeholder="Find a question" aria-label="Find a question" value={text} onChange={(e) => setText(e.target.value)} />}
      {saved.error && <p className="an-note" role="alert">The older questions did not load. <button type="button" className="desk-link" onClick={saved.refresh}>Try again</button></p>}
      {!rows.length && !saved.error && (saved.data
        ? <p className="an-note">Nothing asked yet. Your questions and their answers stay here, also after you close the app.</p>
        : <div className="hq-wait" aria-busy="true"><Skeleton h={30} /><Skeleton h={30} /><Skeleton h={30} /></div>)}
      {rows.length > 0 && !found.length && <p className="an-note">No question has these words.</p>}
      {found.length > 0 && (
        <div className="hq-list">
          {byDay(found, Date.now()).map((d) => (
            <section key={d.day} aria-label={d.day}>
              <h3>{d.day}</h3>
              <ul>
                {d.rows.map((r) => {
                  const key = r.run?.key ?? Math.round(r.started)
                  const away = r.status === 'running' && !r.run
                  return (
                    <li key={r.id}>
                      <button type="button" className="an-row" aria-current={key === shown || undefined} disabled={away}
                        title={away ? 'Not finished yet. It opens here once it is.' : r.question} onClick={() => open(r)}>
                        <b>{r.question}</b>
                        <small><span><span className="num">{clock(r.started)}</span> {r.botName}</span><State row={r} /></small>
                      </button>
                    </li>
                  )
                })}
              </ul>
            </section>
          ))}
        </div>
      )}
    </Panel>
  )
}
