// Insider: crypto's public "insider" data, live (Rassam, 2026-12-05). His two references: a terminal's on-chain tab
// (mempool and block socket tiles, then a table of Bitcoin transactions of 100 BTC or more with seen time, status,
// BTC moved, USD, transaction and from -> to) and a "neural core" of strings from agents to assets. Built on Lemma's
// look and data: more sources than the references (Ethereum and stablecoins, exchange labels, Hyperliquid's top
// traders, Binance positioning, stablecoin supply), all free. The feeds run while this screen is open (D-167).
import { useEffect, useState } from 'react'
import { api, useQuery, type Meta, type Onchain, type OnchainMove } from '../api'
import { Info, PageBar, Panel, Skeleton, Stat } from '../components/ui'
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
                <td>{flowWord(m)}{m.risk && <span className="ins-risk" title={m.risk}>Flagged wallet</span>}</td>
              </tr>)
          })}
        </tbody>
      </table>
    </div>
  )
}

function Smart({ d, now }: { d: Onchain; now: number }) {
  const s = d.smart
  if (!s) return <div className="ins-pad"><Skeleton h={120} /><p className="ins-empty">Reading the top traders' positions (about 40 calls).</p></div>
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
            <small className="num">{c.n_long}L {c.n_short}S</small>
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
      ) : <Skeleton h={80} />}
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
      ) : <Skeleton h={80} />}
    </div>
  )
}

function Tiles({ d }: { d: Onchain }) {
  const f = d.flows.BTC
  const btc = d.crowd?.find((c) => c.coin === 'BTC')
  const big = d.smart?.biggest[0]
  return (
    <div className="tiles">
      <div className="tile">
        <span>Bitcoin into exchanges, net, 24 h</span>
        <b className="num">{f ? `${f.net > 0 ? '+' : ''}${fmtNum(f.net, 1)} BTC` : '—'}</b>
        <small>{f ? `${fmtNum(f.in, 0)} in, ${fmtNum(f.out, 0)} out; ${f.moved ? Math.round((100 * f.labelled) / f.moved) : 0}% of ${fmtNum(f.moved, 0)} BTC moved had a label` : 'no big Bitcoin move recorded yet'}</small>
      </div>
      <div className="tile">
        <span>Stablecoin supply, 24 h</span>
        <b className={`num ${tone(d.stables?.total.d1)}`}>{usd(d.stables?.total.d1, true, 2)}</b>
        <small>{d.stables ? d.stables.assets.map((a) => `${a.symbol} ${usd(a.d1, true)}`).join(', ') : 'loading'}</small>
      </div>
      <div className="tile">
        <span>Hyperliquid top traders, net</span>
        <b className={`num ${tone(d.smart?.net_usd)}`}>{usd(d.smart?.net_usd, true)}</b>
        <small>{d.smart ? `${d.smart.traders} traders${big ? `; biggest: ${big.coin} ${big.side} ${usd(big.usd)}` : ''}` : 'loading'}</small>
      </div>
      <div className="tile">
        <span>Binance top traders long, BTC</span>
        <b className="num">{pct(btc?.top_long)}</b>
        <small>{btc ? `${pct(btc.top_long_day)} a day ago; all accounts ${pct(btc.accounts_long)}` : 'loading'}</small>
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
        {!d ? <div className="ins-grid"><Panel title="Feeds" className="ins-wide"><div className="ins-pad"><Skeleton h={60} /></div></Panel></div> : (
          <>
            <Tiles d={d} />
            <div className="ins-grid">
              <Panel title="Feeds" note={d.watching ? `running while this screen is open, then ${d.config.watch_minutes} min` : 'stopped'} className="ins-wide">
                <Feeds d={d} now={now} />
              </Panel>
              <Panel title="Large Bitcoin transactions" note={`≥ ${d.config.btc_min} BTC moved, change excluded · ${d.counts.btc} in 24 h`} className="ins-main">
                <Moves rows={d.btc} tz={tz} unit="BTC" empty={`No transaction of ${d.config.btc_min} BTC or more yet. The feed reads about five transactions a second.`} />
              </Panel>
              <Panel title="Smart money" note="Hyperliquid top traders, net by coin" className="ins-side">
                <Smart d={d} now={now} />
              </Panel>
              <Panel title="Neural core" note="strings = events seen in 24 h, by desk and asset" className="ins-wide">
                <NeuralCore core={d.core} />
              </Panel>
              <Panel title="Large Ethereum and stablecoin moves" note={`≥ ${usd(d.config.usd_min)} · ${d.counts.eth} in 24 h`} className="ins-main">
                <Moves rows={d.eth} tz={tz} unit="asset" empty="No ETH, USDT or USDC move that size yet. The node is read once a minute." />
              </Panel>
              <Panel title="Crowd and stablecoins" note="Binance 1 h, a day ago in grey · DefiLlama" className="ins-side">
                <Crowd d={d} />
              </Panel>
            </div>
          </>
        )}
      </div>
    </div>
  )
}
