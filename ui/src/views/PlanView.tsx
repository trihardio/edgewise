import { Check, Copy, Plus, X } from 'lucide-react'
import { useEffect, useState, type ReactNode } from 'react'
import { api, ApiError, type Meta, type Plan, type PlanCheck, type Side } from '../api'
import { Notice, Seal, Segmented, Skeleton } from '../components/ui'
import { fmtNum, fmtPrice, fmtQty, fmtR, marketOf, tickerOf } from '../lib/format'
import { usePlan } from '../lib/plan'
import { clearPlan, setPlan, setState, useStore, type PlanDraft } from '../lib/store'
import './tests.css'
import './plan.css'

const toNum = (s: string) => { const v = Number(s.replace(/,/g, '')); return s.trim() !== '' && Number.isFinite(v) ? v : null }
const SIDES = ['Long', 'Short'] as const

const WRITTEN: [key: 'thesis' | 'invalidation' | 'against' | 'confluence', label: string][] = [
  ['thesis', 'Thesis'],
  ['invalidation', 'Invalidation'],
  ['against', 'Strongest case against'],
  ['confluence', 'Confluence score'],
]

/** Which field the backend's sentence is about, so it can sit next to that field. */
function errorField(msg: string | undefined): 'stop' | 'targets' | 'equity' | 'entry' | null {
  if (!msg) return null
  if (/^target/i.test(msg)) return 'targets'
  if (/entry and stop/i.test(msg)) return 'stop'
  if (/^equity/i.test(msg)) return 'equity'
  if (/^entry/i.test(msg)) return 'entry'
  if (/^stop/i.test(msg)) return 'stop'
  return null
}

function NumField({ id, label, value, onChange, invalid, extra, msg }: {
  id: string; label: string; value: string; onChange: (v: string) => void; invalid?: boolean; extra?: ReactNode; msg?: string
}) {
  return (
    <div className="field">
      <div className="plan-label">
        <label htmlFor={id}>{label}</label>
        {extra}
      </div>
      <input id={id} className="input num r" inputMode="decimal" autoComplete="off" spellCheck={false} value={value}
        aria-invalid={invalid || undefined} aria-describedby={msg ? id + '-msg' : undefined}
        onFocus={(e) => e.target.select()} onChange={(e) => onChange(e.target.value.replace(/[^\d.,-]/g, ''))} />
      {msg && <p id={id + '-msg'} className="plan-err" role="alert">{msg}</p>}
    </div>
  )
}

// ── left: the form ───────────────────────────────────────────────────────────

