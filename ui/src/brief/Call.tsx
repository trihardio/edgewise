// Brief → IHSG call: bullish or bearish for the next session, the one after and the next five sessions, each with
// the out-of-sample record that says how far to trust it (GET /api/brief/call, src/edgewise/brief/predict.py), and a
// button that opens the Monte Carlo market simulation (GET /api/brief/simulation). Fetched live, so the morning
// call appears by itself once the US session has closed.
import { useEffect, useRef, useState, type CSSProperties, type ReactNode } from 'react'
import { api, useQuery, type Query, type BriefCall, type BriefSimulation, type CallRead } from '../api'
import { Info, More, Notice, Skeleton, usePresence } from '../components/ui'
import { fmtNum } from '../lib/format'
import { pct, rate, shortDate } from './fmt'
import { ModelScore } from './ModelScore'
import { Chip, Section, Tile } from './parts'

const HORIZON = { next: 'Next session', after: 'The session after', week: 'Next 5 sessions' } as const
const NAME: Record<string, string> = {
  m_spx: 'S&P 500 overnight', m_ndx: 'Nasdaq overnight', m_eem: 'Emerging-market stocks overnight', m_eido: 'Indonesia ETF (EIDO) overnight',
  m_vix: 'VIX overnight', m_usdidr: 'USD/IDR overnight', m_dxy: 'Dollar index overnight', m_wti: 'Oil overnight', m_us10y: 'US 10-year yield overnight',
  m_asia_open: 'Tokyo, Seoul and Taipei opening gap',
  e_ihsg_r1: "IHSG's move today", e_ihsg_r5: "IHSG's last 5 sessions", e_ihsg_d20: 'IHSG against its MA20', e_ihsg_d200: 'IHSG against its MA200',
  e_ihsg_vol20: "IHSG's volatility", e_asia_r1: 'Asian markets today', e_ihsg_vs_asia: 'IHSG against Asia today', e_spx_r1: 'S&P 500, last session',
  e_spx_r5: 'S&P 500, 5 sessions', e_vix_lvl: 'VIX level', e_vix_r5: 'VIX, 5 sessions', e_usdidr_r5: 'USD/IDR, 5 sessions', e_dxy_r5: 'Dollar index, 5 sessions',
  e_us10y_r5: 'US 10-year yield, 5 sessions', e_eem_r5: 'Emerging-market stocks, 5 sessions', e_wti_r5: 'Oil, 5 sessions',
}
const tone = (r: CallRead) => (r.call === 'No call' ? undefined : r.side === 'bullish' ? 'up' : 'dn')

/** One reading: the call, its probability, and the measured record that backs or denies it. */
function Read({ r, label }: { r: CallRead; label: string }) {
  const rec = r.record, mc = r.monte_carlo
  const gain = (rec.hit - rec.always_up) * 100
  return (
    <td>
      <span className="bf-call"><Chip tone={tone(r)}>{r.call}</Chip> <b className="num">{rate(r.p_up)}</b> <span className="mute">chance up</span></span>
      <span className="bf-call-note mute">
        {r.edge ? <>Right <b>{rate(rec.hit, 1)}</b> of {fmtNum(rec.n, 0)} calls</> : <b>No edge: coin flip</b>}
        <Info label={`${label}: the measured record`}>
          {r.edge
            ? <>{label}: right <b>{rate(rec.hit, 1)}</b> of {fmtNum(rec.n, 0)} calls since {rec.from.slice(0, 4)} (always saying up: {rate(rec.always_up, 1)}).
              {r.tier?.hit != null && <> Calls this sure: <b>{rate(r.tier.hit)}</b> of {fmtNum(r.tier.n, 0)}.</>}</>
            : <>{label}: <b>no edge</b>. Right {rate(rec.hit, 1)} of {fmtNum(rec.n, 0)}, against {rate(rec.always_up, 1)} for always saying up
              ({gain >= 0 ? '+' : '−'}{fmtNum(Math.abs(gain), 1)} pts, luck alone reaches {rate(mc.luck_95, 1)}). Treat as a coin flip.</>}
        </Info>
      </span>
    </td>
  )
}

