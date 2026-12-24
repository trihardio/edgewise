import { Check, ChevronsUpDown, Copy, Mic, Plus, X } from 'lucide-react'
import { useEffect, useRef, useState, type ReactNode } from 'react'
import { api, ApiError, type Meta, type Plan, type PlanCheck, type Side } from '../api'
import { Collapse, Info, Notice, PageBar, Panel, Seal, Segmented, Skeleton, Stat, Term } from '../components/ui'
import { fmtNum, fmtPrice, fmtQty, fmtR, marketOf, tickerOf } from '../lib/format'
import { useVoice } from '../desk/useVoice'
import { VoiceOffer } from '../desk/VoiceOffer'
import { usePlan } from '../lib/plan'
import { clearPlan, getState, planFor, setPlan, setState, useStore, type PlanDraft } from '../lib/store'
import './desk.css' // the mic button
import './tests.css'
import './plan.css'

const toNum = (s: string) => { const v = Number(s.replace(/,/g, '')); return s.trim() !== '' && Number.isFinite(v) ? v : null }
const SIDES = ['Long', 'Short'] as const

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

/** One numbered step of the calculator: the number becomes a tick once the step is filled. */
function Step({ n, done, children }: { n: number; done: boolean; children: ReactNode }) {
  return (
    <div className="plan-step" data-done={done || undefined}>
      <span className="plan-n num" aria-hidden="true">{done ? <Check size={13} strokeWidth={2.2} /> : n}</span>
      {children}
    </div>
  )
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

// ── top: say the trade, and the fields below fill themselves ─────────────────

const DRAFTED = { invalidation: 'invalidation', against: 'case against' } as const
const listed = (xs: string[]) => (xs.length < 2 ? xs.join('') : `${xs.slice(0, -1).join(', ')} and ${xs[xs.length - 1]}`)

function SayIt({ symbol }: { symbol: string }) {
  const [text, setText] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [done, setDone] = useState<string[] | null>(null)

  async function fill(words: string) {
    if (busy || words.trim().length < 2) return
    setBusy(true); setError(''); setDone(null)
    try {
      const r = await api.planSpoken({ text: words, symbol, draft: planFor(getState(), symbol) })
      const held = planFor(getState(), r.symbol)
      const drafted = (Object.keys(DRAFTED) as (keyof typeof DRAFTED)[]).filter((k) => r.drafted[k] && !held[k].trim()) // never over his own words
      if (r.equity) setState((s) => ({ equity: { ...s.equity, [marketOf(r.symbol)]: r.equity! } }))
      setPlan(r.symbol, { ...Object.fromEntries(drafted.map((k) => [k, r.drafted[k]])), ...r.said })
      if (getState().symbol === symbol) setState({ symbol: r.symbol }) // he may have opened another one meanwhile
      setDone([`Filled in for ${tickerOf(r.symbol)}. Check the numbers before you use them.`, ...r.notes,
        ...(drafted.length ? [`The AI worded the ${listed(drafted.map((k) => DRAFTED[k]))}, because you did not say it.`] : [])])
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e))
    }
    setBusy(false)
  }

  const voice = useVoice((heard) => {
    const all = [text.trim(), heard].filter(Boolean).join(' ')
    setText(all)
    void fill(all)
  })
  const listening = voice.stage === 'listening', reading = voice.stage === 'reading'
  return (
    <Panel title="Say your trade" note="uses a little of your Claude plan" className="plan-say"
      plain="Press the mic, say the trade the way you would tell a friend, and press it again. The plan below fills itself in.">
      <form className="plan-say-row" onSubmit={(e) => { e.preventDefault(); void fill(text) }}
        onKeyDown={(e) => { if (e.key === 'Escape' && listening) { e.stopPropagation(); voice.cancel() } }}>
        {voice.status?.supported && (
          <button type="button" ref={voice.button} className={`ask-mic${listening ? ' is-on' : ''}`} onClick={() => { if (!busy) voice.press() }}
            aria-disabled={busy || reading || voice.stage === 'opening'} aria-pressed={listening}
            aria-label={listening ? 'Stop and fill in the plan' : 'Say the trade'} title={listening ? 'Stop and fill in (Esc throws it away)' : 'Talk'}>
            <Mic size={18} strokeWidth={2} aria-hidden="true" />
          </button>
        )}
        <textarea className="input" rows={2} value={text} maxLength={3000} aria-label="Your trade in words" aria-describedby="plan-say-state"
          placeholder="Long Solana now, stop 5% below, first target 2R, because funding has reset" onChange={(e) => setText(e.target.value)}
          onKeyDown={(e) => { if (e.key === 'Enter' && (e.metaKey || e.ctrlKey)) { e.preventDefault(); void fill(text) } }} />
        <button type="submit" className="btn btn-primary" disabled={busy || listening || reading || text.trim().length < 2}>{busy ? 'Filling in' : 'Fill the plan'}</button>
      </form>
      <div className="plan-say-state" id="plan-say-state">
        {listening ? <p><span role="status">Listening.</span> <span className="num">{Math.floor(voice.seconds / 60)}:{String(voice.seconds % 60).padStart(2, '0')}</span> Press the mic again when you are done.</p>
          : reading ? <p role="status">Writing down what you said.</p>
          : busy ? <p role="status">Sorting it into the plan. This takes about fifteen seconds.</p>
          : voice.stage === 'offer' ? <p><VoiceOffer voice={voice} /></p>
          : error || voice.problem ? <p role="alert" className="plan-err">{error || voice.problem}</p>
          : done ? <div role="status">{done.map((l) => <p key={l}>{l}</p>)}</div>
          : <p>Name the coin or stock, long or short, entry, stop, targets and why. Leave out what you do not know yet.</p>}
      </div>
    </Panel>
  )
}

