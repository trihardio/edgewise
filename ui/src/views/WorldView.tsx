// World: the one place for countries (D-134 map screen; the Quant tab "Countries" moved here on 2026-12-03). The map
// is the picker: it shades each economy by the chosen layer, either its main stock index (Markets: today, the week,
// the month, the year) or a World Bank yearly figure (Economy). Up is green and down red for markets; the economy
// scale runs violet (lowest) to cyan (highest). A pick opens the card: the index over six horizons, the economy's
// history and figures in words, and the releases ahead for its currency. Flat (Web Mercator, NASA GIBS tiles) or
// Globe (orthographic, one NASA whole-earth picture). "Chart" draws only the outline the app carries, so it also
// works with no network. Nothing here places an order.
import { X } from 'lucide-react'
import { useEffect, useMemo, useRef, useState } from 'react'
import { api, useQuery, type CalendarEvent, type Meta } from '../api'
import { Select } from '../components/Select'
import { Info, Notice, PageBar, Segmented, Stat, usePresence } from '../components/ui'
import { fmtBig } from '../lib/details'
import { fmtDate, fmtNum, fmtSigned, tone } from '../lib/format'
import { sessions } from '../lib/sessions'
import { inkOf, loadWorld, rgba, type World } from '../world/geo'
import { mercX, mercY, tilesIn, unmercX, unmercY } from '../world/merc'
import { project, unproject, type View } from '../world/ortho'
import { PLACE } from '../world/places'
import './world.css'

const GIBS = 'https://gibs.earthdata.nasa.gov/wmts/epsg3857/best'
// The globe wraps one whole-earth picture (plate carrée) instead of tiles; GIBS sends it with CORS open, so its
// pixels can be read and laid on the sphere.
const WHOLE = 'https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi?SERVICE=WMS&REQUEST=GetMap&VERSION=1.3.0&CRS=EPSG:4326&BBOX=-90,-180,90,180&WIDTH=2048&HEIGHT=1024&FORMAT=image/jpeg'
const BASES = ['Night', 'Satellite', 'Chart'] as const
type Base = (typeof BASES)[number]
const TILE: Record<Base, { url: ((z: number, x: number, y: number) => string) | null; whole: string | null; credit: string }> = {
  Night: { url: (z, x, y) => `${GIBS}/VIIRS_Black_Marble/default/2016-01-01/GoogleMapsCompatible_Level8/${z}/${y}/${x}.png`, whole: `${WHOLE}&LAYERS=VIIRS_Black_Marble&TIME=2016-01-01`, credit: 'NASA Black Marble 2016 (GIBS)' },
  Satellite: { url: (z, x, y) => `${GIBS}/BlueMarble_ShadedRelief_Bathymetry/default/2004-08-01/GoogleMapsCompatible_Level8/${z}/${y}/${x}.jpeg`, whole: `${WHOLE}&LAYERS=BlueMarble_ShadedRelief_Bathymetry`, credit: 'NASA Blue Marble (GIBS)' },
  Chart: { url: null, whole: null, credit: 'Natural Earth' },
}
const PROJS = ['Flat', 'Globe'] as const
type Proj = (typeof PROJS)[number]
const MAX_TILE_Z = 8, MAX_Z = 7
const PIC_RETRY_MS = 10_000 // a picture that failed (a dropped network) is asked for again after this
const GLOBE_MAX_Z = 3 // the globe's radius is 0.42 of the shorter side × 2^z
const EURO: [number, number] = [8.68, 50.11] // the euro area has no outline of its own: its tag sits on Frankfurt, where the ECB is
// Too small for the 1:110m outline, so there is no shape to tag: their markers sit on the city.
const CITY_STATES: Record<string, [number, number]> = { SGP: [103.82, 1.35], HKG: [114.17, 22.32] }
// the 21 euro members (Bulgaria since 2026-01-01, Council Decision (EU) 2025/1407) less Malta, too small for the outline
const EURO_USERS = ['DEU', 'FRA', 'ITA', 'ESP', 'PRT', 'NLD', 'AUT', 'BEL', 'FIN', 'IRL', 'GRC', 'SVK', 'SVN', 'EST', 'LVA', 'LTU',
  'LUX', 'CYP', 'HRV', 'BGR']
/** The calendar's currencies and the country each belongs to. "ALL" (OPEC, G20…) has no place and is list-only. */
const HOME_OF: Record<string, string> = { USD: 'USA', EUR: 'EMU', GBP: 'GBR', JPY: 'JPN', AUD: 'AUS', NZD: 'NZL', CAD: 'CAN', CHF: 'CHE', CNY: 'CHN' }
const currencyOf = (code: string) => (EURO_USERS.includes(code) ? 'EUR' : Object.entries(HOME_OF).find(([, c]) => c === code)?.[0] ?? null)
/** Economies with a stock index but no World Bank series in the app. */
const NAMES: Record<string, string> = { TWN: 'Taiwan', EMU: 'Euro Area' }
/** The exchange whose session the top bar tracks, for the economies that have one. */
const SESSION_OF: Record<string, string> = { IDN: 'IDX', USA: 'NYSE' }

// The layers: a stock index over a horizon ("m:1D") or a World Bank indicator key ("growth").
const MARKET_H: { key: string; label: string }[] = [
  { key: '1D', label: 'today' }, { key: '1W', label: 'this week' }, { key: '1M', label: 'this month' },
  { key: 'YTD', label: 'this year' }, { key: '1Y', label: 'one year' },
]
const H_LABEL: Record<string, string> = { '1D': 'Day', '1W': 'Week', '1M': 'Month', '3M': '3 months', YTD: 'Year to date', '1Y': 'One year' }
const HISTORY = ['growth', 'inflation', 'unemployment'] as const // the economy's past, drawn in the card

type Series = [number, number][]
interface Cam { x: number; y: number; z: number } // the centre on the Mercator square, and the zoom
interface Globe extends View { z: number }
interface Tag { code: string; lon: number; lat: number; name: string; value: string; rank: number; tone?: 'up' | 'dn' }
interface Row { code: string; name: string; value: number; year: number | null; prev: number | null; index: string | null }
const START: Cam = { x: mercX(22), y: mercY(20), z: 2.2 }
const GLOBE_START: Globe = { lon: 105, lat: 12, z: 0 }
const RAD = Math.PI / 180
const show = (v: number | undefined, unit: string) => (v === undefined ? 'n/a' : unit === 'USD' ? fmtBig(v) : `${fmtNum(v, 1)}%`)
const pctS = (v: number) => `${fmtSigned(v, 1)}%`
const indexName = (n: string) => n.replace(/ \(.*\)$/, '') // "Nikkei 225 (Japan)" → "Nikkei 225"
const saved = <T extends string>(key: string, ok: readonly T[], fallback: T): T => {
  try { const v = localStorage.getItem(key) as T | null; return v && ok.includes(v) ? v : fallback } catch { return fallback }
}
const keep = (key: string, v: string) => { try { localStorage.setItem(key, v) } catch { /* storage blocked: the choice lasts this visit */ } }
const inside = (lon: number, lat: number, ring: number[]) => {
  let hit = false
  for (let i = 0, j = ring.length - 2; i < ring.length; j = i, i += 2) {
    if ((ring[i + 1] > lat) !== (ring[j + 1] > lat) && lon < ((ring[j] - ring[i]) * (lat - ring[i + 1])) / (ring[j + 1] - ring[i + 1]) + ring[i]) hit = !hit
  }
  return hit
}

