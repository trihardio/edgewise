// Brief sections about the market as a whole: the IHSG daily view, the morning check against the US night,
// outside markets and headlines.
import { useMemo, type CSSProperties, type ReactNode } from 'react'
import type { Brief, BriefCall, BriefLevel } from '../api'
import { cssVar } from '../components/PriceChart'
import { More } from '../components/ui'
import { fmtNum } from '../lib/format'
import { BriefChart, type BriefBand, type BriefLine } from './BriefChart'
import { Push } from './Call'
import { dir, longDate, pct, rate, shortDate } from './fmt'
import { Key, Lead, Section, Tile } from './parts'

const NF0 = (v: number | null | undefined) => fmtNum(v, 0)
const NO_SHAPES: never[] = [] // one array for every render: a new one would rebuild the chart

type TileRow = { label: string; value: ReactNode; note?: ReactNode; info?: ReactNode }

/** The IHSG's close, bias, next-session bands and ATR. One list, shown as tiles on top (older briefs) or inside the panel. */
function indexTiles(brief: Brief): TileRow[] {
  const ix = brief.index
  const sc = brief.scorecard
  const r = ix.range_next
  const band = (lo: number | null | undefined, hi: number | null | undefined) => (lo == null || hi == null ? '—' : `${NF0(lo)} – ${NF0(hi)}`)
  const held = (key: '50' | '80') => sc?.out_of_sample.range?.[key]
  const meaning = (key: '50' | '80') => {
    const h = held(key)
    return (
      <span>
        Built to hold the next session&apos;s low and high {key}% of the time.
        {h ? ` Measured out of sample: both held ${rate(h.both_held, 1)} of ${fmtNum(h.sessions, 0)} sessions.` : ''}
      </span>
    )
  }
  return [
    { label: 'Close', value: fmtNum(ix.close, 2), note: <span className={`num ${dir(ix.change_pct)}`}>{pct(ix.change_pct)} on the day</span> },
    { label: 'Bias', value: <span className="bf-val-sm">{ix.bias}</span> },
    { label: 'Next session, 80% band', value: band(r.low80, r.high80), note: held('80') ? `held ${rate(held('80')!.both_held, 1)} of ${fmtNum(held('80')!.sessions, 0)}` : undefined, info: meaning('80') },
    { label: 'Next session, 50% band', value: band(r.low50, r.high50), note: held('50') ? `held ${rate(held('50')!.both_held, 1)} of ${fmtNum(held('50')!.sessions, 0)}` : undefined, info: meaning('50') },
    { label: 'ATR', value: ix.atr_pct == null ? '—' : `${fmtNum(ix.atr_pct, 2)}%`, info: 'Average true range over 14 sessions, as % of the close.' },
  ]
}

