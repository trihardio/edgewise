// The Crypto brief tab (GET/POST /api/crypto-brief, src/lemma/brief/crypto.py), made after every 1h close. Built by code
// from free data with no AI. The next 4 hours first (CryptoForecast.tsx), then whether Bitcoin and alts are bull or bear:
// verdict tiles, each side's checks, the case against, what would flip it, and the measured past results. The verdicts read
// the checks so far; they are not the forecast. A missing check is "No data", not neutral.
import { CircleHelp, Minus, TrendingDown, TrendingUp } from 'lucide-react'
import { useRef, useState, type ReactNode } from 'react'
import { createPortal } from 'react-dom'
import { api, invalidate, setCached, useQuery, type CryptoBrief, type CryptoBriefAnswer, type CryptoSide, type CryptoVote } from '../api'
import { BotWait } from '../components/BotWait'
import { Select } from '../components/Select'
import { Info, More, Notice, Stat } from '../components/ui'
import { VerdictChip } from '../desk/ReportVisuals'
import { fmtClock, fmtNum, fmtPct, tzAbbrev } from '../lib/format'
import { CryptoDailyPanel, CryptoForecastPanel } from './CryptoForecast'
import { Answer, Section } from './parts'
import { evMove, evShare, keyLabel, netText, sinceText, tally, verdictView, voteView, type VerdictKind, type VoteKind } from './verdicts'
import { HorizonsGroup } from './Horizons'
import './cryptobrief.css'

const BIG = { size: 26, strokeWidth: 1.8, 'aria-hidden': true } as const
const KIND_ICON: Record<VerdictKind, ReactNode> = {
  bull: <TrendingUp {...BIG} />, bear: <TrendingDown {...BIG} />, mixed: <Minus {...BIG} />, none: <CircleHelp {...BIG} />,
}
const VOTE_GLYPH: Record<VoteKind, string> = { bull: '▲', bear: '▼', neutral: '–', missing: '?' }
const SIDES = [{ key: 'btc', name: 'Bitcoin' }, { key: 'alts', name: 'Alts' }] as const

function VoteChip({ vote }: { vote: CryptoVote }) {
  const v = voteView(vote)
  return <span className="cb-vote" data-kind={v.kind}><span aria-hidden="true">{VOTE_GLYPH[v.kind]}</span>{v.word}</span>
}

function Tile({ name, side }: { name: string; side: CryptoSide }) {
  const v = verdictView(side), t = tally(side.groups)
  const counts = `${t.bull} bull, ${t.bear} bear, ${t.neutral} neutral, ${t.missing} no data`
  return (
    <li className="rep-tile cb-tile" data-kind={v.kind}>
      <span className="rep-tile-label">{name}{side.price !== null ? <span className="num"> · ${fmtNum(side.price, 0)}</span> : null}</span>
      <b className="cb-verdict">{KIND_ICON[v.kind]}{v.title}</b>
      <span className="cb-sub">{v.sub}</span>
      <span className="cb-pips" role="img" aria-label={`Groups: ${counts}`}>
        {side.groups.map((g) => { const k = voteView(g.vote).kind; return <i key={g.id} data-kind={k} title={`${g.label}: ${voteView(g.vote).word}`}>{VOTE_GLYPH[k]}</i> })}
      </span>
      <span className="rep-tile-note num">
        Net {netText(side.net)} · {sinceText(side)}{side.change_30d_pct !== null ? ` · 30 days ${fmtPct(side.change_30d_pct, 1)}` : ''}
      </span>
    </li>
  )
}

