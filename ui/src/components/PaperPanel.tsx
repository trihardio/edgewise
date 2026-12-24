// The paper broker (src/lemma/forwardtest/broker.py) in the chart's side panel: an order ticket filled from the
// plan's long/short box, open positions with live P&L, pending orders and recent trades. Paper only: nothing here
// reaches an exchange. Buy and Short at market fill at once at the price on the chart (D-205); every other fill is worked
// out on the server from 1-minute bars each time this panel reads the account.
// With an IDX stock open it is the IDX wallet (D-163): only IDX items, and the IDX forward bot. Other symbols show the
// other markets' items, never IDX ones, so the two wallets stay apart.
import { memo, useEffect, useRef, useState } from 'react'
import { api, ApiError, getCached, type PaperOrderType, type PaperPlaced, type PaperPosition, type Side } from '../api'
import { handChanged, handClosed, handOpened, paperChanged, usePaperBook } from '../chart/paper'
import { instantLevels } from '../chart/paperbook'
import { chartHandle, toast } from '../chart/state'
import { ForwardBot } from '../screener/ForwardBot'
import { fmtNum, fmtPrice, fmtQty, fmtR, marketOf, PAPER_REASON, refusalText, tickerOf } from '../lib/format'
import { planFor, setPlan, setState, useStore } from '../lib/store'
import { Info, Notice, Segmented } from './ui'

const SIDES = ['Long', 'Short'] as const
const TYPES: Record<string, PaperOrderType> = { Market: 'market', Limit: 'limit', Stop: 'stop' }
const MARGIN = ['crypto', 'forex', 'commodity'] // margin markets (portfolio/leverage.py); IDX and US are cash accounts
const when = (t: number, tz: string) => new Date(t * 1000).toLocaleString('en-GB', { day: '2-digit', month: 'short', hour: '2-digit', minute: '2-digit', timeZone: tz })
const num = (s: string) => { const v = Number(s.replace(/,/g, '')); return s.trim() && Number.isFinite(v) && v > 0 ? v : null }
const money = (market: string, v: number | null) => (v === null ? '—' : (v > 0 ? '+' : '') + fmtNum(v, market === 'idx' ? 0 : 2))
const tone = (v: number | null) => (v === null || v === 0 ? '' : v > 0 ? 'up' : 'dn')

/** The chart's live price, when it shows this symbol; null leaves the price to the server. */
const livePrice = (symbol: string) => { const l = chartHandle.current?.live(); return l?.symbol === symbol ? l.price : null }

/** What went wrong with a press. No answer (status 0) does not mean that nothing happened: the server may have done it all the same. */
const problemOf = (e: unknown) => e instanceof ApiError && e.status === 0
  ? 'The backend did not answer. The order may still have gone through: check the list below before you press again.'
  : e instanceof Error ? e.message : String(e)

/** One open position: P&L, then its stop and target as fields. Save moves them (they must stay on their side of the
 * last price, the server checks); the drawn rays follow on the next read. */