// ── Monte Carlo pop-up ───────────────────────────────────────────────────────

function Fan({ s }: { s: BriefSimulation }) {
  const W = 620, H = 260, L = 8, R = 58, T = 10, B = 22
  const all = [...s.bands.p5, ...s.bands.p95, s.close]
  const lo = Math.min(...all), hi = Math.max(...all), span = hi - lo || 1
  const x = (d: number) => L + (d / s.days) * (W - L - R)
  const y = (v: number) => T + ((hi - v) / span) * (H - T - B)
  const line = (v: number[]) => [`${x(0)},${y(s.close)}`, ...v.map((p, i) => `${x(i + 1).toFixed(1)},${y(p).toFixed(1)}`)].join(' ')
  const area = (a: number[], b: number[]) => `${line(a)} ${[...b].map((p, i) => `${x(i + 1).toFixed(1)},${y(p).toFixed(1)}`).reverse().join(' ')} ${x(0)},${y(s.close)}`
  const ticks = [lo, lo + span / 2, hi]
  return (
    <svg className="bf-fan" viewBox={`0 0 ${W} ${H}`} role="img"
      aria-label={`Simulated IHSG paths for ${s.days} sessions. Middle path ends near ${fmtNum(s.bands.p50[s.days - 1], 0)}; 9 in 10 paths end between ${fmtNum(s.bands.p5[s.days - 1], 0)} and ${fmtNum(s.bands.p95[s.days - 1], 0)}.`}>
      {ticks.map((v) => <g key={v}><line className="bf-fan-grid" x1={L} x2={W - R} y1={y(v)} y2={y(v)} /><text x={W - R + 6} y={y(v)} dy="0.32em">{fmtNum(v, 0)}</text></g>)}
      {[1, 5, 10, 21].filter((d) => d <= s.days).map((d) => <text key={d} x={x(d)} y={H - 6} textAnchor="middle">{d}d</text>)}
      <clipPath id="bf-fan-clip"><rect x={L} y={T} width={W - L - R} height={H - T - B} /></clipPath>
      <g clipPath="url(#bf-fan-clip)">{/* a single path may leave the 9-in-10 range: it is cut at the frame, not drawn over the axis */}
        <polygon className="bf-fan-wide" points={area(s.bands.p95, s.bands.p5)} />
        <polygon className="bf-fan-mid" points={area(s.bands.p75, s.bands.p25)} />
        {s.sample.slice(0, 30).map((p, i) => <polyline key={i} className="bf-fan-path" points={line(p)} />)}
        <polyline className="bf-fan-median" points={line(s.bands.p50)} />
      </g>
      <line className="bf-fan-now" x1={L} x2={W - R} y1={y(s.close)} y2={y(s.close)} />
    </svg>
  )
}

