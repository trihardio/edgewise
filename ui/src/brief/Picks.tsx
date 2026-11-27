// Brief sections: the picks (only setups fired by a strategy graded at the brief's floor or better (config/brief.yaml picks.min_grade, D); paper only, often none) and the
// priority and risk map.
// Nothing here places or simulates an order: the plan table is the plan, the position box on the chart is a drawing.
import { CircleCheck, CircleX } from 'lucide-react'
import type { Brief, BriefPick, BriefPickStrategy, BriefTier, Grade } from '../api'
import { Info } from '../components/ui'
import '../tester/tester.css' // .ts-grade, the Tester's grade box
import { fmtNum, fmtPrice } from '../lib/format'
import { dir, KIND_LABEL, pct, rate, scrollToStock, TIER_LABEL } from './fmt'
import { Chip, flowTone, Lead, Section } from './parts'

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

export function PickCard({ p }: { p: BriefPick }) {
  const pl = p.plan
  const away = (v: number) => pct(((v - pl.entry) / pl.entry) * 100, 1)
  const failing = p.risk_checks.filter((c) => !c.pass).map((c) => c.label)
  // briefs saved before the take-profit ladder have one target
  const tps = pl.targets?.length ? pl.targets
    : [{ label: 'Target', price: pl.target, gain_pct: ((pl.target - pl.entry) / pl.entry) * 100, r: pl.rr, lots: p.lots, share: 1, full_exit: true }]
  const rows: [string, string][] = [
    ['Entry', `Next open, about ${fmtPrice(p.symbol, pl.ref)}`],
    ['Stop', `${fmtPrice(p.symbol, pl.stop)} (${away(pl.stop)})`],
    ['Lots', p.lots == null ? '—' : fmtNum(p.lots, 0)],
    ['Position value', p.position_value == null ? '—' : `Rp${fmtNum(p.position_value, 0)}`],
    ['Loss at stop', p.loss_at_stop == null ? '—' : `Rp${fmtNum(p.loss_at_stop, 0)}`],
  ]
  return (
    <article className="rep-card bf-pick" aria-label={`${p.ticker} ${KIND_LABEL[p.kind]} pick`} onClick={() => scrollToStock(p.ticker)}>
      <header className="bf-pick-head">
        <button type="button" className="bf-link" onClick={(e) => { e.stopPropagation(); scrollToStock(p.ticker) }}
          aria-label={`${p.ticker}: go to its stock page below`}>
          <b>{p.ticker}</b>
        </button>
        <span className="mute bf-ellipsis">{p.name}</span>
        <span className="bf-chips">
          {p.strategy ? <Chip>{p.strategy.name} · grade {p.strategy.grade ?? 'none'}</Chip> : <Chip tone="warn">No strategy (old brief)</Chip>}
          <Chip>{TIER_LABEL[p.tier]}</Chip>
          <Chip tone={flowTone(p.flow_label)}>{p.flow_label}</Chip>
        </span>
      </header>
      <table className="rep-table bf-tps">
        <caption className="sr-only">{p.ticker} take-profit levels</caption>
        <thead><tr><th scope="col">Exit</th><th scope="col">Price</th><th scope="col">Gain</th><th scope="col">R</th><th scope="col">Sell</th></tr></thead>
        <tbody>
          {tps.map((t) => (
            <tr key={t.label}>
              <th scope="row">{t.label}{t.full_exit && tps.length > 1 ? <span className="mute"> · full exit</span> : null}</th>
              <td className="num">{fmtPrice(p.symbol, t.price)}</td>
              <td className="num up">{pct(t.gain_pct, 1)}</td>
              <td className="num">{fmtNum(t.r, 1)}R</td>
              <td className="num">{t.lots == null ? `${fmtNum(t.share * 100, 0)}%` : `${fmtNum(t.lots, 0)} lot${t.lots === 1 ? '' : 's'}`}</td>
            </tr>
          ))}
        </tbody>
      </table>
      <table className="rep-table bf-plan">
        <caption className="sr-only">{p.ticker} plan</caption>
        <tbody>
          {rows.map(([k, v]) => <tr key={k}><th scope="row">{k}{k === 'Entry' ? <Info label="About the stop and exits">Stop and exits keep these distances from the actual open.{pl.target_from ? ` Last exit: ${pl.target_from}.` : ''}</Info> : null}</th><td className="num">{v}</td></tr>)}
        </tbody>
      </table>
      {p.strategy ? <Evidence s={p.strategy} /> : null}
      <p><b>Hold:</b> {p.hold}</p>
      <Lead className="selectable" text={p.thesis} label="Thesis, in full" />
      {/* risk before reward: what would prove the trade wrong, and the best argument against it, stay in view */}
      {p.invalidation ? <Lead className="selectable" text={p.invalidation} prefix={<b>Invalidation: </b>} label="Invalidation, in full" /> : null}
      <Lead className="selectable" text={p.against} prefix={<b>Against: </b>} label="The case against, in full" />
      <p className="bf-risk" data-ok={p.risk_ok}>
        {p.risk_ok ? <CircleCheck size={14} strokeWidth={1.8} aria-hidden="true" /> : <CircleX size={14} strokeWidth={1.8} aria-hidden="true" />}
        <span>{p.risk_ok ? 'Risk checks pass' : `A risk check fails${failing.length ? `: ${failing.join('; ')}` : ''}`}</span>
      </p>
    </article>
  )
}

