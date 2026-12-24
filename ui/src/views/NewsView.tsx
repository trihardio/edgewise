// News: four panels, US stocks, IDX stocks, crypto and forex & commodities, each from its own free feeds (config/news.yaml via
// GET /api/news/{group}). Headlines are parsed, never read by a model, so this screen costs no Claude tokens.
// Each panel refreshes every minute; headlines that arrived since the last refresh carry a dot.
// Headlines of a high-impact kind (earnings, deals, legal, hacks, listings, macro…; rules in config/news.yaml) carry a
// label and a rule, and the "Important" filter keeps only those. The search box finds news for one stock or coin
// (GET /api/news/search), picked from the same type-ahead as the chart.
import { ExternalLink, Newspaper, X, Zap } from 'lucide-react'
import { useEffect, useRef, useState } from 'react'
import { api, useQuery, type Meta, type NewsAiSummary, type NewsFeed, type NewsGroup, type NewsItem, type NewsSearch, type NewsStory, type Query } from '../api'
import { BotWait } from '../components/BotWait'
import { Info, Notice, PageBar, Panel, Skeleton, Stat } from '../components/ui'
import { SymbolInput } from '../components/SymbolInput'
import { ago, fmtDate, tickerOf } from '../lib/format'
import { setState } from '../lib/store'
import { NewsDesk } from './NewsDesk'
import './news.css'
import { takeHandoff } from '../lib/handoff'

const GROUPS: { id: NewsGroup; label: string; plain: string }[] = [
  { id: 'us', label: 'US stocks', plain: 'American company news. The large story on top is the one to read first.' },
  { id: 'idx', label: 'IDX stocks', plain: 'News from the Indonesian market, mostly in Indonesian.' },
  { id: 'crypto', label: 'Crypto', plain: 'Coin news. A tag under a headline opens that coin on the chart.' },
  { id: 'macro', label: 'Forex & commodities', plain: 'Currencies, gold, oil and the central banks that move them.' },
]
type Filter = 'all' | 'important' | 'watchlist'

function useNow(everyMs: number) {
  const [now, setNow] = useState(() => Date.now())
  useEffect(() => { const id = setInterval(() => setNow(Date.now()), everyMs); return () => clearInterval(id) }, [everyMs])
  return now
}


function Headline({ it, tz, now, fresh, onPick, picked, lead }: {
  it: NewsItem; tz: string; now: number; fresh: boolean; onPick?: (id: string) => void; picked?: boolean; lead?: boolean
}) {
  return (
    <li className="nw-item" id={onPick ? `nw-${it.id}` : undefined} data-fresh={fresh || undefined} data-important={it.important || undefined} data-lead={lead || undefined}
      data-other={it.about === false || undefined} aria-current={picked || undefined}>
      <p className="nw-meta">
        {it.published ? <time className="num" dateTime={new Date(it.published * 1000).toISOString()} title={fmtDate(it.published, tz, true)}>{ago(it.published, now)}</time>
          : <span>—</span>}
        <span>{it.source}</span>
        {it.labels.slice(0, 2).map((l) => <span key={l} className="nw-label">{l}</span>)}
        {lead && it.important && <span className="nw-flag">Important</span>}
        {it.about === false && <span className="nw-other" title="Names neither the ticker nor the company: probably another company">other company?</span>}
        {it.important && !lead && <span className="sr-only">important</span>}
        {fresh && <span className="sr-only">new</span>}
        {it.important && <Zap className="nw-imp" size={11} strokeWidth={2} aria-hidden="true" />}
      </p>
      {onPick
        ? <p className="nw-title-row">
            <button type="button" className="nw-title nw-pick" onClick={() => onPick(it.id)}>{it.title}</button>
            <a className="nw-open" href={it.url} target="_blank" rel="noreferrer noopener" aria-label="Open the article" title="Open the article">
              <ExternalLink size={13} strokeWidth={1.8} aria-hidden="true" />
            </a>
          </p>
        : <a className="nw-title" href={it.url} target="_blank" rel="noreferrer noopener">
            {it.title}<ExternalLink size={12} strokeWidth={1.8} aria-hidden="true" />
          </a>}
      {it.summary && !it.summary.startsWith(it.title) && <p className="nw-sum">{it.summary}</p>} {/* Google News repeats the headline */}
      {it.tags.length > 0 && (
        <p className="nw-tags">
          {it.tags.map((s) => (
            <button key={s} type="button" className="nw-tag num" title={`Open ${s} on the chart`} onClick={() => setState({ symbol: s, view: 'chart' })}>
              {tickerOf(s)}
            </button>
          ))}
        </p>
      )}
    </li>
  )
}