function Simulation({ open, onClose }: { open: boolean; onClose: () => void }) {
  const ref = useRef<HTMLDialogElement>(null)
  const q = useQuery<BriefSimulation>('brief:sim', () => api.briefSimulation(21))
  useEffect(() => { // stays mounted for the dialog's exit (base.css fades it out), so open and close are driven from here
    const d = ref.current
    if (!d) return
    if (open && !d.open) d.showModal()
    if (!open && d.open) d.close()
  }, [open])
  const s = q.data
  return (
    <dialog ref={ref} className="bf-dialog" aria-label="IHSG Monte Carlo simulation" onClose={onClose}
      onClick={(e) => { if (e.target === ref.current) ref.current?.close() }}>
      <header className="bf-dialog-head">
        <h2>IHSG Monte Carlo simulation
          {s && <Info label="How the simulation is built">Each simulated day is a real past IHSG day drawn at random, crash days included, scaled to today's
            volatility ({fmtNum(s.vol_next_pct, 2)}% a day; usual {fmtNum(s.vol_usual_pct, 2)}%). This sizes risk; it does not call direction: its
            "closes higher" odds sit near 50% by construction, and rerun on the past its 5-session up-or-down guess was right {rate(s.check.hit)} of the
            time. A shock with no precedent in the {fmtNum(s.window, 0)} sessions since {s.from.slice(0, 4)} is not in the draw. Method: filtered
            historical simulation (GARCH volatility, real past days as shocks). "Range held before": on {s.check.n} reruns since {s.check.since.slice(0, 4)}, the
            close 5 sessions later was inside the 9-in-10 range {rate(s.check.inside90)} of the time (target 90%) and inside the half range {rate(s.check.inside50)} (target 50%).</Info>}
        </h2>
        <button type="button" className="btn btn-quiet btn-sm" onClick={() => ref.current?.close()}>Close</button>
      </header>
      {!s ? (q.error ? <Notice title="The simulation did not run">{q.error.message}</Notice> : <Skeleton h={320} />) : (
        <>
          <p className="mute num selectable">{fmtNum(s.paths, 0)} paths · next {s.days} sessions · from {fmtNum(s.close, 2)} ({shortDate(s.date)})</p>
          <Fan s={s} />
          <p className="bf-fan-key mute" aria-hidden="true">
            <span><i className="is-wide" />9 in 10 paths</span><span><i className="is-mid" />Half the paths</span>
            <span><i className="is-median" />Middle path</span><span><i className="is-path" />30 single paths</span>
          </p>
          <table className="rep-table">
            <caption className="sr-only">Simulated outcomes by sessions ahead</caption>
            <thead><tr><th scope="col" className="bf-left">Sessions ahead</th><th scope="col">Closes higher</th><th scope="col">9-in-10 range</th>
              <th scope="col">Middle</th><th scope="col">Down 3% or more</th><th scope="col">Up 3% or more</th></tr></thead>
            <tbody>{s.at.map((a) => (
              <tr key={a.days}><th scope="row" className="bf-left">{a.days}</th><td className="num">{rate(a.up)}</td>
                <td className="num">{fmtNum(a.p5, 0)} – {fmtNum(a.p95, 0)}</td><td className="num">{fmtNum(a.p50, 0)}</td>
                <td className="num dn">{rate(a.down3)}</td><td className="num up">{rate(a.up3)}</td></tr>))}</tbody>
          </table>
          <ul className="rep-tiles">
            <Tile label="Touches −5%" value={rate(s.touch.down5)} tone="dn" note={`in ${s.days} sessions · −10%: ${rate(s.touch.down10)}`} />
            <Tile label="Touches +5%" value={rate(s.touch.up5)} tone="up" note={`in ${s.days} sessions`} />
            <Tile label="A single −5% day" value={rate(s.crash_day, 1)} note={`worst real day: ${pct(s.worst_seen_pct, 1)}`} />
            <Tile label="Range held before" value={rate(s.check.inside90)} note={`target 90% · half-range ${rate(s.check.inside50)}`} />
          </ul>
        </>
      )}
    </dialog>
  )
}

// ── the panel ────────────────────────────────────────────────────────────────

/** The live reading for the next session: the 08:45 one once the US session is in, else the 16:30 one. */
export const liveRead = (c: BriefCall) => {
  const next = c.horizons.find((h) => h.key === 'next')!
  return c.night_in ? next.morning : next.evening
}
/** The call in a few words, for the title strip. */
export const callWords = (c: BriefCall) => { const l = liveRead(c); return `${l.call} ${rate(l.p_up)}` }

const T = ({ label, value, note, info, tone, className }: { label: string; value: ReactNode; note?: ReactNode; info?: ReactNode; tone?: string; className?: string }) => (
  <div className={className ? `tile ${className}` : 'tile'}>
    <span>{label}{info ? <Info label={`About ${label}`}>{info}</Info> : null}</span>
    <b className={`num ${tone ?? ''}`}>{value}</b>
    {note ? <small>{note}</small> : null}
  </div>
)