// ── left: the numbers, in the order to fill them ─────────────────────────────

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
  const filled = (v: string) => (toNum(v) ?? 0) > 0
  return (
    <Panel title="Your numbers" note={<span className="num">{symbol}</span>} className="plan-form"
      plain="Fill these from top to bottom. The answer beside them builds as you go.">
      <div className="plan-steps">
        <Step n={1} done>
          <div className="field">
            <span>Coin, stock, pair or commodity</span>
            <button type="button" className="input plan-sym" onClick={() => setState({ searchOpen: true })} aria-label={`Change symbol, now ${symbol}`}>
              <b className="num">{tickerOf(symbol)}</b><span>{meta.markets[market].name}</span><ChevronsUpDown size={14} strokeWidth={1.6} aria-hidden="true" />
            </button>
          </div>
        </Step>
        <Step n={2} done>
          <div className="field">
            <span>Side: long profits if the price rises, short if it falls</span>
            <Segmented label="Side" options={SIDES} value={draft.side === 'long' ? 'Long' : 'Short'} onChange={(v) => set({ side: v.toLowerCase() as Side })} />
          </div>
        </Step>
        <Step n={3} done={filled(draft.entry)}>
          <NumField id="plan-entry" label={`Entry price, ${cur}`} value={draft.entry} onChange={(v) => set({ entry: v })}
            invalid={where === 'entry'} msg={quote.msg ?? (where === 'entry' ? error : undefined)}
            extra={<button type="button" className="plan-link" disabled={quote.busy} onClick={lastPrice}>{quote.busy ? 'Fetching' : 'Use last price'}</button>} />
        </Step>
        <Step n={4} done={filled(draft.stop)}>
          <NumField id="plan-stop" label={`Stop price, ${cur}`} value={draft.stop} onChange={(v) => set({ stop: v })}
            invalid={where === 'stop'} msg={where === 'stop' ? error : undefined}
            extra={<span className="plan-what"><Term k="stop">What is a stop?</Term></span>} />
        </Step>
        <Step n={5} done={targets.some(filled)}>
          <fieldset className="plan-targets">
            <legend>Target price, {cur}</legend>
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
        </Step>
        <Step n={6} done={filled(equity)}>
          <NumField id="plan-equity" label={`Account size (equity), ${cur}`} value={equity}
            onChange={(v) => setState((s) => ({ equity: { ...s.equity, [market]: v } }))}
            invalid={where === 'equity'} msg={where === 'equity' ? error : undefined}
            extra={<Info label="About account size">The money in the account, also called equity. Shared by every {marketName} symbol.</Info>} />
        </Step>
      </div>
    </Panel>
  )
}

