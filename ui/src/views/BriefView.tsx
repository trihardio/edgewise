// Brief: the daily end-of-day report for the Indonesian market (GET /api/brief). Built by code from free data with no
// AI at runtime (src/lemma/brief). Everything in it was known at 16:30 Jakarta on the session date. Picks are a
// ranked watchlist with measured odds: paper only, and nothing on this screen places or simulates an order.
import { useEffect, useRef, useState } from 'react'
import { api, invalidate, useQuery, type Brief, type BriefCall, type Meta } from '../api'
import { CallSection, CallTiles, callWords, liveRead } from '../brief/Call'
import { CryptoBriefTab } from '../brief/CryptoBrief'
import { BreadthSection, ForeignSection } from '../brief/Flow'
import { IndexSection, MorningSection, OutsideSection } from '../brief/Market'
import { OutlookSection } from '../brief/Outlook'
import { PicksSection, RiskMapSection } from '../brief/Picks'
import { ScorecardSection } from '../brief/Scorecard'
import { HorizonsGroup } from '../brief/Horizons'
import { StockAnalysisTab } from '../brief/StockAnalysis'
import { CoinAnalysisTab } from '../brief/CoinAnalysis'
import { StocksSection } from '../brief/Stocks'
import { StorySection } from '../brief/Story'
import { VixSection } from '../brief/Vix'
import { WorldWeekTab } from '../brief/WorldWeek'
import { dir, pct, rate } from '../brief/fmt'
import { Answer } from '../brief/parts'
import { BotWait } from '../components/BotWait'
import { Select } from '../components/Select'
import { More, Notice, PageBar, Stat, Term } from '../components/ui'
import { VerdictChip } from '../desk/ReportVisuals'
import { fmtClock, fmtNum, tzAbbrev } from '../lib/format'
import '../desk/report.css'
import './brief.css'
import { takeHandoff } from '../lib/handoff'
import { getState, setState, type BriefPage } from '../lib/store'

/** The strip: whole markets first, then one name at a time. The group's word saves repeating it in every tab. */
const TABS: [group: string, tabs: [BriefPage, label: string, full: string][]][] = [
  ['Markets', [['brief', 'IDX', 'IDX brief'], ['crypto', 'Crypto', 'Crypto brief'], ['week', 'World', 'World week']]],
  ['Analysis', [['stock', 'Stock', 'Stock analysis'], ['coin', 'Coin', 'Coin analysis']]],
]

