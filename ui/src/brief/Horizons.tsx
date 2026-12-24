// Price forecast: where a market, stock or coin may close in 1 day to 3 years (GET /api/horizons, and `horizons` on the
// stock and coin analysis). One market is a fan with a table that repeats every number in it; a group is a list whose rows
// open their fan. The range is the forecast; a direction is named only where it was measured. The bounds are for the close
// on that date, never for the days before it.
import { ChevronDown } from 'lucide-react'
import { useState } from 'react'
import { api, useQuery, type HorizonGroup, type HorizonRow, type Horizons, type HorizonsAnswer } from '../api'
import { PriceFloor } from '../components/PriceFloor'
import { Collapse, Info, Notice, Segmented, Skeleton } from '../components/ui'
import { useWidth } from '../quant/charts'
import { shortDate } from './fmt'
import {
  barScale, chance, firstSentence, gridMoves, groupVerdict, heightScale, heldText, levelAt, moveText, pastCloses, priceText, rangeText, recordText, spansOf, tag, usable, type Tag,
} from './horizonmath'
import { Section } from './parts'
import './horizons.css'

const TITLE = 'Price forecast'
const PLAIN = 'On each date the price should close inside the shaded band most of the time. Held is how often bands made this way were right before.'
const day = (iso: string) => `${shortDate(iso)} ${iso.slice(0, 4)}`

function About({ items }: { items: Horizons[] }) {
  const each = (pick: (h: Horizons) => string) => [...new Set(items.map(pick).filter(Boolean))]
  const rest = items.length === 1 ? firstSentence(items[0].verdict)[1] : ''
  return (
    <>
      {rest ? `${rest} ` : ''}
      A range is for the close on that date only; the price can leave it on the way there.
      The whole band aims to hold 8 times in 10 and the inner band 5 times in 10; Held is how often the whole one really did on later years.
      No measured direction edge: the chance shown is how often it rose before. Where that share told no more than a coin flip it is given as history only, as “rose 57% before”.
      The dates are spaced evenly here although they are very uneven in time. When the range is very wide, equal steps up the chart are equal ratios, not equal amounts.
      {items.some((h) => h.unit === 'bp') ? ' For a yield, up means the yield rises, and its moves are in basis points (100 bp is 1 percentage point) on a scale of their own.' : ''}
      {' '}{each((h) => h.method).join(' ')}
      {each((h) => h.source).length ? ` Written up in: ${each((h) => h.source).join(', ')}.` : ''}
    </>
  )
}

const Mark = ({ t }: { t: Tag }) => <>{t.kind ? <span aria-hidden="true">{t.kind === 'up' ? '▲ ' : '▼ '}</span> : null}{t.word}</>