function PlanForm({ meta, symbol, draft, equity, error }: { meta: Meta; symbol: string; draft: PlanDraft; equity: string; error?: string }) {
  const market = marketOf(symbol)
  const cur = meta.markets[market].currency
  const set = (patch: Partial<PlanDraft>) => setPlan(symbol, patch)
  const [quote, setQuote] = useState<{ busy: boolean; msg?: string }>({ busy: false })
  const [confirm, setConfirm] = useState(false)
  useEffect(() => { setConfirm(false); setQuote({ busy: false }) }, [symbol])
  const where = errorField(error)

  async function lastPrice() {
    setQuote({ busy: true })
    try {
      const q = (await api.quotes([symbol])).quotes[0]
      if (q?.last == null) setQuote({ busy: false, msg: q?.error ?? 'No last price for this symbol right now.' })
      else { set({ entry: String(q.last) }); setQuote({ busy: false }) }
    } catch (e) {
      setQuote({ busy: false, msg: e instanceof ApiError ? e.message : String(e) })
    }
  }

  const targets = draft.targets.length ? draft.targets : ['']
  const marketName = { idx: 'IDX', us: 'US', crypto: 'crypto', forex: 'forex', commodity: 'commodity' }[market]
  return (
    <aside className="tri-left plan-form" aria-label="Plan inputs">
      <h2 className="label panel-title">Plan · <span className="num">{symbol}</span></h2>
      <div className="plan-fields">
        <div className="field">
          <span>Side</span>
          <Segmented label="Side" options={SIDES} value={draft.side === 'long' ? 'Long' : 'Short'} onChange={(v) => set({ side: v.toLowerCase() as Side })} />
        </div>
        <NumField id="plan-entry" label={`Entry, ${cur}`} value={draft.entry} onChange={(v) => set({ entry: v })}
          invalid={where === 'entry'} msg={quote.msg ?? (where === 'entry' ? error : undefined)}
          extra={<button type="button" className="plan-link" disabled={quote.busy} onClick={lastPrice}>{quote.busy ? 'Fetching' : 'Use last price'}</button>} />
        <NumField id="plan-stop" label={`Stop, ${cur}`} value={draft.stop} onChange={(v) => set({ stop: v })}
          invalid={where === 'stop'} msg={where === 'stop' ? error : undefined} />
        <fieldset className="plan-targets">
          <legend>Targets, {cur}</legend>
          {targets.map((t, i) => (
            <div className="plan-target" key={i}>
              <span className="mute num" aria-hidden="true">{i + 1}</span>
              <input className="input num r" inputMode="decimal" autoComplete="off" aria-label={`Target ${i + 1}, ${cur}`} value={t}
                aria-invalid={where === 'targets' || undefined} onFocus={(e) => e.target.select()}
                onChange={(e) => set({ targets: targets.map((x, j) => (j === i ? e.target.value.replace(/[^\d.,-]/g, '') : x)) })} />
              <button type="button" className="btn btn-quiet plan-icon" aria-label={`Remove target ${i + 1}`} disabled={targets.length === 1 && t === ''}
                onClick={() => set({ targets: targets.length === 1 ? [''] : targets.filter((_, j) => j !== i) })}>
                <X size={14} strokeWidth={1.6} aria-hidden="true" />
              </button>
            </div>
          ))}
          {where === 'targets' && <p className="plan-err" role="alert">{error}</p>}
          {targets.length < 3 && (
            <button type="button" className="plan-link plan-add" onClick={() => set({ targets: [...targets, ''] })}>
              <Plus size={14} strokeWidth={1.6} aria-hidden="true" />Add target
            </button>
          )}
        </fieldset>
        <NumField id="plan-equity" label={`Account equity, ${cur}`} value={equity}
          onChange={(v) => setState((s) => ({ equity: { ...s.equity, [market]: v } }))}
          invalid={where === 'equity'} msg={where === 'equity' ? error : undefined} />
        <p className="plan-hint">Shared by every {marketName} symbol.</p>
      </div>

      <h2 className="label panel-title">Written plan</h2>
      <div className="plan-fields">
        <label className="field"><span>Thesis</span>
          <textarea className="input" rows={3} value={draft.thesis} onChange={(e) => set({ thesis: e.target.value })} placeholder="Why this trade, why now" /></label>
        <label className="field"><span>Invalidation</span>
          <textarea className="input" rows={2} value={draft.invalidation} onChange={(e) => set({ invalidation: e.target.value })} placeholder="What would prove it wrong" /></label>
        <label className="field"><span>Strongest case against</span>
          <textarea className="input" rows={2} value={draft.against} onChange={(e) => set({ against: e.target.value })} placeholder="The best argument for not taking it" /></label>
        <NumField id="plan-conf" label="Confluence score, 0 to 10" value={draft.confluence} onChange={(v) => set({ confluence: v })}
          invalid={draft.confluence !== '' && !(toNum(draft.confluence)! >= 0 && toNum(draft.confluence)! <= 10)} />
      </div>

      <div className="plan-clear">
        {confirm ? (
          <div role="group" aria-label="Confirm clear">
            <p>Clear the levels and notes for {tickerOf(symbol)}? Equity stays.</p>
            <div className="plan-clear-row">
              <button type="button" className="btn btn-quiet btn-sm" onClick={() => { clearPlan(symbol); setConfirm(false) }}>Clear plan</button>
              <button type="button" className="btn btn-quiet btn-sm" autoFocus onClick={() => setConfirm(false)}>Keep it</button>
            </div>
          </div>
        ) : (
          <button type="button" className="btn btn-quiet btn-sm" onClick={() => setConfirm(true)}>Clear plan</button>
        )}
      </div>
    </aside>
  )
}

// ── main: the sized result ───────────────────────────────────────────────────

const unitOf = (symbol: string) => {
  const m = marketOf(symbol)
  if (m === 'forex') return 'units'
  if (m === 'commodity') return 'contracts'
  if (m !== 'crypto') return 'shares'
  return tickerOf(symbol).replace(/(USDT|USDC|USD|BUSD|IDR)$/, '') || 'units'
}