const keep = (i: NewsItem, filter: Filter) => filter === 'all' || (filter === 'important' ? i.important : i.tags.length > 0)

/** One market's list: its heading carries the count, the age of the last refresh and the sources (the (i)); one scroll area. */
function Column({ q, label, plain, filter, tz, now }: { q: Query<NewsFeed>; label: string; plain: string; filter: Filter; tz: string; now: number }) {
  const data = q.data
  // ids seen before this refresh: anything else that lands is "new" until the next one
  const seen = useRef<Set<string> | null>(null)
  const [fresh, setFresh] = useState<Set<string>>(new Set())
  useEffect(() => {
    if (!data) return
    const ids = data.items.map((i) => i.id)
    if (seen.current) setFresh(new Set(ids.filter((id) => !seen.current!.has(id))))
    seen.current = new Set([...(seen.current ?? []), ...ids])
  }, [data])

  const items = (data?.items ?? []).filter((i) => keep(i, filter))
  // the column leads with its newest important headline; with none, the newest one. The rest stay newest first
  const lead = items.find((i) => i.important) ?? items[0]
  const down = data?.sources.filter((s) => s.error) ?? []
  const note = data && (
    <>
      <span className="num">{items.length}<span className="nw-age"> · updated {ago(data.fetched_at, now)}</span></span>
      {down.length > 0 && <span className="nw-down">{down.length} down<span className="sr-only">: sources not answering</span></span>}
      <Info label={`${label} sources`}>
        Updated {ago(data.fetched_at, now) === 'now' ? 'just now' : `${ago(data.fetched_at, now)} ago`}.<br />
        {data.sources.map((s) => s.name).join(' · ')}
        {down.length > 0 && <><br /><span className="nw-down">{down.map((s) => `${s.name}: ${s.error}`).join('; ')}</span></>}
      </Info>
    </>
  )
  return (
    <Panel title={label} note={note} className="nw-col" plain={plain}>
      <div className="nw-scroll" aria-live="polite">
        {!data && q.error && (
          <Notice title={`${label} news didn't load`} action={<button type="button" className="btn btn-quiet btn-sm" onClick={q.refresh}>Try again</button>}>
            {q.error.message}
          </Notice>
        )}
        {!data && !q.error && <div className="nw-skel">{[0, 1, 2, 3, 4].map((i) => <Skeleton key={i} h={54} />)}</div>}
        {data && items.length === 0 && (
          <p className="nw-empty mute">{filter === 'watchlist' ? 'No headline names a watchlist symbol right now.'
            : filter === 'important' ? 'Nothing important right now.' : 'No headlines from these feeds right now.'}</p>
        )}
        {items.length > 0 && (
          <ol className="nw-list nw-feed">
            {[lead, ...items.filter((i) => i !== lead)].map((it) => <Headline key={it.id} it={it} tz={tz} now={now} fresh={fresh.has(it.id)} lead={it === lead} />)}
          </ol>
        )}
      </div>
    </Panel>
  )
}

const RANGES = [{ h: 72, label: '3 days' }, { h: 168, label: '1 week' }, { h: 720, label: '1 month' }, { h: 2160, label: '3 months' }, { h: 8760, label: '1 year' }]
const PAGE = 400 // headlines drawn at once: a year of a big name is ~3,000
const range = (h: number) => RANGES.find((r) => r.h === h)?.label ?? `${Math.round(h / 24)} days`

function Stories({ stories, current, now, onPick }: { stories: NewsStory[]; current?: string; now: number; onPick: (id: string) => void }) {
  const when = (st: NewsStory) => (st.first && st.last && ago(st.first, now) !== ago(st.last, now) ? `${ago(st.last, now)}–${ago(st.first, now)} ago` : st.last ? `${ago(st.last, now)} ago` : '')
  return (
    <>
      <h3 className="label nw-dg-h">Key stories, important first</h3>
      <ol className="nw-dg-stories">
        {stories.map((st) => (
          <li key={st.ids[0]} data-important={st.important || undefined} aria-current={(current !== undefined && st.ids.includes(current)) || undefined}>
            <button type="button" onClick={() => onPick(st.ids[0])}>
              <span className="nw-meta">
                {st.labels.slice(0, 2).map((l) => <span key={l} className="nw-label">{l}</span>)}
                <span className="num">{st.count > 1 ? `${st.count} outlets · ` : ''}{when(st)}</span>
                {st.important && <><span className="sr-only">important</span><Zap className="nw-imp" size={11} strokeWidth={2} aria-hidden="true" /></>}
              </span>
              <span className="nw-dg-st">{st.title}</span>
            </button>
          </li>
        ))}
      </ol>
    </>
  )
}