function Fan({ h, rows, on, onSpan }: { h: Horizons; rows: HorizonRow[]; on: HorizonRow; onSpan: (s: string, hover?: boolean) => void }) {
  const [box, w] = useWidth()
  const past = pastCloses(h, (h.past ?? []).map(([t, c]) => ({ t, c })))
  const height = rows.length > 3 ? 264 : 200
  const TOP = 14, BOTTOM = height - 26, LEFT = 50
  const right = Math.max(...rows.flatMap((r) => [r.lo80, r.mid, r.hi80]).map((v) => priceText(h, v).length)) * 6.8 + 18 // room for the longest price
  const end = w - right
  const now = past.length ? LEFT + (end - LEFT) * (w < 520 ? 0.2 : 0.34) : LEFT + 8
  const step = (end - now) / rows.length
  const s = heightScale(h, rows, past.map((c) => c.c))
  const y = (v: number) => BOTTOM - s.at(v) * (BOTTOM - TOP)
  const x = (i: number) => now + (i + 1) * step
  const line = (pick: (r: HorizonRow) => number) => [`${now},${y(h.price)}`, ...rows.map((r, i) => `${x(i)},${y(pick(r))}`)]
  const band = (lo: (r: HorizonRow) => number, hi: (r: HorizonRow) => number) => [...line(hi), ...line(lo).reverse()].join(' ')
  const at = rows.indexOf(on)
  // three price tags on the right edge, kept a line apart when the range is thin
  const mid = Math.max(TOP + 16, Math.min(BOTTOM - 16, y(on.mid)))
  const tags = [{ v: on.hi80, y: Math.min(y(on.hi80), mid - 17) }, { v: on.mid, y: mid }, { v: on.lo80, y: Math.max(y(on.lo80), mid + 17) }]
  const last = rows[rows.length - 1]
  return (
    <div ref={box} className="hz-plot" style={{ height }} onPointerLeave={() => onSpan('', true)}>
      {w > 0 && (
        <svg className="hz-chart num" width={w} height={height} role="img"
          aria-label={`${h.name}: ${priceText(h, h.price)} now. In ${last.label} it should close between ${priceText(h, last.lo80)} and ${priceText(h, last.hi80)}${heldText(last) ? `; ranges like that held ${heldText(last)} of the time` : ', about 8 times in 10'}. The table has every number.`}>
          {gridMoves(h, s, BOTTOM - TOP).map((m) => (
            <g key={m}>
              <line className="hz-grid" data-zero={m === 0 || undefined} x1={LEFT} x2={end} y1={y(levelAt(h, m))} y2={y(levelAt(h, m))} />
              <text x={LEFT - 6} y={y(levelAt(h, m)) + 4} textAnchor="end">{m === 0 ? '0' : moveText(h, m)}</text>
            </g>
          ))}
          <polygon className="hz-b80" points={band((r) => r.lo80, (r) => r.hi80)} />
          <polygon className="hz-b50" points={band((r) => r.lo50, (r) => r.hi50)} />
          <polyline className="hz-mid" points={line((r) => r.mid).join(' ')} />
          {past.length ? <polyline className="hz-past" points={[...past.map((c, i) => `${LEFT + (i / past.length) * (now - LEFT)},${y(c.c)}`), `${now},${y(h.price)}`].join(' ')} /> : null}
          <line className="hz-now" x1={now} x2={now} y1={TOP - 6} y2={BOTTOM} />
          <line className="hz-at" x1={x(at)} x2={x(at)} y1={TOP - 6} y2={BOTTOM} />
          {tags.map((t, i) => (
            <g key={i}>
              <line className="hz-guide" x1={x(at)} x2={end} y1={y(t.v)} y2={y(t.v)} />
              <circle className="hz-dot" cx={x(at)} cy={y(t.v)} r={3.5} />
              <rect className="hz-tag" x={end + 6} y={t.y - 8} width={right - 6} height={16} />
              <text className="hz-tagtext" x={end + 11} y={t.y + 4}>{priceText(h, t.v)}</text>
            </g>
          ))}
          {past.length && now - LEFT > 110 ? <text x={LEFT} y={height - 8}>{new Date(past[0].t * 1000).toLocaleDateString('en-GB', { month: 'short', year: 'numeric', timeZone: 'UTC' })}</text> : null}
          <text x={now} y={height - 8} textAnchor={past.length ? 'middle' : 'start'}>Now</text>
          {rows.map((r, i) => <text key={r.span} data-on={r === on || undefined} x={x(i)} y={height - 8} textAnchor="middle">{step < 58 ? r.span.toUpperCase() : r.label}</text>)}
          {rows.map((r, i) => <rect key={r.span} className="hz-hit" x={x(i) - step / 2} y={0} width={step} height={height} onPointerEnter={() => onSpan(r.span, true)} onClick={() => onSpan(r.span)} />)}
        </svg>
      )}
    </div>
  )
}