/** True when the position cap, not the risk budget, decided the size. */
function cappedByPosition(plan: Plan, entry: number | null, equity: number | null, maxPct: number) {
  if (!entry || !equity || !plan.stop_distance) return false
  const byRisk = (plan.risk_amount / plan.stop_distance) * entry / equity * 100
  return byRisk > maxPct
}

function Result({ meta, symbol, plan, draft, equity }: { meta: Meta; symbol: string; plan: Plan; draft: PlanDraft; equity: string }) {
  const cur = plan.currency
  const money = (v: number | null | undefined) => `${fmtNum(v, cur === 'IDR' ? 0 : 2)} ${cur}`
  const t1 = plan.targets[0]
  const maxPct = Number(meta.risk.position.max_position_pct ?? 100)
  const capped = cappedByPosition(plan, toNum(draft.entry), toNum(equity), maxPct)
  const unit = unitOf(symbol)
  return (
    <>
      <div className="plan-big">
        {t1 ? <span className="figure num">{fmtR(t1.rr)}</span> : <span className="figure num mute">—</span>}
        <span className="mute">{t1 ? 'reward:risk to target 1' : 'Add a target to see reward:risk.'}</span>
      </div>

      <div className="plan-cols">
        <section aria-label="Size">
          <h2 className="label panel-title">Size</h2>
          <div className="kv"><span>Quantity</span><b className="num">{fmtQty(plan.qty)} {unit}{plan.market === 'idx' && plan.lots != null ? ` · ${fmtNum(plan.lots, 0)} lots` : ''}</b></div>
          {plan.market === 'idx' && <p className="plan-note mute">A lot on IDX is {fmtNum(plan.lot_size, 0)} shares; size is rounded down to whole lots.</p>}
          <div className="kv"><span>Position value</span><b className="num">{money(plan.position_value)}</b></div>
          <div className="kv"><span>Share of equity</span><b className="num">{fmtNum(plan.position_pct, 2)}% <span className="mute">of {fmtNum(maxPct, 0)}% max</span></b></div>
        </section>
        <section aria-label="Risk">
          <h2 className="label panel-title">Risk</h2>
          <div className="kv"><span>Risk budget, {fmtNum(plan.risk_per_trade_pct, 2)}% of equity</span><b className="num">{money(plan.risk_amount)}</b></div>
          <div className="kv"><span>Loss at the stop, fees included</span><b className="num dn">{money(plan.loss_at_stop)}</b></div>
          <div className="kv"><span>Stop distance</span><b className="num">{fmtPrice(symbol, plan.stop_distance)}</b></div>
          {capped && (
            <p className="plan-note">The position cap of {fmtNum(maxPct, 0)}% set this size, not the risk budget, so the loss at the stop is below the budget.</p>
          )}
        </section>
        <section aria-label="Fees, estimated">
          <h2 className="label panel-title">Fees, estimated</h2>
          <div className="kv"><span>Entry fee, {fmtNum(plan.fees.buy_pct, 2)}%</span><b className="num">{money(plan.fees.entry)}</b></div>
          <div className="kv"><span>Exit fee at the stop, {fmtNum(plan.fees.sell_pct, 2)}%</span><b className="num">{money(plan.fees.exit_at_stop)}</b></div>
        </section>
      </div>

      <section className="plan-targets-sec" aria-label="Targets">
        <h2 className="label panel-title">Targets</h2>
        {plan.targets.length ? (
          <table className="table plan-targets-t">
            <thead><tr><th scope="col">Target</th><th scope="col" className="r">Price</th><th scope="col" className="r">R multiple</th><th scope="col" className="r">Gross profit</th></tr></thead>
            <tbody>
              {plan.targets.map((t, i) => (
                <tr key={i}>
                  <td>{i + 1}</td>
                  <td className="r num">{fmtPrice(symbol, t.price)}</td>
                  <td className="r num">{fmtR(t.rr)}</td>
                  <td className="r num up">{money(t.profit)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        ) : <p className="plan-note mute">No targets yet. A plan needs at least one to judge reward against risk.</p>}
      </section>
    </>
  )
}

// ── right: checks, written fields, copy ──────────────────────────────────────

function checkValue(c: PlanCheck): string | null {
  if (c.value === null) return null
  if (c.id === 'min_reward_risk') return `${fmtNum(c.value, 2)} / ${fmtNum(c.limit, 2)}R`
  if (c.id.endsWith('_pct')) return `${fmtNum(c.value, 2)} / ${fmtNum(c.limit, 0)}%`
  return c.limit === null ? fmtQty(c.value) : `${fmtQty(c.value)} / ${fmtQty(c.limit)}`
}

function planMarkdown(symbol: string, draft: PlanDraft, plan: Plan | undefined, tz: string): string {
  const cur = plan?.currency ?? ''
  const date = new Intl.DateTimeFormat('en-CA', { timeZone: tz, year: 'numeric', month: '2-digit', day: '2-digit' }).format(new Date())
  const or = (s: string) => s.trim() || '_not written_'
  const lines = [
    `## Trade plan: ${symbol} ${draft.side === 'long' ? 'Long' : 'Short'}`,
    `${date}. Planned in the terminal; no order was placed.`,
    '',
    `- Entry: ${draft.entry || '—'} ${cur}`,
    `- Stop: ${draft.stop || '—'} ${cur}`,
    ...draft.targets.filter((t) => t.trim()).map((t, i) => `- Target ${i + 1}: ${t} ${cur}${plan?.targets[i] ? ` (${fmtR(plan.targets[i].rr)}, gross ${fmtNum(plan.targets[i].profit, 2)} ${cur})` : ''}`),
  ]
  if (plan) {
    lines.push(
      `- Size: ${fmtQty(plan.qty)} ${unitOf(symbol)}${plan.market === 'idx' && plan.lots != null ? ` (${fmtNum(plan.lots, 0)} lots)` : ''}, value ${fmtNum(plan.position_value, 2)} ${cur}, ${fmtNum(plan.position_pct, 2)}% of equity`,
      `- Risk budget: ${fmtNum(plan.risk_amount, 2)} ${cur} (${fmtNum(plan.risk_per_trade_pct, 2)}%). Loss at stop with fees: ${fmtNum(plan.loss_at_stop, 2)} ${cur}`,
      `- Reward:risk to target 1: ${plan.targets[0] ? fmtR(plan.targets[0].rr) : '—'}`,
      '', '### Checks',
      ...plan.checks.map((c) => `- [${c.pass ? 'x' : ' '}] ${c.label}${checkValue(c) ? ` (${checkValue(c)})` : ''}`),
      plan.ok ? 'Inside risk limits.' : 'Not inside risk limits.',
    )
  } else lines.push('- Not sized yet.')
  lines.push('', '### Written',
    `- Thesis: ${or(draft.thesis)}`, `- Invalidation: ${or(draft.invalidation)}`,
    `- Strongest case against: ${or(draft.against)}`, `- Confluence: ${draft.confluence.trim() ? draft.confluence + ' / 10' : '_not scored_'}`)
  return lines.join('\n')
}

function PlanSide({ meta, symbol, draft, plan, loading, error }: { meta: Meta; symbol: string; draft: PlanDraft; plan: Plan | undefined; loading: boolean; error?: string }) {
  const [copied, setCopied] = useState<'ok' | 'fail' | null>(null)
  useEffect(() => {
    if (!copied) return
    const id = setTimeout(() => setCopied(null), 2200)
    return () => clearTimeout(id)
  }, [copied])
  const failed = plan?.checks.filter((c) => !c.pass) ?? []
  const written = WRITTEN.map(([k, label]) => ({ label, done: draft[k].trim() !== '' }))
  const missing = written.filter((w) => !w.done)

  return (
    <aside className="tri-side" aria-label="Checks">
      <section>
        <h2 className="label panel-title">Risk checks</h2>
        {plan ? (
          <>
            <ul className="plan-list">
              {plan.checks.map((c) => (
                <li className="gate plan-check" key={c.id}>
                  <Seal on={c.pass} />
                  <span>{c.label}<span className="sr-only">{c.pass ? ', passed' : ', failed'}</span></span>
                  {checkValue(c) && <b className="num">{checkValue(c)}</b>}
                </li>
              ))}
            </ul>
            <p className="side-note plan-summary">
              {plan.ok ? 'Inside risk limits.' : `Not inside risk limits. Failed: ${failed.map((c) => c.label).join('; ')}.`}
            </p>
          </>
        ) : loading ? (
          <div className="tests-skel">{[0, 1, 2, 3, 4].map((i) => <Skeleton key={i} h={18} />)}</div>
        ) : error ? (
          <p className="side-note mute">No checks while the planner refuses the numbers. Fix the marked field first.</p>
        ) : (
          <p className="side-note mute">The checks against your limits in config/risk.yaml appear once the plan has an entry, a stop and your equity.</p>
        )}
      </section>
      <section>
        <h2 className="label panel-title">Written plan</h2>
        <p className="side-note mute">A plan states its thesis, its invalidation and the strongest case against it.</p>
        <ul className="plan-list">
          {written.map((w) => (
            <li className="gate" key={w.label}>
              <Seal on={w.done} />
              <span>{w.label}<span className="sr-only">{w.done ? ', written' : ', still empty'}</span></span>
              <b className={w.done ? 'mute' : ''}>{w.done ? 'Written' : 'Empty'}</b>
            </li>
          ))}
        </ul>
        {missing.length === 0 && <p className="side-note">Every written part is filled in.</p>}
      </section>
      <section className="plan-copy">
        <button type="button" className="btn btn-quiet btn-block" onClick={() => {
          navigator.clipboard.writeText(planMarkdown(symbol, draft, plan, meta.display_timezone)).then(() => setCopied('ok'), () => setCopied('fail'))
        }}>
          {copied === 'ok' ? <Check size={15} strokeWidth={1.6} aria-hidden="true" /> : <Copy size={15} strokeWidth={1.6} aria-hidden="true" />}
          {copied === 'ok' ? 'Copied as Markdown' : 'Copy plan as text'}
        </button>
        <p className="side-note mute" role="status">
          {copied === 'fail' ? 'The clipboard refused the copy. Click again, or check the browser permission.' : 'For your journal. Nothing is sent anywhere.'}
        </p>
      </section>
    </aside>
  )
}

export default function PlanView({ meta }: { meta: Meta }) {
  const symbol = useStore((s) => s.symbol)
  const { draft, equity, gaps, plan, error, loading } = usePlan(symbol)
  const where = errorField(error)

  let body
  if (gaps.length) {
    const list = gaps.length === 1 ? gaps[0] : gaps.slice(0, -1).join(', ') + ' and ' + gaps[gaps.length - 1]
    body = (
      <>
        <div className="plan-big"><span className="figure num">— R</span><span className="mute">reward:risk to target 1, once sized</span></div>
        <Notice title="Not sized yet">To size this plan, give it {list}.</Notice>
        <section className="plan-limits" aria-label="Limits this plan will be checked against">
          <h3 className="label panel-title">Your limits, from config/risk.yaml</h3>
          <div className="kv"><span>Risk per trade</span><b className="num">{fmtNum(Number(meta.risk.account.risk_per_trade_pct), 2)}% of equity</b></div>
          <div className="kv"><span>Largest position</span><b className="num">{fmtNum(Number(meta.risk.position.max_position_pct), 0)}% of equity</b></div>
          <div className="kv"><span>Lowest reward:risk</span><b className="num">{fmtR(Number(meta.risk.position.min_reward_risk))}</b></div>
          <div className="kv"><span>A stop is required</span><b>{meta.risk.position.require_stop ? 'Yes' : 'No'}</b></div>
        </section>
      </>
    )
  } else if (error && !where) body = <Notice title="The planner refused these numbers">{error}</Notice>
  else if (error) body = <Notice title="The planner refused these numbers">{error} The field it concerns is marked on the left.</Notice>
  else if (!plan) body = <div className="tests-skel"><Skeleton h={48} w={180} /><Skeleton h={18} /><Skeleton h={18} /><Skeleton h={18} /><Skeleton h={18} /></div>
  else body = <Result meta={meta} symbol={symbol} plan={plan} draft={draft} equity={equity} />

  return (
    <div className="tri plan">
      <PlanForm meta={meta} symbol={symbol} draft={draft} equity={equity} error={error} />
      <section className="tri-main plan-main" aria-label="Sized plan">
        <header className="plan-head">
          <b className="num">{symbol}</b>
          <span className="mute">{draft.side === 'long' ? 'Long' : 'Short'} · {meta.markets[marketOf(symbol)].name} · planning only, nothing is sent</span>
        </header>
        <div className="plan-body" aria-busy={loading}>{body}</div>
      </section>
      <PlanSide meta={meta} symbol={symbol} draft={draft} plan={plan} loading={loading} error={error} />
    </div>
  )
}
