// Heatmap: a treemap of a whole market. Tile area = size (market cap, or 24h volume for crypto),
// colour = price change, grouped by sector. Everything on screen comes from GET /api/heatmap.
import { ChevronRight } from 'lucide-react'
import { memo, useCallback, useEffect, useLayoutEffect, useMemo, useRef, useState } from 'react'
import { useQuery, type Market, type Meta } from '../api'
import { Notice, Skeleton } from '../components/ui'
import { fmtClock, fmtPct, fmtPrice, tone, tzAbbrev } from '../lib/format'
import { setState } from '../lib/store'
import { fetchHeatmap, loadPrefs, savePrefs, type HeatItem, type Heatmap, type Prefs } from '../heatmap/data'
import { BUCKETS, STEP, bucketOf, fmtBig, legendLabel, legendRange, textFit, type Bucket, type TileText } from '../heatmap/scale'
import { layout, type GroupIn, type LaidGroup } from '../heatmap/treemap'
import './heatmap.css'

type Tile = HeatItem & { group: string }
/** A tile ready to draw: pixel box (gap already taken off), colour bucket, label. */
interface Drawn { tile: Tile; rank: number; x: number; y: number; w: number; h: number; bucket: Bucket | null; text: TileText | null; head: string }
interface Scene { labels: { name: string; x: number; y: number; w: number; h: number }[]; drawn: Drawn[]; dropped: number }

const MARKETS: { id: Market; label: string; title: string }[] = [
  { id: 'us', label: 'US · S&P 500', title: 'S&P 500 stocks by GICS sector, sized by market cap' },
  { id: 'idx', label: 'IDX · LQ45', title: 'LQ45 stocks on the Indonesia Stock Exchange by sector, sized by market cap' },
  { id: 'crypto', label: 'Crypto · Binance', title: 'The most traded Binance USDT pairs, sized by 24-hour volume' },
  { id: 'forex', label: 'Forex', title: 'Major forex pairs and the dollar index, every tile the same size' },
  { id: 'commodity', label: 'Commodities', title: 'Front-month futures for metals, energy and agriculture, every tile the same size' },
]
const PAD = 3 // px between the map and the edge of the pane
const GAP = 2 // px of black between tiles (TradingView measures 2)
const LABEL_H = 20
const FOCUSABLE_PER_GROUP = 30 // Tab reaches the largest tiles of each group; the rest stay clickable

/** Watch an element's size. Whole pixels only, so a half-pixel wobble does not re-layout. */
function useSize(ref: React.RefObject<HTMLElement | null>) {
  const [size, setSize] = useState({ w: 0, h: 0 })
  useLayoutEffect(() => {
    const el = ref.current
    if (!el) return
    const ro = new ResizeObserver(([e]) => {
      const w = Math.round(e!.contentRect.width), h = Math.round(e!.contentRect.height)
      setSize((s) => (s.w === w && s.h === h ? s : { w, h }))
    })
    ro.observe(el)
    return () => ro.disconnect()
  }, [ref])
  return size
}