// ── 2. IHSG daily view ──────────────────────────────────────────────────────
/** `tiles`: show the figure tiles in the panel (when the screen's top row is the call, not these). */
export function IndexSection({ brief, tiles = true }: { brief: Brief; tiles?: boolean }) {
  const ix = brief.index
  const lines = useMemo<BriefLine[]>(() => {
    const up = cssVar('--up'), dn = cssVar('--down')
    return [
      ...ix.resistances.map((l, i) => ({ price: l.price, title: `R${i + 1}`, color: dn })),
      ...ix.supports.map((l, i) => ({ price: l.price, title: `S${i + 1}`, color: up })),
    ]
  }, [ix.resistances, ix.supports])
  const bands = useMemo<BriefBand[]>(() => {
    const r = ix.range_next, c = cssVar('--ind-3')
    const out: BriefBand[] = []
    if (r.low80 != null && r.high80 != null) out.push({ low: r.low80, high: r.high80, label: '80%', color: c, alpha: 0.1, above: true })
    if (r.low50 != null && r.high50 != null) out.push({ low: r.low50, high: r.high50, label: '50%', color: c, alpha: 0.16 })
    return out
  }, [ix.range_next])

  const levels: { label: string; l: BriefLevel }[] = [
    ...ix.resistances.map((l, i) => ({ label: `Resistance ${i + 1}`, l })).reverse(),
    ...ix.supports.map((l, i) => ({ label: `Support ${i + 1}`, l })),
  ]

  return (
    <Section title="IHSG daily view" plain="The Indonesian market index on one chart, with the prices where it has stopped before and the usual range for the next day." aside={ix.name}>
      {tiles ? (
        <ul className="rep-tiles">
          {indexTiles(brief).map((t) => <Tile key={t.label} label={t.label} value={t.value} note={t.note} info={t.info} />)}
        </ul>
      ) : null}
      <div className="bf-split">
        <div className="bf-pane">
          <p className="bf-legend">
            <Key colour="var(--ind-2)">MA20</Key>
            <Key colour="var(--ind-3)">MA50</Key>
            {ix.ma200_line && <Key colour="var(--ind-4)">MA200</Key>}
            <Key colour="var(--up)" kind="level">Support</Key>
            <Key colour="var(--down)" kind="level">Resistance</Key>
            <span className="bf-key"><i className="bf-swatch" aria-hidden="true" />Next-session 80% and 50% bands</span>
          </p>
          <BriefChart candles={ix.candles} ma20={ix.ma20_line} ma50={ix.ma50_line} ma200={ix.ma200_line} shapes={ix.drawings ?? NO_SHAPES} tick={0.01} symbol="IDX:COMPOSITE"
            decimals={2} height={360} visible={63} controls extraLines={lines} bands={bands} label="IHSG daily candles with its averages, supports, resistances, trend lines, Fibonacci grid, patterns and the next-session range" />
        </div>
        <div className="bf-side">
          <table className="rep-table bf-levels">
            <thead><tr><th scope="col">Level</th><th scope="col">Price</th><th scope="col">Distance</th><th scope="col" className="bf-left">What it is</th></tr></thead>
            <tbody>
              {levels.map(({ label, l }) => (
                <tr key={label}>
                  <th scope="row">{label}</th>
                  <td className="num">{fmtNum(l.price, 2)}</td>
                  <td className={`num ${dir(l.pct)}`}>{pct(l.pct)}</td>
                  <td className="bf-left">{l.why}</td>
                </tr>
              ))}
            </tbody>
          </table>
          <Lead className="bf-scenario selectable" text={ix.scenario} />
          {ix.behaviour && (() => {
            const b = ix.behaviour
            return (
              <>
                <p className="bf-scenario selectable"><b>How the IHSG behaves</b> (last {b.sessions} sessions): {b.regime}</p>
                <More label="Autocorrelation, volatility and tails">
                  <p>
                    {b.returns_autocorr ? "The index's daily moves carry into the next session more than chance (likely thinly traded members that catch up a day late). " : ''}
                    {b.vol_clusters && b.vol_state ? `Volatility clusters and is ${b.vol_state} now (${fmtNum(b.vol20_pct, 0)}% annualised over 20 sessions, above ${fmtNum(b.vol_rank_pct ?? 0, 0)}% of the last year)${b.vol_state === 'high' ? ': widen stops or cut size' : ''}. ` : ''}
                    Tails: excess kurtosis {fmtNum(b.excess_kurtosis, 1)}, so gaps through stops happen far more than a normal curve says.
                  </p>
                </More>
              </>
            )
          })()}
        </div>
      </div>
    </Section>
  )
}

// ── 3. tomorrow morning check ───────────────────────────────────────────────
/** Row of the five-row morning table that a given S&P 500 move falls in. */
const nightRow = (p: number) => (p <= -1 ? 0 : p <= -0.25 ? 1 : p < 0.25 ? 2 : p < 1 ? 3 : 4)