/** The day's answer as tiles: the next-session call with its chance, then the measured hit rates that back it. */
export function CallTiles({ c }: { c: BriefCall }) {
  const next = c.horizons.find((h) => h.key === 'next')!
  const live = liveRead(c)
  const m = next.morning.record, mc = next.morning.monte_carlo
  const tiers = m.tiers.filter((t) => t.hit !== null && t.edge >= 0.1)
  return (
    <div className="tiles bf-tiles bf-tiles-n" style={{ '--n': 5 + tiers.length, '--m': 4 + tiers.length } as CSSProperties /* the call tile is two cells wide on wide screens (--n cells), one on the middle ones (--m): every row is full */}>
      <T className="bf-tile-call" label={HORIZON.next} value={live.call} tone={tone(live)} note={`${rate(live.p_up)} chance of a higher close than ${fmtNum(c.close, 2)}`}
        info={c.night_in
          ? <>The US session of {shortDate(c.us_bar)} is in. Calls this sure were right {live.tier?.hit != null ? rate(live.tier.hit) : rate(m.hit)} of the time since {m.from.slice(0, 4)}.</>
          : <>This is the 16:30 reading, which has <b>no measured edge</b>. The call that works comes at 08:45, after the US close; the table below shows what it will say for each kind of US night.</>} />
      <T label="Best honest hit rate" value={rate(m.hit, 1)} note={`at 08:45, ${fmtNum(m.n, 0)} calls`}
        info={`Next session at 08:45, ${fmtNum(m.n, 0)} calls ${m.from.slice(0, 4)}–${m.to.slice(0, 4)}; Monte Carlo range ${rate(mc.interval[0], 1)} to ${rate(mc.interval[1], 1)}.`} />
      <T label="Always saying up" value={rate(m.always_up, 1)} note="the bar to beat" info={`Luck alone reaches ${rate(mc.luck_95, 1)} in 1 run of 20.`} />
      {tiers.map((t) => (
        <T key={t.edge} label={`${fmtNum(50 + t.edge * 100, 0)}% sure or more`} value={rate(t.hit)} note={`${rate(t.share)} of days · ${fmtNum(t.n, 0)} calls`}
          info={`When ${fmtNum(50 + t.edge * 100, 0)}% sure or more: right ${rate(t.hit)} of the time, on ${rate(t.share)} of days (${fmtNum(t.n, 0)} calls).`} />))}
      <T label="Days moving 2%+" value={rate(m.big_days.hit)} note={`${fmtNum(m.big_days.n, 0)} days · ${rate(m.big_days.down_share)} falls`}
        info={`Days that moved 2% or more: ${fmtNum(m.big_days.n, 0)} such days; ${rate(m.big_days.down_share)} of them were falls.`} />
    </div>
  )
}

