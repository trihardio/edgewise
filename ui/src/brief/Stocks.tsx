// Brief section 9: one page per stock, like the deck's pages. The chart carries every bar on disk and the backend's
// computed drawings (level rays, Fibonacci grid, trend lines, structure, patterns, and for a pick a position box
// right of the last bar), all read-only.
import { ChartCandlestick } from 'lucide-react'
import { memo } from 'react'
import type { BriefLevel, BriefStock } from '../api'
import { fmtNum, fmtPrice } from '../lib/format'
import { setState } from '../lib/store'
import { BriefChart } from './BriefChart'
import { dir, pct, TIER_LABEL } from './fmt'
import { More } from '../components/ui'
import { Chip, flowTone, Lead, Row, Section } from './parts'

const prices = (symbol: string, ls: BriefLevel[]) => (ls.length ? ls.map((l) => fmtPrice(symbol, l.price)).join(' • ') : '—')

const StockCard = memo(function StockCard({ s }: { s: BriefStock }) {
  const extra = s.tags.filter((t) => t !== s.flow_label)
  return (
    <article className="rep-card bf-stock" aria-label={`${s.ticker} stock page`}>
      <p className="bf-fine mute num">
        {TIER_LABEL[s.tier]} · ATR {fmtNum(s.atr_pct, 1)}% · relative volume {s.rvol == null ? '—' : `${fmtNum(s.rvol, 2)}×`} · MA20 {fmtPrice(s.symbol, s.ma20)} · MA50 {fmtPrice(s.symbol, s.ma50)}
      </p>
      <BriefChart candles={s.candles} ma20={s.ma20_line} ma50={s.ma50_line} ma200={s.ma200_line} shapes={s.drawings} tick={s.tick} symbol={s.symbol}
        height={340} visible={250} controls label={`${s.ticker} daily candles with its support and resistance, trend lines, Fibonacci grid and patterns`} />
      <dl className="bf-kv">
        <dt>Flow</dt>
        <dd className="bf-chips">
          <Chip tone={flowTone(s.flow_label)}>{s.flow_label}</Chip>
          {extra.map((t) => <Chip key={t} tone={flowTone(t)}>{t}</Chip>)}
        </dd>
        <dt>View</dt><dd className="selectable"><Lead className="" text={s.view} /></dd>
        <dt>Support</dt><dd className="num">{prices(s.symbol, s.supports)}</dd>
        <dt>Resistance</dt><dd className="num">{prices(s.symbol, s.resistances)}</dd>
        <dt>Base swing</dt><dd className="num">{s.base_swing ? `${fmtPrice(s.symbol, s.base_swing.low)} – ${fmtPrice(s.symbol, s.base_swing.high)}` : '—'}</dd>
      </dl>
      <More label="Flow note and strategy">
        <p><b>Flow note:</b> {s.flow_note}</p>
        <p><b>Strategy:</b> {s.strategy}</p>
      </More>
      <div className="bf-stock-foot">
        <button type="button" className="btn btn-quiet btn-sm" onClick={() => setState({ symbol: s.symbol, view: 'chart' })}>
          <ChartCandlestick size={15} strokeWidth={1.6} aria-hidden="true" /> Open in Chart
        </button>
      </div>
    </article>
  )
})

export function StocksSection({ stocks }: { stocks: BriefStock[] }) {
  return (
    <Section title="Stock pages" plain="One line for each stock. Press it for the chart and the levels." aside={`${stocks.length} stocks`} bare>
      {stocks.length
        ? <div className="bf-rows">{stocks.map((s) => (
            <Row key={s.symbol} id={`bf-${s.ticker}`} label={`${s.ticker} stock page`} head={<>
              <span className="bf-row-id"><b>{s.ticker}</b><span className="mute bf-ellipsis">{s.name}</span></span>
              <span className="num">{fmtPrice(s.symbol, s.close)}</span>
              <span className={`num ${dir(s.change_pct)}`}>{pct(s.change_pct)}</span>
              <span><Chip tone={flowTone(s.flow_label)}>{s.flow_label}</Chip></span>
              <span className="mute">{TIER_LABEL[s.tier]}</span>
            </>}>
              <StockCard s={s} />
            </Row>
          ))}</div>
        : <p className="mute">No stock pages in this brief.</p>}
    </Section>
  )
}