/** `wide`: take the whole row (a past date has no call beside it). */
export function MorningSection({ brief, call, wide }: { brief: Brief; call?: BriefCall; wide?: boolean }) {
  const night = call?.horizons.find((h) => h.key === 'next')?.if_night
  const rows = brief.morning_check
  const k = brief.night_known
  const hit = k && rows.length === 5 ? nightRow(k.spx_pct) : -1
  return (
    <Section cols={wide ? undefined : 5} title="Tomorrow morning check" aside="check before the open" info="This brief is written before the US session. Check this table before the open.">
      <p className="bf-lead">
        {k ? (
          <b>S&amp;P 500 closed <span className={`num ${dir(k.spx_pct)}`}>{pct(k.spx_pct)}</span> on {longDate(k.bar_date)}.</b>
        ) : (
          <span className="mute">The US session has not closed yet, so no row is marked.</span>
        )}
      </p>
      <table className="rep-table bf-morning">
        <thead>
          <tr>
            <th scope="col">If the S&amp;P 500 …</th>
            <th scope="col">Sessions</th>
            <th scope="col">IHSG closed up</th>
            <th scope="col">Average move</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((r, i) => (
            <tr key={r.if} data-hit={i === hit || undefined} aria-current={i === hit ? 'true' : undefined}>
              <th scope="row">
                {r.if.replace(/^S&P 500 /, '')}
                {i === hit ? <span className="bf-chip bf-chip-now">Last night</span> : null}
              </th>
              <td className="num">{fmtNum(r.sessions, 0)}</td>
              <td className="num"><span className="bf-rate" aria-hidden="true"><i style={{ width: `${(r.up_rate ?? 0) * 100}%` }} /></span>{rate(r.up_rate)}</td>
              <td className={`num ${dir(r.avg_move_pct)}`}>{pct(r.avg_move_pct)}</td>
            </tr>
          ))}
        </tbody>
      </table>
      {night ? (
        <div className="bf-night selectable" role="group" aria-label="What the call becomes for each US close">
          <b className="bf-night-title">What our call becomes if the S&amp;P 500 closes at</b>
          <ul>{night.map((g) => (
            <li key={g.night_pct}><span className="num">{g.night_pct > 0 ? '+' : g.night_pct < 0 ? '−' : ''}{fmtNum(Math.abs(g.night_pct), 0)}%</span>
              <b>{g.call}</b><span className="num mute">{rate(g.p_up)} up</span></li>))}</ul>
        </div>) : null}
      {call ? <Push c={call} /> : null}
      <p className="mute bf-fine">Before 09:00: find the row the S&amp;P 500 closed in, then see how often the IHSG rose after nights like it. The bar&apos;s middle mark is a coin toss, 50%.</p>
    </Section>
  )
}

// ── 4. outside markets and headlines ────────────────────────────────────────
const closeFmt = (v: number) => fmtNum(v, v >= 10000 ? 0 : v >= 1000 ? 1 : 2)

export function OutsideSection({ brief, tz, wide }: { brief: Brief; tz: string; wide?: boolean }) {
  const when = (t: number | null) =>
    t ? new Intl.DateTimeFormat('en-GB', { timeZone: tz, day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit', hour12: false }).format(new Date(t * 1000)) : '—'
  return (
    <Section cols={wide ? undefined : 5} title="Outside markets" aside="final at 16:30" info="Each market's last close, final at 16:30 Jakarta.">
      <ul className="rep-tiles bf-mkts" style={{ '--cols': [6, 5, 4, 3].find((c) => brief.outside.length % c === 0) ?? 4 } as CSSProperties}>
        {brief.outside.map((o) => (
          <Tile key={o.symbol} label={o.label} value={closeFmt(o.close)}
            note={<span><b className={`num ${dir(o.change_pct)}`}>{pct(o.change_pct)}</b> · <span className="num">{shortDate(o.bar_date)}</span></span>} />
        ))}
      </ul>
      <h3 className="bf-sub">Headlines</h3>
      {brief.headlines.length ? (
        <ul className="bf-news">
          {brief.headlines.map((h) => (
            <li key={h.url}>
              <a href={h.url} target="_blank" rel="noreferrer">{h.title}</a>
              <span className="mute num">{h.source} · {when(h.published)}</span>
            </li>
          ))}
        </ul>
      ) : (
        <p className="mute">Headlines are fetched for the newest brief only.</p>
      )}
    </Section>
  )
}
