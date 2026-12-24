// Brief → Coin analysis: pick any Binance or Bybit coin and read it top-down (GET /api/coin/analysis, free public
// data, no AI at runtime). The crypto twin of the Stock analysis tab: verdict and key insights first, then market data,
// the research pack, the concept library read on the last closed bar, and the average-down check. Crypto is
// two-sided, so every strategy is checked long and short. Paper only: nothing here places an order.
import { useEffect, useRef, useState } from 'react'
import { createPortal } from 'react-dom'
import { api, useQuery, type CoinAnalysis, type SymbolHit } from '../api'
import { Info, More, Notice, Stat, usePresence } from '../components/ui'
import { Waiting } from './Waiting'
import { fmtNum } from '../lib/format'
import { getState, setState } from '../lib/store'
import { ResearchPackView } from '../research/ResearchPack'
import { pct, shortDate } from './fmt'
import { AverageDown, ConceptsSection } from './Knowledge'
import { Lead, Section, Tile, Answer } from './parts'
import { Behaviour } from './StockAnalysis'
import { HorizonsPanel } from './Horizons'

const TABS = ['Summary', 'Market data', 'Technical', 'Concepts', 'Average down'] as const
type Tab = (typeof TABS)[number]
const px = (v: number | null | undefined) => (v == null ? '—' : fmtNum(v, Math.abs(v) >= 100 ? 2 : Math.abs(v) >= 1 ? 3 : 6))
const yes = (v: boolean | null) => (v == null ? <span className="mute">not checked</span> : v ? <b className="up">Yes</b> : 'No')

// ── picker: the app's symbol search, crypto only ────────────────────────────
const coins = (r: { results: SymbolHit[] } | undefined) => (r?.results ?? []).filter((s) => s.market === 'crypto').slice(0, 8)

function Picker({ value, onPick }: { value: string; onPick: (symbol: string) => void }) {
  const [text, setText] = useState(value.split(':')[1] ?? value)
  const [open, setOpen] = useState(false)
  const [term, setTerm] = useState('')
  useEffect(() => { const t = setTimeout(() => setTerm(text.trim().toUpperCase()), 150); return () => clearTimeout(t) }, [text])
  const found = useQuery(open && term ? `symbols:${term}` : null, () => api.symbols(term))
  const hits = coins(found.data)
  const typed = text.trim().toUpperCase()
  const go = (symbol: string) => { setText(symbol.split(':')[1] ?? symbol); setOpen(false); onPick(symbol) }
  const submit = async () => {
    if (!typed) return
    // Enter right after the last key: the list still belongs to the text before it, so ask for this one
    const [first] = term === typed && found.data ? hits : coins(await api.symbols(typed).catch(() => undefined))
    go(first?.symbol ?? (typed.includes(':') ? typed : `BINANCE:${typed}`))
  }
  const shown = usePresence(open && hits.length > 0)
  const kept = useRef(hits) // the matches stay while the list shrinks away
  if (hits.length) kept.current = hits
  return (
    <form className="sa-pick" role="search" onSubmit={(e) => { e.preventDefault(); void submit() }}>
      <label className="sr-only" htmlFor="ca-sym">Coin, as its Binance or Bybit pair</label>
      <input id="ca-sym" className="input num" placeholder="Coin pair, e.g. SOLUSDT" autoComplete="off" spellCheck={false}
        value={text} onChange={(e) => { setText(e.target.value); setOpen(true) }} onFocus={() => setOpen(true)}
        onBlur={() => setTimeout(() => setOpen(false), 120)} aria-controls="ca-hits" aria-expanded={open && hits.length > 0} />
      <button type="submit" className="btn btn-quiet btn-sm">Analyse</button>
      {shown && (
        <ul id="ca-hits" className="sa-hits float-in" data-leaving={shown === 'leaving' || undefined} role="listbox" aria-label="Matching coins">
          {kept.current.map((s) => (
            <li key={s.symbol} role="option" aria-selected={s.symbol === value}>
              <button type="button" onMouseDown={(e) => e.preventDefault()} onClick={() => go(s.symbol)}>
                <b className="num">{s.symbol}</b><span className="mute bf-ellipsis">{s.name}</span>
              </button>
            </li>
          ))}
        </ul>
      )}
    </form>
  )
}