/** `grouped` is the user's choice; a market with one group (crypto) has nothing to label either way. */
function buildScene(data: Heatmap, grouped: boolean, w: number, h: number): Scene {
  const step = STEP[data.market]
  // forex and futures codes (GC1!, ZW1!) mean little at a glance: those tiles show the name (Gold, EUR/USD)
  const head = (it: HeatItem) => (data.market === 'forex' || data.market === 'commodity' ? it.name : it.ticker)
  const tag = (g: { name: string; items: HeatItem[] }): GroupIn<Tile> => ({ name: g.name, items: g.items.map((it) => ({ ...it, group: g.name })) })
  // ungrouped: one pool, but each tile keeps the sector it came from (the tooltip still names it)
  const groups = grouped ? data.groups.map(tag) : [{ name: 'All', items: data.groups.flatMap((g) => tag(g).items) }]
  const { groups: laid, dropped } = layout(groups, { x: PAD, y: PAD, w: w - 2 * PAD, h: h - 2 * PAD }, { labelH: grouped && data.groups.length > 1 ? LABEL_H : 0 })

  const drawn: Drawn[] = []
  const labels: Scene['labels'] = []
  const px = (g: LaidGroup<Tile>) => {
    if (g.label) labels.push({ name: g.name, x: Math.round(g.label.x), y: Math.round(g.label.y), w: Math.round(g.label.w), h: g.label.h })
    for (const { item, rect, rank } of g.tiles) {
      // snap the shared edges to whole pixels first, then take the gap off, so neighbours stay exactly GAP apart
      const x0 = Math.round(rect.x), y0 = Math.round(rect.y)
      const x1 = Math.round(rect.x + rect.w), y1 = Math.round(rect.y + rect.h)
      const tw = x1 - x0 - GAP, th = y1 - y0 - GAP
      if (tw < 1 || th < 1) continue // under a pixel once the gap is off: nothing to see or click
      const bucket = item.change_pct === null ? null : bucketOf(item.change_pct, step)
      drawn.push({ tile: item, rank, x: x0 + GAP / 2, y: y0 + GAP / 2, w: tw, h: th, bucket, text: textFit(tw, th, head(item), item.change_pct), head: head(item) })
    }
  }
  laid.forEach(px)
  return { labels, drawn, dropped: dropped.length }
}

function asOfLabel(iso: string, tz: string): string {
  const d = new Date(iso)
  if (Number.isNaN(d.getTime())) return iso
  const day = (x: Date) => new Intl.DateTimeFormat('en-CA', { timeZone: tz }).format(x)
  const date = day(d) === day(new Date()) ? '' : new Intl.DateTimeFormat('en-GB', { timeZone: tz, day: 'numeric', month: 'short' }).format(d) + ', '
  return `${date}${fmtClock(tz, d)} ${tzAbbrev(tz, d)}`
}

const Tiles = memo(function Tiles({ drawn, onEnter, onLeave, onFocusTile, onOpen }: {
  drawn: Drawn[]
  onEnter: (t: Tile) => void
  onLeave: () => void
  onFocusTile: (t: Tile, el: HTMLElement) => void
  onOpen: (t: Tile) => void
}) {
  return (
    <>
      {drawn.map(({ tile, rank, x, y, w, h, bucket, text, head }) => (
        <button
          key={tile.symbol}
          type="button"
          className="hm-tile"
          data-b={bucket ?? 'none'}
          tabIndex={rank < FOCUSABLE_PER_GROUP ? 0 : -1}
          style={{ left: x, top: y, width: w, height: h, fontSize: text?.fs }}
          aria-label={`${tile.ticker}, ${tile.name}, ${fmtPct(tile.change_pct)}`}
          onPointerEnter={() => onEnter(tile)}
          onPointerLeave={onLeave}
          onFocus={(e) => onFocusTile(tile, e.currentTarget)}
          onBlur={onLeave}
          onClick={() => onOpen(tile)}
        >
          {text && <b>{head}</b>}
          {text?.pct && <span className="num">{text.label}</span>}
        </button>
      ))}
    </>
  )
})

function Tip({ tile, data, multiGroup, tipRef }: { tile: Tile; data: Heatmap; multiGroup: boolean; tipRef: React.RefObject<HTMLDivElement | null> }) {
  const cur = data.currency
  return (
    <div className="hm-tip" ref={tipRef} role="tooltip">
      <b>{tile.name}</b>
      <span className="hm-tip-sym">{tile.symbol}</span>
      <dl className="num">
        <dt>Last</dt><dd>{tile.last === null ? '—' : `${fmtPrice(tile.symbol, tile.last)} ${cur}`}</dd>
        <dt>Change {data.market === 'crypto' ? '24h' : '1D'}</dt>
        <dd className={tone(tile.change_pct)}>{tile.change_pct === null ? 'No data' : fmtPct(tile.change_pct)}</dd>
        {data.size_by !== 'equal' && <><dt>{data.size_by === 'volume' ? '24h volume' : 'Market cap'}</dt><dd>{fmtBig(tile.size)} {cur}</dd></>}
        {multiGroup && <><dt>Sector</dt><dd className="hm-tip-text">{tile.group}</dd></>}
      </dl>
    </div>
  )
}