function SidePanel({ name, side }: { name: string; side: CryptoSide }) {
  const v = verdictView(side)
  const ev = side.evidence
  return (
    <Section cols={6} title={`${name} checks`} aside={<span className="cb-chip" data-kind={v.kind}>{v.title}{v.kind === 'mixed' ? `, ${v.sub.toLowerCase()}` : ''}</span>}>
      {side.groups.length > 0 ? (
        <div className="cb-scroll">
          <table className="rep-table cb-checks">
            <caption className="sr-only">{name}: each group and the checks in it</caption>
            <thead><tr><th scope="col">Group and check</th><th scope="col">Vote</th><th scope="col">Reading</th><th scope="col">Why</th></tr></thead>
            {side.groups.map((g) => (
              <tbody key={g.id}>
                <tr className="cb-group"><th scope="rowgroup">{g.label}</th><td><VoteChip vote={g.vote} /></td><td colSpan={2} className="mute">Group vote</td></tr>
                {g.checks.map((c) => (
                  <tr key={c.id}><th scope="row" className="cb-check">{c.label}</th><td><VoteChip vote={c.vote} /></td><td className="num">{c.value || '—'}</td><td>{c.why}</td></tr>
                ))}
              </tbody>
            ))}
          </table>
        </div>
      ) : <p className="mute">No checks ran for this side.</p>}

      <div className="cb-cols">
        <div>
          <h3 className="label">Case against</h3>
          {side.against.length ? <ul className="cb-list">{side.against.map((a, i) => <li key={i}>{a}</li>)}</ul>
            : <p className="mute">{side.verdict === null ? 'No verdict to argue against.' : 'No check disagrees.'}</p>}
        </div>
        <div>
          <h3 className="label">What would flip it</h3>
          {side.flips.length ? <ul className="cb-list">{side.flips.map((a, i) => <li key={i}>{a}</li>)}</ul> : <p className="mute">Nothing listed.</p>}
        </div>
      </div>
      <p className="cb-since num">{sinceText(side)}</p>

      <h3 className="label">
        What followed in the past
        <Info label="About the measured past results">Counted on past daily data: each row takes the days this side read as that verdict and measures what the price did over the next 7 and 30 days. It describes the past; it is not a forecast or a promise.{ev?.note ? ` ${ev.note}` : ''}</Info>
      </h3>
      {ev && ev.rows.length ? (
        <>
          {ev.result && <p><b>{ev.result}</b></p>}
          <div className="cb-scroll">
            <table className="rep-table cb-ev num">
              <caption className="sr-only">{name}: measured past results by verdict</caption>
              <thead>
                <tr>
                  <th scope="col" className="bf-left">Period</th><th scope="col" className="bf-left">Verdict</th><th scope="col">Days</th><th scope="col">Runs</th>
                  <th scope="col" title="Average move over the next 7 days">Avg 7d</th><th scope="col" title="Share of cases that ended higher after 7 days">Up 7d</th>
                  <th scope="col" title="Average move over the next 30 days">Avg 30d</th><th scope="col" title="Share of cases that ended higher after 30 days">Up 30d</th>
                </tr>
              </thead>
              <tbody>
                {ev.rows.map((r, i) => (
                  <tr key={i}>
                    <th scope="row">{r.period}</th><td className="bf-left">{r.verdict.charAt(0).toUpperCase() + r.verdict.slice(1)}</td><td>{r.days}</td><td>{r.runs}</td>
                    <td>{evMove(r.next_7d_pct)}</td><td>{evShare(r.up_7d_pct)}</td><td>{evMove(r.next_30d_pct)}</td><td>{evShare(r.up_30d_pct)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      ) : <p className="mute">{ev?.note || 'No measured past results for this side yet.'}</p>}
    </Section>
  )
}

function Method({ brief }: { brief: CryptoBrief }) {
  return (
    <Info label="How the verdict is made">
      Each side is read from groups of checks. A check votes bull, bear or neutral, or has no data (shown as No data, never counted as neutral). A group votes the sign of its bull checks minus its bear checks.
      Net is bull groups minus bear groups: +2 or more is bull, −2 or less is bear, anything else is mixed, leaning the way the net points. Fewer than 3 groups with a vote gives no verdict.
      Funding and Fear and Greed are read against the crowd. Alts are an equal-weight basket of the 50 most traded Binance spot coins except Bitcoin; the basket-to-Bitcoin ratio stands in for Bitcoin dominance.
      Thresholds were fixed before any measurement (config/crypto_brief.yaml). {brief.sources.length ? `Sources: ${brief.sources.join('; ')}. ` : ''}
      Bull or bear reads the market so far; the next hours are a separate forecast.
    </Info>
  )
}

/** `stats` and `controls` are slots in the screen's title strip (BriefView): the verdicts and the date picker go up there. */
export function CryptoBriefTab({ tz, stats, controls }: { tz: string; stats: HTMLElement | null; controls: HTMLElement | null }) {
  const [key, setKey] = useState<string | undefined>() // undefined: the newest saved brief
  const [building, setBuilding] = useState(false)
  const [problem, setProblem] = useState<string | null>(null)
  const q = useQuery<CryptoBriefAnswer>(`crypto-brief:${key ?? 'latest'}`, () => api.cryptoBrief(key), key ? undefined : 60_000) // a new brief follows every 1h close
  const brief = q.data?.brief ?? null
  const keys = useRef<CryptoBriefAnswer['keys']>([]) // kept while another brief loads, so the picker never disappears
  if (q.data?.keys.length) keys.current = q.data.keys

  const build = async () => {
    setBuilding(true)
    setProblem(null)
    try {
      const a = await api.cryptoBriefBuild() // reads the newest candles: up to a minute
      invalidate('crypto-brief:')
      setCached('crypto-brief:latest', a)
      setKey(undefined)
    } catch (e) {
      setProblem(e instanceof Error ? e.message : String(e))
    } finally {
      setBuilding(false)
    }
  }
  const make = (label: string) => (
    <button type="button" className="btn btn-quiet btn-sm" disabled={building} onClick={build}
      title="Makes this hour's brief again, up to the last 1h close. It can take up to a minute.">
      {building ? 'Refreshing…' : label}
    </button>
  )

  const made = brief ? new Date(brief.made_at * 1000) : null
  const asOf = brief?.as_of ? new Date(brief.as_of * 1000) : null
  let body
  if (!q.data && (q.loading || building)) {
    body = (
      <div className="bf-wait">
        <p className="mute">{building ? 'Making the brief up to the last 1h close. This can take up to a minute.' : 'Loading the crypto brief.'}</p>
        <BotWait bot="lemma" move="compute" title="Opening the crypto brief" />
      </div>
    )
  } else if (!q.data) {
    body = <Notice title="The crypto brief did not load" action={<button type="button" className="btn btn-quiet btn-sm" onClick={q.refresh}>Try again</button>}>{q.error?.message}</Notice>
  } else if (!brief) {
    body = (
      <Notice title="No crypto brief yet" action={make('Make one now')}>
        A new brief is made a minute after every 1h close while the app is open. You can also make this hour's now.
      </Notice>
    )
  } else {
    body = (
      <>
        <Answer say={brief.headline || 'Bitcoin and alts, from the checks below.'}
          sub="This reads the checks so far; it is not a forecast. For what comes next, trust the price ranges more than any direction.">
          <VerdictChip verdict={!brief.live ? 'Daily close' : asOf ? `${fmtClock(tz, asOf)} close` : 'On request'} />
          <span className="bf-say-note">
            {!brief.live ? `Read from daily candles closed up to ${brief.bar} (UTC).`
              : asOf ? 'Uses only 1h candles closed by then. Bull or bear can still change before the daily close.'
                : "Made on request before briefs were hourly, so today's daily candle had not closed."}
          </span>
          <Method brief={brief} />
          {brief.errors.length > 0 && (
            <>
              <span className="bf-say-warn">{brief.errors.length === 1 ? '1 check could not run.' : `${brief.errors.length} checks could not run.`}</span>
              <More label="Which checks"><ul className="cb-list">{brief.errors.map((e, i) => <li key={i}>{e}</li>)}</ul></More>
            </>
          )}
        </Answer>
        <ul className="rep-tiles cb-tiles" aria-label="Verdicts">
          {SIDES.map((s) => <Tile key={s.key} name={s.name} side={brief[s.key]} />)}
        </ul>
        <p className="cb-legend mute">▲ bull · ▼ bear · – neutral · ? no data. One mark per group of checks.</p>
        <div className="bf-grid">
          {key ? null : <HorizonsGroup group="crypto" />}{/* made from the newest close, so an older brief does not show it */}
          {brief.forecast && Object.keys(brief.forecast.sides).length > 0 && <CryptoForecastPanel f={brief.forecast} tz={tz} />}
          {brief.forecast_daily && Object.keys(brief.forecast_daily.sides).length > 0 && <CryptoDailyPanel f={brief.forecast_daily} tz={tz} />}
          {SIDES.map((s) => <SidePanel key={s.key} name={s.name} side={brief[s.key]} />)}
        </div>
      </>
    )
  }

  return (
    <>
      {stats && brief ? createPortal(
        <>
          {made ? <Stat label="Made">{fmtClock(tz, made)} {tzAbbrev(tz, made)}</Stat> : null}
          {SIDES.map((x) => <Stat key={x.key} label={x.name}>{verdictView(brief[x.key]).title}</Stat>)}
        </>, stats) : null}
      {controls ? createPortal(
        <>
          {keys.current.length > 0 && (
            <Select className="bf-date num" aria-label="Older crypto briefs" value={brief?.key ?? ''} disabled={building} placeholder="Loading"
              options={keys.current.map((k) => ({ value: k.key, label: keyLabel(k.key) }))} onChange={setKey} />
          )}
          {make('Refresh now')}
        </>, controls) : null}
      {problem ? <p className="bf-problem" role="alert">The brief could not be refreshed: {problem}</p> : null}
      {building && brief ? <BotWait bot="lemma" move="compute" title="Making the brief again" tight>Reading the newest candles. Up to a minute; the numbers below are the ones from before.</BotWait> : null}
      <div className="cb" aria-busy={building || undefined}>{body}</div>
    </>
  )
}
