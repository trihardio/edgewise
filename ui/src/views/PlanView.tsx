import { Check, Copy, Plus, X } from 'lucide-react'
import { useEffect, useRef, useState, type ReactNode } from 'react'
import { api, ApiError, type Meta, type Plan, type PlanCheck, type Side } from '../api'
import { Collapse, Info, Notice, PageBar, Panel, Seal, Segmented, Skeleton, Stat } from '../components/ui'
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

/** A message under a field: it folds open when there is one and shut when there is none, keeping its words while it leaves. */
function ErrorLine({ id, text }: { id?: string; text: string | undefined }) {
  const last = useRef('')
  if (text) last.current = text
  return <Collapse open={!!text}><p id={id} className="plan-err" role="alert">{text || last.current}</p></Collapse>
}

function NumField({ id, label, value, onChange, invalid, extra, msg, wide }: {
  id: string; label: string; value: string; onChange: (v: string) => void; invalid?: boolean; extra?: ReactNode; msg?: string; wide?: boolean
}) {
  return (
    <div className={wide ? 'field plan-wide' : 'field'}>
      <div className="plan-label">
        <label htmlFor={id}>{label}</label>
        {extra}
      </div>
      <input id={id} className="input num r" inputMode="decimal" autoComplete="off" spellCheck={false} value={value}
        aria-invalid={invalid || undefined} aria-describedby={msg ? id + '-msg' : undefined}
        onFocus={(e) => e.target.select()} onChange={(e) => onChange(e.target.value.replace(/[^\d.,-]/g, ''))} />
      <ErrorLine id={id + '-msg'} text={msg} />
    </div>
  )
}

// ── left: the form ───────────────────────────────────────────────────────────