/** The right side while no headline is picked: Haiku's short read of every headline in the range (titles only, cached
 *  6 hours per symbol and range on the server), then the code-ranked key stories. */
function AiSummary({ data, symbol, hours, tz, now, onPick }: {
  data: NewsSearch; symbol: string; hours: number; tz: string; now: number; onPick: (id: string) => void
}) {
  const q = useQuery<NewsAiSummary>(`news-ai:${symbol}:${hours}`, () => api.newsSummary(symbol, hours))
  const [again, setAgain] = useState(false)
  const [failed, setFailed] = useState<string | null>(null)
  useEffect(() => setFailed(null), [symbol, hours])
  const redo = async () => {
    setAgain(true); setFailed(null)
    try { await api.newsSummary(symbol, hours, true) } catch (e) { setFailed(e instanceof Error ? e.message : String(e)) } finally { setAgain(false); q.refresh() }
  }
  const s = q.data
  return (
    <aside className="nw-digest arrive-fade" aria-label="Summary of all the news" aria-busy={!s && !q.error}>
      <h3 className="label">What's happening · last {range(hours)}</h3>
      {!s && q.error && <Notice title="The AI summary didn't load" action={<button type="button" className="btn btn-quiet btn-sm" onClick={q.refresh}>Try again</button>}>{q.error.message}</Notice>}
      {!s && !q.error && <BotWait bot="news" move="read" title="Haiku is reading the headlines" tight />}
      {s && !s.text && <p className="mute">No headlines about this symbol to summarise.</p>}
      {s?.text && <div className="nw-ai selectable">{s.text.split('\n').filter((l) => l.trim()).map((l, i) => (
        l.startsWith('- ') ? <p key={i} className="nw-ai-b">{l.slice(2)}</p> : <p key={i} className={/^(In short|Watch):/.test(l) ? 'nw-ai-k' : ''}>{l}</p>
      ))}</div>}
      {s?.text && (
        <p className="nw-dg-note mute">
          Written by Haiku from {s.headlines_used} of {s.headlines_total ?? s.headlines_used} headlines (titles only, important first),{' '}
          {fmtDate(s.made_at, tz, true)}{s.cached ? ', saved copy' : ''}. Check the articles before acting.{' '}
          <button type="button" className="linklike" disabled={again} onClick={redo}>{again ? 'Rewriting…' : 'Rewrite now'}</button>
          {failed ? <span role="alert"> It was not rewritten: {failed}</span> : null}
        </p>
      )}
      {data.digest && data.digest.stories.length > 0 && <Stories stories={data.digest.stories} now={now} onPick={onPick} />}
    </aside>
  )
}

/** The right side once a headline is picked: that story, then what all the headlines say (code-written, no AI). */
function Digest({ data, picked, tz, now, onPick, onClose }: {
  data: NewsSearch; picked: NewsItem; tz: string; now: number; onPick: (id: string) => void; onClose: () => void
}) {
  const g = data.digest
  const same = g?.stories.find((st) => st.ids.includes(picked.id))
  return (
    <aside className="nw-digest arrive-fade" aria-label="Summary">
      <div className="nw-dg-head">
        <p className="nw-meta">
          {picked.published && <time className="num" title={fmtDate(picked.published, tz, true)}>{ago(picked.published, now)}</time>}
          <span>{picked.source}</span>
          {picked.labels.map((l) => <span key={l} className="nw-label">{l}</span>)}
        </p>
        <button type="button" className="btn btn-quiet btn-sm" onClick={onClose} aria-label="Close the summary" title="Close the summary"><X size={14} strokeWidth={1.8} aria-hidden="true" /></button>
      </div>
      <h3 className="nw-dg-title">{picked.title}</h3>
      <p className="nw-dg-links">
        <a className="btn btn-quiet btn-sm" href={picked.url} target="_blank" rel="noreferrer noopener"><ExternalLink size={13} strokeWidth={1.8} aria-hidden="true" />Open the article</a>
        {same && same.count > 1 && <span className="mute">Same story from {same.count} outlets</span>}
        {picked.about === false && <span className="nw-other">Probably another company: left out of the summary</span>}
      </p>
      {g ? (
        <>
          <h3 className="label nw-dg-h">What's happening</h3>
          {g.lines.map((l) => <p key={l} className="nw-dg-line">{l}</p>)}
          <Stories stories={g.stories} current={picked.id} now={now} onPick={onPick} />
          <p className="mute nw-dg-note">Grouped and ranked by code from the headlines (keyword labels, outlet count, date), not read by an AI: open the article for the facts.</p>
        </>
      ) : <p className="mute">No summary from this server version.</p>}
    </aside>
  )
}

