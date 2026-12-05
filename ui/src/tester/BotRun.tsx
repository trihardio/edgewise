// A Strategy Lab run inside the tester: the Desk's live view while it works, its answer when it lands. The run lives in
// the Desk's store (desk/runs.ts), so leaving the tester does not stop it and the Desk lists it too.
import { useEffect, useRef } from 'react'
import type { Bot } from '../api'
import { Activity } from '../desk/Activity'
import { AnswerView } from '../desk/Report'
import { update, useDesk, type Run } from '../desk/runs'
import { setState } from '../lib/store'

export function BotRun({ runKey, bots, onDone }: { runKey: number; bots: Bot[] | undefined; onDone?: (run: Run) => void }) {
  const { runs } = useDesk()
  const run = runs.find((r) => r.key === runKey)
  const settled = useRef(false)
  useEffect(() => {
    if (!run || run.status === 'running' || settled.current) return
    settled.current = true
    onDone?.(run)
  }, [run, onDone])
  if (!run) return <p className="mute ts-note">This run is no longer in the session list.</p>
  return (
    <div className="ts-botrun">
      <Activity run={run} bot={bots?.find((b) => b.id === run.bot)} />
      {run.status !== 'running' && (
        <div className="ts-answer arrive-fade">
          {run.status === 'error'
            ? <p role="alert" className="ts-err">{run.error}{run.hint ? ` ${run.hint}` : ''}</p>
            : <div className="ts-answer-text"><AnswerView run={run} /></div>}
          <button type="button" className="btn btn-quiet btn-sm" onClick={() => { update({ report: run.key }); setState({ view: 'desk' }) }}>
            Open the full report on the Desk
          </button>
        </div>
      )}
    </div>
  )
}