/** Plain statements of the latest figures against the country's own ten-year average. */
function outlook(name: string, d: Record<string, Series>): string {
  const last = (s: Series | undefined) => (s?.length ? s[s.length - 1] : null)
  const g = last(d.growth), i = last(d.inflation), u = last(d.unemployment), c = last(d.current)
  const parts: string[] = []
  if (g) {
    const past = d.growth.filter(([y]) => y < g[0] && y >= g[0] - 10)
    const avg = past.length ? past.reduce((a, p) => a + p[1], 0) / past.length : null
    parts.push(`${name}'s economy ${g[1] >= 0 ? 'grew' : 'shrank'} ${fmtNum(Math.abs(g[1]), 1)}% in ${g[0]}` +
      (avg === null ? '.' : `, ${g[1] >= avg ? 'above' : 'below'} its average of ${fmtNum(avg, 1)}% over the ${past.length} years before.`))
  }
  if (i) parts.push(`Consumer prices ${i[1] >= 0 ? 'rose' : 'fell'} ${fmtNum(Math.abs(i[1]), 1)}% in ${i[0]}.`)
  if (u) parts.push(`Unemployment was ${fmtNum(u[1], 1)}% in ${u[0]}.`)
  if (c) parts.push(`The current account showed a ${c[1] >= 0 ? 'surplus' : 'deficit'} of ${fmtNum(Math.abs(c[1]), 1)}% of GDP in ${c[0]}.`)
  return parts.join(' ')
}

/** The last 16 years of one yearly series as bars, with its newest value. */
function Years({ label, s, unit }: { label: string; s: Series | undefined; unit: string }) {
  if (!s || s.length < 2) return null
  const tail = s.slice(-16), top = Math.max(...tail.map((p) => Math.abs(p[1]))) || 1
  return (
    <figure className="world-years">
      <div className="world-years-head"><span>{label}</span><b className="num">{show(tail.at(-1)![1], unit)}</b></div>
      <svg viewBox={`0 0 ${tail.length * 10} 44`} preserveAspectRatio="none" aria-hidden="true">
        {tail.map(([y, v], i) => { const h = (Math.abs(v) / top) * 20; return <rect key={y} x={i * 10 + 1} width="8" y={v >= 0 ? 22 - h : 22} height={Math.max(h, 0.6)} className={v >= 0 ? undefined : 'neg'} /> })}
      </svg>
      <figcaption className="mute num"><span>{tail[0][0]}</span><span>{tail.at(-1)![0]}</span></figcaption>
    </figure>
  )
}

/** The map. Everything it draws is handed in; it owns only the camera. `fly` moves the camera when it changes.
 *  `fills` holds 0..1 on the economy scale, or -1..1 (down..up) when `diverge` is set. */