function Body({ c }: { c: BriefCall }) {
  const next = c.horizons.find((h) => h.key === 'next')!
  const live = liveRead(c)
  const miss = c.largest_moves.find((x) => !x.called && x.move_pct < 0) // the largest fall the model did not see coming
  const drivers = live.drivers.filter((d) => Math.abs(d.push) >= 0.02)
  return (
    <>
      <div className="bf-scroll">
      <table className="rep-table bf-calls">
        <caption className="sr-only">Direction call by horizon, at 16:30 and at 08:45</caption>
        <thead><tr><th scope="col" className="bf-left">Horizon</th><th scope="col" className="bf-left">At 16:30 (after the IDX close)</th>
          <th scope="col" className="bf-left">At 08:45 (after the US close){!c.night_in ? <Info label="US session not finished">The US session has not finished, so this column reads as "no news".</Info>
            : c.asia_open_in ? null : <Info label="Asian opens not in">Tokyo, Seoul and Taipei have not opened yet (public by 08:20 Jakarta), so this is the model without them.</Info>}</th></tr></thead>
        <tbody>{c.horizons.map((h) => (
          <tr key={h.key}><th scope="row" className="bf-left">{HORIZON[h.key]}</th>
            <Read r={h.evening} label="Out-of-sample" /><Read r={h.morning} label="Out-of-sample" /></tr>))}</tbody>
      </table>
      </div>
      <More label="Live record and models in shadow" wide>
        <div className="ms-pair">
          <ModelScore title="08:45 next-session call" t={next.morning.tournament} />
          <ModelScore title="16:30 next-session call" t={next.evening.tournament} />
        </div>
      </More>
      {next.if_night && (
        <div className="bf-night selectable" role="group" aria-label="If the US closes">
          <b className="bf-night-title">If the US closes</b>
          <ul>{next.if_night.map((g) => (
            <li key={g.night_pct}><span className="num">{g.night_pct > 0 ? '+' : g.night_pct < 0 ? '−' : ''}{fmtNum(Math.abs(g.night_pct), 0)}%</span>
              <b>{g.call}</b><span className="num mute">{rate(g.p_up)} up</span></li>))}</ul>
        </div>)}
      <div className="bf-push selectable">
        <b className="bf-night-title">What is pushing {c.night_in ? 'the 08:45' : 'the 16:30'} call</b>
        {drivers.length
          ? <ul className="bf-chips">{drivers.map((d) => <li key={d.key}><Chip tone={d.push > 0 ? 'up' : 'dn'}>{NAME[d.key] ?? d.key}<span className="mute">{d.push > 0 ? 'up' : 'down'}</span></Chip></li>)}</ul>
          : <span className="mute bf-fine">Nothing of size.</span>}
      </div>
      <details className="sa-sources"><summary>The 12 largest moves since {c.test_from.slice(0, 4)}, and what the 08:45 model said</summary>
        <div className="sa-fold">
        <table className="rep-table">
          <thead><tr><th scope="col" className="bf-left">Session</th><th scope="col">IHSG</th><th scope="col">Model's chance up</th><th scope="col" className="bf-left">Called</th></tr></thead>
          <tbody>{c.largest_moves.map((x) => (
            <tr key={x.date ?? x.move_pct}><th scope="row" className="bf-left">{x.date ?? '—'}</th><td className={`num ${x.move_pct > 0 ? 'up' : 'dn'}`}>{pct(x.move_pct, 1)}</td>
              <td className="num">{rate(x.p_up)}</td><td className="bf-left">{x.called ? 'Right' : 'Wrong'}</td></tr>))}</tbody>
        </table>
        <p className="mute bf-fine selectable">A shock that starts in Jakarta or mid-session is in no overnight number{miss ? <> ({miss.date}: {pct(miss.move_pct, 1)} with the model at {rate(miss.p_up)} up)</> : null}.
          Falls that start abroad are usually caught.</p>
        </div>
      </details>
      <More label="Method and limits">
        <p>A 99% hit rate is not reachable on daily direction, here or anywhere: the model is right about 6 days in 10 at 08:45 and no better than a coin at 16:30, and it says so
          instead of forcing a call.</p>
        <p>Method: one logistic model per horizon, refitted yearly on earlier data only; features and settings were chosen on 2010–2019 and the figures
          above are 2020 onward, read once. The 08:45 call works through the opening gap, so it is knowledge for the open, not a trade from yesterday's close.</p>
        <p>Not in the model (no free daily data): coal, palm oil, Bank Indonesia decisions, intraday order flow. Since round 12 a nickel ETC and a
          coal producer, the ECB's rupiah rate and two new model classes run in shadow beside it and are scored live; one takes over only by the rule
          shown with the live record. The 08:45 chance is calibrated on 2010–2019 (it read too close to 50%); no call changed side.</p>
      </More>
    </>
  )
}

/** `q` is the one live fetch of the call (GET /api/brief/call), made by the screen so the title strip and the tiles share it. */
export function CallSection({ q }: { q: Query<BriefCall> }) {
  const [sim, setSim] = useState(false)
  const simShown = usePresence(sim)
  return (
    <Section cols={7} fill title="IHSG call" plain="Whether the index is more likely to close up or down, and how often calls like this were right." aside={q.data ? `after the ${shortDate(q.data.date)} close` : undefined}
      info="Bullish or bearish for the next session, the one after and the next five, each with the measured out-of-sample hit rate.">
      {q.data ? <Body c={q.data} /> : q.error
        ? <Notice title="The call did not load" action={<button type="button" className="btn btn-quiet btn-sm" onClick={q.refresh}>Try again</button>}>{q.error.message}</Notice>
        : <div className="bf-skel">{[0, 1, 2, 3].map((i) => <Skeleton key={i} h={i ? 36 : 28} />)}</div>}
      <div className="bf-foot"><button type="button" className="btn btn-quiet btn-sm" onClick={() => setSim(true)}>View IHSG Monte Carlo simulation</button></div>
      {simShown && <Simulation open={sim} onClose={() => setSim(false)} />}
    </Section>
  )
}
