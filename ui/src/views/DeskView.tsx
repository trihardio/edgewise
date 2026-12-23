// Desk: ask the team of bots. The team and this session's answers on the left, the conversation on the right: a question to
// start from, then the bot at work, then its answer. Two more tabs show how each bot works and the map of how they connect.
import { ArrowUpRight, CornerDownRight, PenLine, RotateCcw } from 'lucide-react'
import { useEffect, useRef, useState } from 'react'
import { api, useQuery, type Bot, type Meta } from '../api'
import { Notice, PageBar, Skeleton, Stat } from '../components/ui'
import { Dialog } from '../chart/Dialog'
import { parseAnswer } from '../desk/answer'
import { Composer, BotPage, framesOf, StartPage, type Target } from '../desk/Ask'
import { asksFor, fillAsk, followUp, type Ask } from '../desk/asks'
import { Flows } from '../desk/Flows'
import { MapView } from '../desk/MapView'
import { CopyButton, Report, RunState, RunView } from '../desk/Report'
import { startRun, update, useDesk, type Run } from '../desk/runs'
import { Face } from '../desk/Sprite'
import { inOrder, Team } from '../desk/Team'
import { parseBlocks } from '../lib/markdown'
import { getState, setState } from '../lib/store'
import '../desk/map.css'
import '../desk/report.css'
import './desk.css'

const GUIDE = 'lemma' // Pip answers when nobody is picked
const TABS = { ask: 'Ask', flows: 'How they work', map: 'Workflow map' } as const
type Tab = keyof typeof TABS

/** What the answer concluded, in one line, for a follow-up. */
function conclusion(run: Run): string {
  const p = parseAnswer(run.result ?? '')
  return p.report?.headline ?? parseBlocks(p.body).find((b) => b.kind === 'p')?.text ?? ''
}