function PlanForm({ meta, symbol, draft, equity, error }: { meta: Meta; symbol: string; draft: PlanDraft; equity: string; error?: string }) {
  const market = marketOf(symbol)
  const cur = meta.markets[market].currency
  const set = (patch: Partial<PlanDraft>) => setPlan(symbol, patch)
  const [quote, setQuote] = useState<{ busy: boolean; msg?: string }>({ busy: false })
  useEffect(() => { setQuote({ busy: false }) }, [symbol])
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
    <Panel title="Inputs" note={<span className="num">{symbol}</span>} className="plan-form">
      <div className="plan-fields">
        <div className="field plan-wide">
          <span>Side</span>
          <Segmented label="Side" options={SIDES} value={draft.side === 'long' ? 'Long' : 'Short'} onChange={(v) => set({ side: v.toLowerCase() as Side })} />
        </div>
        <NumField id="plan-entry" label={`Entry, ${cur}`} value={draft.entry} onChange={(v) => set({ entry: v })}
          invalid={where === 'entry'} msg={quote.msg ?? (where === 'entry' ? error : undefined)}
          extra={<button type="button" className="plan-link" disabled={quote.busy} onClick={lastPrice}>{quote.busy ? 'Fetching' : 'Use last price'}</button>} />
        <NumField id="plan-stop" label={`Stop, ${cur}`} value={draft.stop} onChange={(v) => set({ stop: v })}
          invalid={where === 'stop'} msg={where === 'stop' ? error : undefined} />
        <fieldset className="plan-targets plan-wide">
          <legend>Targets, {cur}</legend>
          {targets.map((t, i) => (
            <div className={i > 0 ? 'plan-target arrive-fade' : 'plan-target'} key={i}>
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
          <ErrorLine text={where === 'targets' ? error : undefined} />
          {targets.length < 3 && (
            <button type="button" className="plan-link plan-add" onClick={() => set({ targets: [...targets, ''] })}>
              <Plus size={14} strokeWidth={1.6} aria-hidden="true" />Add target
            </button>
          )}
        </fieldset>
        <NumField wide id="plan-equity" label={`Account equity, ${cur}`} value={equity}
          onChange={(v) => setState((s) => ({ equity: { ...s.equity, [market]: v } }))}
          invalid={where === 'equity'} msg={where === 'equity' ? error : undefined}
          extra={<Info label="About account equity">Shared by every {marketName} symbol.</Info>} />
      </div>

      <h3 className="plan-sub">Written plan</h3>
      <div className="plan-fields">
        <label className="field plan-wide"><span>Thesis</span>
          <textarea className="input" rows={3} value={draft.thesis} onChange={(e) => set({ thesis: e.target.value })} placeholder="Why this trade, why now" /></label>
        <label className="field plan-wide"><span>Invalidation</span>
          <textarea className="input" rows={2} value={draft.invalidation} onChange={(e) => set({ invalidation: e.target.value })} placeholder="What would prove it wrong" /></label>
        <label className="field plan-wide"><span>Strongest case against</span>
          <textarea className="input" rows={2} value={draft.against} onChange={(e) => set({ against: e.target.value })} placeholder="The best argument for not taking it" /></label>
        <NumField wide id="plan-conf" label="Confluence score, 0 to 10" value={draft.confluence} onChange={(v) => set({ confluence: v })}
          invalid={draft.confluence !== '' && !(toNum(draft.confluence)! >= 0 && toNum(draft.confluence)! <= 10)} />
      </div>

    </Panel>
  )
}

/** Clear plan, in the title strip: asks once, then clears the levels and notes (equity stays). */
function ClearPlan({ symbol }: { symbol: string }) {
  const [confirm, setConfirm] = useState(false)
  useEffect(() => { setConfirm(false) }, [symbol])
  if (!confirm) return <button type="button" className="btn btn-quiet btn-sm" onClick={() => setConfirm(true)}>Clear plan</button>
  return (
    <div className="plan-clear arrive-fade" role="group" aria-label="Confirm clear">
      <span>Clear the levels and notes for {tickerOf(symbol)}? Equity stays.</span>
      <button type="button" className="btn btn-quiet btn-sm" onClick={() => { clearPlan(symbol); setConfirm(false) }}>Clear plan</button>
      <button type="button" className="btn btn-quiet btn-sm" autoFocus onClick={() => setConfirm(false)}>Keep it</button>
    </div>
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
        <section aria-label="Size" className="plan-c-size">
          <h3 className="plan-sub">Size</h3>
          <div className="kv"><span>Quantity{plan.market === 'idx' && <> <Info label="IDX lots">A lot on IDX is {fmtNum(plan.lot_size, 0)} shares; size is rounded down to whole lots.</Info></>}</span><b className="num">{fmtQty(plan.qty)} {unit}{plan.market === 'idx' && plan.lots != null ? ` · ${fmtNum(plan.lots, 0)} lots` : ''}</b></div>
          <div className="kv"><span>Position value</span><b className="num">{money(plan.position_value)}</b></div>
          <div className="kv"><span>Share of equity</span><b className="num">{fmtNum(plan.position_pct, 2)}% <span className="mute">of {fmtNum(maxPct, 0)}% max</span></b></div>
        </section>
        <section aria-label="Risk" className="plan-c-risk">
          <h3 className="plan-sub">Risk</h3>
          <div className="kv"><span>Risk budget, {fmtNum(plan.risk_per_trade_pct, 2)}% of equity</span><b className="num">{money(plan.risk_amount)}</b></div>
          <div className="kv"><span>Loss at the stop, fees included</span><b className="num dn">{money(plan.loss_at_stop)}</b></div>
          <div className="kv"><span>Stop distance</span><b className="num">{fmtPrice(symbol, plan.stop_distance)}</b></div>
          {capped && (
            <p className="plan-note">The position cap of {fmtNum(maxPct, 0)}% set this size, not the risk budget, so the loss at the stop is below the budget.</p>
          )}
        </section>
        <section aria-label="Fees, estimated" className="plan-c-fees">
          <h3 className="plan-sub">Fees, estimated</h3>
          <div className="kv"><span>Entry fee, {fmtNum(plan.fees.buy_pct, 2)}%</span><b className="num">{money(plan.fees.entry)}</b></div>
          <div className="kv"><span>Exit fee at the stop, {fmtNum(plan.fees.sell_pct, 2)}%</span><b className="num">{money(plan.fees.exit_at_stop)}</b></div>
        </section>
      </div>

      <section className="plan-targets-sec" aria-label="Targets">
        <h3 className="plan-sub">Targets</h3>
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
        ) : <p className="plan-note mute">No targets yet. Add one to judge reward against risk.</p>}
      </section>
    </>
  )
}