/** One market: the verdict, the fan and its table. `span` is the date marked on the chart; pointing at another shows it. */
function Forecast({ h, span, onSpan }: { h: Horizons; span: string; onSpan: (s: string) => void }) {
  const [hover, setHover] = useState('')
  const rows = usable(h)
  const on = rows.find((r) => r.span === hover) ?? rows.find((r) => r.span === span) ?? rows[rows.length - 1]
  const point = (s: string, over?: boolean) => { setHover(over ? s : ''); if (!over) onSpan(s) }
  return (
    <div className="hz">
      <p className="hz-say selectable">{firstSentence(h.verdict)[0]}</p>
      <div className="hz-body">
        <div className="hz-left">
          <p className="hz-key" aria-hidden="true"><span><i className="is-80" />Likely range{heldText(on) ? `, held ${heldText(on)}` : ', about 8 times in 10'}</span><span><i className="is-50" />Inner range</span><span><i className="is-mid" />Middle</span></p>
          <Fan h={h} rows={rows} on={on} onSpan={point} />
        </div>
        <div className="hz-right">
          <table className="rep-table hz-table">
            <caption className="sr-only">{h.name}: the range it should close in, the chance of a rise and the direction for each date</caption>
            <thead><tr><th scope="col">On</th><th scope="col">Should close between</th><th scope="col">Held</th><th scope="col">Chance of up</th><th scope="col">Direction</th></tr></thead>
            <tbody onPointerLeave={() => setHover('')}>
              {rows.map((r) => {
                const t = tag(r), c = chance(r)
                return (
                  <tr key={r.span} data-on={r === on || undefined} onPointerEnter={() => setHover(r.span)} onClick={() => point(r.span)}>
                    <th scope="row"><button type="button" className="hz-pick" aria-pressed={r === on} title="Mark this date on the chart">{r.label}</button><small>{day(r.until)}</small></th>
                    <td className="num"><span className="hz-pair"><b>{priceText(h, r.lo80)} to {priceText(h, r.hi80)}</b><small>{rangeText(h, r)}</small></span></td>
                    <td className="num hz-held">{heldText(r) || '—'}</td>
                    <td>{!c ? <small>not shown</small> : c.share ? <span className="hz-pair"><b className="num">{c.share}</b><small>{c.note}</small></span> : <small className="hz-past-share">{c.note}</small>}</td>
                    <td className="hz-dir"><b className={t.kind}><Mark t={t} /></b>{r.note ? <Info label={`About ${r.label}`}>{r.note}</Info> : null}{t.more ? <small>{t.more}</small> : null}</td>
                  </tr>
                )
              })}
            </tbody>
          </table>
          <p className="hz-record">{recordText(on)}</p>
        </div>
      </div>
      {h.floor ? <PriceFloor f={h.floor} price={(v) => priceText(h, v)} /> : null}
    </div>
  )
}

/** One stock, coin or market. Nothing for an analysis saved before forecasts existed; a sentence when none could be made. */
export function HorizonsPanel({ h, name }: { h: Horizons | null | undefined; name: string }) {
  const [span, setSpan] = useState('1m') // the verdict speaks of 1 month, so that date is marked first
  if (h === undefined) return null
  if (!h || !usable(h).length) return <Section title={TITLE}><p className="mute">No price forecast for {name} yet: it needs a longer price history, or its prices did not load.</p></Section>
  return (
    <Section title={TITLE} plain={PLAIN} info={<About items={[h]} />}
      aside={<span className="hz-aside"><span title={h.name}>{h.name}</span><b className="num">{priceText(h, h.price)}</b>{shortDate(h.as_of)} close</span>}>
      <Forecast key={h.symbol} h={h} span={span} onSpan={setSpan} />
    </Section>
  )
}