function PositionRow({ p, busy, act }: { p: PaperPosition; busy: boolean; act: (fn: () => Promise<unknown>) => Promise<void> }) {
  const [stop, setStop] = useState(String(p.stop)), [target, setTarget] = useState(String(p.target ?? ''))
  const [seen, setSeen] = useState({ stop: p.stop, target: p.target })
  if (seen.stop !== p.stop || seen.target !== p.target) { // moved elsewhere (or saved): show the server's levels
    setSeen({ stop: p.stop, target: p.target }); setStop(String(p.stop)); setTarget(String(p.target ?? ''))
  }
  const s = num(stop), t = num(target)
  const changed = (s !== null && s !== p.stop) || (t !== null && t !== p.target)
  const save = () => act(() => api.paperAmend(p.id, { ...(s !== null && s !== p.stop ? { stop: s } : {}), ...(t !== null && t !== p.target ? { target: t } : {}) }))
  const edit = (label: string, value: string, set: (v: string) => void) => (
    <label className="pa-field">
      <span>{label}</span>
      <input className="input num" inputMode="decimal" autoComplete="off" spellCheck={false} value={value} placeholder="none" disabled={!!p.closing}
        onChange={(e) => set(e.target.value)} onKeyDown={(e) => { if (e.key === 'Enter' && changed && !busy) save() }} />
    </label>
  )
  return (
    <div className="pa-row">
      <button type="button" className="pa-sym" onClick={() => setState({ symbol: p.symbol })} title="Show on the chart">
        <b>{tickerOf(p.symbol)}</b> <span className={p.side === 'long' ? 'up' : 'dn'}>{p.side === 'long' ? 'Long' : 'Short'}</span>{p.hand ? <span className="mute"> yours</span> : null}
      </button>
      <span className={`num ${tone(p.upnl)}`}>{money(p.market, p.upnl)} <span className="mute">{fmtR(p.r, 1)}</span></span>
      {p.closing ? <span className="mute">Closing at the next bar</span>
        : <button type="button" className="btn btn-quiet btn-sm" disabled={busy} onClick={() => act(async () => { await api.paperClose(p.id, livePrice(p.symbol)); if (p.hand) handClosed(p.id) })}>Close</button>}
      <span className="pa-sub num mute">{fmtQty(p.qty)} @ {fmtPrice(p.symbol, p.entry)}{p.last !== null ? ` · last ${fmtPrice(p.symbol, p.last)}` : ''}
        {p.leverage && p.leverage > 1 ? ` · ${fmtNum(p.leverage, 0)}×${p.liquidation ? ` · liq ${fmtPrice(p.symbol, p.liquidation)}` : ''}` : ''}
        {p.parts?.length && p.qty0 ? ` · ${fmtNum(100 * (1 - p.qty / p.qty0), 0)}% already sold` : ''}
        {p.exits ? ` · strategy exits on ${p.exits.tf} candles` : ''}</span>
      <div className="pa-edit">
        {edit('Stop', stop, setStop)}
        {edit('Target', target, setTarget)}
        <button type="button" className="btn btn-quiet btn-sm" disabled={!changed || busy || !!p.closing} onClick={save}>Save</button>
      </div>
    </div>
  )
}

