// Brief sections: the picks. From 2026-11-29 they are the Screener's own scan, each with its chart and computed
// analysis (D-113); older briefs and Stock analysis show the plan only. Older rule: (only setups fired by a strategy graded at the brief's floor or better (config/brief.yaml picks.min_grade, D); paper only, often none) and the
// priority and risk map.
// Nothing here places or simulates an order: the plan table is the plan, the position box on the chart is a drawing.
import { CircleCheck, CircleX } from 'lucide-react'
import type { Brief, BriefPick, BriefPickAnalysis, BriefPickStrategy, BriefStock, BriefStrategyRow, BriefTier, Grade } from '../api'
import { DoNotHold } from '../components/DoNotHold'
import { Info, More } from '../components/ui'
import '../tester/tester.css' // .ts-grade, the Tester's grade box
import { fmtNum, fmtPrice } from '../lib/format'
import { pickRank } from '../lib/pickrank'
import { BriefChart } from './BriefChart'
import { dir, KIND_LABEL, pct, rate, scrollToStock, TIER_LABEL } from './fmt'
import { FileTile } from '../research/FileTile'
import { Chip, flowTone, Lead, Row, Section, Tile } from './parts'

/** The out-of-sample record of the strategy behind a pick: the evidence its grade stands on. */
function Evidence({ s }: { s: BriefPickStrategy }) {
  const rows: [string, string][] = [
    ['OOS trades', s.oos_trades == null ? '—' : fmtNum(s.oos_trades, 0)],
    ['Expectancy', s.oos_expectancy_r == null ? '—' : `${fmtNum(s.oos_expectancy_r, 2)}R`],
    ['Profit factor', s.oos_profit_factor == null ? '—' : fmtNum(s.oos_profit_factor, 2)],
  ]
  return (
    <div className="bf-rec">
      <dl>{rows.map(([k, v]) => <div key={k}><dt>{k}</dt><dd className="num">{v}</dd></div>)}</dl>
      <span className="mute">{s.tested_on ? `Tested on ${s.tested_on}, out of sample` : 'Out of sample'}</span>
    </div>
  )
}

function GradeBox({ grade }: { grade: Grade | null }) {
  return <span className="ts-grade" data-grade={grade ?? undefined} aria-label={grade ? `Strategy grade ${grade}` : 'Not graded'}>{grade ?? '–'}</span>
}

/** The reading under a pick's chart: what is missing and what is wrong come before the chart facts. */
function Reading({ a }: { a: BriefPickAnalysis }) {
  return (
    <div className="bf-reading selectable">
      {a.needs.length ? <div><b>Still needs</b><ul>{a.needs.map((x) => <li key={x}>{x}</li>)}</ul></div> : null}
      {a.wrong.length ? <div><b>What is wrong</b><ul>{a.wrong.map((x) => <li key={x}>{x}</li>)}</ul></div> : null}
      <dl className="bf-kv">
        {a.reads.map((r) => [<dt key={r.label}>{r.label}</dt>, <dd key={`${r.label}-v`} className={r.tone ?? undefined}>{r.text}</dd>])}
      </dl>
      {a.optional.length ? <More label="Supporting conditions it misses"><ul>{a.optional.map((x) => <li key={x}>{x}</li>)}</ul></More> : null}
      <p><b>What to do:</b> {a.do}</p>
    </div>
  )
}

const TONE = { good: 'up', bad: 'dn', warn: 'warn', neutral: undefined } as const

/** The stock's fundamental read (research/fundamental.py, D-159): the company's record beside the chart's read.
 *  A reading aid only: annual-report flags did not separate good from bad IDX trades (D-092), so it never filters picks. */
