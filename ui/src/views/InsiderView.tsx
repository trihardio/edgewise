// Insider: crypto's public "insider" data, live (Rassam, 2026-12-05). His two references: a terminal's on-chain tab
// (mempool and block socket tiles, then a table of Bitcoin transactions of 100 BTC or more with seen time, status,
// BTC moved, USD, transaction and from -> to) and a "neural core" of strings from agents to assets. Built on Lemma's
// look and data: more sources than the references (Ethereum and stablecoins, exchange labels, Hyperliquid's top
// traders, Binance positioning, stablecoin supply), all free. The feeds run while this screen is open (D-167).
import { useEffect, useState } from 'react'
import { api, useQuery, type Meta, type Onchain, type OnchainMove } from '../api'
import { BotWait } from '../components/BotWait'
import { Info, Notice, PageBar, Panel, Skeleton, Stat, Term } from '../components/ui'
import { NeuralCore } from '../insider/NeuralCore'
import { ago, flowWord, short, sourceLine, usd, who, txUrl } from '../insider/format'
import { fmtNum, tone } from '../lib/format'
import './insider.css'

const clock = (t: number, tz: string) =>
  new Intl.DateTimeFormat('en-GB', { timeZone: tz, hour: '2-digit', minute: '2-digit', second: '2-digit', hour12: false }).format(new Date(t * 1000))
const pct = (v: number | null | undefined) => (v == null ? '—' : `${(v * 100).toFixed(1)}%`)

/** "Seen" ticks every second between polls, as the reference's "last 7.9s ago". */
function useNow(): number {
  const [now, setNow] = useState(() => Date.now() / 1000)
  useEffect(() => { const id = setInterval(() => setNow(Date.now() / 1000), 1000); return () => clearInterval(id) }, [])
  return now
}

function Feeds({ d, now }: { d: Onchain; now: number }) {
  return (
    <ul className="ins-feeds">
      {d.sources.map((s) => (
        <li key={s.id} className={`is-${s.status}`} title={s.note ?? undefined}>
          <span className="ins-feed-name">{s.name}</span>
          <b><span className="ins-led" aria-hidden="true" />{s.status === 'live' ? 'Live' : s.status === 'connecting' ? 'Connecting' : s.status === 'down' ? 'Down' : 'Idle'}</b>
          <small>{sourceLine(s, now)}</small>
          <small className="ins-via">{s.via}</small>
        </li>))}
    </ul>
  )
}

function Who({ side }: { side: OnchainMove['from'] }) {
  return (
    <span className={side.owner ? 'ins-who is-known' : 'ins-who'} title={side.addr ?? undefined}>
      {who(side)}{side.times > 1 && <em className="ins-times" title="times this wallet moved size in the last 24 h">×{side.times}</em>}
    </span>
  )
}

function Moves({ rows, tz, unit, empty }: { rows: OnchainMove[]; tz: string; unit: 'BTC' | 'asset'; empty: string }) {
  if (!rows.length) return <p className="ins-empty">{empty}</p>
  return (
    <div className="ins-scroll">
      <table className="table ins-table">
        <thead><tr>
          <th>Seen</th><th>Status</th>{unit === 'asset' && <th>Asset</th>}<th className="r">{unit === 'BTC' ? 'BTC moved' : 'Amount'}</th>
          <th className="r">USD</th><th>Transaction</th><th>From → to</th><th>What</th>
        </tr></thead>
        <tbody>
          {rows.map((m) => {
            const url = txUrl(m)
            const id = m.id.replace(/^0x/, '')
            return (
              <tr key={`${m.id}:${m.log ?? ''}:${m.asset}`} className={m.risk ? 'is-flagged' : undefined}>
                <td className="num">{clock(m.seen, tz)}</td>
                <td><span className={`ins-status is-${m.status}`}>{m.status === 'confirmed' && m.block ? `Block ${fmtNum(m.block, 0)}` : 'Observed'}</span></td>
                {unit === 'asset' && <td>{m.asset}</td>}
                <td className="r num">{fmtNum(m.amount, m.asset === 'BTC' || m.asset === 'ETH' ? 2 : 0)}</td>
                <td className="r num">{usd(m.usd)}</td>
                <td>{url ? <a className="ins-tx" href={url} target="_blank" rel="noopener noreferrer">{id.slice(0, 10)}…{id.slice(-6)}</a> : short(m.id)}</td>
                <td><Who side={m.from} /> <span className="mute">→</span> <Who side={m.to} /></td>
                <td>{flowWord(m)} {m.risk && <span className="ins-risk" title={m.risk}>Flagged wallet</span>}</td>
              </tr>)
          })}
        </tbody>
      </table>
    </div>
  )
}