function PaperPanelImpl({ symbol, tz }: { symbol: string; tz: string }) {
  const q = usePaperBook()
  const d = useStore((s) => planFor(s, symbol))
  const [typeLabel, setType] = useState('Market')
  const [levText, setLev] = useState('') // empty = Auto: the highest leverage whose liquidation sits past the stop
  const idx = marketOf(symbol) === 'idx'
  const margined = MARGIN.includes(marketOf(symbol)), lev = num(levText)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [refused, setRefused] = useState<PaperPlaced['checks']>([])
  useEffect(() => { setError(null); setRefused([]) }, [symbol])
  const shown = useRef(symbol) // an answer can land after the chart has moved on: it then names its own symbol
  shown.current = symbol
  const type = TYPES[typeLabel]
  const entry = num(d.entry), stop = num(d.stop), target = num(d.targets[0] ?? '')
  const levOk = !margined || !levText.trim() || (lev !== null && lev >= 1)
  const noShort = idx && d.side === 'short' // a short drawn on the chart: the server refuses it (idx_long_only)
  const ready = stop !== null && target !== null && entry !== null && levOk && !noShort

  const act = async (fn: () => Promise<unknown>, all = false, on = symbol) => { // `all`: a bot's trade changed, not his own
    setBusy(true); setError(null); setRefused([])
    try { await fn() } catch (e) { setError((on === shown.current ? '' : `${tickerOf(on)}: `) + problemOf(e)) } finally { setBusy(false); handChanged(); if (all) paperChanged() }
  }
  const refuse = (out: PaperPlaced) => {
    const failed = out.checks.filter((c) => !c.pass)
    if (symbol !== shown.current) throw new Error(`Refused: ${failed.map(refusalText).join('; ')}`)
    setRefused(failed)
  }
  const place = () => act(async () => {
    const out = await api.paperOrder({ symbol, side: d.side, type, price: entry, stop: stop!, target: target!, leverage: margined ? lev : null })
    if (!out.ok) refuse(out)
  })
  /** Filled now at the chart's price: the plan's stop and target where they fit this side, else 1 ATR and 2R. */
  const instant = (side: Side) => act(async () => {
    const live = chartHandle.current?.live()
    if (!live || live.symbol !== symbol) throw new Error('The chart has no price yet. Try again once its candles show.')
    const out = await api.paperOrder({ symbol, side, type: 'market', price: null, at: live.price, leverage: margined ? lev : null,
      ...instantLevels(side, live.price, live.atr, stop, target, idx) })
    if (!out.ok || !out.position) return refuse(out)
    handOpened(out.position)
    toast(`Paper ${side} ${tickerOf(symbol)} opened at ${fmtPrice(symbol, out.position.entry)}`)
  })

  const field = (label: string, value: string, onChange: (v: string) => void, placeholder = '—') => (
    <label className="pp-field">
      <span>{label}</span>
      <input className="input num" inputMode="decimal" autoComplete="off" spellCheck={false} value={value} placeholder={placeholder} onChange={(e) => onChange(e.target.value)} />
    </label>
  )

  const book = q.data
  const acct = book?.accounts[marketOf(symbol)]
  const mine = <T extends { market: string }>(xs: T[]) => xs.filter((x) => (x.market === 'idx') === idx)
  const positions = book ? mine(book.positions) : [], orders = book ? mine(book.orders) : [], trades = book ? mine(book.trades) : []
  const errors = book ? Object.fromEntries(Object.entries(book.errors).filter(([s]) => (marketOf(s) === 'idx') === idx)) : {}
  return (
    <section className="pp" aria-label={idx ? 'IDX paper wallet' : 'Paper broker'}>
      <header className="pn-head">
        <h2>{idx ? 'IDX paper wallet' : 'Paper broker'}</h2>
        <Info label="How paper orders fill">
          {idx && 'This is the IDX wallet: IDX stocks only, kept apart from the other markets\' paper trades. '}
          Buy and Short at market open at once at the chart's price, with fees and no slippage. They take the stop and target
          below where they fit that side, else 1 ATR and 2R. Limit and stop orders fill when a later bar trades through them.
          Your trades are kept apart from the bots', marked &quot;yours&quot;, and only your own position on a coin blocks another. Every position has a stop and a target, the stop is checked first, and fees, slippage, IDX lots and ticks are charged
          as in the backtests. Size comes from config/risk.yaml (1% risk at the stop); paper trades have no portfolio
          limits, minimum reward:risk or margin limit, only per-trade checks (stop, size, leverage, liquidation), one
          position per symbol, and cash within equity for IDX and US.
          Crypto, forex and commodity orders use leverage: Auto takes the highest whose liquidation sits past your stop,
          up to Binance's max for the size (50× where Binance has none). The risk at the stop stays the same.
          Fills are worked out when this panel reads the account, so a closed app catches up on the bars it missed.
        </Info>
      </header>
      <p className="plain">Practise a trade with pretend money at real prices. No order is sent anywhere.</p>

      <div className="pp-lead">
        {acct ? <><b className="figure num">{fmtNum(acct.equity, marketOf(symbol) === 'idx' ? 0 : 2)}</b><span className="mute">{acct.currency} paper equity</span></>
          : <p className="mute">{q.loading ? 'Reading the balance…' : q.error ? 'The balance did not load.' : 'No paper trades in this market yet.'}</p>}
      </div>
      {idx && <div className="pp-bot"><ForwardBot market="idx" tz={tz} /></div>}

      <div className="pp-form">
        {type !== 'market' && <Segmented label="Side" options={SIDES} value={d.side === 'long' ? 'Long' : 'Short'} onChange={(v) => setPlan(symbol, { side: v === 'Long' ? 'long' : 'short' })}
          off={idx ? { Short: 'IDX is long only: retail cannot short Indonesian stocks' } : undefined} />}
        <Segmented label="Order type" options={Object.keys(TYPES)} value={typeLabel} onChange={setType} />
        {type !== 'market' && field(type === 'limit' ? 'Limit price' : 'Stop entry', d.entry, (v) => setPlan(symbol, { entry: v }))}
        {field('Stop-loss', d.stop, (v) => setPlan(symbol, { stop: v }), type === 'market' ? '1 ATR' : '—')}
        {field('Take-profit', d.targets[0] ?? '', (v) => setPlan(symbol, { targets: [v, ...d.targets.slice(1)] }), type === 'market' ? '2R' : '—')}
        {margined && field('Leverage ×', levText, setLev, 'Auto')}
      </div>
      <div className="pp-actions">
        {type === 'market' ? (
          <div className="pp-now">
            <button type="button" className="btn btn-sm" data-side="long" disabled={busy || !levOk} onClick={() => instant('long')}>Buy now</button>
            {!idx && <button type="button" className="btn btn-sm" data-side="short" disabled={busy || !levOk} onClick={() => instant('short')}>Short now</button>}
          </div>
        ) : (
          <>
            <button type="button" className="btn btn-primary btn-sm" disabled={!ready || busy} onClick={place}>
              {busy ? 'Sending…' : `Paper ${d.side === 'long' ? 'buy' : 'sell'} ${tickerOf(symbol)}`}
            </button>
            {!ready && <p className="mute">{noShort ? 'IDX is long only: choose Long, with the stop below the price.' : 'Set a price, a stop-loss and a take-profit, or draw them with the long/short tool.'}</p>}
          </>
        )}
      </div>
      {error && <p className="pp-error" role="alert">{error}</p>}
      {refused.length > 0 && <ul className="pp-fails" role="alert">{refused.map((c) => <li key={c.id}>Refused: {refusalText(c)}</li>)}</ul>}

      {q.error && (
        <Notice title={book ? 'The paper account is not up to date' : 'The paper account did not load'}
          action={<button type="button" className="btn btn-quiet btn-sm" onClick={q.refresh}>Try again</button>}>{q.error.message}</Notice>
      )}
      {[...new Set(Object.values(errors))].map((m) => (
        <p key={m} className="pp-error">Fill checks delayed for {Object.keys(errors).filter((s) => errors[s] === m).map(tickerOf).join(', ')}: {m}. The next check starts where the last one stopped.</p>
      ))}

      {positions.length > 0 && <h3 className="pa-head">Positions</h3>}
      {positions.map((p) => <PositionRow key={p.id} p={p} busy={busy} act={(fn) => act(fn, !p.hand, p.symbol)} />)}

      {orders.length > 0 && <h3 className="pa-head">Pending orders</h3>}
      {orders.map((o) => (
        <div key={o.id} className="pa-row">
          <button type="button" className="pa-sym" onClick={() => setState({ symbol: o.symbol })} title="Show on the chart">
            <b>{tickerOf(o.symbol)}</b> <span className={o.side === 'long' ? 'up' : 'dn'}>{o.side === 'long' ? 'Buy' : 'Sell'} {o.type}</span>
          </button>
          <span className="num">{o.price === null ? 'next open' : fmtPrice(o.symbol, o.price)}</span>
          <span className="pa-sub num mute">{fmtQty(o.qty)} · stop {fmtPrice(o.symbol, o.stop)} · {o.target === null ? 'no target' : `target ${fmtPrice(o.symbol, o.target)}`}{o.expires ? ` · ends in ${fmtNum(Math.max(0, (o.expires * 1000 - Date.now()) / 3_600_000), 1)} h if unfilled` : ''}</span>
          <button type="button" className="btn btn-quiet btn-sm" disabled={busy} onClick={() => act(() => api.paperCancel(o.id), true, o.symbol)}>Cancel</button>
        </div>
      ))}

      {book && <h3 className="pa-head">Closed trades{trades.length ? ` (${trades.length})` : ''}</h3>}
      {book && !trades.length && <p className="pa-sub mute pa-empty">{getCached('paper') ? 'None yet: a position lands here when its stop, target or Close fills.'
        : q.error ? 'The bots\' trades did not load.' : 'Reading the bots\' trades…'}</p>}
      {trades.map((t) => (
        <div key={t.id + t.closed} className="pa-row">
          <button type="button" className="pa-sym" onClick={() => setState({ symbol: t.symbol })} title="Show on the chart">
            <b>{tickerOf(t.symbol)}</b> <span className={t.side === 'long' ? 'up' : 'dn'}>{t.side === 'long' ? 'Long' : 'Short'}</span> <span className="mute">{PAPER_REASON[t.reason]}{t.hand ? ' · yours' : ''}</span>
          </button>
          <span className={`num ${tone(t.pnl)}`}>{money(t.market, t.pnl)} <span className="mute">{fmtR(t.r, 1)}</span></span>
          <span className="pa-sub num mute">
            {fmtQty(t.qty)}{t.leverage && t.leverage > 1 ? ` · ${fmtNum(t.leverage, 0)}×` : ''} · {fmtPrice(t.symbol, t.entry)} → {fmtPrice(t.symbol, t.exit)}
            <br />{when(t.opened, tz)} → {when(t.closed, tz)} · fees {fmtNum(t.entry_fee + t.exit_fee + t.funding, 2)}
            {t.reason === 'early' && t.detail ? ` · ${t.detail}` : ''}
          </span>
        </div>
      ))}
    </section>
  )
}

export const PaperPanel = memo(PaperPanelImpl)