function Fundamentals({ f, ticker }: { f: NonNullable<BriefPick['fundamentals']>; ticker: string }) {
  if ('error' in f) return <div className="bf-fund"><p className="mute">Fundamentals: no read for {ticker}. {f.error}</p><FileTile ticker={ticker} /></div>
  const lead = `Fundamentally strong? ${f.answer}`
  return (
    <div className="bf-fund" aria-label={`${ticker} fundamentals`}>
      <p className="selectable">
        <Chip tone={TONE[f.tone]}>{lead}{f.score != null ? ` · ${fmtNum(f.score, 1)}/5` : ''}</Chip>{' '}
        {f.summary.startsWith(lead) ? f.summary.slice(lead.length + 2) : f.summary}
        <Info label="How the fundamental read works">{f.rules} {f.note}</Info>
      </p>
      <dl className="bf-kv">
        {f.outlook.map((o) => [<dt key={o.horizon}>{o.horizon}</dt>,
          <dd key={`${o.horizon}-v`} className="selectable"><Chip tone={TONE[o.tone]}>{o.label}</Chip> {o.text}</dd>])}
      </dl>
      {f.tiles.length ? (
        <ul className="rep-tiles bf-fund-tiles">
          {f.tiles.map((t) => <Tile key={t.label} label={t.label} value={t.value} note={t.note.length > 50 ? undefined : t.note} info={t.note.length > 50 ? t.note : undefined} />)}
        </ul>
      ) : null}
      <div className="bf-fund-full selectable">
        <table className="rep-table">
          <caption className="sr-only">{ticker} strength scores</caption>
          <thead><tr><th scope="col" className="bf-left">Check</th><th scope="col">Score</th><th scope="col" className="bf-left">Why</th></tr></thead>
          <tbody>{f.dims.map((d) => <tr key={d.name}><th scope="row" className="bf-left">{d.name}</th><td className="num">{d.score}/5</td><td className="bf-left">{d.why}</td></tr>)}</tbody>
        </table>
        <div>
          {f.flags.length ? <div><b>Warnings</b><ul>{f.flags.map((x) => <li key={x}>{x}</li>)}</ul></div> : null}
          {f.events.length ? <div><b>Ahead on the exchange calendar</b><ul>{f.events.map((e) => <li key={`${e.date}${e.title}`}>{e.date}: {e.title}</li>)}</ul></div> : null}
          <p className="mute bf-fine">Statements in {f.currency}{f.as_of ? `, newest quarter ${f.as_of}` : ''}. {f.sources.join('; ')}.{f.errors.length ? ` Not loaded: ${f.errors.join('; ')}` : ''}</p>
        </div>
      </div>
      <FileTile ticker={ticker} />
    </div>
  )
}