export default function BriefView() {
  const meta = useQuery<Meta>('meta', api.meta)
  const tz = meta.data?.display_timezone ?? 'Asia/Jakarta'
  const [page, setPage] = useState<BriefPage>(() => (takeHandoff('brief-page') as BriefPage | null) ?? getState().briefPage)
  useEffect(() => setState({ briefPage: page }), [page]) // the tab is still open after another screen or a reload
  const [date, setDate] = useState<string | undefined>() // undefined: the newest saved brief
  const [fresh, setFresh] = useState<Brief | null>(null) // the result of a rebuild, shown in place of the newest brief
  const [rebuilding, setRebuilding] = useState(false)
  const [problem, setProblem] = useState<string | null>(null)
  const q = useQuery<Brief>(`brief:${date ?? 'latest'}`, () => api.brief(date))
  const brief = date === undefined && fresh ? fresh : q.data
  const dates = useRef<string[]>([]) // kept while another date loads, so the picker never disappears
  if (brief?.dates?.length) dates.current = brief.dates

  const rebuild = async () => {
    setRebuilding(true)
    setProblem(null)
    try {
      const b = await api.brief(undefined, true) // fetches the newest bars and rewrites the newest brief: up to a minute
      for (const saved of ['brief:latest', 'brief:2']) invalidate(saved) // not the call or the simulation: emptied while on screen, nothing would load them again
      call.refresh()
      setFresh(b)
      setDate(undefined)
    } catch (e) {
      setProblem(e instanceof Error ? e.message : String(e))
    } finally {
      setRebuilding(false)
    }
  }

  const live = date === undefined && !!brief // the call is live: it belongs to the newest session only
  const call = useQuery<BriefCall>(live ? 'brief:call' : null, api.briefCall, 15 * 60_000)
  const built = brief ? new Date(brief.built_at) : null
  const options = brief && !dates.current.includes(brief.date) ? [brief.date, ...dates.current] : dates.current
  const [statsSlot, setStatsSlot] = useState<HTMLElement | null>(null) // where the other two tabs put their title-strip numbers
  const [ctlSlot, setCtlSlot] = useState<HTMLElement | null>(null) // ...and their controls

  let body
  if (!brief && (q.loading || rebuilding)) {
    body = (
      <div className="bf-wait">
        <p className="mute">
          {rebuilding
            ? 'Rebuilding the brief from the newest data. This can take up to a minute.'
            : 'Loading the brief. If none is saved yet it is built first, which can take up to a minute.'}
        </p>
        <BotWait bot="lemma" move="read" title="Opening the brief" />
      </div>
    )
  } else if (!brief) {
    body = (
      <Notice title="The brief did not load"
        action={<button type="button" className="btn btn-quiet btn-sm" onClick={q.refresh}>Try again</button>}>
        {q.error?.message}
        {q.error?.status === 404 && !date ? ' You can build one now with “Rebuild with latest data”.' : ''}
      </Notice>
    )
  } else {
    const ix = brief.index
    const c = live ? call.data : undefined
    const read = c ? liveRead(c) : null
    const hit = c?.horizons.find((h) => h.key === 'next')!.morning.record
    const picks = [...(brief.picks.intraday ?? []), ...(brief.picks.swing ?? []), ...(brief.picks.bagger ?? [])]
    const on = picks.filter((p) => p.fired).length
    const jump = (id: string) => document.getElementById(id)?.scrollIntoView({ behavior: 'smooth', block: 'start' })
    body = (
      <>
        {/* the answer first: what happened, what the call says next, and how much to trust it */}
        <Answer
          say={<><Term k="ihsg">IHSG</Term> closed at {fmtNum(ix.close, 2)}, <span className={dir(ix.change_pct)}>{pct(ix.change_pct)}</span> on the day.
            {read ? <> Next session: {read.call === 'No call' ? 'no call either way' : `leaning ${read.side}`}.</> : live ? <> Next session: {call.error ? 'the call did not load' : 'the call is loading'}.</> : <> Bias then: {ix.bias}.</>}</>}
          sub={picks.length ? `${picks.length} stocks are on the watchlist; ${on ? `${on} with the entry on` : 'none has its entry on yet'}.` : 'No stock is on the watchlist today.'}
          figs={[
            ...(c && read && hit ? [
              { label: 'Chance of a higher close', value: rate(read.p_up), note: c.night_in ? 'the 08:45 reading' : '16:30 reading: no measured edge' },
              { label: 'Calls right at 08:45', value: rate(hit.hit, 1), note: `${fmtNum(hit.n, 0)} past calls; always “up” gets ${rate(hit.always_up, 1)}` },
            ] : []),
            { label: 'Entries on', value: `${on} of ${picks.length}`, note: 'watchlist stocks, paper only' },
          ]}>
          {brief.status.validated
            ? <VerdictChip verdict={brief.status.paper_only ? 'Validated · paper only' : 'Validated'} tone="good" />
            : <VerdictChip verdict="Not validated · paper only" tone="warn" />}
          {/Problems:/.test(brief.status.note) ? <span className="bf-say-warn">Some checks could not run.</span> : null}
          <More label="Status in full"><p className="selectable">{brief.status.note}</p></More>
          <nav className="bf-jump" aria-label="In this brief">
            {[['bf-happened', 'What happened'], ['bf-next', 'What is next'], ['bf-watch', 'What to watch'], ['bf-picks', 'Picks']].map(([id, t]) =>
              <button key={id} type="button" className="btn btn-quiet btn-sm" onClick={() => jump(id)}>{t}</button>)}
          </nav>
        </Answer>
        {live ? <HorizonsGroup group="idx" /> : null}{/* made from the newest close, so an older brief does not show it */}
        <div className="bf-grid">
          <h2 className="bf-h" id="bf-happened">What happened</h2>
          <IndexSection brief={brief} />
          <StorySection brief={brief} />
          <BreadthSection brief={brief} />
          <ForeignSection brief={brief} />

          <h2 className="bf-h" id="bf-next">What is likely next</h2>
          {live ? <div>{call.data ? <CallTiles c={call.data} /> : null}</div> : null}
          {live ? <CallSection q={call} /> : null}
          <MorningSection brief={brief} call={live ? call.data ?? undefined : undefined} wide={!live} />
          {brief.outlook ? <OutlookSection brief={brief} wide /> : null}
          <VixSection brief={brief} wide />

          <h2 className="bf-h" id="bf-watch">What to watch</h2>
          <RiskMapSection brief={brief} />
          <OutsideSection brief={brief} tz={tz} wide />

          <h2 className="bf-h" id="bf-picks">Picks and stocks</h2>
          <PicksSection brief={brief} />
          <StocksSection stocks={brief.stocks} />
          <ScorecardSection brief={brief} />
        </div>
      </>
    )
  }

  return (
    <div className="page bf" aria-busy={rebuilding || undefined}>
      {/* the tabs close the strip at the right edge, so they never move when a tab brings its own controls (they sit to the tabs' left) */}
      <PageBar title="Brief" stats={
        <>
          {page === 'brief' && brief ? <Stat label="Brief">{brief.date}</Stat> : null}
          {page === 'brief' && built ? <Stat label="Built">{fmtClock(tz, built)} {tzAbbrev(tz, built)}</Stat> : null}
          {page === 'brief' && live && call.data ? <Stat label="Call">{callWords(call.data)}</Stat> : null}
          <span ref={setStatsSlot} className="bf-slot" />
        </>
      }>
        <span ref={setCtlSlot} className="bf-slot" />
        {page === 'brief' && options.length > 0 && (
          <Select className="bf-date num" aria-label="Brief date" value={brief?.date ?? ''} disabled={rebuilding} placeholder="Loading"
            options={options.map((d) => ({ value: d, label: d }))} onChange={setDate} />
        )}
        {page === 'brief' && (
          <button type="button" className="btn btn-quiet btn-sm" disabled={rebuilding} onClick={rebuild}
            title="Fetches the newest bars and rebuilds the newest brief. It can take up to a minute.">
            {rebuilding ? 'Rebuilding…' : 'Rebuild with latest data'}
          </button>
        )}
        <nav className="bf-tabs" role="tablist" aria-label="Brief">
          {TABS.map(([group, tabs]) => (
            <span key={group} role="presentation" className="bf-tabgroup">
              <small aria-hidden="true">{group}</small>
              {tabs.map(([id, label, full]) => (
                <button key={id} type="button" role="tab" aria-selected={page === id} aria-label={full} title={full} onClick={() => setPage(id)}>{label}</button>
              ))}
            </span>
          ))}
        </nav>
      </PageBar>
      <div className="page-body">
        <div key={page} className="bf-view arrive-fade">
        {page === 'stock' ? <StockAnalysisTab stats={statsSlot} controls={ctlSlot} />
          : page === 'coin' ? <CoinAnalysisTab stats={statsSlot} controls={ctlSlot} />
          : page === 'crypto' ? <CryptoBriefTab tz={tz} stats={statsSlot} controls={ctlSlot} />
          : page === 'week' ? <WorldWeekTab tz={tz} stats={statsSlot} controls={ctlSlot} />
            : <>
              {problem ? <p className="bf-problem" role="alert">The brief could not be rebuilt: {problem}</p> : null}
              {rebuilding && brief ? <BotWait bot="lemma" move="read" title="Making the brief again" tight>Fetching the newest bars. Up to a minute; the numbers below are the ones from before.</BotWait> : null}
              {body}
            </>}
        </div>
      </div>
    </div>
  )
}