/** A source that has not answered yet and is down now: why its panel is empty. Null while it is still being read. */
function down(d: Onchain, id: string) {
  const s = d.sources.find((x) => x.id === id)
  return s?.status === 'down' ? <p className="ins-empty">{s.name}: no answer from {s.via} yet. It is asked again every few minutes. {s.note}</p> : null
}

function Smart({ d, now }: { d: Onchain; now: number }) {
  const s = d.smart
  if (!s) return down(d, 'hyperliquid') ?? <BotWait bot="insider" move="search" title="Reading the top traders' positions" tight>About 40 calls.</BotWait>
  const max = Math.max(1, ...s.coins.map((c) => c.long_usd + c.short_usd))
  return (
    <div className="ins-pad">
      <ul className="ins-bars">
        {s.coins.slice(0, 8).map((c) => (
          <li key={c.coin}>
            <span className="ins-coin">{c.coin}</span>
            <span className="ins-bar" aria-hidden="true">
              <i className="is-long" style={{ width: `${(100 * c.long_usd) / max}%` }} />
              <i className="is-short" style={{ width: `${(100 * c.short_usd) / max}%` }} />
            </span>
            <b className={`num ${tone(c.net_usd)}`}>{usd(c.net_usd, true)}</b>
            <small className="num">{c.n_long} long, {c.n_short} short</small>
          </li>))}
      </ul>
      <h3 className="label">Changes since the last read</h3>
      {d.smart_events.length ? (
        <ul className="ins-events">
          {d.smart_events.slice(0, 6).map((e) => (
            <li key={`${e.addr}${e.asset}${e.seen}${e.kind}`}>
              <span>#{e.rank} {e.kind} {e.asset} {e.side}</span><b className="num">{usd(e.usd)}</b><small>{ago(now - e.seen)}</small>
            </li>))}
        </ul>
      ) : <p className="ins-empty">None yet: changes show from the second read, 5 minutes after the first.</p>}
    </div>
  )
}

function Crowd({ d }: { d: Onchain }) {
  return (
    <div className="ins-pad">
      {d.crowd ? (
        <table className="table ins-crowd-table">
          <thead><tr><th>Binance futures</th><th className="r">Top traders long</th><th className="r">All accounts long</th><th className="r">Taker buy/sell</th></tr></thead>
          <tbody>
            {d.crowd.map((c) => (
              <tr key={c.coin}>
                <td>{c.coin}</td>
                <td className="r num">{pct(c.top_long)} <small className="mute">{pct(c.top_long_day)}</small></td>
                <td className="r num">{pct(c.accounts_long)} <small className="mute">{pct(c.accounts_long_day)}</small></td>
                <td className="r num">{c.taker == null ? '—' : c.taker.toFixed(2)}</td>
              </tr>))}
          </tbody>
        </table>
      ) : down(d, 'binance') ?? <Skeleton h={80} />}
      {d.stables ? (
        <table className="table ins-crowd-table">
          <thead><tr><th>Stablecoin supply</th><th className="r">Now</th><th className="r">24 h</th><th className="r">7 days</th></tr></thead>
          <tbody>
            {[...d.stables.assets, d.stables.total].map((r) => (
              <tr key={r.symbol}>
                <td>{r.symbol}</td><td className="r num">{usd(r.supply, false, 2)}</td>
                <td className={`r num ${tone(r.d1)}`}>{usd(r.d1, true)}</td><td className={`r num ${tone(r.d7)}`}>{usd(r.d7, true)}</td>
              </tr>))}
          </tbody>
        </table>
      ) : down(d, 'stables') ?? <Skeleton h={80} />}
    </div>
  )
}