export function PickCard({ p, stock }: { p: BriefPick; stock?: BriefStock }) {
  const chart = p.chart ?? (p.analysis ? stock : undefined)
  const pl = p.plan, rank = pickRank(p)
  const away = (v: number) => pct(((v - pl.entry) / pl.entry) * 100, 1)
  const failing = p.risk_checks.filter((c) => !c.pass).map((c) => c.label)
  // briefs saved before the take-profit ladder have one target
  const tps = pl.targets?.length ? pl.targets
    : [{ label: 'Target', price: pl.target, gain_pct: ((pl.target - pl.entry) / pl.entry) * 100, r: pl.rr, lots: p.lots, share: 1, full_exit: true }]
  const rows: [string, string][] = [
    ['Entry', p.fired === false ? `Not yet; last close ${fmtPrice(p.symbol, pl.ref)}` : `Next open, about ${fmtPrice(p.symbol, pl.ref)}`],
    ['Stop', `${fmtPrice(p.symbol, pl.stop)} (${away(pl.stop)})`],
    ['Lots', p.lots == null ? '—' : fmtNum(p.lots, 0)],
    ['Position value', p.position_value == null ? '—' : `Rp${fmtNum(p.position_value, 0)}`],
    ['Loss at stop', p.loss_at_stop == null ? '—' : `Rp${fmtNum(p.loss_at_stop, 0)}`],
  ]
  return (
    <article className="rep-card bf-pick" data-chart={chart ? true : undefined} aria-label={`${p.ticker} ${KIND_LABEL[p.kind]} pick`}
      onClick={chart ? undefined : (e) => { if (!(e.target as Element).closest('button, summary, dialog')) scrollToStock(p.ticker) }}>
      <header className="bf-pick-head">
        <button type="button" className="bf-link" onClick={(e) => { e.stopPropagation(); scrollToStock(p.ticker) }}
          aria-label={`${p.ticker}: go to its stock page below`}>
          <b>{p.ticker}</b>
        </button>
        <span className="mute bf-ellipsis">{p.name}</span>
        <span className="bf-chips">
          {p.fired == null ? null : <Chip tone={p.fired ? 'up' : 'warn'}>{p.fired ? 'Entry on' : `Setting up ${p.met}/${p.total}`}</Chip>}
          {p.strategy ? <Chip>{p.strategy.name} · grade {p.strategy.grade ?? 'none'}</Chip> : <Chip tone="warn">No strategy (old brief)</Chip>}
          {p.trade_grade ? <Chip>Trade {p.trade_grade}</Chip> : null}
          {rank?.grade ? <Chip>{rank.title}</Chip> : null}
          {p.risk ? <Chip tone={p.risk === 'low' || p.risk === 'medium' ? undefined : 'warn'}>{p.risk} risk</Chip> : null}
          <Chip>{TIER_LABEL[p.tier]}</Chip>
          <Chip tone={flowTone(p.flow_label)}>{p.flow_label}</Chip>
        </span>
      </header>
      {p.avoid ? <DoNotHold d={p.avoid} /> : null}
      {p.analysis ? <p className="bf-verdict selectable"><b>{p.analysis.verdict}</b></p> : null}
      {chart ? (
        <BriefChart candles={chart.candles} ma20={chart.ma20_line} ma50={chart.ma50_line} ma200={chart.ma200_line} shapes={chart.drawings}
          tick={chart.tick} symbol={p.symbol} height={340} visible={p.chart ? 120 : 250} controls={!p.chart} timeVisible={!!p.chart}
          rightBars={p.chart ? undefined : 60} /* a year of bars is narrow: keep the position box's labels on the chart */
          label={`${p.ticker} ${p.chart ? 'hourly candles, Jakarta time,' : 'daily candles'} with levels, trend lines and the planned entry, stop and target`} />
      ) : null}
      <div className="bf-pick-cols">
      <div className="bf-pick-col">
      <table className="rep-table bf-tps">
        <caption className="sr-only">{p.ticker} take-profit levels</caption>
        <thead><tr><th scope="col">Exit</th><th scope="col">Price</th><th scope="col">Gain</th><th scope="col">R</th><th scope="col">Sell</th><th scope="col">Days</th></tr></thead>
        <tbody>
          {tps.map((t) => (
            <tr key={t.label}>
              <th scope="row">{t.label}{t.full_exit && tps.length > 1 ? <span className="mute"> · full exit</span> : null}</th>
              <td className="num">{fmtPrice(p.symbol, t.price)}</td>
              <td className="num up">{pct(t.gain_pct, 1)}</td>
              <td className="num">{fmtNum(t.r, 1)}R</td>
              <td className="num">{t.lots == null ? `${fmtNum(t.share * 100, 0)}%` : `${fmtNum(t.lots, 0)} lot${t.lots === 1 ? '' : 's'}`}</td>
              {/* the strategy's own backtest: median sessions to the level, and how many of its trades got there */}
              <td className="num" title={t.timing?.median_days != null ? `Middle half ${fmtNum(t.timing.p25_days ?? 0, 0)}-${fmtNum(t.timing.p75_days ?? 0, 0)} sessions; ${fmtNum(t.timing.hit_pct, 0)}% of ${t.timing.n} backtest trades reached ${t.timing.level_r}R` : undefined}>
                {t.timing?.median_days != null ? `~${fmtNum(t.timing.median_days, 0)} (${fmtNum(t.timing.hit_pct, 0)}%)` : '—'}</td>
            </tr>
          ))}
        </tbody>
      </table>
      {p.strategy ? <Evidence s={p.strategy} /> : null}
      </div>
      <div className="bf-pick-col">
      <table className="rep-table bf-plan">
        <caption className="sr-only">{p.ticker} plan</caption>
        <tbody>
          {rows.map(([k, v]) => <tr key={k}><th scope="row">{k}{k === 'Entry' ? <Info label="About the stop and exits">Stop and exits keep these distances from the actual open.{pl.target_from ? ` Last exit: ${pl.target_from}.` : ''}</Info> : null}</th><td className="num">{v}</td></tr>)}
        </tbody>
      </table>
      </div>
      </div>
      {/* risk before reward: what would prove the trade wrong, and the best argument against it, stay in view */}
      {p.invalidation ? <Lead className="selectable" text={p.invalidation} prefix={<b>Invalidation: </b>} label="Invalidation, in full" /> : null}
      <Lead className="selectable" text={p.against} prefix={<b>Against: </b>} label="The case against, in full" />
      <p className="bf-risk" data-ok={p.risk_ok}>
        {p.risk_ok ? <CircleCheck size={14} strokeWidth={1.8} aria-hidden="true" /> : <CircleX size={14} strokeWidth={1.8} aria-hidden="true" />}
        <span>{p.risk_ok ? 'Risk checks pass' : `A risk check fails${failing.length ? `: ${failing.join('; ')}` : ''}`}</span>
      </p>
      {p.fundamentals ? <Fundamentals f={p.fundamentals} ticker={p.ticker} /> : <FileTile ticker={p.ticker} />}
      <More label="Reading, hold and thesis">
        {p.analysis ? <Reading a={p.analysis} /> : null}
        <p><b>Hold:</b> {p.hold}</p>
        {p.manage ? <p><b>Stop:</b> {p.manage}</p> : null}
        {p.trade_why ? <Lead className="selectable" text={p.trade_why} prefix={<b>Trade grade: </b>} label="Trade grade, in full" /> : null}
        {rank ? <p><b>Ranking: </b>{rank.why.join(' ')}</p> : null}
        <Lead className="selectable" text={p.thesis} label="Thesis, in full" />
      </More>
    </article>
  )
}

