// Quant · Seasonality: how an asset has behaved by month, by day of the year and by weekday over the last N full
// calendar years, with the current year drawn beside the average and never mixed into it.
import { useState, type ReactNode } from 'react'
import { api, useQuery, type QuantMeta, type QuantSeasonality } from '../api'
import { Select } from '../components/Select'
import { bucketOf } from '../heatmap/scale'
import { fmtPct, tone } from '../lib/format'
import { Info, More } from '../components/ui'
import { BarChart, LineChart, MONTHS, Panel, PanelSkeletons, Pick, Ready } from './charts'
import { fmtDay, pct, saved } from './format'

const YEARS = [10, 15, 20, 30] as const
const DAYS = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
const MONTH_START = [1, 32, 60, 91, 121, 152, 182, 213, 244, 274, 305, 335] // day of year, non-leap
const LONG = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
const isStr = (v: unknown): v is string => typeof v === 'string'
const isYears = (v: unknown): v is (typeof YEARS)[number] => YEARS.includes(v as (typeof YEARS)[number])

/** Day of a non-leap year → '12 Mar'. */
function dayOfYear(doy: number): string {
  let m = 0
  for (let i = 0; i < 12; i++) if (MONTH_START[i] <= doy) m = i
  return `${Math.round(doy) - MONTH_START[m] + 1} ${MONTHS[m]}`
}

function Tiles({ s }: { s: QuantSeasonality }) {
  const now = s.by_month[s.month - 1], best = s.by_month[s.best], worst = s.by_month[s.worst]
  const share = (m: { pos: number; n: number }) => (m.n ? `positive in ${pct((m.pos / m.n) * 100, 0)} of years (${m.pos} of ${m.n})` : 'no full years yet')
  return (
    <div className="q-tiles">
      <Panel title={`This month · ${LONG[s.month - 1]}`}><p className={`figure num ${tone(now.avg)}`}>{fmtPct(now.avg)}</p><p className="q-tile-sub">Average, {share(now)}</p></Panel>
      <Panel title="Best month"><p className="figure">{LONG[s.best]}</p><p className="q-tile-sub num">Average {fmtPct(best.avg)}, {share(best)}</p></Panel>
      <Panel title="Worst month"><p className="figure">{LONG[s.worst]}</p><p className="q-tile-sub num">Average {fmtPct(worst.avg)}, {share(worst)}</p></Panel>
      <Panel title={`${s.current} to date`}><p className={`figure num ${tone(s.ytd)}`}>{fmtPct(s.ytd)}</p><p className="q-tile-sub num">The average year was at {fmtPct(s.seasonal_today)} by this date</p></Panel>
    </div>
  )
}