/** The hard limits from config/risk.yaml (through the API), shown as tiles beside the sized plan. */
function Limits({ meta }: { meta: Meta }) {
  const r = meta.risk
  return (
    <section aria-label="Limits this plan is checked against">
      <h3 className="plan-sub">Your limits, from config/risk.yaml</h3>
      <div className="tiles plan-tiles">
        <div className="tile"><span>Risk per trade</span><b className="num">{fmtNum(Number(r.account.risk_per_trade_pct), 2)}%</b><small>of equity</small></div>
        <div className="tile"><span>Largest position</span><b className="num">{fmtNum(Number(r.position.max_position_pct), 0)}%</b><small>of equity</small></div>
        <div className="tile"><span>Lowest reward:risk</span><b className="num">{fmtR(Number(r.position.min_reward_risk))}</b><small>minimum</small></div>
        <div className="tile"><span>A stop is required</span><b>{r.position.require_stop ? 'Yes' : 'No'}</b></div>
      </div>
    </section>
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

function PlanSide({ meta, symbol, draft, plan, stale, loading, error }: { meta: Meta; symbol: string; draft: PlanDraft; plan: Plan | undefined; stale: boolean; loading: boolean; error?: string }) {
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
    <Panel title="Checks" note={plan ? (plan.ok ? 'Inside risk limits' : 'Not inside risk limits') : 'Not sized yet'} className="plan-chk">
      <section>
        <h3 className="plan-sub">Risk checks</h3>
        {plan ? (
          <>
            <ul className="plan-list" data-stale={stale}>
              {plan.checks.map((c) => (
                <li className="gate plan-check" key={c.id}>
                  <Seal on={c.pass} />
                  <span>{c.label}<span className="sr-only">{c.pass ? ', passed' : ', failed'}</span></span>
                  {checkValue(c) && <b className="num">{checkValue(c)}</b>}
                </li>
              ))}
            </ul>
            <p className="side-note plan-summary" data-stale={stale}>
              {plan.ok ? 'Inside risk limits.' : `Not inside risk limits. Failed: ${failed.map((c) => c.label).join('; ')}.`}
            </p>
          </>
        ) : loading ? (
          <div className="tests-skel">{[0, 1, 2, 3, 4].map((i) => <Skeleton key={i} h={18} />)}</div>
        ) : error ? (
          <p className="side-note mute">No checks yet. Fix the marked field first.</p>
        ) : (
          <p className="side-note mute">Checks against config/risk.yaml appear once the plan is sized.</p>
        )}
      </section>
      <section>
        <h3 className="plan-sub">Written parts <Info label="What a written plan holds">A plan states its thesis, its invalidation and the strongest case against it.</Info></h3>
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
          {copied === 'fail' ? 'The clipboard refused the copy. Click again, or check the browser permission.' : 'For your journal.'}
        </p>
      </section>
    </Panel>
  )
}

export default function PlanView({ meta }: { meta: Meta }) {
  const symbol = useStore((s) => s.symbol)
  const { draft, equity, gaps, plan, error, loading } = usePlan(symbol)
  const where = errorField(error)
  // keep the last sized plan on screen, dimmed, while a changed number is being worked out: typing must not collapse the panel
  const last = useRef<{ symbol: string; plan: Plan } | null>(null)
  if (plan) last.current = { symbol, plan }
  const shown = plan ?? (loading && last.current?.symbol === symbol ? last.current.plan : undefined)
  const stale = !plan && !!shown

  let body
  if (gaps.length) {
    const list = gaps.length === 1 ? gaps[0] : gaps.slice(0, -1).join(', ') + ' and ' + gaps[gaps.length - 1]
    body = (
      <>
        <div className="plan-big"><span className="figure num">— R</span><span className="mute">reward:risk to target 1, once sized</span></div>
        <Notice title="Not sized yet">To size this plan, give it {list}.</Notice>
        <Limits meta={meta} />
      </>
    )
  } else if (error && !where) body = <Notice title="The planner refused these numbers">{error}</Notice>
  else if (error) body = <Notice title="The planner refused these numbers">{error} The field it concerns is marked on the left.</Notice>
  else if (!shown) body = <div className="tests-skel"><Skeleton h={48} w={180} /><Skeleton h={18} /><Skeleton h={18} /><Skeleton h={18} /><Skeleton h={18} /></div>
  else body = <><div className="plan-sized arrive-fade" data-stale={stale}><Result meta={meta} symbol={symbol} plan={shown} draft={draft} equity={equity} /></div><Limits meta={meta} /></>

  const t1 = shown?.targets[0]
  return (
    <div className="page plan">
      <PageBar title="Trade Plan" stats={<>
        <Stat label="Symbol">{tickerOf(symbol)}</Stat>
        <Stat label="Side">{draft.side === 'long' ? 'Long' : 'Short'}</Stat>
        <Stat label="Reward:risk">{t1 ? fmtR(t1.rr) : '—'}</Stat>
      </>}>
        <ClearPlan symbol={symbol} />
      </PageBar>
      <div className="page-body plan-grid">
        <PlanForm meta={meta} symbol={symbol} draft={draft} equity={equity} error={error} />
        <Panel title="Sized plan" note={`${meta.markets[marketOf(symbol)].name} · planning only, nothing is sent`} className="plan-main">
          <div className="plan-body" aria-busy={loading}>{body}</div>
        </Panel>
        <PlanSide meta={meta} symbol={symbol} draft={draft} plan={shown} stale={stale} loading={loading} error={error} />
      </div>
    </div>
  )
}