/** Why there are picks or none: every IDX strategy with its grade, and whether it may feed the picks. */
function Sources({ rules }: { rules: NonNullable<Brief['pick_rules']> }) {
  return (
    <section className="rep-card" aria-label="Strategies behind the picks">
      <header className="rep-card-head">
        <h3>Strategies that can make a pick</h3>
        <span className="mute">Strategy Tester grades</span>
      </header>
      <table className="rep-table bf-sources">
        <thead>
          <tr><th scope="col">Grade</th><th scope="col" className="bf-left">Strategy</th><th scope="col">Kind</th>
            <th scope="col">OOS trades</th><th scope="col">Expectancy</th><th scope="col" className="bf-left">Feeds picks?</th></tr>
        </thead>
        <tbody>
          {rules.strategies.map((s) => (
            <tr key={s.spec}>
              <td><GradeBox grade={s.grade} /></td>
              <th scope="row" className="bf-left">{s.name}</th>
              <td>{KIND_LABEL[s.kind]}</td>
              <td className="num">{s.oos_trades == null ? '—' : fmtNum(s.oos_trades, 0)}</td>
              <td className="num">{s.oos_expectancy_r == null ? '—' : `${fmtNum(s.oos_expectancy_r, 2)}R`}</td>
              <td className="bf-left">{s.eligible ? <b className="up">Yes</b> : <span className="mute selectable">No: {s.why}</span>}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </section>
  )
}

export function PicksSection({ brief }: { brief: Brief }) {
  const rules = brief.pick_rules
  return (
    <Section title="Picks" aside={rules ? `grade ${rules.min_grade} or better · paper only` : 'a ranked watchlist, not advice'}
      info={rules ? `Picks come only from strategies graded ${rules.min_grade} or better. A ranked watchlist, paper only; often none.` : undefined} bare>
      {rules ? <Lead className="bf-picknote selectable" text={rules.note} label="Why picks are chosen this way" />
        : <p className="bf-picknote selectable" role="note">This brief was saved before picks came from graded strategies. Rebuild it to apply the new rule.</p>}
      {(['intraday', 'swing', 'bagger'] as const).filter((k) => k !== 'bagger' || rules?.max.bagger != null).map((kind) => {
        const list = brief.picks[kind] ?? []
        return (
          <div key={kind} className="bf-group" role="group" aria-label={`${KIND_LABEL[kind]} picks`}>
            <div className="bf-group-head">
              <h3>{KIND_LABEL[kind]} <span className="mute num">{list.length}{rules ? ` of ${rules.max[kind]} max` : ''}</span></h3>
              {list.length ? null : <span className="mute">None today <Info label="Why none">No {KIND_LABEL[kind].toLowerCase()} setup from a qualifying strategy fired on this close.</Info></span>}
            </div>
            {list.length ? <div className="bf-picks">{list.map((p) => <PickCard key={p.symbol} p={p} />)}</div> : null}
          </div>
        )
      })}
      {rules ? <Sources rules={rules} /> : null}
    </Section>
  )
}

// ── 8. priority and risk map ────────────────────────────────────────────────
const TIERS: BriefTier[] = ['priority', 'speculative', 'wait', 'defensive']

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