export default function HeatmapView({ meta }: { meta: Meta }) {
  const [prefs, setPrefs] = useState<Prefs>(loadPrefs)
  const { market, grouped } = prefs
  const update = (p: Partial<Prefs>) => setPrefs((cur) => { const next = { ...cur, ...p }; savePrefs(next); return next })

  // The route keeps a map for 15 minutes; asking every two minutes is cheap and picks up a rebuild.
  const q = useQuery<Heatmap>(`heatmap:${market}`, () => fetchHeatmap(market), 120_000)
  const data = q.data

  // While the route rebuilds in the background it answers with the old map and `refreshing: true`: look again in 30 s.
  const refreshRef = useRef(q.refresh)
  refreshRef.current = q.refresh
  const tries = useRef(0)
  useEffect(() => {
    if (!data?.refreshing) { tries.current = 0; return }
    if (tries.current >= 4) return
    const id = setTimeout(() => { tries.current += 1; refreshRef.current() }, 30_000)
    return () => clearTimeout(id)
  }, [data])

  const stageRef = useRef<HTMLDivElement>(null)
  const size = useSize(stageRef)
  const scene = useMemo(
    () => (data && size.w > 60 && size.h > 60 ? buildScene(data, grouped, size.w, size.h) : null),
    [data, grouped, size.w, size.h],
  )

  // tooltip: follows the pointer, flips at the edges; keyboard focus puts it under the focused tile
  const [hover, setHover] = useState<Tile | null>(null)
  const tipRef = useRef<HTMLDivElement>(null)
  const pos = useRef({ x: 0, y: 0 })
  const place = useCallback(() => {
    const tip = tipRef.current, stage = stageRef.current
    if (!tip || !stage) return
    const r = stage.getBoundingClientRect()
    const tw = tip.offsetWidth, th = tip.offsetHeight
    let x = pos.current.x - r.left + 14, y = pos.current.y - r.top + 16
    if (x + tw > r.width - 4) x = pos.current.x - r.left - tw - 14
    if (y + th > r.height - 4) y = pos.current.y - r.top - th - 12
    tip.style.transform = `translate(${Math.max(4, x)}px, ${Math.max(4, y)}px)`
    tip.style.visibility = 'visible'
  }, [])
  useLayoutEffect(() => { if (hover) place() }, [hover, place])

  const onEnter = useCallback((t: Tile) => setHover(t), [])
  const onLeave = useCallback(() => setHover(null), [])
  const onFocusTile = useCallback((t: Tile, el: HTMLElement) => {
    const r = el.getBoundingClientRect()
    pos.current = { x: r.left + r.width / 2, y: r.bottom - Math.min(24, r.height / 2) }
    setHover(t)
  }, [])
  const onOpen = useCallback((t: Tile) => setState({ symbol: t.symbol, view: 'chart' }), [])

  const step = STEP[market]
  const marketInfo = MARKETS.find((m) => m.id === market)!
  const multiGroup = !!data && data.groups.length > 1
  const empty = !!data && scene !== null && scene.drawn.length === 0

  return (
    <div className="hm">
      <div className="hm-bar" role="toolbar" aria-label="Heatmap controls">
        <div className="hm-grp" role="group" aria-label="Market">
          {MARKETS.map((m) => (
            <button key={m.id} type="button" className="tb-btn" aria-pressed={m.id === market} title={m.title} onClick={() => update({ market: m.id })}>
              {m.label}
            </button>
          ))}
        </div>
        <i className="tb-sep" aria-hidden="true" />
        {data && <span className="hm-fixed" title="Set by the data route; not a choice">Size <b>{data.size_by === 'volume' ? '24h volume' : data.size_by === 'equal' ? 'Equal' : 'Market cap'}</b></span>}
        <span className="hm-fixed" title="Tile colour">Colour <b>{market === 'crypto' ? 'Change 24h, %' : 'Change 1D, %'}</b></span>
        {(multiGroup || (!data && !q.error)) && (
          <>
            <i className="tb-sep" aria-hidden="true" />
            <div className="hm-grp" role="group" aria-label="Group by">
              <button type="button" className="tb-btn" aria-pressed={grouped} onClick={() => update({ grouped: true })}>Sector</button>
              <button type="button" className="tb-btn" aria-pressed={!grouped} onClick={() => update({ grouped: false })}>No grouping</button>
            </div>
          </>
        )}
        <span className="hm-asof num" title={data ? `${data.as_of}\n${data.source}` : undefined}>
          {data && <>
            {data.refreshing && <em>Updating… </em>}
            {q.error && <em title={q.error.message}>Could not refresh. </em>}
            As of {asOfLabel(data.as_of, meta.display_timezone)}
          </>}
        </span>
      </div>

      <div className="hm-stage" ref={stageRef} onPointerMove={(e) => { pos.current = { x: e.clientX, y: e.clientY }; if (hover) place() }}>
        {!data && !q.error && (
          <div className="hm-state">
            <Notice title={`Loading the ${marketInfo.label.split(' · ')[0]} map`}>
              {market === 'us'
                ? 'Building the S&P 500 map. The first load can take about a minute.'
                : 'Building the map from live prices. The first load takes longer than a refresh.'}
            </Notice>
            <div className="hm-skel"><Skeleton w="42%" h={64} /><Skeleton w="30%" h={64} /><Skeleton w="22%" h={64} /></div>
          </div>
        )}
        {!data && q.error && (
          <div className="hm-state">
            {q.error.status === 404
              ? <Notice title="Heatmap not available yet">The heatmap data route isn't available yet.</Notice>
              : (
                <Notice title="Can't load the heatmap" action={<button type="button" className="btn btn-quiet" onClick={q.refresh}>Try again</button>}>
                  {q.error.message}
                </Notice>
              )}
          </div>
        )}
        {empty && <div className="hm-state"><Notice title="Nothing to draw">The heatmap came back without any symbol that has a size, so there are no tiles.</Notice></div>}
        {scene && data && !empty && (
          <div className="hm-scene arrive-fade" key={market}>
            {scene.labels.map((l) => (
              <div key={l.name} className="hm-glabel" style={{ left: l.x, top: l.y, width: l.w, height: l.h }} title={l.name}>
                <span>{l.name}</span><ChevronRight size={12} strokeWidth={2} aria-hidden="true" />
              </div>
            ))}
            <Tiles drawn={scene.drawn} onEnter={onEnter} onLeave={onLeave} onFocusTile={onFocusTile} onOpen={onOpen} />
          </div>
        )}
        {hover && data && <Tip tile={hover} data={data} multiGroup={multiGroup} tipRef={tipRef} />}
      </div>

      <div className="hm-foot">
        <ol className="hm-legend" aria-label={`Colour scale, ${market === 'crypto' ? '24 hour' : '1 day'} change`}>
          {BUCKETS.map((b) => (
            <li key={b} title={legendRange(b, step)}>
              <span className="num">{legendLabel(b, step)}</span>
              <i data-b={b} />
            </li>
          ))}
        </ol>
        <div className="hm-foot-text">
          {data?.note && <span className="hm-note" title={data.note}>{data.note}</span>}
          {scene && scene.dropped > 0 && <span className="hm-missing">{scene.dropped} {scene.dropped === 1 ? 'symbol has' : 'symbols have'} no size and cannot be drawn</span>}
          {data && data.missing.length > 0 && (
            <span className="hm-missing" tabIndex={0} title={data.missing.join(', ')} aria-label={`${data.missing.length} symbols had no data: ${data.missing.join(', ')}`}>
              {data.missing.length} {data.missing.length === 1 ? 'symbol' : 'symbols'} had no data
            </span>
          )}
        </div>
      </div>
    </div>
  )
}