/** A pick as one line: what it is, whether the entry is on, and the plan's three prices. The full card opens under it. */
function PickRow({ p, stock }: { p: BriefPick; stock?: BriefStock }) {
  const pl = p.plan, rank = pickRank(p)
  return (
    <Row label={`${p.ticker} pick`} head={<>
      <span className="bf-row-id"><b>{p.ticker}</b><span className="mute bf-ellipsis">{p.name}</span>{p.avoid ? <Chip tone="warn">Weak quarter</Chip> : null}</span>
      <span>{p.fired == null ? null : <Chip tone={p.fired ? 'up' : 'warn'}>{p.fired ? 'Entry on' : `Setting up ${p.met}/${p.total}`}</Chip>}</span>
      <span className="mute" title={rank?.title}>{p.strategy ? `Grade ${p.strategy.grade ?? 'none'}` : 'No strategy'}{rank?.grade ? `, ranked ${rank.grade}` : ''}</span>
      <span className="num"><small>Stop</small> {fmtPrice(p.symbol, pl.stop)}</span>
      <span className="num"><small>Target</small> {fmtPrice(p.symbol, pl.target)}</span>
      <span className={p.risk_ok ? 'mute' : 'dn'}>{p.risk_ok ? 'Risk checks pass' : 'A risk check fails'}</span>
    </>}>
      <PickCard p={p} stock={stock} />
    </Row>
  )
}

/** What one strategy's scan found this session: its setups, or the entry rule the fewest stocks met. */
function quiet(t: BriefStrategyRow['today']) {
  if (!t || !t.scanned) return <span className="mute">—</span>
  if (t.fired) return <b className="up">{t.fired} setup{t.fired === 1 ? '' : 's'}</b>
  return <span className="mute">No setup: {t.pass} of {t.scanned} stocks meet <code>{t.rule}</code></span>
}