// ── Summary ─────────────────────────────────────────────────────────────────
function Summary({ a }: { a: CoinAnalysis }) {
  const s = a.summary
  const fired = a.setups.strategies.filter((x) => x.fired).length
  return (
    <>
      <Answer say={<>{a.symbol} reads <span className={s.tone === 'good' ? 'up' : s.tone === 'bad' ? 'dn' : ''}>{s.bias.toLowerCase()}</span>.</>}
        figs={[
          ...(s.score != null && s.max != null ? [{ label: 'Score', value: `${fmtNum(s.score, 1)} of ${fmtNum(s.max, 0)}` }] : []),
          { label: 'Strategies fired', value: `${fired} of ${a.setups.strategies.length}`, note: 'on the last close' },
          { label: 'Paper plans', value: `${a.setups.plans.length}`, note: a.setups.plans.length ? 'see Trade plan below' : 'none today' },
        ]}>
        <Lead text={s.do} prefix={<b>What to do: </b>} />
      </Answer>
      <HorizonsPanel h={a.horizons} name={a.symbol.split(':')[1] ?? a.symbol} />
      <div className="bf-two">
        <Section title="Key insights" info="The facts that carry the read.">
          <ul className="sa-insights">
            {s.insights.map((k) => <li key={k.title} data-tone={k.tone}><b>{k.title}.</b> <span className="selectable">{k.text}</span></li>)}
            {s.insights.length === 0 ? <li className="mute">Nothing measurable to report yet.</li> : null}
          </ul>
        </Section>
        <div className="bf-stack-col">
          <Section title="What's wrong">
            {s.wrong.length ? <ul className="sa-list selectable">{s.wrong.map((w) => <li key={w}>{w}</li>)}</ul>
              : <p className="mute">No red flag in the data on this page. <Info label="Not a clean bill">Free public data shows price, funding and flow. It does not show token unlocks, holder concentration or exchange reserves.</Info></p>}
          </Section>
          {s.watch.length ? <Section title="What to watch"><ul className="sa-list selectable">{s.watch.map((w) => <li key={w}>{w}</li>)}</ul></Section> : null}
        </div>
      </div>
      {s.scenarios.length ? (
        <Section title="Scenarios" aside="conditions, not forecasts" bare>
          <div className="sa-scen">
            {s.scenarios.map((c) => (
              <article key={c.name} className="rep-card" data-tone={c.tone}>
                <h3>{c.name}</h3>
                <dl className="sa-kv selectable"><dt>Trigger</dt><dd>{c.trigger}</dd><dt>Route</dt><dd>{c.route}</dd><dt>Risk</dt><dd>{c.risk}</dd></dl>
              </article>
            ))}
          </div>
        </Section>
      ) : null}
      <Section title="Trade plan" aside={`grade ${a.setups.min_grade} or better · long or short · paper only`} info={a.setups.note} bare>
        {a.setups.plans.length ? (
          <table className="rep-table sa-table">
            <thead><tr><th scope="col" className="bf-left">Strategy</th><th scope="col">Grade</th><th scope="col">Side</th><th scope="col">Entry near</th><th scope="col">Stop</th><th scope="col">Target</th><th scope="col">Reward : risk</th></tr></thead>
            <tbody>
              {a.setups.plans.map((p) => (
                <tr key={p.strategy.spec + p.side}>
                  <th scope="row" className="bf-left">{p.strategy.name}</th><td className="num">{p.strategy.grade ?? 'none'}</td>
                  <td className={p.side === 'long' ? 'up' : 'dn'}>{p.side}</td><td className="num">{px(p.entry)}</td><td className="num">{px(p.stop)}</td>
                  <td className="num">{px(p.target)}</td><td className="num">{p.rr == null ? '—' : `${fmtNum(p.rr, 1)}R`}</td>
                </tr>
              ))}
            </tbody>
          </table>
        ) : <p className="mute selectable">No plan today. <Info label="Why no plan">{a.setups.note}</Info></p>}
        <details className="rep-card sa-more">
          <summary>Strategies checked on the last closed bar <span className="mute num">{a.setups.strategies.length} checked · {fired} fired · {a.setups.retired} retired</span></summary>
          <table className="rep-table sa-table">
            <thead><tr><th scope="col" className="bf-left">Strategy</th><th scope="col">Grade</th><th scope="col">Bars</th><th scope="col">Long fired?</th><th scope="col">Short fired?</th><th scope="col" className="bf-left">Note</th></tr></thead>
            <tbody>
              {a.setups.strategies.map((x) => (
                <tr key={x.spec}>
                  <th scope="row" className="bf-left">{x.name}</th><td className="num">{x.grade ?? 'none'}</td><td>{x.tf}</td>
                  <td>{yes(x.fired_long)}</td><td>{yes(x.fired_short)}</td>
                  <td className="bf-left mute selectable">{x.error ?? (x.eligible ? 'May make a plan' : 'Graded below the floor, or not graded yet')}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </details>
      </Section>
    </>
  )
}

// ── Market data ─────────────────────────────────────────────────────────────
function Market({ a }: { a: CoinAnalysis }) {
  const p = a.performance, d = a.derivatives, m = a.market
  return (
    <>
      <Section cols={7} title="Price performance" aside={`closed daily bars to ${shortDate(a.as_of)}`} info="Change from the close before each period; a coin trades every day, so a period is a count of days." bare>
        <ul className="rep-tiles">
          <Tile label="Last close" value={px(p.last)} note={`${fmtNum(p.listed_days, 0)} daily bars read`} />
          <Tile label="From the 52-week high" value={pct(p.from_52w_high_pct)} tone={p.from_52w_high_pct < 0 ? 'dn' : 'up'} />
          <Tile label="Above the 52-week low" value={pct(p.from_52w_low_pct)} />
        </ul>
        <table className="rep-table sa-table">
          <thead><tr><th scope="col" className="bf-left">Period</th><th scope="col">Change</th><th scope="col">Low</th><th scope="col">On</th><th scope="col">High</th><th scope="col">On</th></tr></thead>
          <tbody>
            {p.rows.map((r) => (
              <tr key={r.period}>
                <th scope="row" className="bf-left">{r.period}</th><td className={`num ${r.change_pct < 0 ? 'dn' : 'up'}`}>{pct(r.change_pct)}</td>
                <td className="num">{px(r.low)}</td><td>{shortDate(r.low_date)}</td><td className="num">{px(r.high)}</td><td>{shortDate(r.high_date)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </Section>
      {d ? (
        <Section title="Funding and positioning" aside="Binance perpetual" info={d.note}>
          <ul className="rep-tiles">
            <Tile label="Funding, 7-day mean" value={d.funding_7d_pct_8h == null ? '—' : `${fmtNum(d.funding_7d_pct_8h, 4)}%`} note="per 8 hours" info={d.funding_yearly_pct == null ? undefined : `About ${fmtNum(d.funding_yearly_pct, 0)}% a year for a long at this rate.`} />
            <Tile label="Funding against its 180 days" value={d.funding_rank_180 == null ? '—' : `${fmtNum(d.funding_rank_180, 0)}%`} note="share of days below today" />
            <Tile label="Perpetual premium, 1 day" value={d.basis_1d_pct == null ? '—' : `${fmtNum(d.basis_1d_pct, 3)}%`} note="over the index" />
            <Tile label="Bought at market" value={d.taker_buy_share == null ? '—' : `${fmtNum(d.taker_buy_share * 100, 1)}%`} note={d.taker_buy_share == null ? 'perpetual bars only' : 'of the last day’s volume'} />
          </ul>
        </Section>
      ) : <Notice title="No funding data for this coin">It has no Binance perpetual, or the public futures data did not answer.</Notice>}
      {m ? (
        <Section title="Bitcoin's trend" aside="same closed bar" info={m.note}>
          <ul className="rep-tiles">
            <Tile label="Bitcoin vs its 200-day average" value={m.btc_above_200d ? 'Above' : 'Below'} tone={m.btc_above_200d ? 'up' : 'dn'} />
            <Tile label="Bitcoin vs its 50-day average" value={m.btc_above_50d == null ? '—' : m.btc_above_50d ? 'Above' : 'Below'} tone={m.btc_above_50d == null ? '' : m.btc_above_50d ? 'up' : 'dn'} />
          </ul>
        </Section>
      ) : null}
      <Behaviour s={a.statistics} name={a.symbol.split(':')[1] ?? a.symbol} />
    </>
  )
}

// ── the tab ─────────────────────────────────────────────────────────────────
/** `stats` and `controls` are slots in the screen's title strip (BriefView): the numbers and the picker go up there. */
export function CoinAnalysisTab({ stats, controls }: { stats: HTMLElement | null; controls: HTMLElement | null }) {
  const [symbol, setSymbol] = useState(() => getState().briefCoin)
  const [tab, setTab] = useState<Tab>('Summary')
  useEffect(() => setState({ briefCoin: symbol }), [symbol])
  const rebuild = useRef(false) // Refresh: the server builds it again instead of handing back its 5-minute copy
  const q = useQuery<CoinAnalysis>(`coin:${symbol}`, () => api.coinAnalysis(symbol, rebuild.current))
  const refresh = () => { rebuild.current = true; q.refresh(); rebuild.current = false }
  const a = q.data && q.data.symbol === symbol ? q.data : undefined
  return (
    <>
      {stats && a ? createPortal(<><Stat label="Coin">{a.symbol}</Stat><Stat label="Read">{a.summary.bias}</Stat><Stat label="Last closed bar">{a.as_of}</Stat></>, stats) : null}
      {controls ? createPortal(
        <>
          <Picker value={symbol} onPick={(s) => { setSymbol(s.toUpperCase()); setTab('Summary') }} />
          <button type="button" className="btn btn-quiet btn-sm" disabled={q.loading} onClick={refresh}>{q.loading ? 'Loading…' : 'Refresh'}</button>
        </>, controls) : null}
      <p className="bf-intro">Type a coin pair above. You get a verdict, what is wrong, what to watch and, when a tested strategy fires, a paper plan.</p>
      {!a && q.loading ? <Waiting key={symbol} symbol={symbol} name={symbol.split(':')[1] ?? symbol} usual="10 to 30 seconds" />
        : !a ? <Notice title={`No analysis for ${symbol}`} action={<button type="button" className="btn btn-quiet btn-sm" onClick={q.refresh}>Try again</button>}>{q.error?.message ?? 'Pick a Binance or Bybit coin pair.'}</Notice>
        : (
          <>
            <nav className="sa-tabs" role="tablist" aria-label="Coin analysis sections">
              {TABS.map((t) => <button key={t} type="button" role="tab" aria-selected={tab === t} onClick={() => setTab(t)}>{t}</button>)}
            </nav>
            <div key={tab} className="sa-body" role="tabpanel" aria-label={tab}>
              {tab === 'Summary' && <Summary a={a} />}
              {tab === 'Market data' && <Market a={a} />}
              {tab === 'Technical' && <ResearchPackView symbol={a.symbol} />}
              {tab === 'Concepts' && <ConceptsSection c={a.concepts} />}
              {tab === 'Average down' && <AverageDown symbol={a.symbol} unit="coins" />}
            </div>
            {a.errors.length ? <More label={`Not loaded (${a.errors.length})`}><ul className="bf-notes selectable">{a.errors.map((e) => <li key={e}>{e}</li>)}</ul></More> : null}
            <details className="sa-sources"><summary>Sources ({a.sources.length})</summary>
              <ol className="selectable">{a.sources.map((s, i) => <li key={s + i}>{s}</li>)}</ol>
            </details>
          </>
        )}
    </>
  )
}
