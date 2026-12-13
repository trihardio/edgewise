// Quant → Macro: the forces behind every market at once. Liquidity, credit, real yields, the dollar and the curve from
// FRED (src/edgewise/quant/macro.py), each shown as it was known on the day (publication lag applied). Each panel
// states what Edgewise measured for it on 2026-11-25 (vault note "Market Theories"): context, not signals.
import { api, useQuery, type QuantMacro } from '../api'
import { Info, More } from '../components/ui'
import { fmtNum, fmtSigned } from '../lib/format'
import { LineChart, Panel, PanelSkeletons, RangeBar, Ready, type Line } from './charts'
import { fmtDay } from './format'
import { Sentiment } from './Sentiment'

type Item = QuantMacro['items'][number]
interface Copy {
  title: string; src: string; val: (v: number) => string; chg: (v: number) => string
  /** what a rising value means, what a falling value means */
  up: string; down: string; what: string; tested: string
}
const pp = (v: number) => `${fmtSigned(v, 2)} pts`
const COPY: Record<string, Copy> = {
  liquidity: {
    title: 'Net liquidity', src: 'Fed assets − Treasury account − reverse repo', val: (v) => `$${fmtNum(v / 1000, 2)} tn`, chg: (v) => `${fmtSigned(v, 0)} bn`,
    up: 'More dollars are free to buy assets.', down: 'Dollars are being drained from markets.',
    what: 'The Fed balance sheet minus cash parked at the Treasury and in reverse repo: the dollars left in the banking system.',
    tested: 'Rising over 13 weeks → Bitcoin next month +6.0 points in-sample, +6.5 out-of-sample (25 cases, interval −0.6 to +13.4). Same sign twice, too few cases: on trial in the screener.',
  },
  hy_oas: {
    title: 'High-yield credit spread', src: 'ICE BofA US high-yield OAS', val: (v) => `${fmtNum(v, 2)}%`, chg: pp,
    up: 'Wider than 13 weeks ago: lenders want more to hold weak companies.', down: 'Narrower than 13 weeks ago: credit has eased.',
    what: 'The extra yield over Treasuries that junk-rated companies pay. It widens early when funding gets tight.',
    tested: 'Not tested by Lemma. Read it with the Baa spread beside it.',
  },
  baa: {
    title: 'Baa credit spread', src: "Moody's Baa yield − 10-year Treasury", val: (v) => `${fmtNum(v, 2)} pts`, chg: pp,
    up: 'Wider than 13 weeks ago: investment-grade credit is under pressure.', down: 'Narrower than 13 weeks ago.',
    what: 'The same idea for the lowest investment-grade companies, with a history back to 1986.',
    tested: 'Widening over 20 days → S&P 500 next month +2.16 points (interval −0.4 to +4.7): if anything a rebound, not a warning.',
  },
  real10y: {
    title: 'Real 10-year yield', src: '10-year TIPS', val: (v) => `${fmtNum(v, 2)}%`, chg: pp,
    up: 'Cash pays more after inflation: a headwind for gold and long-duration stocks.', down: 'Cash pays less after inflation: a tailwind for gold.',
    what: 'What a 10-year Treasury pays after inflation. It is the price of waiting, so everything that pays later is valued against it.',
    tested: 'Rising → gold next month −0.58 points (interval −2.7 to +1.6). It explains same-day moves (correlation about −0.5) and predicts nothing.',
  },
  dollar: {
    title: 'Broad dollar', src: 'Fed trade-weighted index, weekly release', val: (v) => fmtNum(v, 1), chg: (v) => fmtSigned(v, 1),
    up: 'A stronger dollar tightens conditions for emerging markets, the rupiah and commodities.', down: 'A weaker dollar eases them.',
    what: 'The dollar against the currencies of US trading partners.',
    tested: 'Above its 100-day average → gold, Bitcoin and IHSG next month: every interval covers zero.',
  },
  slope_10y3m: {
    title: 'Yield curve, 10y − 3m', src: 'Treasury constant maturities', val: (v) => `${fmtSigned(v, 2)} pts`, chg: pp,
    up: 'Steeper than 13 weeks ago.', down: 'Flatter than 13 weeks ago.',
    what: 'Long yields minus short yields. Below zero (inverted) has preceded US recessions, by quarters to years.',
    tested: 'Inverted → S&P 500 next month +0.99 points out-of-sample, the opposite sign of in-sample. A slow flag, not a timing tool.',
  },
  slope_10y2y: {
    title: 'Yield curve, 10y − 2y', src: 'Treasury constant maturities', val: (v) => `${fmtSigned(v, 2)} pts`, chg: pp,
    up: 'Steeper than 13 weeks ago.', down: 'Flatter than 13 weeks ago.',
    what: "The desk's favourite slope: it moves with what the market expects the Fed to do over two years.",
    tested: 'Not tested separately from 10y − 3m.',
  },
  policy: {
    title: 'Fed funds target range', src: 'FOMC target range, upper and lower limit', val: (v) => `${fmtNum(v - 0.125, 2)}–${fmtNum(v + 0.125, 2)}%`, chg: pp,
    up: 'Raised in the last 13 weeks: borrowing got dearer.', down: 'Cut, or held, over the last 13 weeks.',
    what: 'The range the Fed sets for overnight lending between banks. Every other dollar rate is priced off it.',
    tested: 'Not a signal: it moves only at FOMC meetings, and markets price the move before it happens (see Priced Fed move).',
  },
  effr: {
    title: 'Effective fed funds rate', src: 'New York Fed, EFFR', val: (v) => `${fmtNum(v, 2)}%`, chg: pp,
    up: 'Overnight bank lending got dearer.', down: 'Overnight bank lending got cheaper.',
    what: 'The rate banks actually paid each other overnight. It should sit inside the target range; drifting to the top means reserves are getting scarce.',
    tested: 'Not tested by Lemma. Read it against the target range above.',
  },
  sofr: {
    title: 'SOFR', src: 'New York Fed, secured overnight financing rate', val: (v) => `${fmtNum(v, 2)}%`, chg: pp,
    up: 'Overnight cash against Treasuries got dearer.', down: 'Overnight cash against Treasuries got cheaper.',
    what: 'The cost of borrowing cash overnight with Treasuries as collateral. Most US loans and derivatives are priced off it.',
    tested: 'Not tested by Lemma. Read it with the funding gap beside it.',
  },
  funding_gap: {
    title: 'Funding gap, SOFR − EFFR', src: 'SOFR minus EFFR', val: (v) => `${fmtSigned(v, 0)} bp`, chg: (v) => `${fmtSigned(v, 0)} bp`,
    up: 'Repo dearer against fed funds than 13 weeks ago: cash is tighter.', down: 'Repo cheaper against fed funds than 13 weeks ago.',
    what: 'Secured cash should cost less than unsecured. SOFR above EFFR means collateralised cash is scarce; month and quarter ends spike on their own.',
    tested: 'Not tested by Lemma. A strain flag, read over weeks, not on one month-end day.',
  },
  priced_1y: {
    title: 'Priced Fed move, 1 year', src: '1-year Treasury bill − EFFR', val: (v) => pp(v), chg: pp,
    up: 'Fewer cuts, or more hikes, priced than 13 weeks ago.', down: 'More cuts priced than 13 weeks ago.',
    what: 'What the bill market expects the policy rate to average over the next year, against today. Negative = cuts priced. A free proxy for FOMC pricing; fed funds futures are not free.',
    tested: 'Against the EFFR that followed, 2001-2025, weekly: correlation 0.79; when it priced 0.25 points or more, the direction was right 86% of the time (549 weeks, overlapping, about 25 independent years). It forecasts the Fed, not stocks.',
  },
}
const day = (t: number) => fmtDay(new Date(t * 1000).toISOString().slice(0, 10))