function WorldMap({ world, base, proj, fills, diverge, tags, selected, tz, fly, onPick, onZoom, step }: {
  world: World | null; base: Base; proj: Proj; fills: Map<string, number>; diverge: boolean; tags: Tag[]; selected: string | null; tz: string
  fly: { lon: number; lat: number; n: number } | null; onPick: (code: string | null) => void; onZoom: (z: number) => void
  step: { by: number; n: number }
}) {
  const ref = useRef<HTMLCanvasElement>(null)
  const cam = useRef<Cam>({ ...START })
  const gcam = useRef<Globe>({ ...GLOBE_START })
  const live = useRef({ world, base, proj, fills, diverge, tags, selected, tz })
  live.current = { world, base, proj, fills, diverge, tags, selected, tz }
  const api2 = useRef<{ redraw: () => void; flyTo: (lon: number, lat: number) => void; zoomBy: (by: number) => void } | null>(null)

  useEffect(() => {
    const cv = ref.current!, g = cv.getContext('2d')!
    const ink = Object.fromEntries(['--text-1', '--text-2', '--faint', '--chrome', '--data', '--data-2', '--up', '--down', '--glow', '--raised'].map((t) => [t, inkOf(cv, t)])) as Record<string, [number, number, number]>
    const font = getComputedStyle(cv).fontFamily
    const tiles = new Map<string, HTMLImageElement>()
    let hits: { code: string; x0: number; y0: number; x1: number; y1: number }[] = []
    let queued = 0, anim = 0, dragging = false
    // the globe's picture: the whole earth read once into pixels, and the last disc painted from it (reused while still)
    let tex: { url: string; px: Uint8ClampedArray | null; w: number; h: number } | null = null
    let disc: { key: string; cv: HTMLCanvasElement } | null = null

    const fill = (code: string | undefined, sel: boolean, pic: boolean) => {
      const t = code ? live.current.fills.get(code) : undefined
      if (t === undefined) return null
      if (live.current.diverge) { // red for down, green for up, stronger with the size of the move
        return rgba(t >= 0 ? ink['--up'] : ink['--down'], (sel ? 0.62 : pic ? 0.42 : 0.5) * (0.25 + 0.75 * Math.min(1, Math.abs(t))))
      }
      const a = ink['--data-2'], b = ink['--data'] // violet for the lowest, cyan for the highest
      return rgba([0, 1, 2].map((i) => Math.round(a[i] + (b[i] - a[i]) * t)) as [number, number, number], sel ? 0.46 : pic ? 0.3 : 0.5)
    }

    /** The markets: a ring where each trades, green while its session is open. `at` gives the screen spots of a place. */
    const drawMarkets = (at: (lon: number, lat: number) => [number, number][], named: boolean) => {
      const open = new Map(sessions(live.current.tz).map((s) => [s.label, s.open]))
      for (const p of Object.values(PLACE)) {
        if (p.up) continue // crypto has no place on the ground
        const on = open.get(p.session)
        for (const [x, y] of at(p.lon, p.lat)) {
          g.strokeStyle = rgba(on ? ink['--up'] : ink['--text-2'], 0.9); g.lineWidth = 1.2
          g.beginPath(); g.arc(x, y, 5.5, 0, Math.PI * 2); g.stroke()
          if (named) {
            g.font = `400 11px ${font}`; g.textAlign = 'left'; g.textBaseline = 'middle'
            g.fillStyle = rgba(ink['--text-1'], 0.8); g.fillText(`${p.name}${on ? ', open' : ', closed'}`, x + 10, y)
          }
        }
      }
    }
    /** Tags: the selected one first, then the heaviest; one that would cover another is a dot until the map is closer. */
    const drawTags = (at: (lon: number, lat: number) => [number, number][], w: number, h: number) => {
      const L = live.current
      hits = []
      const order = [...L.tags].sort((a, b) => Number(b.code === L.selected) - Number(a.code === L.selected) || b.rank - a.rank)
      g.font = `500 12px ${font}`; g.textBaseline = 'middle'; g.textAlign = 'left'
      // the list and the card lie over the map: a tag that would run in under them is a dot, not a label cut off at their edge
      const cr = cv.getBoundingClientRect()
      const over = [...(cv.parentElement?.querySelectorAll('.world-list, .world-card, .pagebar') ?? [])].map((e) => { const r = e.getBoundingClientRect(); return { x0: r.left - cr.left, y0: r.top - cr.top, x1: r.right - cr.left, y1: r.bottom - cr.top } })
      const dots: { x: number; y: number; sel: boolean }[] = [], labels: { x0: number; x1: number; y: number; tg: Tag; sel: boolean; wn: number }[] = []
      for (const tg of order) for (const [x, y] of at(tg.lon, tg.lat)) {
        if (x < -60 || x > w + 60 || y < -20 || y > h + 20) continue
        const sel = tg.code === L.selected, wn = g.measureText(tg.name).width, wide = wn + g.measureText(tg.value).width + 20
        // to the right of its point, else to the left of it
        const box = [x + 9, x - 9 - wide].map((x0) => ({ code: tg.code, x0, y0: y - 11, x1: x0 + wide, y1: y + 11 }))
          .find((c) => ![...over, ...hits].some((b) => c.x0 < b.x1 + 4 && c.x1 > b.x0 - 4 && c.y0 < b.y1 + 2 && c.y1 > b.y0 - 2))
          ?? (sel ? { code: tg.code, x0: x + 9, y0: y - 11, x1: x + 9 + wide, y1: y + 11 } : null)
        dots.push({ x, y, sel })
        if (!box) { hits.push({ code: tg.code, x0: x - 7, y0: y - 7, x1: x + 7, y1: y + 7 }); continue }
        labels.push({ x0: box.x0, x1: box.x1, y, tg, sel, wn })
        hits.push({ ...box, x0: Math.min(box.x0, x - 7), x1: Math.max(box.x1, x + 7) })
      }
      // every point first, every label after: a later point never lands on an earlier country's name
      for (const d of dots) {
        g.beginPath(); g.arc(d.x, d.y, d.sel ? 4.5 : 3, 0, Math.PI * 2)
        g.fillStyle = rgba(d.sel ? ink['--data'] : ink['--text-1'], 0.95); g.fill()
      }
      for (const l of labels) {
        g.beginPath(); g.roundRect(l.x0, l.y - 11, l.x1 - l.x0, 22, 8)
        g.fillStyle = rgba(ink['--raised'], 0.96); g.fill()
        if (l.sel) { g.strokeStyle = rgba(ink['--text-1'], 0.95); g.lineWidth = 1.2; g.stroke() }
        g.fillStyle = rgba(ink['--text-1'], 1); g.fillText(l.tg.name, l.x0 + 7, l.y)
        g.fillStyle = rgba(l.tg.tone === 'up' ? ink['--up'] : l.tg.tone === 'dn' ? ink['--down'] : ink['--data'], 1); g.fillText(l.tg.value, l.x0 + 13 + l.wn, l.y)
      }
    }

    // ── flat: Web Mercator ──
    const fit = () => { // the world never shows its edge: the zoom and the centre are kept inside the square
      const h = cv.clientHeight || 1, c = cam.current
      c.z = Math.max(Math.log2(h / 256) + 0.02, Math.min(MAX_Z, c.z))
      const half = h / 2 / (256 * 2 ** c.z)
      c.y = Math.max(half, Math.min(1 - half, c.y)); c.x = ((c.x % 1) + 1) % 1
    }
    const drawFlat = (w: number, h: number) => {
      fit()
      const c = cam.current, W = 256 * 2 ** c.z, L = live.current
      const sx = (mx: number) => (mx - c.x) * W + w / 2, sy = (my: number) => (my - c.y) * W + h / 2
      const copies = [-1, 0, 1].filter((k) => sx(k) < w && sx(k + 1) > 0) // the world repeats sideways

      const pic = TILE[L.base].url
      if (pic) {
        const tz = Math.max(1, Math.min(MAX_TILE_Z, Math.round(c.z + 0.2))), n = 2 ** tz, size = W / n
        for (const t of tilesIn(c.x - w / 2 / W, c.y - h / 2 / W, c.x + w / 2 / W, c.y + h / 2 / W, tz)) {
          const url = pic(t.z, t.x, t.y)
          let img = tiles.get(url)
          if (!img) {
            img = new Image(); img.onload = redraw; img.src = url; tiles.set(url, img)
            img.onerror = () => { setTimeout(() => { tiles.delete(url); redraw() }, PIC_RETRY_MS) }
            if (tiles.size > 500) tiles.delete(tiles.keys().next().value!)
          }
          if (img.complete && img.naturalWidth) { g.drawImage(img, sx(t.col / n), sy(t.y / n), size + 0.6, size + 0.6); continue }
          for (let up = 1; up <= 4 && t.z - up >= 1; up++) { // until it arrives, the part of a coarser tile already here
            const old = tiles.get(pic(t.z - up, t.x >> up, t.y >> up)), f = 2 ** up
            if (!old?.complete || !old.naturalWidth) continue
            const sw = old.naturalWidth / f, sh = old.naturalHeight / f
            g.drawImage(old, (t.x % f) * sw, (t.y % f) * sh, sw, sh, sx(t.col / n), sy(t.y / n), size + 0.6, size + 0.6)
            break
          }
        }
      }
      if (L.world) for (const k of copies) {
        for (const ctry of L.world.countries) {
          g.beginPath()
          for (const r of ctry.rings) {
            let px = 0 // an outline that crosses the date line (Russia's far east) carries on past the edge; the next copy of the world completes it
            for (let i = 0; i < r.length; i += 2) {
              let mx = mercX(r[i])
              if (i) mx += Math.round(px - mx)
              px = mx
              const x = sx(mx + k), y = sy(mercY(r[i + 1]))
              if (i) g.lineTo(x, y); else g.moveTo(x, y)
            }
            g.closePath()
          }
          const sel = !!ctry.iso3 && ctry.iso3 === L.selected, f = fill(ctry.iso3, sel, !!pic)
          if (!pic) { g.fillStyle = rgba(ink['--text-2'], 0.07); g.fill() }
          if (f) { g.fillStyle = f; g.fill() }
          g.strokeStyle = rgba(ink['--text-1'], sel ? 1 : pic ? 0.3 : 0.24); g.lineWidth = sel ? 1.6 : 0.6; g.stroke()
        }
      }
      const at = (lon: number, lat: number) => copies.map((k): [number, number] => [sx(mercX(lon) + k), sy(mercY(lat))])
      drawMarkets(at, c.z >= 3.4)
      drawTags(at, w, h)
      onZoom(c.z)
    }

    // ── globe: orthographic ──
    const sphere = (w: number, h: number) => { const c = gcam.current; return { v: c as View, R: Math.min(w, h) * 0.42 * 2 ** c.z, cx: w / 2, cy: h / 2 } }
    const whole = (url: string) => { // the whole-earth picture as pixels, fetched once per base; null until it has arrived
      if (tex?.url === url) return tex.px ? tex : null
      const mine: { url: string; px: Uint8ClampedArray | null; w: number; h: number } = { url, px: null, w: 0, h: 0 }
      tex = mine
      const img = new Image()
      img.crossOrigin = 'anonymous'
      img.onload = () => {
        const oc = document.createElement('canvas'); oc.width = img.naturalWidth; oc.height = img.naturalHeight
        const og = oc.getContext('2d', { willReadFrequently: true })!
        og.drawImage(img, 0, 0)
        try { mine.px = og.getImageData(0, 0, oc.width, oc.height).data; mine.w = oc.width; mine.h = oc.height } catch { /* unreadable: the globe stays a chart */ }
        if (tex === mine) redraw()
      }
      img.onerror = () => { setTimeout(() => { if (tex === mine) { tex = null; redraw() } }, PIC_RETRY_MS) }
      img.src = url
      return null
    }
    const paintDisc = (s: ReturnType<typeof sphere>, w: number, h: number, t: NonNullable<typeof tex>) => {
      // only the part of the disc on screen, at a resolution that keeps a frame under ~400k samples (half while dragging)
      const x0 = Math.max(0, Math.floor(s.cx - s.R)), y0 = Math.max(0, Math.floor(s.cy - s.R))
      const x1 = Math.min(w, Math.ceil(s.cx + s.R)), y1 = Math.min(h, Math.ceil(s.cy + s.R))
      if (x1 <= x0 || y1 <= y0) return
      const stepPx = Math.max(1, Math.sqrt(((x1 - x0) * (y1 - y0)) / 400_000)) * (dragging ? 2 : 1)
      const nw = Math.ceil((x1 - x0) / stepPx), nh = Math.ceil((y1 - y0) / stepPx)
      const key = `${s.v.lon}|${s.v.lat}|${s.R}|${x0}|${y0}|${nw}|${nh}|${t.url}|${t.w}`
      if (disc?.key !== key) {
        const oc = disc?.cv ?? document.createElement('canvas')
        oc.width = nw; oc.height = nh
        const og = oc.getContext('2d')!, img = og.createImageData(nw, nh), o = img.data, src = t.px!
        const s0 = Math.sin(s.v.lat * RAD), c0 = Math.cos(s.v.lat * RAD), l0 = s.v.lon * RAD
        for (let j = 0; j < nh; j++) {
          const y = (s.cy - (y0 + (j + 0.5) * stepPx)) / s.R
          for (let i = 0; i < nw; i++) {
            const x = (x0 + (i + 0.5) * stepPx - s.cx) / s.R, r2 = x * x + y * y
            if (r2 > 1) continue
            const cc = Math.sqrt(1 - r2)
            const lat = Math.asin(Math.max(-1, Math.min(1, cc * s0 + y * c0)))
            const lon = l0 + Math.atan2(x, cc * c0 - y * s0)
            const u = Math.floor((((lon / (2 * Math.PI) + 0.5) % 1) + 1) % 1 * t.w) % t.w
            const vv = Math.min(t.h - 1, Math.floor((0.5 - lat / Math.PI) * t.h))
            const si = (vv * t.w + u) * 4, di = (j * nw + i) * 4, shade = 0.45 + 0.55 * cc // the limb darkens, as a ball does
            o[di] = src[si] * shade; o[di + 1] = src[si + 1] * shade; o[di + 2] = src[si + 2] * shade; o[di + 3] = 255
          }
        }
        og.putImageData(img, 0, 0)
        disc = { key, cv: oc }
      }
      g.save(); g.beginPath(); g.arc(s.cx, s.cy, s.R, 0, Math.PI * 2); g.clip()
      g.imageSmoothingEnabled = true
      g.drawImage(disc.cv, x0, y0, nw * stepPx, nh * stepPx)
      g.restore()
    }
    const drawGlobe = (w: number, h: number) => {
      const L = live.current, s = sphere(w, h)
      const xy = (lon: number, lat: number): [number, number, boolean] => { const [x, y, f] = project(s.v, lon, lat); return [s.cx + s.R * x, s.cy - s.R * y, f] }
      // the ball: a faint sea for the chart, the picture otherwise, and a thin rim of atmosphere
      g.beginPath(); g.arc(s.cx, s.cy, s.R, 0, Math.PI * 2)
      g.fillStyle = rgba(ink['--text-2'], 0.05); g.fill()
      const url = TILE[L.base].whole, t = url ? whole(url) : null
      if (t) paintDisc(s, w, h, t)
      const pic = !!t
      g.lineWidth = 0.5; g.strokeStyle = rgba(ink['--text-1'], 0.07) // graticule: every 30 degrees
      for (let lon = -180; lon < 180; lon += 30) {
        g.beginPath(); let pen = false
        for (let lat = -90; lat <= 90; lat += 3) { const [x, y, f] = xy(lon, lat); if (f) { if (pen) g.lineTo(x, y); else g.moveTo(x, y); pen = true } else pen = false }
        g.stroke()
      }
      for (let lat = -60; lat <= 60; lat += 30) {
        g.beginPath(); let pen = false
        for (let lon = -180; lon <= 180; lon += 3) { const [x, y, f] = xy(lon, lat); if (f) { if (pen) g.lineTo(x, y); else g.moveTo(x, y); pen = true } else pen = false }
        g.stroke()
      }
      if (L.world) for (const ctry of L.world.countries) {
        g.beginPath(); let any = false
        for (const r of ctry.rings) {
          const pts: [number, number, boolean][] = []
          for (let i = 0; i < r.length; i += 2) pts.push(xy(r[i], r[i + 1]))
          if (!pts.some((p) => p[2])) continue // wholly on the far side
          any = true
          pts.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y)))
          g.closePath()
        }
        if (!any) continue
        const sel = !!ctry.iso3 && ctry.iso3 === L.selected, f = fill(ctry.iso3, sel, pic)
        if (!pic) { g.fillStyle = rgba(ink['--text-2'], 0.07); g.fill() }
        if (f) { g.fillStyle = f; g.fill() }
        g.strokeStyle = rgba(ink['--text-1'], sel ? 1 : pic ? 0.3 : 0.24); g.lineWidth = sel ? 1.6 : 0.6; g.stroke()
      }
      g.beginPath(); g.arc(s.cx, s.cy, s.R, 0, Math.PI * 2)
      g.strokeStyle = rgba(ink['--glow'], 0.35); g.lineWidth = 1.5; g.stroke()
      const at = (lon: number, lat: number): [number, number][] => { const [x, y, f] = xy(lon, lat); return f ? [[x, y]] : [] }
      drawMarkets(at, s.R > 900)
      drawTags(at, w, h)
      onZoom(gcam.current.z)
    }

    const draw = () => {
      queued = 0
      const w = cv.clientWidth, h = cv.clientHeight, dpr = window.devicePixelRatio || 1
      if (!w || !h) return
      if (cv.width !== Math.round(w * dpr) || cv.height !== Math.round(h * dpr)) { cv.width = Math.round(w * dpr); cv.height = Math.round(h * dpr) }
      g.setTransform(dpr, 0, 0, dpr, 0, 0)
      g.fillStyle = rgba(ink['--chrome'], 1); g.fillRect(0, 0, w, h)
      if (live.current.proj === 'Globe') drawGlobe(w, h); else drawFlat(w, h)
    }
    const redraw = () => { if (!queued) queued = requestAnimationFrame(draw) }
    const to = (next: Partial<Cam>, about?: [number, number]) => { // jump, keeping the point under `about` (px) where it is
      const c = cam.current, w = cv.clientWidth, h = cv.clientHeight
      if (about && next.z !== undefined) {
        fit()
        const W0 = 256 * 2 ** c.z, mx = c.x + (about[0] - w / 2) / W0, my = c.y + (about[1] - h / 2) / W0
        c.z = Math.max(Math.log2(h / 256) + 0.02, Math.min(MAX_Z, next.z))
        const W1 = 256 * 2 ** c.z
        c.x = mx - (about[0] - w / 2) / W1; c.y = my - (about[1] - h / 2) / W1
      } else Object.assign(c, next)
      redraw()
    }
    const gto = (next: Partial<Globe>) => {
      const c = gcam.current
      Object.assign(c, next)
      c.lat = Math.max(-80, Math.min(80, c.lat)); c.lon = ((((c.lon + 180) % 360) + 360) % 360) - 180
      c.z = Math.max(0, Math.min(GLOBE_MAX_Z, c.z))
      redraw()
    }
    /** Travel there in about half a second; with reduced motion it is simply there. `mix(e)` sets the camera at 0..1. */
    const travel = (mix: (e: number) => void) => {
      cancelAnimationFrame(anim)
      if (matchMedia('(prefers-reduced-motion: reduce)').matches) { mix(1); return }
      const t0 = performance.now()
      const tick = (now: number) => {
        const u = Math.min(1, (now - t0) / 520), e = 1 - (1 - u) ** 3
        mix(e)
        if (u < 1) anim = requestAnimationFrame(tick)
      }
      anim = requestAnimationFrame(tick)
    }
    const flyTo = (lon: number, lat: number) => {
      if (live.current.proj === 'Globe') {
        const from = { ...gcam.current }, goalZ = Math.max(from.z, 0.7)
        let dl = lon - from.lon
        if (dl > 180) dl -= 360; else if (dl < -180) dl += 360 // the short way round
        travel((e) => gto({ lon: from.lon + dl * e, lat: from.lat + (lat - from.lat) * e, z: from.z + (goalZ - from.z) * e }))
        return
      }
      const from = { ...cam.current }, goal = { x: mercX(lon), y: mercY(lat), z: Math.max(from.z, 3.4) }
      let dx = goal.x - from.x
      if (dx > 0.5) dx -= 1; else if (dx < -0.5) dx += 1
      travel((e) => to({ x: from.x + dx * e, y: from.y + (goal.y - from.y) * e, z: from.z + (goal.z - from.z) * e }))
    }
    const zoomBy = (by: number) => {
      if (live.current.proj === 'Globe') { const from = gcam.current.z; travel((e) => gto({ z: from + (by / 2) * e })); return }
      const from = { ...cam.current }
      travel((e) => to({ ...from, z: from.z + by * e }))
    }
    api2.current = { redraw, flyTo, zoomBy }

    let drag: { x: number; y: number; cx: number; cy: number; lon: number; lat: number; moved: boolean } | null = null
    const at = (e: MouseEvent) => { const r = cv.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top] as [number, number] }
    const pick = (px: number, py: number): string | null => {
      const tag = hits.find((b) => px >= b.x0 && px <= b.x1 && py >= b.y0 && py <= b.y1)
      if (tag) return tag.code
      let lon: number, lat: number
      if (live.current.proj === 'Globe') {
        const s = sphere(cv.clientWidth, cv.clientHeight), p = unproject(s.v, (px - s.cx) / s.R, (s.cy - py) / s.R)
        if (!p) return null
        ;[lon, lat] = p
      } else {
        const c = cam.current, W = 256 * 2 ** c.z
        lon = unmercX((((c.x + (px - cv.clientWidth / 2) / W) % 1) + 1) % 1); lat = unmercY(c.y + (py - cv.clientHeight / 2) / W)
      }
      return live.current.world?.countries.find((k) => k.iso3 && k.rings.some((r) => inside(lon, lat, r)))?.iso3 ?? null
    }
    const down = (e: PointerEvent) => {
      cancelAnimationFrame(anim)
      drag = { x: e.clientX, y: e.clientY, cx: cam.current.x, cy: cam.current.y, lon: gcam.current.lon, lat: gcam.current.lat, moved: false }
      cv.setPointerCapture(e.pointerId)
    }
    const move = (e: PointerEvent) => {
      if (!drag) { cv.style.cursor = pick(...at(e)) ? 'pointer' : 'grab'; return }
      if (Math.hypot(e.clientX - drag.x, e.clientY - drag.y) > 4) drag.moved = true
      if (live.current.proj === 'Globe') { // a drag of one radius turns the ball one radian
        dragging = drag.moved
        const R = sphere(cv.clientWidth, cv.clientHeight).R
        gto({ lon: drag.lon - (e.clientX - drag.x) / R / RAD, lat: drag.lat + (e.clientY - drag.y) / R / RAD })
        return
      }
      const W = 256 * 2 ** cam.current.z
      to({ x: drag.cx - (e.clientX - drag.x) / W, y: drag.cy - (e.clientY - drag.y) / W })
    }
    const up = (e: PointerEvent) => {
      const d = drag; drag = null
      if (dragging) { dragging = false; redraw() } // the picture again at full detail
      if (d && !d.moved) onPick(pick(...at(e)))
    }
    const cancel = () => { drag = null; if (dragging) { dragging = false; redraw() } } // the system took the pointer: no pointerup comes
    const wheel = (e: WheelEvent) => {
      e.preventDefault(); cancelAnimationFrame(anim)
      if (live.current.proj === 'Globe') gto({ z: gcam.current.z - e.deltaY * 0.0012 })
      else to({ z: cam.current.z - e.deltaY * 0.0022 }, at(e))
    }
    const dbl = (e: MouseEvent) => { if (live.current.proj === 'Globe') zoomBy(1); else to({ z: cam.current.z + 1 }, at(e)) }
    const ro = new ResizeObserver(redraw)
    ro.observe(cv)
    cv.addEventListener('pointerdown', down); cv.addEventListener('pointermove', move); cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', cancel)
    cv.addEventListener('wheel', wheel, { passive: false }); cv.addEventListener('dblclick', dbl)
    redraw()
    return () => {
      ro.disconnect(); cancelAnimationFrame(queued); cancelAnimationFrame(anim)
      cv.removeEventListener('pointerdown', down); cv.removeEventListener('pointermove', move); cv.removeEventListener('pointerup', up); cv.removeEventListener('pointercancel', cancel)
      cv.removeEventListener('wheel', wheel); cv.removeEventListener('dblclick', dbl)
      for (const img of tiles.values()) img.onload = img.onerror = null
    }
  }, [onPick, onZoom])

  useEffect(() => { api2.current?.redraw() }, [world, base, proj, fills, diverge, tags, selected, tz])
  useEffect(() => { if (fly) api2.current?.flyTo(fly.lon, fly.lat) }, [fly])
  useEffect(() => { if (step.n) api2.current?.zoomBy(step.by) }, [step])
  useEffect(() => { const id = setInterval(() => api2.current?.redraw(), 60_000); return () => clearInterval(id) }, []) // a session opening or closing

  return <canvas ref={ref} className="world-map" role="img" aria-label="A map of the world. Economies are shaded by the chosen layer and tagged; the list beside it holds the same figures." />
}

