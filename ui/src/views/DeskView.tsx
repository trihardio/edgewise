// Desk: your bots on a stage. Pick one to give it a task; the Workflow map shows how they and the workflows connect.
import { ArrowDown, Workflow } from 'lucide-react'
import { useRef, useState } from 'react'
import { api, useQuery, type Meta } from '../api'
import { Notice, PageBar, Skeleton, Stat, usePresence } from '../components/ui'
import { Dialog } from '../chart/Dialog'
import { BotPanel } from '../desk/BotPanel'
import { Flows } from '../desk/Flows'
import { MapView } from '../desk/MapView'
import { Report } from '../desk/Report'
import { update, useDesk } from '../desk/runs'
import { Scene } from '../desk/Scene'
import '../desk/scene.css'
import '../desk/map.css'
import '../desk/report.css'
import './desk.css'

export default function DeskView({ meta }: { meta: Meta }) {
  const bots = useQuery('bots', api.bots)
  const map = useQuery('agent-map', api.agentMap) // ~210 KB: fetched once per visit; also supplies bot avatars
  const [mode, setMode] = useState<'scene' | 'map'>('scene')
  const { runs, bot: picked, report } = useDesk()
  const list = bots.data?.bots
  // the Screener bot lives on the Screener screen now; the workflow map still shows it, since workflows call it
  const onStage = list?.filter((b) => b.id !== 'screener')
  const bot = list?.find((b) => b.id === picked)
  const avatars = map.data?.avatars ?? {}
  const shownReport = runs.find((r) => r.key === report)
  const closeReport = () => update({ report: null })
  // the bot panel fades out before it unmounts: keep the last bot for that moment
  const panel = usePresence(!!bot)
  const lastBot = useRef(bot)
  if (bot) lastBot.current = bot
  const panelBot = bot ?? lastBot.current

  if (mode === 'map') return <MapView map={map} onBack={() => setMode('scene')} />

  // clicking the open bot again closes its panel; another bot shows its latest answer
  const pick = (id: string) => update(id === picked ? { bot: null } : { bot: id, shown: runs.find((r) => r.bot === id)?.key ?? null })

  let state = null
  if (!list && bots.error) state = <Notice title="The bots did not load" action={<button type="button" className="btn btn-quiet btn-sm" onClick={bots.refresh}>Try again</button>}>{bots.error.message}</Notice>
  else if (!list) state = <div className="sc-skel">{[0, 1, 2].map((i) => <Skeleton key={i} h={40} />)}</div>
  else if (!list.length) state = <Notice title="No bots found">Bots are folders in agents/ with an agent.yaml. Add one, run `make map`, then reload.</Notice>

  return (
    <div className="desk" onKeyDown={(e) => {
      const t = e.target as HTMLElement
      // Esc inside the report window closes only that window (the dialog handles it)
      if (e.key === 'Escape' && bot && t.tagName !== 'TEXTAREA' && t.tagName !== 'INPUT' && !t.closest('dialog')) update({ bot: null })
    }}>
      <div className="desk-main">
        <Scene bots={onStage ?? []} selected={bot?.id ?? null} running={runs.find((r) => r.status === 'running')} avatars={avatars}
          onPick={pick} onMap={() => setMode('map')}>
          {/* the title strip floats over the scene; the scene's own hint sits under it (desk.css) and its map button is this one */}
          <div className="page desk-page">
            <PageBar title="Desk" stats={<>
              {/* every bot the app has, as the hub counts them: the Screener's works from its own screen, so one fewer stands here */}
              <Stat label="Bots">{list ? list.length : '…'}</Stat>
              <Stat label="Subagents">{list ? list.reduce((n, b) => n + b.subagents.length, 0) : '…'}</Stat>
            </>}>
              <button type="button" className="btn btn-quiet btn-sm" onClick={() => setMode('map')}><Workflow size={16} strokeWidth={1.6} aria-hidden="true" />Workflow map</button>
            </PageBar>
          </div>
          {state && <div className="sc-notice">{state}</div>}
          {list && list.length > 0 && (
            <button type="button" className="sc-map sc-flows" onClick={() => document.getElementById('desk-flows')?.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'start' })}>
              <ArrowDown size={16} strokeWidth={1.6} aria-hidden="true" />All bots and workflows
            </button>
          )}
        </Scene>
        {list && list.length > 0 && <Flows bots={list} onPick={pick} />}
      </div>
      {panel && panelBot && <BotPanel key={panelBot.id} bot={panelBot} meta={meta} avatar={avatars[panelBot.id]} leaving={panel === 'leaving'} onClose={() => update({ bot: null })} />}
      <Dialog open={!!shownReport} onClose={closeReport} label={shownReport ? `${shownReport.botName} report` : 'Report'} className="rep">
        {shownReport && <Report run={shownReport} bot={list?.find((b) => b.id === shownReport.bot)} avatar={avatars[shownReport.bot]} onClose={closeReport} />}
      </Dialog>
    </div>
  )
}