function List({ items }: { items: Horizons[] }) {
  const spans = spansOf(items)
  const [picked, setPicked] = useState('1m')
  const cur = spans.find((s) => s.span === picked) ?? spans[0]
  const [open, setOpen] = useState<string | null>(items[0].symbol) // the first fan is open; one at a time
  const bar = barScale(items, cur.span)
  return (
    <div className="hz-list">
      <div className="hz-top">
        <p className="hz-say selectable">{groupVerdict(items, cur.span, cur.label)}</p>
        <Segmented options={spans.map((s) => s.span)} value={cur.span} onChange={setPicked} label="How far ahead" show={(o) => spans.find((s) => s.span === o)!.label} />
      </div>
      <div className="hz-row-btn hz-head" aria-hidden="true"><span>Market</span><span>Price</span><span className="hz-barhead"><i style={{ left: `${bar.zero}%` }}>now</i></span><span>Likely range</span><span>Held</span><span>Chance of up</span><span>Direction</span></div>
      {items.map((h) => {
        const r = usable(h).find((x) => x.span === cur.span), shown = open === h.symbol
        const t = r && tag(r), c = r && chance(r)
        const at = (v: number) => `${bar.at(h, v)}%`, inset = (v: number) => `${100 - bar.at(h, v)}%`
        return (
          <div key={h.symbol} className="bf-row" data-open={shown}>
            <button type="button" className="hz-row-btn" aria-expanded={shown} onClick={() => setOpen(shown ? null : h.symbol)}>
              <b className="hz-name" title={h.name}>{h.name}</b>
              <span className="num">{priceText(h, h.price)}</span>
              {r && t ? (
                <>
                  <span className="hz-bar" aria-hidden="true">
                    <i className="is-80" style={{ left: at(r.lo80), right: inset(r.hi80) }} /><i className="is-50" style={{ left: at(r.lo50), right: inset(r.hi50) }} />
                    <i className="is-zero" style={{ left: `${bar.zero}%` }} />
                  </span>
                  <span className="num"><span className="sr-only">should close between </span>{rangeText(h, r)}</span>
                  <span className="num hz-held"><span className="sr-only">held </span>{heldText(r) || '—'}</span>
                  <span>{!c ? <small>no chance shown</small> : c.share ? <><span className="sr-only">chance of up </span><b className="num">{c.share}</b> <small>{c.brief}</small></> : <small>{c.brief}</small>}</span>
                  <span className={`hz-word ${t.kind}`} title={t.more || undefined}>{r.judge === 'few' && !r.call ? 'Too few to judge' : <Mark t={t} />}</span>
                </>
              ) : <span className="hz-none">Not enough history for {cur.label}</span>}
              <ChevronDown size={14} strokeWidth={1.8} aria-hidden="true" />
            </button>
            <Collapse open={shown}><Forecast h={h} span={cur.span} onSpan={setPicked} /></Collapse>
          </div>
        )
      })}
    </div>
  )
}

/** The forecasts of a whole page: one market shows its fan at once, more become a list. */
export function HorizonsGroup({ group }: { group: HorizonGroup }) {
  const q = useQuery<HorizonsAnswer>(`horizons:${group}`, () => api.horizons(group))
  const items = (q.data?.items ?? []).filter((h) => usable(h).length)
  const again = <button type="button" className="btn btn-quiet btn-sm" disabled={q.loading} onClick={q.refresh}>Try again</button>
  if (!q.data && q.loading) return <Section title={TITLE}><div className="hz-wait" role="status" aria-label="Loading the price forecast"><Skeleton w="46%" h={16} /><Skeleton h={264} /></div></Section>
  if (!q.data) return <Section title={TITLE}><Notice title="The price forecast did not load" action={again}>{q.error?.message}</Notice></Section>
  if (!items.length) return <Section title={TITLE}><Notice title="No price forecast yet" action={again}>None of these markets has enough price history loaded.</Notice></Section>
  if (items.length === 1) return <HorizonsPanel h={items[0]} name={items[0].name} />
  const dates = [...new Set(items.map((h) => h.as_of))].sort()
  return (
    <Section title={TITLE} plain={PLAIN} info={<About items={items} />} aside={`${items.length} markets, ${dates.length > 1 ? `closes of ${shortDate(dates[0])} to ${shortDate(dates[dates.length - 1])}` : `${shortDate(dates[0])} close`}`}>
      <List items={items} />
    </Section>
  )
}