function Series({ it, full }: { it: Item; full: boolean }) {
  const c = COPY[it.key]
  if (!c) return null
  const lines: Line[] = [{ key: it.key, label: c.title, cls: 'is-s1', pts: it.series }]
  const lo = it.series[0][0], hi = it.series[it.series.length - 1][0], span = hi - lo
  return (
    <Panel title={c.title} cls={full ? 'is-full' : ''} info={<Info label={`About ${c.title}`}>
      <b>{c.src}</b><br />{c.what}<br />{it.chg_13w >= 0 ? c.up : c.down}<br />Weekly, three years. Hover the chart for a date.
    </Info>}>
      <p className="q-lead is-macro"><b className="figure num">{c.val(it.last)}</b>
        <span>{c.chg(it.chg_13w)} over 13 weeks, {c.chg(it.chg_4w)} over 4</span></p>
      <LineChart lines={lines} h={170} xDomain={[lo, hi]} xTicks={[0.08, 0.5, 0.92].map((f) => lo + f * span)} xFmt={day} yFmt={(y) => fmtNum(y, Math.abs(y) >= 100 ? 0 : 1)}
        label={`${c.title}, weekly, three years`} idle="Hover for a date" tip={(x, ys) => <>{day(x)} · <b>{ys[0] === null ? '—' : c.val(ys[0])}</b></>} />
      <p className="q-keyline num">3-year range {c.val(it.lo)} <RangeBar pos={it.pos} label={`${c.title} is ${it.pos === null ? 'flat' : `${Math.round(it.pos * 100)}% of the way`} from its 3-year low to its high`} /> {c.val(it.hi)}</p>
      <p className="q-verdict is-macro"><span className="clamp-2" title={c.tested}><b>Measured.</b> {c.tested}</span></p>
    </Panel>
  )
}

export function Macro() {
  const q = useQuery('q:macro', api.quant.macro, 60 * 60_000)
  return (
    <>
    <Sentiment />
    <Ready q={q} h={520} failed="FRED did not answer" fallback={<div className="q-grid"><PanelSkeletons n={3} blocks={[40, 160, 40]} /></div>}>{(m) => (
      <>
        <div className="q-grid">{m.items.map((it, i) => <Series key={it.key} it={it} full={i === m.items.length - 1 && m.items.length % 3 === 1} />)}</div>
        <div className="q-foot"><More label="Source and method">
          <p className="q-note">Source: FRED (Federal Reserve Bank of St. Louis), free, read at most twice a day. Each value is placed on the day a trader could first
            have seen it, as of {fmtDay(m.asof)}: yields, spreads, the Fed target and the New York Fed rates the next business day, the Fed balance sheet two days after its Wednesday, the dollar index up to a week late.
            The measurements are from Lemma's own study of 2026-11-25, last 30% of each history held out. These series explain the weather; none earned a place as a trade signal.</p>
        </More></div>
      </>)}</Ready>
    </>
  )
}