/** The written part of the plan, each with its filled mark, and the copy button. */
function Written({ meta, symbol, draft, plan }: { meta: Meta; symbol: string; draft: PlanDraft; plan: Plan | undefined }) {
  const set = (patch: Partial<PlanDraft>) => setPlan(symbol, patch)
  const [copied, setCopied] = useState<'ok' | 'fail' | null>(null)
  useEffect(() => {
    if (!copied) return
    const id = setTimeout(() => setCopied(null), 2200)
    return () => clearTimeout(id)
  }, [copied])
  const filled = [draft.thesis, draft.invalidation, draft.against, draft.confluence].filter((v) => v.trim() !== '').length
  const head = (id: string, value: string, label: ReactNode) => (
    <div className="plan-label">
      <span className="plan-wlabel"><Seal on={value.trim() !== ''} /><span id={id}>{label}</span></span>
      <span>{value.trim() ? 'Written' : 'Empty'}</span>
    </div>
  )
  const area = (key: 'thesis' | 'invalidation' | 'against', label: ReactNode, placeholder: string) => (
    <div className="field">
      {head('plan-l-' + key, draft[key], label)}
      <textarea className="input" rows={3} aria-labelledby={'plan-l-' + key} value={draft[key]} onChange={(e) => set({ [key]: e.target.value })} placeholder={placeholder} />
    </div>
  )
  const conf = draft.confluence
  return (
    <Panel title="Write it down" note={`${filled} of 4 written`} className="plan-written"
      plain="A plan says why you take the trade, what would prove it wrong and the best reason not to. Then copy it into your journal.">
      <div className="plan-wfields">
        {area('thesis', <Term k="thesis">Thesis</Term>, 'Why this trade, why now')}
        {area('invalidation', <Term k="invalidation">Invalidation</Term>, 'What would prove it wrong')}
        {area('against', 'Strongest case against', 'The best argument for not taking it')}
        <div className="field">
          {head('plan-l-conf', conf, <><Term k="confluence">Confluence</Term> score, 0 to 10</>)}
          <input className="input num r" inputMode="decimal" autoComplete="off" aria-labelledby="plan-l-conf" value={conf}
            aria-invalid={(conf !== '' && !(toNum(conf)! >= 0 && toNum(conf)! <= 10)) || undefined}
            onChange={(e) => set({ confluence: e.target.value.replace(/[^\d.,-]/g, '') })} />
        </div>
      </div>
      <div className="plan-copy">
        <button type="button" className="btn btn-quiet" onClick={() => {
          navigator.clipboard.writeText(planMarkdown(symbol, draft, plan, meta.display_timezone)).then(() => setCopied('ok'), () => setCopied('fail'))
        }}>
          {copied === 'ok' ? <Check size={15} strokeWidth={1.6} aria-hidden="true" /> : <Copy size={15} strokeWidth={1.6} aria-hidden="true" />}
          {copied === 'ok' ? 'Copied as Markdown' : 'Copy plan as text'}
        </button>
        <p className="mute" role="status">
          {copied === 'fail' ? 'The clipboard refused the copy. Click again, or check the browser permission.' : 'For your journal.'}
        </p>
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

/** The four answers: how much to buy, what is lost if wrong, gained if right, and reward to risk. Until the plan is
 *  sized each one holds its place, so the reader sees what is coming. */
function Answer({ meta, symbol, plan }: { meta: Meta; symbol: string; plan: Plan | undefined }) {
  const cur = plan?.currency ?? meta.markets[marketOf(symbol)].currency
  const money = (v: number | null | undefined) => `${fmtNum(v, cur === 'IDR' ? 0 : 2)} ${cur}`
  const t1 = plan?.targets[0]
  return (
    <div className="plan-answer">
      <div className="plan-lead">
        <span>How much to buy or sell</span>
        <b className="num">{plan ? <>{fmtQty(plan.qty)} <small>{unitOf(symbol)}{plan.market === 'idx' && plan.lots != null ? `, ${fmtNum(plan.lots, 0)} lots` : ''}</small></> : '—'}</b>
      </div>
      <dl className="plan-three">
        <div><dt>You lose if wrong</dt><dd className={plan ? 'num dn' : 'num mute'}>{plan ? money(plan.loss_at_stop) : '—'}</dd><small>at the stop, fees included</small></div>
        <div><dt>You gain if right</dt><dd className={t1 ? 'num up' : 'num mute'}>{t1 ? money(t1.profit) : '—'}</dd><small>at target 1, before fees</small></div>
        <div><dt><Term k="rr">Reward to risk</Term></dt><dd className={t1 ? 'num' : 'num mute'}>{t1 ? fmtR(t1.rr) : '—'}</dd><small>{plan && !t1 ? 'add a target to see it' : 'to target 1'}</small></div>
      </dl>
    </div>
  )
}

function Details({ meta, symbol, plan, draft, equity }: { meta: Meta; symbol: string; plan: Plan; draft: PlanDraft; equity: string }) {
  const cur = plan.currency
  const money = (v: number | null | undefined) => `${fmtNum(v, cur === 'IDR' ? 0 : 2)} ${cur}`
  const maxPct = Number(meta.risk.position.max_position_pct ?? 100)
  const capped = cappedByPosition(plan, toNum(draft.entry), toNum(equity), maxPct)
  return (
    <>
      <section aria-label="Size and risk">
        <h3 className="plan-sub">Size and risk</h3>
        <div className="kv"><span>Position value{plan.market === 'idx' && <> <Info label="IDX lots">A lot on IDX is {fmtNum(plan.lot_size, 0)} shares; size is rounded down to whole lots.</Info></>}</span><b className="num">{money(plan.position_value)}</b></div>
        <div className="kv"><span>Share of account</span><b className="num">{fmtNum(plan.position_pct, 2)}% <span className="mute">of {fmtNum(maxPct, 0)}% max</span></b></div>
        <div className="kv"><span>Risk budget, {fmtNum(plan.risk_per_trade_pct, 2)}% of account</span><b className="num">{money(plan.risk_amount)}</b></div>
        <div className="kv"><span>Stop distance</span><b className="num">{fmtPrice(symbol, plan.stop_distance)}</b></div>
        {capped && (
          <p className="plan-note">The position cap of {fmtNum(maxPct, 0)}% set this size, not the risk budget, so the loss at the stop is below the budget.</p>
        )}
      </section>
      <section aria-label="Fees, estimated">
        <h3 className="plan-sub">Fees, estimated</h3>
        <div className="kv"><span>Entry fee, {fmtNum(plan.fees.buy_pct, 2)}%</span><b className="num">{money(plan.fees.entry)}</b></div>
        <div className="kv"><span>Exit fee at the stop, {fmtNum(plan.fees.sell_pct, 2)}%</span><b className="num">{money(plan.fees.exit_at_stop)}</b></div>
      </section>
      <section aria-label="Targets">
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

/** The hard limits (config/risk.yaml, through the API), in plain words. */
function Limits({ meta }: { meta: Meta }) {
  const r = meta.risk
  return (
    <section aria-label="Limits this plan is checked against">
      <h3 className="plan-sub">Your limits <Info label="Where these limits live">Set in config/risk.yaml. Every plan is checked against them.</Info></h3>
      <div className="kv"><span>Risk per trade</span><b className="num">{fmtNum(Number(r.account.risk_per_trade_pct), 2)}% of account</b></div>
      <div className="kv"><span>Largest position</span><b className="num">{fmtNum(Number(r.position.max_position_pct), 0)}% of account</b></div>
      <div className="kv"><span>Lowest reward to risk</span><b className="num">{fmtR(Number(r.position.min_reward_risk))}</b></div>
      <div className="kv"><span>A stop is required</span><b>{r.position.require_stop ? 'Yes' : 'No'}</b></div>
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

function Checks({ meta, plan, stale, loading, error }: { meta: Meta; plan: Plan | undefined; stale: boolean; loading: boolean; error?: string }) {
  const failed = plan?.checks.filter((c) => !c.pass) ?? []
  return (
    <Panel title="Within your limits?" className="plan-chk" plain="The app checks the size against the limits you set. A failed check is a reason to change the plan.">
      {plan ? (
        <div data-stale={stale} className="plan-sized">
          <p className={plan.ok ? 'plan-verdict up' : 'plan-verdict dn'}>{plan.ok ? 'Inside risk limits' : 'Not inside risk limits'}</p>
          <ul className="plan-list">
            {plan.checks.map((c) => (
              <li className="gate plan-check" key={c.id}>
                <Seal on={c.pass} />
                <span>{c.label}<span className="sr-only">{c.pass ? ', passed' : ', failed'}</span></span>
                {checkValue(c) && <b className="num">{checkValue(c)}</b>}
              </li>
            ))}
          </ul>
          {!plan.ok && <p className="plan-note">Failed: {failed.map((c) => c.label).join('; ')}.</p>}
        </div>
      ) : loading ? (
        <div className="tests-skel">{[0, 1, 2, 3, 4].map((i) => <Skeleton key={i} h={18} />)}</div>
      ) : (
        <p className="plan-note mute">{error ? 'No checks yet. Fix the marked field first.' : 'The checks appear once the plan is sized.'}</p>
      )}
      <Limits meta={meta} />
    </Panel>
  )
}

export default function PlanView({ meta }: { meta: Meta }) {
  const symbol = useStore((s) => s.symbol)
  const { draft, equity, gaps, plan, error, down, loading, refresh } = usePlan(symbol)
  const refused = down ? undefined : error
  const where = errorField(refused)
  // keep the last sized plan on screen, dimmed, while a changed number is being worked out: typing must not collapse the panel
  const last = useRef<{ symbol: string; plan: Plan } | null>(null)
  if (plan) last.current = { symbol, plan }
  const shown = plan ?? (loading && last.current?.symbol === symbol ? last.current.plan : undefined)
  const stale = !plan && !!shown

  let note
  if (gaps.length) {
    const list = gaps.length === 1 ? gaps[0] : gaps.slice(0, -1).join(', ') + ' and ' + gaps[gaps.length - 1]
    note = <Notice title="Not sized yet">To size this plan, give it {list}.</Notice>
  } else if (down) note = <Notice title="The plan was not sized" action={<button type="button" className="btn btn-quiet btn-sm" onClick={refresh}>Try again</button>}>{error}</Notice>
  else if (error) note = <Notice title="The planner refused these numbers">{error}{where ? ' The field it concerns is marked on the left.' : ''}</Notice>
  else if (!shown) note = <div className="tests-skel"><Skeleton h={18} /><Skeleton h={18} /><Skeleton h={18} /></div>
  const sized = !gaps.length && !error ? shown : undefined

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
        <SayIt symbol={symbol} />
        <PlanForm meta={meta} symbol={symbol} draft={draft} equity={equity} error={refused} />
        <Panel title="The answer" note={`${meta.markets[marketOf(symbol)].name}, planning only, nothing is sent`} className="plan-main"
          plain="How big the trade can be so that being wrong costs only what you allow.">
          <div aria-busy={loading} className="plan-sized" data-stale={stale}>
            <Answer meta={meta} symbol={symbol} plan={sized} />
            {note}
            {sized && <div className="arrive-fade"><Details meta={meta} symbol={symbol} plan={sized} draft={draft} equity={equity} /></div>}
          </div>
        </Panel>
        <Checks meta={meta} plan={shown} stale={stale} loading={loading} error={refused} />
        <Written meta={meta} symbol={symbol} draft={draft} plan={plan} />
      </div>
    </div>
  )
}
