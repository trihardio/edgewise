// The newest saved backtest for (strategy, symbol, timeframe): verdict, gates, and "Run backtest".
import { memo, useEffect, useState } from 'react'
import { api, fetchCached, useQuery, type Backtest, type Meta } from '../api'
import { setUi } from '../chart/state'
import { fmtDate, tickerOf } from '../lib/format'
import { setState, useStore } from '../lib/store'
import { Select } from './Select'
import { GateList, Notice, Skeleton, VerdictSeal } from './ui'

const detailKey = (id: string, ranAt: number) => `backtest:${id}:${ranAt}`

function EvidencePanelImpl({ meta, symbol, tf }: { meta: Meta; symbol: string; tf: string }) {
  const strategies = useQuery('strategies', api.strategies)
  const list = useQuery('backtests', api.backtests)
  const picked = useStore((s) => s.strategy)
  const all = strategies.data?.strategies ?? []
  const strategy = all.find((s) => s.path === picked) ?? all[0]

  const summary = strategy && list.data?.backtests
    .filter((b) => b.spec === strategy.path && b.symbol === symbol && b.tf === tf)
    .sort((a, b) => b.ran_at - a.ran_at)[0]
  const detail = useQuery<Backtest>(summary ? detailKey(summary.id, summary.ran_at) : null, () => api.backtest(summary!.id))
  const result = detail.data

  const [running, setRunning] = useState(false)
  const [runError, setRunError] = useState<string | null>(null)
  useEffect(() => setRunError(null), [symbol, tf, strategy?.path])

  // the chart marks this result's trades when asked
  useEffect(() => { setUi({ evidence: result ?? null }) }, [result])
  useEffect(() => () => setUi({ evidence: null }), [])

  const run = async () => {
    if (!strategy) return
    setRunning(true)
    setRunError(null)
    try {
      const res = await api.runBacktest({ spec: strategy.path, symbol, tf })
      await fetchCached(detailKey(res.id, res.ran_at), async () => res) // the list refresh below finds it cached
      list.refresh()
    } catch (e) {
      setRunError(e instanceof Error ? e.message : String(e))
    } finally {
      setRunning(false)
    }
  }

  const runButton = (
    <button type="button" className="btn btn-primary btn-block" disabled={running || !strategy} aria-busy={running} onClick={run}>
      {running ? 'Running backtest…' : 'Run backtest'}
    </button>
  )

  let body
  if (strategies.error && !strategies.data) {
    body = <Notice title="Strategies didn't load" action={<button type="button" className="btn btn-quiet btn-sm" onClick={strategies.refresh}>Try again</button>}>{strategies.error.message}</Notice>
  } else if (!strategies.data || (!list.data && !list.error)) {
    body = <div className="ev-pad"><Skeleton w={180} h={54} /></div>
  } else if (!strategy) {
    body = <Notice title="No strategies yet">Add a strategy file under strategies/ (make strategy name="…"), then come back to test it.</Notice>
  } else if (list.error && !list.data) {
    body = <Notice title="Saved results didn't load" action={<button type="button" className="btn btn-quiet btn-sm" onClick={list.refresh}>Try again</button>}>{list.error.message}</Notice>
  } else if (!summary) {
    body = <p className="ev-pad mute">No test of {strategy.name} on {tickerOf(symbol)} {tf} yet.</p>
  } else if (!result) {
    body = detail.error
      ? <Notice title="This result didn't load" action={<button type="button" className="btn btn-quiet btn-sm" onClick={detail.refresh}>Try again</button>}>{detail.error.message}</Notice>
      : <div className="ev-pad"><Skeleton w={180} h={54} /></div>
  } else {
    body = (
      <>
        <div className="ev-pad">
          <VerdictSeal verdict={result.verdict} passed={result.gates_passed} total={result.gates_total}
            note={result.cut ? `Out-of-sample from ${fmtDate(result.cut, meta.display_timezone)}` : 'No out-of-sample split'} />
        </div>
        {/* remount per result so each lands unfilled and the seals stamp in sequence */}
        <GateList key={`${result.id}:${result.ran_at}`} gates={result.gates} stampKey={`${result.id}:${result.ran_at}`} />
        {result.synthetic && <p className="ev-note">Synthetic data. It checks the engine, not the edge.</p>}
        <p className="ev-meta mute num">{result.period} · run {fmtDate(result.ran_at, meta.display_timezone, true)}</p>
      </>
    )
  }

  return (
    <section className="ev" aria-label="Evidence">
      <header className="pn-head">
        <h2>Evidence</h2>
        {all.length > 0 && (
          <div className="ev-pick">
            <Select aria-label="Strategy" value={strategy?.path ?? ''} onChange={(v) => setState({ strategy: v })}
              options={all.map((s) => ({ value: s.path, label: s.name, hint: s.timeframe }))} />
          </div>
        )}
      </header>
      <p className="plain">How a strategy did on this symbol's past prices. It does not promise a result.</p>
      {body}
      {strategy && (
        <div className="ev-actions">
          {runButton}
          {running && <p className="mute" role="status">Fees, slippage and the out-of-sample split are included; this takes a few seconds.</p>}
          {runError && <p className="ev-error" role="alert">The backtest didn't run: {runError}</p>}
          {result && (
            <button type="button" className="btn btn-quiet btn-sm" onClick={() => setState({ backtestId: result.id, view: 'tests' })}>Open in Tests</button>
          )}
        </div>
      )}
    </section>
  )
}

export const EvidencePanel = memo(EvidencePanelImpl)
