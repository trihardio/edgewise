// The News Desk bot as a popup on the News screen, only on a click (it uses Rassam's Claude plan, so the forecast shows
// before Start). With a stock searched: one button researches its news over the chosen range, and the suggestions come
// from its headlines. Without one: market-wide suggestions. Runs live in the Desk's store, so the Desk lists them too.
import { ArrowRight, Newspaper, Search, X } from 'lucide-react'
import { useRef, useState } from 'react'
import { api, useQuery, type NewsSearch } from '../api'
import { Dialog } from '../chart/Dialog'
import { startRun } from '../desk/runs'
import { tickerOf } from '../lib/format'
import { Collapse } from '../components/ui'
import { BotRun } from '../tester/BotRun'
import { useDialogExit } from '../tester/useDialogExit'

const BOT = 'news'
const FORECAST = 'Runs the News Desk on your Claude plan: a Sonnet lead, Haiku helpers (collector, calendar), '
  + 'a Sonnet impact scorer and summarizer, and for one stock a Sonnet fundamentals check. You get what moves the price, what is '
  + 'already priced in, dated catalysts and a short "so what".'
let lastRun: number | null = null // survives closing the popup and leaving the screen
const cut = (s: string, n: number) => (s.length > n ? s.slice(0, n - 1) + '…' : s)

function suggestions(symbol: string, days: string, data: NewsSearch | undefined): string[] {
  if (!symbol) return [
    "What in today's IDX news moves prices, and which stocks?",
    'US market news, last 24 hours: what matters for the open?',
    'Crypto today: hacks, listings, unlocks or ETF flows?',
    'Macro this week: what moves gold, oil and the dollar?',
  ]
  const t = tickerOf(symbol), g = data?.digest, labels = g?.labels ?? {}
  const top = g?.stories.find((s) => s.important) ?? g?.stories[0]
  const out = [`What does the last ${days} of ${t} news mean for the price?`]
  if (top) out.push(`Is "${cut(top.title, 70)}" already priced in?`)
  if (labels.Earnings) out.push(`${t}'s next earnings: date, expectations, risk.`)
  else if (labels.Deal) out.push(`${t}'s deals in the news: terms and what they change.`)
  out.push(`Catalysts for ${t} in the next 7 days.`)
  return out.slice(0, 4)
}

export function NewsDesk({ symbol, hours, days, onClose: leave }: { symbol: string; hours: number; days: string; onClose: () => void }) {
  const [open, onClose] = useDialogExit(leave)
  const bots = useQuery('bots', api.bots)
  const data = useQuery<NewsSearch>(symbol ? `news-search:${symbol}:${hours}` : null, () => api.newsSearch(symbol, hours)).data
  const [text, setText] = useState('')
  const [pending, setPending] = useState<string | null>(null) // the task waiting for Start
  const [run, setRun] = useState<number | null>(lastRun)
  const [error, setError] = useState<string | null>(null)
  const lastPending = useRef('')
  if (pending) lastPending.current = pending // the confirmation keeps its words while it folds shut
  const scope = symbol ? `scope: symbol ${symbol}, lookback ${Math.max(1, Math.round(hours / 24))} days` : 'scope: market, lookback 24h'
  const ask = (q: string) => { if (q.trim().length >= 6) setPending(`News research, ${scope}. ${q.trim()}`) }

  function start() {
    const bot = bots.data?.bots.find((b) => b.id === BOT)
    if (!bot || !pending) { setError('The News Desk bot is not in agents/. Reload the screen.'); return }
    lastRun = startRun(bot, pending)
    setRun(lastRun); setPending(null); setError(null)
  }

  return (
    <Dialog open={open} onClose={onClose} label="News Desk" className="nwd">
      <header className="nwd-head">
        <h2><Newspaper size={17} strokeWidth={1.7} aria-hidden="true" />News Desk</h2>
        <span className="nwd-scope num">{symbol ? `${tickerOf(symbol)} · last ${days}` : 'Market-wide'}</span>
        <button type="button" className="btn btn-quiet btn-sm" onClick={onClose} aria-label="Close"><X size={14} strokeWidth={1.8} aria-hidden="true" /></button>
      </header>
      <div className="nwd-body">
        {symbol && (
          <button type="button" className="btn btn-primary nwd-go" onClick={() => ask('What happened, what moves the price, what is coming next, and the so-what for a trader.')}>
            Research {tickerOf(symbol)} news, last {days}
          </button>
        )}
        <form className="nwd-ask" onSubmit={(e) => { e.preventDefault(); ask(text) }}>
          <label className="sr-only" htmlFor="nwd-q">Your question</label>
          <input id="nwd-q" className="input" value={text} onChange={(e) => setText(e.target.value)}
            placeholder={symbol ? `Ask about ${tickerOf(symbol)}'s news…` : 'Ask about today’s news…'} />
          <button type="submit" className="btn btn-quiet" disabled={text.trim().length < 6}><Search size={14} strokeWidth={1.8} aria-hidden="true" />Ask</button>
        </form>
        <ul className="nwd-sugg" aria-label="Suggestions">
          {suggestions(symbol, days, data).map((s) => (
            <li key={s}><button type="button" onClick={() => setText(s)} title={s}><ArrowRight size={12} strokeWidth={1.8} aria-hidden="true" /><span>{s}</span></button></li>
          ))}
        </ul>
        <Collapse open={pending !== null}>
          <div className="ts-confirm" role="group" aria-label="Start the News Desk">
            <p>{FORECAST}</p>
            <p className="mute selectable nwd-task">{pending ?? lastPending.current}</p>
            <div className="ts-actions">
              <button type="button" className="btn btn-primary btn-sm" onClick={start}>Start</button>
              <button type="button" className="btn btn-quiet btn-sm" onClick={() => setPending(null)}>Cancel</button>
            </div>
          </div>
        </Collapse>
        {error && <p role="alert" className="ts-err">{error}</p>}
        {run !== null && <BotRun key={run} runKey={run} bots={bots.data?.bots} />}
      </div>
    </Dialog>
  )
}