function Body({ s }: { s: QuantSeasonality }) {
  const span = `${s.years[0]}–${s.years[1]}`
  const avg = s.path.avg.map((v, i): [number, number] => [i + 1, v])
  return (
    <>
      <Tiles s={s} />
      <div className="q-grid">
        <Panel title="Typical year vs this year" plain="This year’s path beside the average of earlier years. The past does not promise the next month." info={<Info label="About this chart">% change from the previous year's last close. Hover for a date.</Info>}>
          <LineChart h={280} xDomain={[1, 365]} xTicks={MONTH_START} xFmt={(d) => MONTHS[MONTH_START.indexOf(d)]} yFmt={(v) => fmtPct(v, 0)}
            lines={[{ key: 'avg', label: `Average ${span}`, cls: 'is-s1', pts: avg }, { key: 'now', label: String(s.current), cls: 'is-s2', pts: s.path.now }]}
            label={`${s.name}: the average year of ${span} against ${s.current}. ${s.current} is at ${fmtPct(s.ytd)}; the average year was at ${fmtPct(s.seasonal_today)} by this date.`}
            idle={<>Hover for a date · data to {fmtDay(s.asof)}</>}
            tip={(x, [a, n]) => <>{dayOfYear(x)} · average {span} <b>{fmtPct(a)}</b>{n !== null && <> · {s.current} <b>{fmtPct(n)}</b></>}</>} />
          <p className="q-keyline" aria-hidden="true"><i className="q-key is-s1" />Average {span} <i className="q-key is-s2" />{s.current}</p>
        </Panel>
        <Panel title="Average return by month" plain="Which months have tended to rise or fall." info={<Info label="About this chart">Average over {span}. Hover a month for how often it was positive.</Info>}>
          <BarChart h={280} fmt={(v) => fmtPct(v, 1)} label={`Average monthly return of ${s.name}, ${span}. Best: ${LONG[s.best]} ${fmtPct(s.by_month[s.best].avg)}. Worst: ${LONG[s.worst]} ${fmtPct(s.by_month[s.worst].avg)}.`}
            bars={s.by_month.map((m, i) => ({ label: MONTHS[i], value: m.avg, cls: (m.avg ?? 0) >= 0 ? 'is-up' : 'is-dn', mark: i === s.month - 1 ? 'now' : undefined }))}
            idle="Hover a month"
            tip={(i) => <>{LONG[i]} · average <b>{fmtPct(s.by_month[i].avg)}</b> · positive in {s.by_month[i].pos} of {s.by_month[i].n} years</>} />
        </Panel>
        <Panel title="Day of the week" plain="The average move on each weekday." info={<Info label="About this chart">Average daily move, {span}. Hover a day for how often it closed higher.</Info>}>
          <BarChart h={280} fmt={(v) => fmtPct(v, 2)} label={`Average daily return of ${s.name} by weekday, ${span}.`}
            bars={s.dow.map((d) => ({ label: DAYS[d.day], value: d.avg, cls: d.avg >= 0 ? 'is-up' : 'is-dn' }))}
            idle="Hover a day"
            tip={(i) => <>{DAYS[s.dow[i].day]} · average <b>{fmtPct(s.dow[i].avg, 3)}</b> · closed higher {pct(s.dow[i].pos, 0)} of {s.dow[i].n.toLocaleString('en-US')} days</>} />
        </Panel>
        <Panel title="Monthly returns by year, %" plain="Every month of every year. Green rose, red fell." cls="q-scroll-x is-full">
          <table className="table q-heat is-months num">
            <thead><tr><th scope="col">Year</th>{MONTHS.map((m) => <th key={m} scope="col" className="r">{m}</th>)}<th scope="col" className="r">Year</th></tr></thead>
            <tbody>
              {s.table.map((row) => (
                <tr key={row.year}>
                  <th scope="row">{row.year}{row.year === s.current && <span> to date</span>}</th>
                  {row.months.map((v, i) => <td key={i} className="r" data-b={v === null ? undefined : bucketOf(v, 3)}>{v === null ? '' : fmtPct(v, 1).replace('%', '')}</td>)}
                  <td className="r is-total" data-b={row.total === null ? undefined : bucketOf(row.total, 10)}>{row.total === null ? '—' : fmtPct(row.total, 1).replace('%', '')}</td>
                </tr>))}
            </tbody>
          </table>
        </Panel>
      </div>
      <div className="q-foot"><More label="Method and caveats">
              <p>Averages use full calendar years only ({span}); {s.current} is shown beside them. A past pattern is a description, not a forecast: check the share of positive years before leaning on an average. Source: Yahoo daily closes.</p>
      </More></div>
    </>
  )
}

// ── two markets side by side ────────────────────────────────────────────────
/** Pearson r of the two markets' monthly returns over the full years both have, and how often they moved the same way. */
function together(a: QuantSeasonality, b: QuantSeasonality): { r: number | null; same: number; n: number } {
  const bm = new Map(b.table.filter((t) => t.year !== b.current).map((t) => [t.year, t.months]))
  const pairs: [number, number][] = []
  for (const t of a.table) {
    const other = t.year !== a.current ? bm.get(t.year) : undefined
    if (other) t.months.forEach((v, i) => { const w = other[i]; if (v !== null && w !== null) pairs.push([v, w]) })
  }
  const n = pairs.length
  if (n < 12) return { r: null, same: 0, n }
  const mx = pairs.reduce((s, p) => s + p[0], 0) / n, my = pairs.reduce((s, p) => s + p[1], 0) / n
  let sxy = 0, sxx = 0, syy = 0
  for (const [x, y] of pairs) { sxy += (x - mx) * (y - my); sxx += (x - mx) ** 2; syy += (y - my) ** 2 }
  return { r: sxx && syy ? sxy / Math.sqrt(sxx * syy) : null, same: pairs.filter(([x, y]) => Math.sign(x) === Math.sign(y)).length, n }
}

function Compare({ a, b }: { a: QuantSeasonality; b: QuantSeasonality }) {
  const spanA = `${a.years[0]}–${a.years[1]}`, spanB = `${b.years[0]}–${b.years[1]}`
  const tg = together(a, b)
  const m = a.month - 1
  const two = (x: ReactNode, y: ReactNode, tx?: number | null, ty?: number | null) => (
    <dl className="q-two num">
      <div><dt>{a.key}</dt><dd className={tone(tx)}>{x}</dd></div>
      <div><dt>{b.key}</dt><dd className={tone(ty)}>{y}</dd></div>
    </dl>)
  return (
    <section aria-label={`${a.key} compared with ${b.key}`}>
      <div className="q-tiles">
        <Panel title={`This month · ${LONG[m]}`}>{two(fmtPct(a.by_month[m].avg), fmtPct(b.by_month[m].avg), a.by_month[m].avg, b.by_month[m].avg)}<p className="q-tile-sub">Average, {a.key} {spanA} · {b.key} {spanB}</p></Panel>
        <Panel title={`${a.current} to date`}>{two(fmtPct(a.ytd), fmtPct(b.ytd), a.ytd, b.ytd)}</Panel>
        <Panel title="Best · worst month">{two(`${MONTHS[a.best]} · ${MONTHS[a.worst]}`, `${MONTHS[b.best]} · ${MONTHS[b.worst]}`)}</Panel>
        <Panel title="Move together" plain="How closely the two markets have moved.">
          <p className="figure num">{tg.r === null ? '—' : `r ${tg.r.toFixed(2)}`}</p>
          <p className="q-tile-sub num">{tg.r === null ? `Too few shared months (${tg.n})` : `Same direction in ${pct((tg.same / tg.n) * 100, 0)} of ${tg.n} shared months`}</p>
        </Panel>
      </div>
      <div className="q-grid is-two">
        <Panel title={`Typical year: ${a.key} vs ${b.key}`} info={<Info label="About this chart">% change from the previous year's last close. Hover for a date.</Info>}>
          <LineChart h={280} xDomain={[1, 365]} xTicks={MONTH_START} xFmt={(d) => MONTHS[MONTH_START.indexOf(d)]} yFmt={(v) => fmtPct(v, 0)}
            lines={[{ key: 'a', label: `${a.key} ${spanA}`, cls: 'is-s1', pts: a.path.avg.map((v, i): [number, number] => [i + 1, v]) },
                    { key: 'b', label: `${b.key} ${spanB}`, cls: 'is-s3', pts: b.path.avg.map((v, i): [number, number] => [i + 1, v]) }]}
            label={`Average year of ${a.name} (${spanA}) against ${b.name} (${spanB}).`}
            idle="Hover for a date"
            tip={(x, [p, q]) => <>{dayOfYear(x)} · {a.key} <b>{fmtPct(p)}</b> · {b.key} <b>{fmtPct(q)}</b></>} />
          <p className="q-keyline" aria-hidden="true"><i className="q-key is-s1" />{a.key} {spanA} <i className="q-key is-s3" />{b.key} {spanB}</p>
        </Panel>
        <Panel title="Average return by month" plain="Which months have tended to rise or fall." info={<Info label="About this chart">% positive = share of years the month closed up.</Info>}>
          <table className="table q-heat num">
            <thead><tr><th scope="col">Month</th><th scope="col" className="r">{a.key}</th><th scope="col" className="r">% positive</th><th scope="col" className="r">{b.key}</th><th scope="col" className="r">% positive</th></tr></thead>
            <tbody>
              {LONG.map((label, i) => {
                const x = a.by_month[i], y = b.by_month[i]
                const share = (v: { pos: number; n: number }) => (v.n ? pct((v.pos / v.n) * 100, 0) : '—')
                return (
                  <tr key={label} aria-current={i === m ? 'date' : undefined}>
                    <th scope="row">{label}{i === m && <span> now</span>}</th>
                    <td className="r" data-b={x.avg === null ? undefined : bucketOf(x.avg, 3)}>{fmtPct(x.avg, 1)}</td>
                    <td className="r mute">{share(x)}</td>
                    <td className="r" data-b={y.avg === null ? undefined : bucketOf(y.avg, 3)}>{fmtPct(y.avg, 1)}</td>
                    <td className="r mute">{share(y)}</td>
                  </tr>)
              })}
            </tbody>
          </table>
        </Panel>
      </div>
      <More label="Method and caveats">
              <p>Each market averages its own full years ({a.key} {spanA}, {b.key} {spanB}). "Move together" uses the monthly returns of the years both have, in each market's own currency. Below: {a.name} in full.</p>
      </More>
    </section>
  )
}

export function Seasonality({ meta }: { meta: QuantMeta }) {
  const [a0, saveAsset] = saved('season.asset', 'ES', isStr)
  const [y0, saveYears] = saved<(typeof YEARS)[number]>('season.years', 15, isYears)
  const [v0, saveVs] = saved('season.vs', '', isStr)
  const known = (k: string) => meta.assets.some((a) => a.key === k)
  const [asset, setAsset] = useState(known(a0) ? a0 : meta.assets[0].key)
  const [vs, setVs] = useState(known(v0) && v0 !== asset ? v0 : '')
  const [years, setYears] = useState(y0)
  const q = useQuery(`q:season:${asset}:${years}`, () => api.quant.seasonality(asset, years), 15 * 60_000)
  const qb = useQuery(vs ? `q:season:${vs}:${years}` : null, () => api.quant.seasonality(vs, years), 15 * 60_000)
  const name = (k: string) => meta.assets.find((a) => a.key === k)?.name
  const group = meta.assets.find((a) => a.key === asset)?.group ?? meta.groups[0]
  const pick = (k: string) => { setAsset(k); saveAsset(k); if (k === vs) { setVs(''); saveVs('') } }
  return (
    <>
      <div className="q-tools" role="toolbar" aria-label="Seasonality controls">
        <Pick label="Market group" value={group} onChange={(g) => pick(meta.assets.find((a) => a.group === g)!.key)} options={meta.groups.map((g) => ({ key: g, label: g }))} />
        <Pick label="Asset" value={asset} onChange={pick} options={meta.assets.filter((a) => a.group === group).map((a) => ({ key: a.key, label: a.key }))} />
        <Pick label="Years averaged" value={years} onChange={(k) => { setYears(k); saveYears(k) }} options={YEARS.map((y) => ({ key: y, label: `${y}y` }))} />
        <Select aria-label="Compare with" className="q-select" value={vs} onChange={(k) => { setVs(k); saveVs(k) }}
          options={[{ value: '', label: 'Compare with…' }, ...meta.assets.filter((a) => a.key !== asset).map((a) => ({ value: a.key, label: a.name, hint: a.group }))]} />
        <span className="q-tools-name">{name(asset)}{vs && <> vs {name(vs)}</>}</span>
      </div>
      <Ready q={q} h={420} fallback={<><div className="q-tiles"><PanelSkeletons n={4} blocks={[40]} /></div><div className="q-grid is-two"><PanelSkeletons n={2} blocks={[160]} /></div></>}>{(s) => (
        <>
          {vs && <Ready q={qb} h={360} failed={`${vs} did not load`}>{(b) => <Compare a={s} b={b} />}</Ready>}
          <Body s={s} />
        </>
      )}</Ready>
    </>
  )
}