export default function DeskView({ meta }: { meta: Meta }) {
  const bots = useQuery('bots', api.bots)
  const map = useQuery('agent-map', api.agentMap) // ~210 KB: fetched once per visit; also supplies bot avatars
  const [tab, setTab] = useState<Tab>('ask')
  const { runs, bot: picked, shown, report, drafts } = useDesk()
  const frames = framesOf(meta)
  const [target, setTarget] = useState<Target>(() => { const s = getState(); return { symbol: s.symbol, tf: frames.includes(s.tf) ? s.tf : '1d' } }) // starts on the symbol open in the app
  const [example, setExample] = useState<{ bot: string; ask: Ask } | null>(null) // the example in the box, while its text is untouched
  const [focusKey, setFocusKey] = useState(0)
  const scroller = useRef<HTMLDivElement>(null)

  const all = bots.data?.bots
  // the Screener bot lives on the Screener screen; the other tabs still show it, since workflows call it
  const list = all && inOrder(all.filter((b) => b.id !== 'screener'))
  const avatars = map.data?.avatars ?? {}
  const run = runs.find((r) => r.key === shown)
  const running = runs.find((r) => r.status === 'running')
  const open = all?.find((b) => b.id === (run?.bot ?? picked))
  const asked: Bot | undefined = open ?? list?.find((b) => b.id === GUIDE) ?? list?.[0] // who the box goes to
  const draft = asked ? drafts[asked.id] ?? '' : ''
  const shownReport = runs.find((r) => r.key === report)
  const closeReport = () => update({ report: null })

  useEffect(() => { if (scroller.current) scroller.current.scrollTop = 0 }, [run?.key, run?.status, open?.id])

  const write = (bot: string, text: string) => update({ drafts: { ...drafts, [bot]: text } })
  /** A bot from the team: its latest answer, or its own page. Words typed before choosing go along to it. */
  const pick = (id: string) => {
    const carry = !open && asked && asked.id !== id && draft && !drafts[id] && !example
    update({ bot: id, shown: runs.find((r) => r.bot === id)?.key ?? null, ...(carry ? { drafts: { ...drafts, [asked.id]: '', [id]: draft } } : {}) })
  }
  const fresh = (bot: string | null) => update({ bot, shown: null })
  const ask = (bot: string, a: Ask) => {
    setExample({ bot, ask: a })
    update({ bot, shown: null, drafts: { ...drafts, [bot]: fillAsk(a, target.symbol, target.tf) } })
    setFocusKey((k) => k + 1)
  }
  /** A new symbol or timeframe rewrites the box only while it still holds the example as written. */
  const retarget = (t: Target) => {
    if (example && drafts[example.bot] === fillAsk(example.ask, target.symbol, target.tf)) write(example.bot, fillAsk(example.ask, t.symbol, t.tf))
    setTarget(t)
  }
  const send = (text = draft) => {
    if (!asked || !text.trim() || running) return
    const key = startRun(asked, text.trim())
    setExample(null)
    update({ bot: asked.id, shown: key, report: null, drafts: { ...drafts, [asked.id]: '' } }) // it plays here; the window is one click away
  }
  const refill = (bot: string, text: string) => { setExample(null); write(bot, text); setFocusKey((k) => k + 1) }

  let body
  if (tab === 'map') body = <MapView map={map} />
  else if (!list) {
    body = bots.error
      ? <Notice title="The bots did not load" action={<button type="button" className="btn btn-quiet btn-sm" onClick={bots.refresh}>Try again</button>}>{bots.error.message}</Notice>
      : <div className="desk-body" aria-busy="true"><div className="panel desk-wait">{Array.from({ length: 9 }, (_, i) => <Skeleton key={i} h={44} />)}</div><div className="panel desk-wait"><Skeleton w={320} h={34} /><Skeleton w="60%" /><Skeleton h={220} /></div></div>
  } else if (!list.length || !asked) body = <Notice title="No bots found">Bots are folders in agents/ with an agent.yaml. Add one, run `make map`, then reload.</Notice>
  else if (tab === 'flows') body = <Flows bots={all!} onPick={(id) => { if (id === 'screener') setState({ view: 'screener' }); else { setTab('ask'); pick(id) } }} />
  else body = (
    <div className="desk-body" onKeyDown={(e) => {
      const t = e.target as HTMLElement
      // Esc goes back to the first page; the report window and an open list handle their own
      if (e.key === 'Escape' && open && !e.defaultPrevented && !/^(TEXTAREA|INPUT)$/.test(t.tagName) && !t.closest('dialog')) fresh(null)
    }}>
      <Team bots={list} picked={open?.id ?? null} runs={runs} shown={run?.key} avatars={avatars} onPick={pick}
        onShow={(r) => update({ bot: r.bot, shown: r.key })} onNew={() => fresh(null)} />
      <section className="panel desk-main" aria-label={open ? `Conversation with ${open.name}` : 'Ask the team'}>
        {run && (
          <header className="desk-head">
            <Face id={run.bot} avatar={avatars[run.bot]} />
            <div><h2>{run.botName}</h2><p className="mute"><RunState run={run} /></p></div>
            {run.status === 'done' && run.result && <CopyButton text={run.result} />}
            <button type="button" className="btn btn-quiet btn-sm" onClick={() => update({ report: run.key })}><ArrowUpRight size={14} strokeWidth={1.8} aria-hidden="true" />Open in a window</button>
            <button type="button" className="btn btn-quiet btn-sm" onClick={() => fresh(run.bot)}><PenLine size={14} strokeWidth={1.8} aria-hidden="true" />New question</button>
          </header>
        )}
        <p className="sr-only" role="status">{run && run.status !== 'running' ? (run.status === 'done' ? `${run.botName} has answered.` : `${run.botName} did not finish.`) : ''}</p>
        <div className="desk-scroll" ref={scroller}>
          {run ? <div key={run.key} className="desk-run arrive-fade" aria-busy={run.status === 'running'}><RunView run={run} bot={open} avatar={avatars[run.bot]} /></div>
            : open ? <div key={open.id} className="arrive-fade"><BotPage bot={open} avatar={avatars[open.id]} meta={meta} target={target} onTarget={retarget} onAsk={ask} /></div>
              : <div key="start" className="arrive-fade"><StartPage bots={list} avatars={avatars} meta={meta} target={target} onTarget={retarget} onAsk={ask} /></div>}
        </div>
        <Composer bot={asked} avatar={avatars[asked.id]} value={draft} onChange={(t) => write(asked.id, t)} onSend={send} running={running} focusKey={focusKey}
          extra={run && run.status !== 'running' && !running && (
            <div className="ak-next">
              {run.status === 'done' && <button type="button" onClick={() => refill(run.bot, followUp(run.task, conclusion(run)))}><CornerDownRight size={14} strokeWidth={1.8} aria-hidden="true" />Ask a follow-up</button>}
              <button type="button" onClick={() => refill(run.bot, run.task)}><RotateCcw size={13} strokeWidth={1.8} aria-hidden="true" />{run.status === 'done' ? 'Ask it again' : 'Try again'}</button>
              {asksFor(run.bot).asks.filter((a) => fillAsk(a, target.symbol, target.tf) !== run.task).slice(0, 2).map((a) => (
                <button key={a.label} type="button" onClick={() => { setExample({ bot: run.bot, ask: a }); write(run.bot, fillAsk(a, target.symbol, target.tf)); setFocusKey((k) => k + 1) }}>{a.label.replaceAll('{symbol}', target.symbol.split(':').pop()!)}</button>
              ))}
            </div>
          )} />
      </section>
    </div>
  )

  return (
    <div className={tab === 'ask' ? 'desk page' : 'desk page is-wide'}>
      <PageBar title="Desk" stats={<>
        <Stat label="Bots">{all ? all.length : '…'}</Stat>
        <Stat label="Helpers">{all ? all.reduce((n, b) => n + b.subagents.length, 0) : '…'}</Stat>
      </>}>
        <div role="tablist" aria-label="Desk">
          {(Object.keys(TABS) as Tab[]).map((t) => <button key={t} type="button" role="tab" aria-selected={t === tab} onClick={() => setTab(t)}>{TABS[t]}</button>)}
        </div>
      </PageBar>
      {body}
      <Dialog open={!!shownReport} onClose={closeReport} label={shownReport ? `${shownReport.botName} report` : 'Report'} className="rep">
        {shownReport && <Report run={shownReport} bot={all?.find((b) => b.id === shownReport.bot)} avatar={avatars[shownReport.bot]} onClose={closeReport} />}
      </Dialog>
    </div>
  )
}