/** The answer first: each reading as a figure and a plain sentence about it. */
function Lead({ d }: { d: Onchain }) {
  const f = d.flows.BTC
  const btc = d.crowd?.find((c) => c.coin === 'BTC')
  const big = d.smart?.biggest[0]
  const d1 = d.stables?.total.d1
  return (
    <div className="ins-lead">
      <div>
        <span><Term k="whale">Whale</Term> moves, 24 h</span>
        <b className="num">{fmtNum(d.counts.btc + d.counts.eth, 0)}</b>
        <p>{d.counts.btc + d.counts.eth ? 'Large transfers seen on chain' : 'No large transfer seen on chain yet'}: {d.counts.btc} in Bitcoin, {d.counts.eth} in Ethereum and stablecoins.</p>
      </div>
      <div>
        <span>Bitcoin <Term k="exchangeflow">exchange flow</Term>, net 24 h</span>
        <b className="num">{f ? `${f.net > 0 ? '+' : ''}${fmtNum(f.net, 1)} BTC` : '—'}</b>
        <p>{!f ? 'No big Bitcoin move recorded yet, so there is no flow to show.' : !f.in && !f.out ? 'No big move to or from a known exchange wallet yet.' : f.net > 0 ? 'More Bitcoin went into exchanges than came out.' : f.net < 0 ? 'More Bitcoin came out of exchanges than went in.' : 'As much Bitcoin went into exchanges as came out.'}</p>
        {f && <small>{fmtNum(f.in, 0)} in, {fmtNum(f.out, 0)} out. Only {f.moved ? Math.round((100 * f.labelled) / f.moved) : 0}% of {fmtNum(f.moved, 0)} BTC moved had a known owner.</small>}
      </div>
      <div>
        <span>Hyperliquid top traders, net</span>
        <b className={`num ${tone(d.smart?.net_usd)}`}>{usd(d.smart?.net_usd, true)}</b>
        <p>{!d.smart ? 'Reading their positions.' : `The ${d.smart.traders} top traders hold ${d.smart.net_usd < 0 ? 'more short than long' : d.smart.net_usd > 0 ? 'more long than short' : 'as much long as short'}.`}</p>
        {big && <small>Biggest: {big.coin} {big.side} {usd(big.usd)}</small>}
      </div>
      <div>
        <span>Stablecoin supply, 24 h</span>
        <b className={`num ${tone(d1)}`}>{usd(d1, true, 2)}</b>
        <p>{d1 == null ? 'Reading the supply.' : d1 > 0 ? 'There are more digital dollars than a day ago.' : d1 < 0 ? 'There are fewer digital dollars than a day ago.' : 'Supply is unchanged from a day ago.'}</p>
        {d.stables && <small>{d.stables.assets.map((a) => `${a.symbol} ${usd(a.d1, true)}`).join(', ')}, all others {usd(d.stables.assets.reduce((left, a) => left - a.d1, d.stables.total.d1), true)}</small>}
      </div>
      <div>
        <span>Binance top traders, Bitcoin</span>
        <b className="num">{pct(btc?.top_long)}</b>
        <p>{btc ? `Share of them that is long. It was ${pct(btc.top_long_day)} a day ago.` : 'Reading the ratios.'}</p>
        {btc && <small>All accounts: {pct(btc.accounts_long)} long</small>}
      </div>
    </div>
  )
}

