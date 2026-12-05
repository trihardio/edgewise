// The crypto brief's next 4 hours (src/edgewise/brief/crypto_hourly.py): Bitcoin's last 24 closed 1h candles with the 80%
// range ahead, then each hour's call and range for Bitcoin and alts. The table repeats every number the chart shows.
import type { CryptoForecast } from '../api'
import { More } from '../components/ui'
import { Section } from './parts'
import { fmtClock, fmtNum, fmtPct, tzAbbrev } from '../lib/format'
import { callView, edgeText, recordText, reachedPrice } from './verdicts'

const W = 760, TOP = 12, BOTTOM = 178, HEIGHT = 204, RIGHT = 72 // px in the drawing's own units
const SIDES = [{ key: 'btc', name: 'Bitcoin' }, { key: 'alts', name: 'Alts' }] as const

function RangeChart({ f, tz }: { f: CryptoForecast; tz: string }) {
  const hours = f.sides.btc?.hours ?? []
  const at = (pct: number) => reachedPrice(f.price, pct)
  const clock = (t: number) => fmtClock(tz, new Date(t * 1000))
  const ps = [...f.candles.flatMap((c) => [c[2], c[3]]), ...hours.flatMap((r) => [at(r.low?.[0] ?? r.close[0]), at(r.high?.[1] ?? r.close[1])])]
  const lo = Math.min(...ps), hi = Math.max(...ps)
  const slot = (W - RIGHT) / (f.candles.length + hours.length + 0.5)
  const x = (i: number) => (i + 0.5) * slot // candle i's middle; hour h closes at the end of candle n - 1 + h
  const y = (p: number) => BOTTOM - ((p - lo) / (hi - lo || 1)) * (BOTTOM - TOP)
  const now = x(f.candles.length - 1) + slot / 2, end = (h: number) => now + h * slot
  const line = (pick: (r: (typeof hours)[number]) => number) => [`${now},${y(f.price)}`, ...hours.map((r) => `${end(r.h)},${y(at(pick(r)))}`)]
  const last = hours.at(-1)
  return (
    <svg className="cf-chart num" viewBox={`0 0 ${W} ${HEIGHT}`} role="img"
      aria-label={last ? `Bitcoin's last 24 hours, then an 80% range that reaches ${fmtNum(at(last.close[0]), 0)} to ${fmtNum(at(last.close[1]), 0)} in ${last.h} hours` : "Bitcoin's last 24 hours"}>
      <line className="cf-now" x1={now} x2={now} y1={TOP - 6} y2={BOTTOM + 6} />
      <polygon className="cf-band" points={[...line((r) => r.close[1]), ...line((r) => r.close[0]).reverse()].join(' ')} />
      {hours.every((r) => r.high && r.low) && [line((r) => r.high![1]), line((r) => r.low![0])].map((pts, i) => (
        <polyline key={i} className="cf-reach" points={pts.join(' ')} />
      ))}
      {f.candles.map(([t, o, h, l, c], i) => (
        <g key={t} className="cf-candle" data-up={c >= o || undefined}>
          <line x1={x(i)} x2={x(i)} y1={y(h)} y2={y(l)} />
          <rect x={x(i) - slot * 0.32} width={slot * 0.64} y={y(Math.max(o, c))} height={Math.max(1, Math.abs(y(o) - y(c)))} />
          <rect className="cf-hit" x={x(i) - slot / 2} y={0} width={slot} height={HEIGHT}>
            <title>{`${clock(t)} to ${clock(t + 3600)}: open ${fmtNum(o, 0)}, high ${fmtNum(h, 0)}, low ${fmtNum(l, 0)}, close ${fmtNum(c, 0)}`}</title>
          </rect>
        </g>
      ))}
      {hours.map((r) => (
        <rect key={r.h} className="cf-hit" x={end(r.h - 1)} y={0} width={slot} height={HEIGHT}>
          <title>{`By ${clock(f.as_of + r.h * 3600)}: close ${fmtNum(at(r.close[0]), 0)} to ${fmtNum(at(r.close[1]), 0)} (80%)`}</title>
        </rect>
      ))}
      {last && [last.close[1], last.close[0]].map((v, i) => (
        <text key={i} x={end(last.h) + 6} y={y(at(v)) + 4}>{fmtNum(at(v), 0)}</text>
      ))}
      <text x={x(0)} y={HEIGHT - 4} textAnchor="start">{clock(f.candles[0]?.[0] ?? f.as_of)}</text>
      <text x={now} y={HEIGHT - 4} textAnchor="middle">{clock(f.as_of)} close</text>
      {last && <text x={end(last.h)} y={HEIGHT - 4} textAnchor="start">{clock(f.as_of + last.h * 3600)}</text>}
    </svg>
  )
}

export function CryptoForecastPanel({ f, tz }: { f: CryptoForecast; tz: string }) {
  const shown = SIDES.filter((s) => f.sides[s.key])
  const hours = f.sides[shown[0]?.key ?? 'btc']?.hours ?? []
  const made = new Date(f.as_of * 1000)
  const range = (key: 'btc' | 'alts', [a, b]: [number, number]) =>
    key === 'btc' ? `${fmtNum(reachedPrice(f.price, a), 0)} to ${fmtNum(reachedPrice(f.price, b), 0)}` : `${fmtPct(a, 1)} to ${fmtPct(b, 1)}`
  return (
    <Section title={`Next ${hours.length} hours`} aside={<span className="num">from the {fmtClock(tz, made)} {tzAbbrev(tz, made)} close</span>}
      info={`Made from closed 1h candles only. Direction: boosted trees on Bitcoin's and the alts' price, volume, market buying, funding, premium, open interest, long/short ratio and the time of day. It is called only at 55% or more either way. Range: 8 times in 10, the close should land inside it. It comes from recent volatility, the hour and the weekday. The dashed lines are the high and low it passes only about 1 time in 10. Bitcoin is the Binance perpetual, and alts are the average of the 50 most traded perps except Bitcoin. Last fitted on data to ${f.trained_to.slice(0, 10)}. Each forecast is kept as first made and scored when its time is up. It never picks or sizes a trade. Full results: the vault note "2026-12-01 Crypto hourly forecast".`}>
    <div className="cf">
    <div className="cf-body">
      {f.sides.btc ? <RangeChart f={f} tz={tz} /> : null}
      <div className="cb-scroll">
        <table className="rep-table cf-table num">
          <caption className="sr-only">Each hour's call, chance of a higher close and 80% range</caption>
          <thead>
            <tr>
              <th scope="col">By</th>
              {hours.map((r) => <th scope="col" key={r.h}>{fmtClock(tz, new Date((f.as_of + r.h * 3600) * 1000))} (+{r.h}h)</th>)}
            </tr>
          </thead>
          <tbody>
            {shown.map((s) => (
              <tr key={s.key}>
                <th scope="row">{s.name}</th>
                {f.sides[s.key]!.hours.map((r) => {
                  const v = callView(r)
                  return (
                    <td key={r.h}>
                      <span className="cb-vote" data-kind={v.kind}><span aria-hidden="true">{v.mark}</span>{v.word}</span>
                      <span className="cf-sub">{v.chance}</span>
                      <b>{range(s.key, r.close)}</b>
                    </td>
                  )
                })}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      </div>
      <p className="cf-edge">{edgeText(f)}</p>
      <More label="How it has done so far"><p className="mute num">{shown.map((s) => recordText(s.name, f.sides[s.key]!.record)).join(' ')}</p></More>
    </div>
    </Section>
  )
}