/** News about one stock or coin: Google News plus the group feeds, up to 3 months back, newest first. Picking a
 *  headline splits the panel: the list stays on the left, the summary of all of it opens on the right. */
function Results({ q, symbol, filter, tz, now, onClear, hours, setHours }: {
  q: Query<NewsSearch>; symbol: string; filter: Filter; tz: string; now: number; onClear: () => void; hours: number; setHours: (h: number) => void
}) {
  const [pick, setPick] = useState<string | null>(null)
  const [shown, setShown] = useState(PAGE)
  useEffect(() => { setPick(null); setShown(PAGE) }, [symbol, hours])
  const items = (q.data?.items ?? []).filter((i) => filter !== 'important' || i.important) // search results name no watchlist symbol
  const picked = pick ? q.data?.items.find((i) => i.id === pick) : undefined
  const choose = (id: string) => { setPick(id); requestAnimationFrame(() => document.getElementById(`nw-${id}`)?.scrollIntoView({ block: 'nearest' })) }
  return (
    <Panel className="nw-col nw-search-panel" title={`News for ${tickerOf(symbol)}`} note={
      <span className="nw-head-r">
        <span className="nw-grp" role="group" aria-label="How far back">
          {RANGES.map((r) => <button key={r.h} type="button" className="tb-btn" aria-pressed={hours === r.h} onClick={() => setHours(r.h)}>{r.label}</button>)}
        </span>
        <span className="num">{q.data ? `${items.length} in the last ${range(hours)}` : ''}</span>
        <button type="button" className="btn btn-quiet btn-sm" onClick={onClear} aria-label="Clear search" title="Clear search"><X size={14} strokeWidth={1.8} aria-hidden="true" /></button>
      </span>}>
      <p className="nw-sources mute">
        <span className="num">{symbol}</span>
        <Info label="Where these headlines come from">
          {q.data?.sources?.length
            ? q.data.sources.map((x) => (x.error ? `${x.name} didn't answer` : `${x.name} ${x.count}`)).join(' · ')
            : 'Google News, Bing News, IDX announcements and the free feeds'}
        </Info>
        <span>Pick a headline to read its story</span>
      </p>
      <div className="nw-split" data-open={q.data && q.data.items.length > 0 ? true : undefined}>
        <div className="nw-scroll" aria-live="polite">
          {!q.data && q.error && (
            <Notice title="The search didn't load" action={<button type="button" className="btn btn-quiet btn-sm" onClick={q.refresh}>Try again</button>}>{q.error.message}</Notice>
          )}
          {!q.data && !q.error && <BotWait bot="news" move="search" title="Going through the news">{hours > 2160 && <>A year of news is up to 53 searches: the first load can take 30–40 s for a big name, then it is kept 30 minutes.</>}</BotWait>}
          {q.data && items.length === 0 && (
            <p className="nw-empty mute">{filter === 'important' && q.data.items.length > 0 ? `No important headline about this symbol in the last ${range(hours)}.` : `No headlines about this symbol in the last ${range(hours)}.`}</p>
          )}
          {items.length > 0 && <ol className="nw-list">{items.slice(0, shown).map((it) => <Headline key={it.id} it={it} tz={tz} now={now} fresh={false} onPick={choose} picked={it.id === pick} />)}</ol>}
          {items.length > shown && <button type="button" className="btn btn-quiet btn-sm nw-more" onClick={() => setShown((n) => n + PAGE)}>Show {Math.min(PAGE, items.length - shown)} more of {items.length - shown}</button>}
        </div>
        {q.data && q.data.items.length > 0 && (picked
          ? <Digest data={q.data} picked={picked} tz={tz} now={now} onPick={choose} onClose={() => setPick(null)} />
          : <AiSummary data={q.data} symbol={symbol} hours={hours} tz={tz} now={now} onPick={choose} />)}
      </div>
    </Panel>
  )
}