export default function InsiderView({ meta }: { meta: Meta }) {
  const q = useQuery('onchain', () => api.onchain(), 5000)
  const now = useNow()
  const d = q.data
  const tz = meta.display_timezone
  const live = d?.sources.filter((s) => s.status === 'live').length ?? 0
  return (
    <div className="page ins">
      <PageBar title="Insider" stats={d && <>
        <Stat label="Feeds live">{live}/{d.sources.length}</Stat>
        <Stat label="Big moves, 24 h">{fmtNum(d.counts.btc + d.counts.eth, 0)}</Stat>
        <Stat label="BTC">{d.price.BTC ? `$${fmtNum(d.price.BTC, 0)}` : '—'}</Stat>
        <Stat label="Labelled wallets">{fmtNum(d.labels.wallets + d.labels.learned, 0)}</Stat>
      </>}>
        <Info label="How this works">
          <p>Public data only, no keys, no AI. Bitcoin: every new mempool transaction from blockchain.com's socket; a row
            is one that moves at least {d?.config.btc_min ?? 100} BTC, not counting change back to its own inputs. Blocks
            from mempool.space mark rows confirmed. Ethereum: a public node, once a minute, for ETH, USDT and USDC moves of
            at least {usd(d?.config.usd_min ?? 5e6)}. Smart money: Hyperliquid's top 40 traders by this month's PnL
            (account over $1M), read every 5 minutes. Crowd: Binance futures ratios. Supply: DefiLlama.</p>
          <p>Owners come from GraphSense's open label packs (exchange reserve wallets, mining pools, sanctions and hack
            lists; most from 2021-2023), files you add to data/onchain/labels/, and wallets learned from transactions
            that spend an exchange's coins together (marked "?"). Most wallets have no free label, so flows are partial.
            ×3 means a wallet moved size three times today. Observed means the coins moved, not that anyone bought or sold.</p>
          <p>The feeds run while this screen is open and stop {d?.config.watch_minutes ?? 10} minutes after; hours nobody
            watched have no rows. Vault: On-chain Data Sources.</p>
        </Info>
      </PageBar>
      <div className="page-body">
        {!d ? (
          q.loading || !q.error ? (
            <div className="ins-grid" role="status" aria-label="Loading the feeds">
              <Panel title="Right now" className="ins-wide"><div className="ins-lead">{[0, 1, 2, 3, 4].map((i) => <Skeleton key={i} h={96} />)}</div></Panel>
              <Panel title="Large Bitcoin transactions" className="ins-main"><div className="ins-pad"><Skeleton h={260} /></div></Panel>
              <Panel title="Top traders' positions" className="ins-side"><BotWait bot="insider" move="search" title="Following the big wallets" tight /></Panel>
            </div>
          ) : <Notice title="The feeds did not load" action={<button type="button" className="btn btn-quiet btn-sm" onClick={q.refresh}>Try again</button>}>{q.error.message}</Notice>
        ) : (
          <div className="ins-grid">
            <Panel title="Right now" className="ins-wide" plain="What large holders and traders are doing. It describes what happened; none of it is tested as a signal.">
              <Lead d={d} />
            </Panel>
            <div className="ins-col ins-main">
              <Panel title="Large Bitcoin transactions" note={`${d.config.btc_min} BTC or more`} plain="Each row is one big transfer. A transfer is not the same as a purchase or a sale.">
                <Moves rows={d.btc} tz={tz} unit="BTC" empty={`No transaction of ${d.config.btc_min} BTC or more yet. The feed reads about five transactions a second.`} />
              </Panel>
              <Panel title="Large Ethereum and stablecoin moves" note={`${usd(d.config.usd_min)} or more`} className="ins-fill" plain="The same list for Ether and the two big digital dollars.">
                <Moves rows={d.eth} tz={tz} unit="asset" empty="No ETH, USDT or USDC move that size yet. The node is read once a minute." />
              </Panel>
            </div>
            <div className="ins-col ins-side">
              <Panel title="Top traders' positions" note="Hyperliquid, by coin" plain="How much the most profitable accounts this month have bet on a rise (long) or a fall (short).">
                <Smart d={d} now={now} />
              </Panel>
              <Panel title="Crowd and stablecoins" note="Binance and DefiLlama" plain="Which way Binance futures traders lean (grey: a day ago), and how many stablecoins exist.">
                <Crowd d={d} />
              </Panel>
            </div>
            <Panel title="Neural core" note="seen in 24 h" className="ins-wide" plain="Which kind of event touched which coin. More strings mean more events.">
              <NeuralCore core={d.core} />
            </Panel>
            <Panel title="Feeds" note={d.watching ? `running while this screen is open, then ${d.config.watch_minutes} min` : 'stopped'} className="ins-wide" plain="Where the numbers come from, and whether each source is connected now.">
              <Feeds d={d} now={now} />
            </Panel>
          </div>
        )}
      </div>
    </div>
  )
}
