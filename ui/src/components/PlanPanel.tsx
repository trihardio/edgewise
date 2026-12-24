// The trade plan for the chart's symbol: reward to risk first, then the size and the limit check.
// The long/short tools on the chart draw into this draft. The full form is the Plan view; nothing here sends an order.
import { memo, useRef } from 'react'
import type { Plan } from '../api'
import { fmtNum, fmtQty, fmtR, marketOf, tickerOf } from '../lib/format'
import { usePlan } from '../lib/plan'
import { setPlan, setState } from '../lib/store'
import { Seal, Segmented, Skeleton, Term } from './ui'

const SIDES = ['Long', 'Short'] as const

const listWords = (xs: string[]) => (xs.length < 2 ? xs.join('') : xs.slice(0, -1).join(', ') + ' and ' + xs[xs.length - 1])

function unitOf(symbol: string, plan: Plan): string {
  if (marketOf(symbol) === 'forex') return 'units'
  if (marketOf(symbol) === 'commodity') return 'contracts'
  if (marketOf(symbol) !== 'crypto') return plan.lot_size > 1 ? `shares · ${fmtNum(plan.lots, 0)} lots` : 'shares'
  return tickerOf(symbol).replace(/(USDT|USDC|BUSD|USD)$/, '') || tickerOf(symbol)
}

function PlanPanelImpl({ symbol }: { symbol: string }) {
  const p = usePlan(symbol)
  // keep the last sized plan on screen while a new one is being worked out, so typing does not flicker
  const last = useRef<{ symbol: string; plan: Plan } | null>(null)
  if (p.plan) last.current = { symbol, plan: p.plan }
  const plan = p.plan ?? (p.loading && last.current?.symbol === symbol ? last.current.plan : undefined)
  const stale = !p.plan && !!plan

  const d = p.draft
  const field = (label: string, value: string, onChange: (v: string) => void) => (
    <label className="pp-field">
      <span>{label}</span>
      <input className="input num" inputMode="decimal" autoComplete="off" spellCheck={false} value={value}
        placeholder="—" onChange={(e) => onChange(e.target.value)} />
    </label>
  )

  const rr = plan?.targets[0]?.rr
  const equity = Number(p.equity.replace(/,/g, ''))
  const failing = plan?.checks.filter((c) => !c.pass) ?? []
  const needsEquity = p.gaps.includes('your account equity')

  return (
    <section className="pp" aria-label="Trade plan">
      <header className="pn-head"><h2>Trade plan</h2><span className="mute">{d.side === 'long' ? 'Long' : 'Short'}</span></header>

      <div className="pp-lead" data-stale={stale}>
        {plan && rr !== undefined ? (
          <><b className="figure">{fmtR(rr, 1)}</b><span className="mute"><Term k="rr">reward to risk</Term>, target 1</span></>
        ) : plan ? (
          <p className="mute">Add a first target to see reward to risk.</p>
        ) : p.loading ? (
          <Skeleton w={120} h={40} />
        ) : p.gaps.length ? (
          <p className="mute">To size this plan, add {listWords(p.gaps)}.</p>
        ) : null}
      </div>

      <div className="pp-form">
        <Segmented label="Side" options={SIDES} value={d.side === 'long' ? 'Long' : 'Short'}
          onChange={(v) => setPlan(symbol, { side: v === 'Long' ? 'long' : 'short' })} />
        {field('Entry', d.entry, (v) => setPlan(symbol, { entry: v }))}
        {field('Stop', d.stop, (v) => setPlan(symbol, { stop: v }))}
        {field('Target 1', d.targets[0] ?? '', (v) => setPlan(symbol, { targets: [v, ...d.targets.slice(1)] }))}
      </div>

      {p.error && <p className="pp-error" role="alert">Not sized: {p.error}</p>}

      {plan && (
        <div data-stale={stale} className="pp-sized">
          <div className="kv"><span>How much to buy or sell</span><b className="num">{fmtQty(plan.qty)} {unitOf(symbol, plan)}</b></div>
          <div className="kv">
            <span>You lose if wrong, fees in</span>
            <b className="num">{equity > 0 ? fmtNum((plan.loss_at_stop / equity) * 100, 2) + '% · ' : ''}{fmtNum(plan.loss_at_stop, marketOf(symbol) === 'idx' ? 0 : 2)} {plan.currency}</b>
          </div>
          {d.targets.length > 1 && plan.targets.slice(1).map((t, i) => (
            <div className="kv" key={i}><span>Target {i + 2}</span><b className="num">{fmtR(t.rr, 1)}</b></div>
          ))}
          <div className="pp-limits">
            <Seal on={plan.ok} />
            <span>{plan.ok ? 'Inside risk limits' : 'Outside risk limits'}</span>
            <b className="num">{plan.checks.length - failing.length} of {plan.checks.length}</b>
          </div>
          {failing.length > 0 && (
            <ul className="pp-fails">
              {failing.map((c) => <li key={c.id}>Not met: {c.label}</li>)}
            </ul>
          )}
        </div>
      )}

      <div className="pp-actions">
        {needsEquity && <p className="mute">Account equity for this market is set in the planner.</p>}
        <button type="button" className="btn btn-quiet btn-sm" onClick={() => setState({ view: 'plan' })}>
          {needsEquity ? 'Set equity in the planner' : 'Open planner'}
        </button>
      </div>
    </section>
  )
}

export const PlanPanel = memo(PlanPanelImpl)