export default function NewsView({ meta }: { meta: Meta }) {
  const [filter, setFilter] = useState<Filter>('all')
  const [text, setText] = useState(() => takeHandoff('news-symbol') ?? '')
  const [symbol, setSymbol] = useState('') // the searched symbol: the field holds a full symbol (picked or typed), after a short pause
  useEffect(() => {
    const t = text.trim().toUpperCase()
    const id = setTimeout(() => setSymbol(t.includes(':') && t.split(':')[1] ? t : ''), 350)
    return () => clearTimeout(id)
  }, [text])
  const now = useNow(30_000)
  const [hours, setHours] = useState(2160) // the searched stock's range, shared with the News Desk
  const [desk, setDesk] = useState(false)
  // the feeds are read here so the title strip can sum them up; the same requests the panels made before (none while a symbol is searched)
  const feeds = [
    useQuery<NewsFeed>(symbol ? null : 'news:us', () => api.news('us'), 60_000),
    useQuery<NewsFeed>(symbol ? null : 'news:idx', () => api.news('idx'), 60_000),
    useQuery<NewsFeed>(symbol ? null : 'news:crypto', () => api.news('crypto'), 60_000),
    useQuery<NewsFeed>(symbol ? null : 'news:macro', () => api.news('macro'), 60_000),
  ]
  const search = useQuery<NewsSearch>(symbol ? `news-search:${symbol}:${hours}` : null, () => api.newsSearch(symbol, hours), 300_000)
  const shown = symbol
    ? (search.data?.items ?? []).filter((i) => filter !== 'important' || i.important) // search results name no watchlist symbol
    : feeds.flatMap((f) => (f.data?.items ?? []).filter((i) => keep(i, filter)))
  const sources = symbol ? search.data?.sources ?? [] : feeds.flatMap((f) => f.data?.sources ?? [])
  const loaded = symbol ? !!search.data : feeds.some((f) => f.data)
  const newest = shown.reduce((m, i) => Math.max(m, i.published ?? 0), 0)
  return (
    <div className="page nw">
      <PageBar title="News" stats={loaded && <>
        <Stat label="Headlines">{shown.length}</Stat>
        {newest > 0 && <Stat label="Newest">{ago(newest, now)}</Stat>}
        {sources.length > 0 && <Stat label="Sources answering">{sources.filter((x) => !x.error).length}/{sources.length}</Stat>}
      </>}>
        <div role="tablist" aria-label="Show">
          <button type="button" role="tab" aria-selected={filter === 'all'} onClick={() => setFilter('all')}>All</button>
          <button type="button" role="tab" aria-selected={filter === 'important'} onClick={() => setFilter('important')}
            title="Earnings, deals, legal action, hacks, listings, halts, macro and leadership changes (rules in config/news.yaml)">Important</button>
          <button type="button" role="tab" aria-selected={filter === 'watchlist'} onClick={() => setFilter('watchlist')}
            title="Only headlines that name a symbol in config/markets.yaml watchlists">Watchlist</button>
        </div>
        <div className="nw-search">
          <label className="sr-only" htmlFor="nw-sym">Search news for a stock or coin</label>
          <SymbolInput id="nw-sym" meta={meta} value={text} onChange={setText} />
        </div>
        <button type="button" className="btn btn-quiet btn-sm nw-desk-btn" aria-pressed={desk} onClick={() => setDesk((v) => !v)}
          title="Ask the News Desk bot (runs only when you press Start, on your Claude plan)">
          <Newspaper size={15} strokeWidth={1.7} aria-hidden="true" />News Desk
        </button>
        <Info label="About this screen">Free feeds, refreshed every minute. Labels come from keyword rules (no AI). A stock search adds a short Haiku summary, saved 6 hours.</Info>
      </PageBar>
      <div className="page-body nw-body" data-single={symbol ? true : undefined}>
        {symbol
          ? <Results q={search} symbol={symbol} filter={filter} tz={meta.display_timezone} now={now} onClear={() => { setText(''); setSymbol('') }} hours={hours} setHours={setHours} />
          : GROUPS.map((g, i) => <Column key={g.id} q={feeds[i]} label={g.label} plain={g.plain} filter={filter} tz={meta.display_timezone} now={now} />)}
      </div>
      {desk && <NewsDesk symbol={symbol} hours={hours} days={range(hours)} onClose={() => setDesk(false)} />}
    </div>
  )
}