const again = (retry: () => void) => <button type="button" className="btn btn-quiet btn-sm" onClick={retry}>Try again</button>
const impactDot = (i: CalendarEvent['impact']) => <i className="world-impact" data-impact={i} title={`${i} impact`} aria-hidden="true" />
const NO_FILLS = new Map<string, number>()

export default function WorldView({ meta }: { meta: Meta }) {
  const tz = meta.display_timezone
  const countries = useQuery('world:countries', api.quant.countries, 3_600_000)
  const markets = useQuery('world:markets', api.quant.worldMarkets, 900_000)
  const calendar = useQuery('world:calendar', api.quant.calendar, 300_000)
  const [world, setWorld] = useState<World | null>(null)
  const [worldError, setWorldError] = useState<string | null>(null)
  const [outline, setOutline] = useState(0) // bumped to ask for the outline again
  const [base, setBase] = useState<Base>(() => saved('lemma.world.base', BASES, 'Night'))
  const [proj, setProj] = useState<Proj>(() => saved('lemma.world.proj', PROJS, 'Flat'))
  const [tab, setTab] = useState<'Countries' | 'Calendar'>('Countries')
  const [layer, setLayer] = useState(() => { try { return localStorage.getItem('lemma.world.layer') || 'm:1D' } catch { return 'm:1D' } })
  const [every, setEvery] = useState(false) // the calendar list: low-impact releases too
  const [selected, setSelected] = useState<string | null>(null)
  const [fly, setFly] = useState<{ lon: number; lat: number; n: number } | null>(null)
  const [step, setStep] = useState({ by: 0, n: 0 })
  const [zoom, setZoom] = useState(START.z)
  useEffect(() => { let on = true; setWorldError(null); loadWorld().then((w) => on && setWorld(w), (e: Error) => on && setWorldError(e.message)); return () => { on = false } }, [outline])
  useEffect(() => keep('lemma.world.base', base), [base])
  useEffect(() => keep('lemma.world.proj', proj), [proj])
  useEffect(() => keep('lemma.world.layer', layer), [layer])

  const d = countries.data
  const isMarket = layer.startsWith('m:')
  const horizon = isMarket ? layer.slice(2) : '1D'
  const ind = isMarket ? undefined : d?.indicators.find((i) => i.key === layer) ?? d?.indicators[0]
  const byIndex = useMemo(() => new Map((markets.data?.rows ?? []).map((r) => [r.country, r])), [markets.data])
  const nameOf = (code: string) => d?.countries.find((c) => c.code === code)?.name ?? NAMES[code] ?? code
  const placeOf = (code: string): [number, number] | null => (code === 'EMU' ? EURO : CITY_STATES[code] ?? world?.countries.find((c) => c.iso3 === code)?.c ?? null)
  /** each economy's reading on the chosen layer, highest first */
  const rows = useMemo<Row[]>(() => {
    const out: Row[] = isMarket
      ? [...byIndex.values()].flatMap((r) => { const v = r.returns?.[horizon]; return v == null ? [] : [{ code: r.country, name: nameOf(r.country), value: v, year: null, prev: null, index: indexName(r.name) }] })
      : d && ind ? d.countries.flatMap((c) => {
        const s = d.series[c.code]?.[ind.key]
        return s?.length ? [{ code: c.code, name: c.name, value: s[s.length - 1][1], year: s[s.length - 1][0], prev: s.length > 1 ? s[s.length - 2][1] : null, index: null }] : []
      }) : []
    return out.sort((a, b) => b.value - a.value)
  }, [d, ind, isMarket, horizon, byIndex]) // eslint-disable-line react-hooks/exhaustive-deps
  const ahead = useMemo(() => { const now = Date.now() / 1000; return (calendar.data?.events ?? []).filter((e) => e.time >= now).sort((a, b) => a.time - b.time) }, [calendar.data])
  const listed = every ? ahead : ahead.filter((e) => e.impact === 'High' || e.impact === 'Medium')
  const up = rows.filter((r) => r.value > 0).length

  const fills = useMemo(() => {
    if (isMarket) { const m = Math.max(...rows.map((r) => Math.abs(r.value)), 1e-9); return new Map(rows.map((r) => [r.code, r.value / m])) }
    const lo = Math.min(...rows.map((r) => r.value)), hi = Math.max(...rows.map((r) => r.value))
    return new Map(rows.map((r) => [r.code, hi > lo ? (r.value - lo) / (hi - lo) : 0.5]))
  }, [rows, isMarket])
  const tags = useMemo<Tag[]>(() => {
    if (tab === 'Countries') return rows.flatMap((r) => {
      const p = placeOf(r.code)
      return p ? [{ code: r.code, lon: p[0], lat: p[1], name: r.name, value: isMarket ? pctS(r.value) : show(r.value, ind!.unit),
        rank: d?.series[r.code]?.gdp?.at(-1)?.[1] ?? 0, tone: isMarket ? (r.value >= 0 ? 'up' as const : 'dn' as const) : undefined }] : []
    })
    return Object.entries(HOME_OF).flatMap(([ccy, code]) => { // the calendar: how many releases each currency has ahead
      const n = listed.filter((e) => e.currency === ccy).length, p = placeOf(code)
      return n && p ? [{ code, lon: p[0], lat: p[1], name: ccy, value: String(n), rank: n }] : []
    })
  }, [d, ind, rows, tab, listed, world, isMarket]) // eslint-disable-line react-hooks/exhaustive-deps

  const go = (code: string | null) => {
    setSelected(code)
    const p = code ? placeOf(code) : null
    if (p) setFly((f) => ({ lon: p[0], lat: p[1], n: (f?.n ?? 0) + 1 }))
  }
  const layerLabel = isMarket ? `Stock index, ${MARKET_H.find((m) => m.key === horizon)?.label ?? horizon}` : ind?.label ?? ''
  const layers = [
    ...MARKET_H.map((m) => ({ value: `m:${m.key}`, label: `Stock index, ${m.label}`, group: 'Markets' })),
    ...(d?.indicators ?? []).map((i) => ({ value: i.key, label: i.label, group: 'Economy' })),
  ]
  const listError = isMarket ? (markets.error && !markets.data ? markets.error.message : null) : (countries.error && !d ? countries.error.message : null)
  const loading = isMarket ? !markets.data && !markets.error : !d && !countries.error

  // the card
  // the card keeps showing the last pick while it fades out, so closing it never blanks it first
  const held = useRef<string | null>(null)
  if (selected) held.current = selected
  const card = selected ?? held.current
  const econ = card && d ? d.series[card] : undefined
  const mk = card ? byIndex.get(card) : undefined
  const selRow = rows.find((r) => r.code === card)
  const selCcy = card ? currencyOf(card) : null
  const selEvents = selCcy ? ahead.filter((e) => e.currency === selCcy).slice(0, 6) : []
  const sess = card && SESSION_OF[card] ? sessions(tz).find((s) => s.label === SESSION_OF[card]) : undefined
  const cardState = usePresence(!!selected && !!(econ || mk))
  const unitOf = (k: string) => d?.indicators.find((i) => i.key === k)?.unit ?? '%'
  const labelOf = (k: string) => d?.indicators.find((i) => i.key === k)?.label ?? k

  return (
    <div className="world">
      <WorldMap world={world} base={base} proj={proj} fills={tab === 'Countries' ? fills : NO_FILLS} diverge={isMarket} tags={tags} selected={selected} tz={tz}
        fly={fly} step={step} onPick={setSelected} onZoom={setZoom} />
      <div className="page world-page">
        <PageBar title="World" stats={<>
          <Stat label="Economies">{d ? d.countries.length : countries.error ? '—' : '…'}</Stat>
          <Stat label={`Indexes up, ${MARKET_H.find((m) => m.key === horizon)?.label ?? horizon}`}>{markets.data ? `${isMarket ? up : [...byIndex.values()].filter((r) => (r.returns?.['1D'] ?? 0) > 0).length} of ${byIndex.size}` : markets.error ? '—' : '…'}</Stat>
          <Stat label="Releases ahead">{calendar.data ? `${ahead.length}, ${ahead.filter((e) => e.impact === 'High').length} high` : calendar.error ? '—' : '…'}</Stat>
        </>}>
          <Segmented options={PROJS} value={proj} onChange={setProj} label="Flat map or globe" />
          <Segmented options={BASES} value={base} onChange={setBase} label="Picture under the map" />
        </PageBar>
        <div className="world-body">
          <aside className="world-list" aria-label="Economies and the data calendar">
            <div role="tablist" aria-label="What the list shows">
              {(['Countries', 'Calendar'] as const).map((t) => <button key={t} type="button" role="tab" aria-selected={t === tab} onClick={() => setTab(t)}>{t}</button>)}
            </div>
            {tab === 'Countries' ? (
              <>
                <div className="world-pick">
                  <Select aria-label="Layer" value={layer} onChange={setLayer} options={layers} />
                                  </div>
                <p className="world-key">
                  <span className="world-scale" data-diverge={isMarket || undefined} aria-hidden="true" />
                  <span>{isMarket ? 'A red country’s stock index fell over this period; a green one’s rose.' : 'Countries are shaded from violet, the lowest figure shown, to blue, the highest.'}</span>
                </p>
                {listError ? <Notice title={isMarket ? 'The stock indexes did not load' : 'The country data did not load'} action={again(isMarket ? markets.refresh : countries.refresh)}>{listError}</Notice> : (
                  <div className="world-rows" role="tabpanel">
                    <table className="table">
                      <thead><tr><th>Country</th><th className="r">{isMarket ? '%' : ind?.unit === 'USD' ? 'USD' : ind?.unit ?? ''}</th><th className={isMarket ? undefined : 'r'}>{isMarket ? 'Index' : 'On the year before'}</th></tr></thead>
                      <tbody>
                        {rows.map((r) => (
                          <tr key={r.code} aria-selected={r.code === selected} onClick={() => go(r.code)}>
                            <td>{r.name}</td>
                            {isMarket ? <>
                              <td className={`r num ${tone(r.value)}`}>{pctS(r.value)}</td>
                              <td className="mute world-title" title={r.index ?? undefined}>{r.index}</td>
                            </> : <>
                              <td className="r num">{show(r.value, ind!.unit)}</td>
                              <td className={`r num ${r.prev === null ? 'mute' : r.value >= r.prev ? 'up' : 'dn'}`}>{r.prev === null ? 'n/a' : ind!.unit === 'USD' ? `${fmtSigned(((r.value - r.prev) / Math.abs(r.prev)) * 100, 1)}%` : `${fmtSigned(r.value - r.prev, 1)} pts`}</td>
                            </>}
                          </tr>
                        ))}
                      </tbody>
                    </table>
                    {loading && <p className="world-none mute">{isMarket ? 'Reading 38 stock indexes…' : 'Reading the World Bank figures…'}</p>}
                  </div>
                )}
              </>
            ) : (
              <>
                <div className="world-pick">
                  <Segmented options={['High and medium', 'All'] as const} value={every ? 'All' : 'High and medium'} onChange={(v) => setEvery(v === 'All')} label="Which releases" />
                </div>
                {calendar.error && !calendar.data ? <Notice title="The calendar did not load" action={again(calendar.refresh)}>{calendar.error.message}</Notice> : (
                  <div className="world-rows" role="tabpanel">
                    <table className="table">
                      <thead><tr><th>When</th><th>For</th><th>Release</th></tr></thead>
                      <tbody>
                        {listed.map((e, i) => (
                          <tr key={`${e.time}${e.currency}${e.title}${i}`} aria-selected={!!selected && HOME_OF[e.currency] === selected} onClick={() => go(HOME_OF[e.currency] ?? null)}>
                            <td className="num mute">{fmtDate(e.time, tz, true)}</td>
                            <td>{impactDot(e.impact)}{e.currency === 'ALL' ? 'World' : e.currency}</td>
                            <td className="world-title" title={e.title}>{e.title}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                    {!calendar.data && <p className="world-none mute">Reading the calendar…</p>}
                    {calendar.data && !listed.length && <p className="world-none mute">No releases left this week at this level.</p>}
                  </div>
                )}
              </>
            )}
            <p className="world-src mute">
              {tab === 'Calendar' ? `${calendar.data?.source ?? 'Forex Factory'}, this week, in your time zone.`
                : isMarket ? 'Yahoo daily closes; the last close may be today’s, still trading.'
                : `${d?.source ?? 'World Bank'}, yearly${d?.updated ? `, updated ${d.updated}` : ''}${d?.live === false ? ' (saved copy: the World Bank did not answer)' : ''}.`}
            </p>
          </aside>

          {cardState && card && (econ || mk) && (
            <aside className="world-card float-in" data-leaving={cardState === 'leaving' || undefined} aria-label={`${nameOf(card)}: details`}>
              <div className="world-card-in arrive-fade" key={card}>
              <header>
                <span className="mute">{tab === 'Calendar' && selCcy ? `${selCcy} releases` : layerLabel}</span>
                <h2>{nameOf(card)}</h2>
                <button type="button" className="world-x" aria-label="Close the card" onClick={() => setSelected(null)}><X size={16} strokeWidth={1.8} aria-hidden="true" /></button>
              </header>
              <p className="world-big">
                <b className={`num ${isMarket && selRow ? tone(selRow.value) : ''}`}>{selRow ? (isMarket ? pctS(selRow.value) : show(selRow.value, ind!.unit)) : 'n/a'}</b>
                <span className="mute">{selRow ? (isMarket ? `${selRow.index}, ${layerLabel.replace('Stock index, ', '')}` : `${layerLabel}, ${selRow.year}`) : isMarket ? 'No stock index in the app for this economy' : 'Not published for this economy'}</span>
              </p>

              {mk && (
                <>
                  <h3>{indexName(mk.name)}{mk.asof ? <small className="mute num"> close {mk.asof}</small> : null}</h3>
                  {mk.returns ? (
                    <dl className="world-perf">
                      {(markets.data?.horizons ?? []).map((hz) => { const v = mk.returns![hz]; return <div key={hz}><dt>{H_LABEL[hz] ?? hz}</dt><dd className={`num ${tone(v)}`}>{v == null ? 'n/a' : pctS(v)}</dd></div> })}
                    </dl>
                  ) : <p className="mute">Yahoo did not return this index just now.</p>}
                  {sess && <p className="mute"><i className="dot" data-on={sess.open} aria-hidden="true" /> {sess.label} {sess.state}</p>}
                </>
              )}

              {econ && (
                <>
                  <h3>Economy</h3>
                  {HISTORY.map((k) => <Years key={k} label={labelOf(k)} s={econ[k]} unit={unitOf(k)} />)}
                  <dl className="world-kv">
                    {d!.indicators.map((i) => { const s = econ[i.key]; return <div key={i.key}><dt>{i.label}</dt><dd className="num">{show(s?.at(-1)?.[1], i.unit)}{s?.length ? <small> {s.at(-1)![0]}</small> : null}</dd></div> })}
                  </dl>
                  <p className="world-words">{outlook(nameOf(card), econ) || 'The World Bank has published no recent figures for this economy.'}</p>
                </>
              )}

              <h3>Releases ahead</h3>
              {selEvents.length ? (
                <ul className="world-events">
                  {selEvents.map((e, i) => <li key={`${e.time}${e.title}${i}`}>{impactDot(e.impact)}<span>{e.title}</span><time className="num mute">{fmtDate(e.time, tz, true)}</time></li>)}
                </ul>
              ) : <p className="mute">{selCcy ? `Nothing left this week for ${selCcy}.` : 'The calendar does not cover this country’s currency.'}</p>}
              </div>
            </aside>
          )}

          <footer className="world-foot">
            <span className="num">{proj === 'Globe' ? 'globe' : 'zoom'} {zoom.toFixed(1)}</span>
            <span>
              {TILE[base].credit}
              <Info label="Where the map comes from">
                <b>Pictures:</b> NASA GIBS, free and open: tiles fetched as the flat map moves, one whole-earth picture for the globe (Night is the 2016 Black Marble; Satellite is Blue Marble). <b>Outline:</b> Natural Earth 1:110m, public domain, kept in the app. <b>Figures:</b> Yahoo daily closes for the 38 stock indexes, World Bank yearly series, and the Forex Factory calendar. The euro area has no outline, so its tag sits on Frankfurt; Singapore and Hong Kong are too small for the outline and sit on the city.
              </Info>
            </span>
            <span className="world-zoom">
              <button type="button" className="btn btn-quiet btn-sm" aria-label="Zoom in" onClick={() => setStep((s) => ({ by: 0.8, n: s.n + 1 }))}>+</button>
              <button type="button" className="btn btn-quiet btn-sm" aria-label="Zoom out" onClick={() => setStep((s) => ({ by: -0.8, n: s.n + 1 }))}>−</button>
            </span>
          </footer>
          {worldError && <Notice title="The map's outline did not load" action={again(() => setOutline((n) => n + 1))}>{worldError}</Notice>}
        </div>
      </div>
    </div>
  )
}