/** Why there are picks or none: every IDX strategy with its grade, and whether it may feed the picks. */
function Sources({ rules }: { rules: NonNullable<Brief['pick_rules']> }) {
  return (
    <section className="rep-card" aria-label="Strategies behind the picks">
      <header className="rep-card-head">
        <h3>{rules.source === 'screener' ? 'Strategies: full entries on liquid stocks' : 'Strategies that can make a pick'}</h3>
        <span className="mute">Strategy Tester grades</span>
      </header>
      <table className="rep-table bf-sources">
        <thead>
          <tr><th scope="col">Grade</th><th scope="col" className="bf-left">Strategy</th><th scope="col">Kind</th>
            <th scope="col">OOS trades</th><th scope="col">Expectancy</th>{rules.source === 'screener' ? null : <th scope="col" className="bf-left">Feeds picks?</th>}
            <th scope="col" className="bf-left">This session</th></tr>
        </thead>
        <tbody>
          {rules.strategies.map((s) => (
            <tr key={s.spec}>
              <td><GradeBox grade={s.grade} /></td>
              <th scope="row" className="bf-left">{s.name}</th>
              <td>{KIND_LABEL[s.kind]}</td>
              <td className="num">{s.oos_trades == null ? '—' : fmtNum(s.oos_trades, 0)}</td>
              <td className="num">{s.oos_expectancy_r == null ? '—' : `${fmtNum(s.oos_expectancy_r, 2)}R`}</td>
              {rules.source === 'screener' ? null : <td className="bf-left">{s.eligible ? <b className="up">Yes</b> : <span className="mute selectable">No: {s.why}</span>}</td>}
              <td className="bf-left selectable">{quiet(s.today)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </section>
  )
}

export function PicksSection({ brief }: { brief: Brief }) {
  const rules = brief.pick_rules
  const fromScreener = rules?.source === 'screener'
  return (
    <Section title="Picks" plain="Stocks close to matching a tested rule. Press one to see its chart and plan. It is a watchlist, not advice." aside={fromScreener ? 'from the Screener · paper only' : rules ? `grade ${rules.min_grade} or better · paper only` : 'a ranked watchlist, not advice'}
      info={fromScreener ? 'The same scan as the Screener: stocks meeting at least 70% of a live strategy\'s conditions, each stock\'s best setup. Only setups with the entry on count in the forward test.' : rules ? `Picks come only from strategies graded ${rules.min_grade} or better. A ranked watchlist, paper only; often none.` : undefined} bare>
      {rules ? <Lead className="bf-picknote selectable" text={rules.note} label="Why picks are chosen this way" />
        : <p className="bf-picknote selectable" role="note">This brief was saved before picks came from graded strategies. Rebuild it to apply the new rule.</p>}
      {(['intraday', 'swing', 'bagger'] as const).filter((k) => k !== 'bagger' || rules?.max.bagger != null).map((kind) => {
        const list = brief.picks[kind] ?? []
        return (
          <div key={kind} className="bf-group" role="group" aria-label={`${KIND_LABEL[kind]} picks`}>
            <div className="bf-group-head">
              <h3>{KIND_LABEL[kind]} <span className="mute num">{list.length}{rules && !fromScreener ? ` of ${rules.max[kind]} max` : ''}</span></h3>
              {list.length ? null : <span className="mute">None today <Info label="Why none">{fromScreener ? `The Screener found no ${KIND_LABEL[kind].toLowerCase()} setup on these bars.` : `No ${KIND_LABEL[kind].toLowerCase()} setup from a qualifying strategy fired on this close.`}</Info></span>}
            </div>
            {list.length ? <div className="bf-rows">{list.map((p) => <PickRow key={p.symbol} p={p} stock={brief.stocks.find((s) => s.ticker === p.ticker)} />)}</div> : null}
          </div>
        )
      })}
      {rules ? <More label="Strategies behind the picks"><Sources rules={rules} /></More> : null}
    </Section>
  )
}

// ── 8. priority and risk map ────────────────────────────────────────────────
const TIERS: BriefTier[] = ['priority', 'speculative', 'wait', 'defensive']

/** No column width of its own: alone it takes the row, and the screen can stack it under the Daily view. */
export function RiskMapSection({ brief }: { brief: Brief }) {
  const pages = new Set(brief.stocks.map((s) => s.ticker))
  const tiers = brief.scorecard?.out_of_sample.tiers
  return (
    <Section title="Priority and risk map" aside={tiers ? 'out of sample' : undefined} info={tiers ? 'Out-of-sample 5-session moves from the scorecard.' : undefined}>
      <table className="rep-table bf-riskmap">
        <thead>
          <tr>
            <th scope="col">Group</th><th scope="col" className="bf-left">Names</th>
            {tiers ? <th scope="col" className="bf-left">Next 5 sessions, out of sample</th> : null}
          </tr>
        </thead>
        <tbody>
          {TIERS.map((t) => {
            const names = brief.risk_map[t] ?? []
            const f = tiers?.[t]?.fwd5
            return (
              <tr key={t}>
                <th scope="row">{TIER_LABEL[t]}</th>
                <td className="bf-left">
                  {names.length ? (
                    <ul className="bf-chips">
                      {names.map((n) => (
                        <li key={n}>
                          {pages.has(n)
                            ? <button type="button" className="bf-chip bf-chip-btn" onClick={() => scrollToStock(n)} title={`Go to the ${n} page`}>{n}</button>
                            : <span className="bf-chip">{n}</span>}
                        </li>
                      ))}
                    </ul>
                  ) : <span className="mute">None today</span>}
                </td>
                {tiers ? (
                  <td className="bf-left num">
                    {f ? <>Average move <b className={dir(f.mean_pct)}>{pct(f.mean_pct)}</b>, fell {rate(f.down_rate)} of the time <span className="mute">({fmtNum(f.stock_days, 0)} stock-days)</span></> : <span className="mute">No measure</span>}
                  </td>
                ) : null}
              </tr>
            )
          })}
        </tbody>
      </table>
    </Section>
  )
}
