// Open paper positions from the Screener popup: one button per setup, and one per strategy for every coin it fired on.
// Each opens at once at the last price with the strategy's stop and target distances and its own exits (D-205), or is a limit
// order at a limit plan (LimitPlans.tsx),
// and keeps its setup for the forward-test brief (src/lemma/forwardtest/setups.py). Paper only: nothing here reaches an exchange.
import { useEffect, useState } from 'react'
import { api, fetchCached, useQuery, type PaperBook, type PaperSetupResult, type SetupKey } from '../api'
import { HAND, handChanged } from '../chart/paper'
import { assetOf, placedNote, refusalText, tickerOf } from '../lib/format'

const keyOf = (s: SetupKey) => `${s.symbol}|${s.spec}|${s.side}|${s.order ?? 'market'}`
const problem = (r: PaperSetupResult) => r.error ?? `Failed check: ${r.refused.map(refusalText).join('; ')}`

export interface PaperOpen {
  /** coins and symbols (assetOf) with an open position or a pending order of Rassam's own; undefined until it has loaded */
  held: Set<string> | undefined
  busy: ReadonlySet<string>
  /** what the last press did, or why the buttons are off */
  note: string | null
  open: (setups: SetupKey[], jobId: string | null) => Promise<void>
}

/** `scope`: the market and kind on screen. Changing it clears the last message. */
export function usePaperOpen(active: boolean, scope: string): PaperOpen {
  const q = useQuery<PaperBook>(active ? HAND : null, api.paperHand, 20_000)
  const [busy, setBusy] = useState<ReadonlySet<string>>(new Set())
  const [note, setNote] = useState<string | null>(null)
  useEffect(() => setNote(null), [active, scope])
  const held = q.data && new Set([...q.data.positions, ...q.data.orders].map((x) => assetOf(x.symbol)))

  const open = async (setups: SetupKey[], jobId: string | null) => {
    const keys = setups.map(keyOf)
    setNote(null)
    setBusy((b) => new Set([...b, ...keys]))
    try {
      const { results } = await api.paperSetups(setups.map(({ symbol, spec, side, order }) => ({ symbol, spec, side, order })), jobId)
      const done = results.filter((r) => r.ok), failed = results.filter((r) => !r.ok)
      setNote([
        placedNote(done, setups[0].order === 'limit'),
        ...failed.map((r) => `${tickerOf(r.symbol)} was not opened. ${problem(r)}`),
      ].filter(Boolean).join(' '))
      await fetchCached(HAND, api.paperHand).catch(() => {}) // the buttons then show it as open
      handChanged() // and the chart and its Paper panel
    } catch (e) {
      setNote(`Nothing was opened: ${e instanceof Error ? e.message : String(e)}`)
    } finally {
      setBusy((b) => new Set([...b].filter((k) => !keys.includes(k))))
    }
  }
  const off = !q.data && q.error ? `Paper buttons are off: your paper positions did not load. ${q.error.message}` : null
  return { held, busy, note: note ?? off, open }
}

export function PaperButton({ paper, setup, jobId, expires, stop }: {
  paper: PaperOpen; setup: SetupKey; jobId: string | null
  /** the strategy enters on a buy stop: the order waits at the plan's entry (D-165) */
  stop?: boolean
  /** limit plans: unix seconds when the plan runs out */
  expires?: number
}) {
  const name = tickerOf(setup.symbol), limit = setup.order === 'limit'
  if (paper.held?.has(assetOf(setup.symbol))) return <span className="mute" title="It has an open paper position or a pending order">Open</span>
  if (expires !== undefined && expires * 1000 <= Date.now()) return <span className="mute" title="Run the scan again for a new limit plan">Ran out</span>
  const busy = paper.busy.has(keyOf(setup)), verb = setup.side === 'long' ? 'buy' : 'sell'
  const label = limit ? `Limit ${verb}` : `Paper ${verb}`
  return (
    <button type="button" className="btn btn-quiet btn-sm" disabled={busy || !paper.held} onClick={() => void paper.open([setup], jobId)}
      title={limit ? `Paper ${verb} ${name} with a limit order, at this plan's limit, stop and target` : stop ? `Paper ${verb} ${name} now at the last price, with the strategy's stop and target distances. The strategy itself waits for a ${verb} stop at this plan's entry.`
        : `Paper ${verb} ${name} now at the last price, with the strategy's stop and target distances`}
      aria-label={limit ? `Paper limit ${verb} ${name}` : `Paper ${verb} ${name}`}>
      {busy ? 'Opening…' : label}
    </button>
  )
}

/** One button per strategy: every coin whose full entry fired and that has no paper position yet. Asks before it opens. */
export function PaperAll({ paper, rows, jobId }: {
  paper: PaperOpen; rows: (SetupKey & { strategy: string; fired: boolean })[]; jobId: string | null
}) {
  const [ask, setAsk] = useState<string | null>(null)
  useEffect(() => setAsk(null), [jobId])
  if (!paper.held) return null
  const groups = new Map<string, { name: string; rows: SetupKey[] }>()
  for (const r of rows) {
    if (!r.fired || paper.held.has(assetOf(r.symbol))) continue
    const g = groups.get(r.spec) ?? { name: r.strategy, rows: [] }
    if (!g.rows.some((x) => assetOf(x.symbol) === assetOf(r.symbol))) g.rows.push(r) // one position per coin
    groups.set(r.spec, g)
  }
  if (!groups.size) return null
  const picked = ask === null ? undefined : groups.get(ask)
  const n = picked?.rows.length ?? 0
  return (
    <div className="scn-all">
      {picked ? (
        <div className="ts-confirm arrive-fade" role="group" aria-label={`Open ${picked.name} paper trades`}>
          <p>
            Open {n} paper {n === 1 ? 'position' : 'positions'} now from {picked.name}, with its stops and targets:{' '}
            {picked.rows.map((r) => `${tickerOf(r.symbol)} ${r.side}`).join(', ')}.
            {' '}Each risks about 1% of the paper balance{n > 1 ? `, so about ${n}% if every stop is hit` : ''}.
          </p>
          <div className="ts-actions">
            <button type="button" className="btn btn-primary btn-sm" onClick={() => { setAsk(null); void paper.open(picked.rows, jobId) }}>
              Open {n} paper {n === 1 ? 'trade' : 'trades'}
            </button>
            <button type="button" className="btn btn-quiet btn-sm" onClick={() => setAsk(null)}>Cancel</button>
          </div>
        </div>
      ) : [...groups].map(([spec, g]) => {
        const busy = g.rows.some((r) => paper.busy.has(keyOf(r)))
        return (
          <button key={spec} type="button" className="btn btn-quiet btn-sm" disabled={busy} onClick={() => setAsk(spec)}>
            {busy ? `Opening ${g.name}…` : `Paper trade ${g.rows.length === 1 ? 'the 1 coin' : `all ${g.rows.length}`} fired: ${g.name}`}
          </button>
        )
      })}
    </div>
  )
}
