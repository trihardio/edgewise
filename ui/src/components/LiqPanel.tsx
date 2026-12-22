// Chart side panel: the ESTIMATED liquidation map for BTC, ETH and SOL perpetuals (src/edgewise/data/liquidations.py).
// Long liquidations (below price) grow left, short liquidations (above price) grow right, on a price axis; the nearest
// clusters are listed. Reasoning and the measured stop-hunt test: vault note "Liquidation Heatmap".
import { useState } from 'react'
import { api, useQuery, type LiqMap } from '../api'
import { More } from './ui'
import { fmtNum, fmtSigned, tickerOf } from '../lib/format'
import { Readout, Ready, useWidth } from '../quant/charts'
import '../views/quant.css'

const COVERED = ['BTCUSDT', 'ETHUSDT', 'SOLUSDT']
const ROWS = 48 // price rows in the profile (bins are merged to fit)
const usd = (v: number) => `$${fmtNum(v / 1e6, v >= 1e8 ? 0 : 1)}M`

function Profile({ m, h }: { m: LiqMap; h: number }) {
  const [ref, w] = useWidth()
  const [at, setAt] = useState<number | null>(null)
  const lo = m.price * 0.94, hi = m.price * 1.06 // the +-6% that matters intraday; the API keeps +-10%
  const rows = Array.from({ length: ROWS }, (_, i) => ({ p0: lo + ((hi - lo) * i) / ROWS, p1: lo + ((hi - lo) * (i + 1)) / ROWS, long: 0, short: 0 }))
  for (const b of m.bins) {
    const i = Math.floor(((b.price - lo) / (hi - lo)) * ROWS)
    if (i >= 0 && i < ROWS) { rows[i].long += b.long_usd; rows[i].short += b.short_usd }
  }
  const top = Math.max(1, ...rows.map((r) => Math.max(r.long, r.short)))
  const mid = w / 2, half = w / 2 - 6, rh = h / ROWS
  const y = (p: number) => h - ((p - lo) / (hi - lo)) * h
  const r = at === null ? null : rows[at]
  return (
    <>
      <Readout>{r ? <>{fmtNum(r.p0, 0)}–{fmtNum(r.p1, 0)} · longs <b>{usd(r.long)}</b> · shorts <b>{usd(r.short)}</b></>
        : <>Estimated liquidations within ±6% · price {fmtNum(m.price, 2)}</>}</Readout>
      <div ref={ref} className="q-plot" style={{ height: h }}>
        {w > 0 && (
          <svg width={w} height={h} role="img" aria-label={`${m.symbol} estimated liquidation levels`} onPointerLeave={() => setAt(null)}>
            {rows.map((row, i) => {
              const top0 = h - (i + 1) * rh
              return (
                <g key={i} onPointerEnter={() => setAt(i)}>
                  <rect className="q-hit" x={0} y={top0} width={w} height={rh} />
                  {row.long > 0 && <rect className="q-bar is-dn" data-on={at === i} x={mid - (row.long / top) * half} y={top0 + 0.5} width={(row.long / top) * half} height={Math.max(1, rh - 1)} />}
                  {row.short > 0 && <rect className="q-bar is-up" data-on={at === i} x={mid} y={top0 + 0.5} width={(row.short / top) * half} height={Math.max(1, rh - 1)} />}
                </g>
              )
            })}
            <line className="q-zero is-base" x1={mid} x2={mid} y1={0} y2={h} />
            <g className="q-gex-mark"><line x1={0} x2={w} y1={y(m.price)} y2={y(m.price)} />
              <text className="q-bar-mark" x={4} y={y(m.price) - 14}>Price {fmtNum(m.price, 0)}</text></g>
            <text className="q-bar-mark" x={4} y={4}>+6%</text>
            <text className="q-bar-mark" x={4} y={h - 14}>−6%</text>
          </svg>
        )}
      </div>
      <p className="q-keyline" aria-hidden="true">
        <span><i className="q-key is-box" style={{ background: 'var(--down)' }} />Longs liquidated if price falls here</span>
        <span><i className="q-key is-box" style={{ background: 'var(--up)' }} />Shorts liquidated if price rises here</span></p>
    </>
  )
}

export function LiqPanel({ symbol }: { symbol: string }) {
  const t = tickerOf(symbol).toUpperCase().replace(/\.P$/, '')
  const covered = COVERED.includes(t)
  const q = useQuery(`liq:${t}`, () => api.liquidations(covered ? t : 'BTCUSDT'), 5 * 60_000)
  return (
    <section aria-label="Liquidation map">
      <header className="pn-head"><h2>Liquidations</h2></header>
      <p className="plain">An estimate of the prices where borrowed positions would be force-closed. A longer bar means more money.</p>
      {!covered && <p className="mute" style={{ padding: '0 var(--s2)' }}>The map covers BTC, ETH and SOL perpetuals; showing BTCUSDT.</p>}
      <div style={{ padding: '0 var(--s2)' }}>
        <Ready q={q} h={420} failed="The liquidation map did not load">{(m) => {
          const below = m.long_clusters.filter((c) => c.dist_pct < 0).sort((a, b) => b.dist_pct - a.dist_pct)[0]
          const above = m.short_clusters.filter((c) => c.dist_pct > 0).sort((a, b) => a.dist_pct - b.dist_pct)[0]
          return (
            <>
              <Profile m={m} h={420} />
              <dl className="q-facts is-two num">
                <div><dt>Largest below (longs)</dt><dd>{below ? <>{fmtNum(below.price, 0)}<span>{fmtSigned(below.dist_pct, 1)}% · {usd(below.usd)}</span></> : '—'}</dd></div>
                <div><dt>Largest above (shorts)</dt><dd>{above ? <>{fmtNum(above.price, 0)}<span>{fmtSigned(above.dist_pct, 1)}% · {usd(above.usd)}</span></> : '—'}</dd></div>
              </dl>
              <p className="q-note">Estimate, not exchange data. Use it to see where a move can accelerate, not as an entry signal.</p>
              <More label="Method and tests">
                <p>Bybit open interest added over {m.days} days, spread over assumed leverage
                  ({Object.keys(m.leverage).map((l) => `${l}x`).join(', ')}) and removed when price trades through.</p>
                <p>Tested on 180 days of BTC, ETH and SOL: a sweep of a cluster followed by a close back (the "stop hunt") did not lead to a reliable reversal, and
                  price did not travel to the bigger cluster more often than distance explains. After a close through a long
                  cluster (a flush) the next 4 hours rose on all three coins (+0.1% to +0.8%), an untested idea, not a strategy.</p>
              </More>
            </>
          )
        }}</Ready>
      </div>
    </section>
  )
}
