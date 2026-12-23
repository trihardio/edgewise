// The pictures of the waiting stage (Theatre.tsx; the page crawler is in pageScene.ts), each a place a few thousand sparks fly to plus the lines and things
// drawn around them: an orb web with a spider for the web, a book for a note, a brain for thinking and searching the notes,
// a field of columns for numbers, handwriting for writing, orbits for the helpers. Names and words on them are real (the sites,
// notes, helpers and lines of this run); the shapes themselves are decoration and show no figures.
import type { Catch, Lane, PageText, StepKind } from './live'
import { page } from './pageScene'

export const N = 4200
export const TAU = Math.PI * 2
const GOLD = Math.PI * (3 - Math.sqrt(5))
/** The same "random" number in 0..1 for the same i and salt, so a spark keeps its place. */
export const rnd = (i: number, salt = 0) => { const v = Math.sin(i * 12.9898 + salt * 78.233) * 43758.5453; return v - Math.floor(v) }
export const clamp = (v: number, lo = 0, hi = 1) => Math.max(lo, Math.min(hi, v))
export const mix = (a: number, b: number, k: number) => a + (b - a) * k
export const smooth = (k: number) => { const c = clamp(k); return c * c * (3 - 2 * c) }

export interface Inks { bg: string; line: string; text: string; soft: string; mute: string; sand: string; teal: string; brand: string }
export interface Frame {
  g: CanvasRenderingContext2D
  w: number; h: number // the canvas
  cx: number; cy: number; free: number // the middle and width of the part the text pane leaves free
  R: number // half the height a picture may use
  t: number; dt: number
  a: number // how far this picture has faded in
  ink: Inks
  still: boolean
  catches: Catch[]; notes: string[]; helpers: Lane[]; words: string[]; page: PageText | null; scanning: boolean
}
/** Where a spark belongs: light 0..1, ink 0 sand, 1 teal, 2 white. Written in place, since it is asked for N times a frame. */
export interface Spot { x: number; y: number; light: number; ink: 0 | 1 | 2; size: number }
export interface Scene {
  before?(f: Frame): void // once a frame, ahead of the sparks
  aim(i: number, f: Frame, o: Spot): void
  under?(f: Frame): void // lines behind the sparks
  over?(f: Frame): void // things and names in front of them
}

// ── a small camera: x right, y up, z towards the viewer ──────────────────────

const p = { x: 0, y: 0, z: 0, k: 1 } // the last projected point
type Cam = (x: number, y: number, z: number) => void
function camera(cx: number, cy: number, S: number, yaw: number, pitch: number, far = 4): Cam {
  const sy = Math.sin(yaw), cw = Math.cos(yaw), sp = Math.sin(pitch), cp = Math.cos(pitch)
  return (x, y, z) => {
    const x1 = x * cw + z * sy, z1 = z * cw - x * sy
    p.z = y * sp + z1 * cp
    p.k = far / (far - p.z)
    p.x = cx + x1 * S * p.k
    p.y = cy - (y * cp - z1 * sp) * S * p.k
  }
}

/** Names beside their points, each on solid ground. One that would cover an earlier one or `keep`, or leave the free part,
 * is left out. */
function chips(f: Frame, list: { x: number; y: number; text: string; now?: boolean; dim?: boolean; gap?: number }[], keep?: [number, number, number, number]) {
  const { g, ink } = f, taken = keep ? [keep] : []
  const left = f.cx - f.free / 2, right = f.cx + f.free / 2
  g.save()
  g.font = '500 11px -apple-system, BlinkMacSystemFont, system-ui, sans-serif'
  g.textBaseline = 'middle'
  for (const c of list) {
    const text = c.text.length > 30 ? c.text.slice(0, 29).trimEnd() + '…' : c.text, wide = Math.ceil(g.measureText(text).width) + 14
    const gap = c.gap ?? 12, y = Math.round(clamp(c.y - 9, 6, f.h - 26))
    const x = [c.x + gap, c.x - gap - wide].map(Math.round).find((q) => q > left + 4 && q + wide < right - 6 && !taken.some(([a, b, m, n]) => q < a + m + 4 && q + wide + 4 > a && y < b + n + 3 && y + 21 > b)) // right of the point, else left
    if (x === undefined) continue
    taken.push([x, y, wide, 18])
    g.globalAlpha = f.a
    g.fillStyle = ink.bg; g.fillRect(x, y, wide, 18)
    g.strokeStyle = c.now ? ink.brand : ink.line; g.lineWidth = 1; g.strokeRect(x + 0.5, y + 0.5, wide - 1, 17)
    g.fillStyle = c.now ? ink.text : c.dim ? ink.mute : ink.soft
    g.fillText(text, x + 7, y + 9.5)
  }
  g.restore()
}

/** The spider without its legs, shared by the web and the page. */
export function spiderBody(g: CanvasRenderingContext2D, ink: Inks, x: number, y: number, dir: number, s: number) {
  g.save()
  g.translate(x, y); g.rotate(dir); g.scale(s, s)
  g.fillStyle = ink.text; g.strokeStyle = ink.bg; g.lineWidth = 1.4
  g.beginPath(); g.ellipse(-11, 0, 10.5, 8, 0, 0, TAU); g.fill(); g.stroke()
  g.beginPath(); g.ellipse(2, 0, 6, 4.8, 0, 0, TAU); g.fill(); g.stroke()
  g.fillStyle = ink.brand // the widow's hourglass
  g.beginPath(); g.moveTo(-16, -3.4); g.lineTo(-11, 0); g.lineTo(-16, 3.4); g.closePath(); g.moveTo(-6, -3.4); g.lineTo(-11, 0); g.lineTo(-6, 3.4); g.closePath(); g.fill()
  g.fillStyle = ink.bg
  for (const e of [-1.7, 1.7]) { g.beginPath(); g.arc(5.6, e, 0.95, 0, TAU); g.fill() }
  g.restore()
}

// ── the web ──────────────────────────────────────────────────────────────────

const SPOKES = 21, TURNS = 11, KNOTS = SPOKES * TURNS + 1
const spokeAt = Array.from({ length: SPOKES }, (_, k) => ((k + (rnd(k, 3) - 0.5) * 0.55) / SPOKES) * TAU)
const knotR = (j: number) => 0.1 + 0.82 * (j / (KNOTS - 1)) ** 0.92 + (rnd(j, 5) - 0.5) * 0.012
const KNOT = Array.from({ length: KNOTS }, (_, j) => ({ r: knotR(j), a: spokeAt[j % SPOKES] }))
const SAG = Array.from({ length: KNOTS - 1 }, (_, j) => { // each piece of the spiral hangs in towards the middle
  const a = KNOT[j].a, b = KNOT[j + 1].a + (j % SPOKES === SPOKES - 1 ? TAU : 0)
  return { r: ((KNOT[j].r + KNOT[j + 1].r) / 2) * (0.9 + 0.05 * rnd(j, 7)), a: (a + b) / 2 }
})
const SLOTS = Array.from({ length: 12 }, (_, s) => ((s * 8 + 3) % SPOKES) + SPOKES * [6, 9, 7, 8, 5, 9, 6, 8, 7, 9, 5, 8][s]) // knots that hold a site, far apart

function web(): Scene {
  const kx = new Float32Array(KNOTS), ky = new Float32Array(KNOTS), sx = new Float32Array(KNOTS), sy = new Float32Array(KNOTS)
  const waves: { r: number; a: number; at: number }[] = []
  const slot = new Map<string, number>() // a site keeps its knot
  let cam: Cam = () => {}, wide = 1.4, size = 1
  const place = (r: number, a: number, t: number) => {
    let z = 0.05 * Math.sin(t * 0.9 + r * 3 + a * 2) * r
    for (const q of waves) {
      const d = Math.hypot(r * Math.cos(a) - q.r * Math.cos(q.a), r * Math.sin(a) - q.r * Math.sin(q.a)), age = t - q.at
      if (d < age * 1.6) z += 0.11 * Math.sin((d - age * 1.6) * 13) * Math.exp(-age * 1.7 - d)
    }
    cam(Math.cos(a) * r * wide, Math.sin(a) * r, z)
  }

  // the spider: where it stands on the web, where it goes, and eight feet that hold a thread until they must step
  const bug = { r: 0.12, a: 0.4, tr: 0.12, ta: 0.4, head: 0, wait: 0, visit: 0, goal: '' }
  const feet = Array.from({ length: 8 }, (_, k) => {
    const side = k < 4 ? -1 : 1, n = k % 4
    return { side, n, at: side * [0.5, 1.12, 1.85, 2.6][n], len: [36, 31, 29, 37][n], r: 0.12, a: 0.4, fr: 0.12, fa: 0.4, go: 1 }
  })
  const flat = (r: number, a: number) => [Math.cos(a) * r * wide, Math.sin(a) * r] as const
  const angle = (from: number, to: number) => Math.atan2(Math.sin(to - from), Math.cos(to - from))
  const hold = (x: number, y: number) => { // the nearest radial thread to a point of the web
    const r = Math.hypot(x / wide, y), a = Math.atan2(y, x / wide)
    let best = 0
    for (let k = 1; k < SPOKES; k++) if (Math.abs(angle(a, spokeAt[k])) < Math.abs(angle(a, spokeAt[best]))) best = k
    return { r: clamp(r, 0.04, 1), a: spokeAt[best] }
  }

  function crawl(f: Frame) {
    const now = f.catches.find((c) => c.state === 'now') ?? f.catches[f.catches.length - 1]
    const send = (label: string) => { const k = KNOT[SLOTS[slot.get(label) ?? 0]]; bug.tr = k.r; bug.ta = k.a; bug.goal = label }
    if (now && now.label !== bug.goal && now.state === 'now') send(now.label)
    const da = angle(bug.a, bug.ta), dr = bug.tr - bug.r, far = Math.abs(da) * bug.r + Math.abs(dr) > 0.015
    const [x0, y0] = flat(bug.r, bug.a)
    if (far) {
      bug.wait = 0
      const pace = 0.42 * f.dt * clamp(0.45 + 1.1 * Math.sin(f.t * 2.3) + 0.5 * Math.sin(f.t * 5.1), 0, 1.35) // it scuttles and stops
      if (Math.abs(da) * bug.r > 0.012) bug.a += Math.sign(da) * Math.min(Math.abs(da), pace / Math.max(0.12, bug.r))
      else bug.r += Math.sign(dr) * Math.min(Math.abs(dr), pace)
    } else {
      if (!bug.wait) waves.push({ r: bug.r, a: bug.a, at: f.t })
      bug.wait += f.dt
      if (bug.wait > 2.6) { // nothing new: it goes round what it caught, or walks the web
        bug.visit++
        const c = f.catches[bug.visit % Math.max(1, f.catches.length)]
        if (c) send(c.label); else { const k = KNOT[Math.floor(40 + rnd(bug.visit, 11) * 160)]; bug.tr = k.r; bug.ta = k.a }
        bug.wait = 0
      }
    }
    if (waves.length > 5) waves.shift()
    const [x, y] = flat(bug.r, bug.a), moved = Math.hypot(x - x0, y - y0)
    if (moved > 1e-5) bug.head += angle(bug.head, Math.atan2(y - y0, x - x0)) * Math.min(1, f.dt * 7)
    const unit = f.R * 0.98
    feet.forEach((q, k) => {
      const reach = (q.len * size) / unit, want = hold(x + Math.cos(bug.head + q.at) * reach, y + Math.sin(bug.head + q.at) * reach)
      const [wx, wy] = flat(want.r, want.a), [fx, fy] = flat(q.r, q.a)
      if (q.go >= 1) {
        const busy = feet[(k + 4) % 8].go < 1 || (k % 4 && feet[k - 1].go < 1)
        if (Math.hypot(wx - fx, wy - fy) > 0.42 * reach && !busy) { q.fr = q.r; q.fa = q.a; q.go = 0; q.r = want.r; q.a = want.a }
      } else q.go = Math.min(1, q.go + f.dt / 0.12)
    })
  }

  function spider(f: Frame) {
    const { g, ink } = f
    place(bug.r, bug.a, f.t)
    const bx = p.x, by = p.y, s = size * p.k
    const [hx, hy] = flat(bug.r, bug.a)
    const nx = hx + Math.cos(bug.head) * 0.06, ny = hy + Math.sin(bug.head) * 0.06
    place(Math.hypot(nx / wide, ny), Math.atan2(ny, nx / wide), f.t)
    const dir = Math.atan2(p.y - by, p.x - bx)
    g.save()
    g.globalAlpha = f.a
    g.lineCap = 'round'; g.lineJoin = 'round'
    for (const q of feet) {
      place(q.r, q.a, f.t)
      let fx = p.x, fy = p.y
      if (q.go < 1) { place(q.fr, q.fa, f.t); const k = smooth(q.go); fx = mix(p.x, fx, k); fy = mix(p.y, fy, k) - Math.sin(k * Math.PI) * 5 * s }
      const out = dir - q.at, ax = bx + Math.cos(dir) * (3 - q.n * 1.7) * s + Math.cos(out) * 3 * s, ay = by + Math.sin(dir) * (3 - q.n * 1.7) * s + Math.sin(out) * 3 * s
      const bend = (q.n < 2 ? -1 : 1) * q.side * -1, l = Math.hypot(fx - ax, fy - ay) || 1, up = Math.max(3 * s, 11 * s - l * 0.12)
      const mx = mix(ax, fx, 0.45) + ((fy - ay) / l) * up * bend, my = mix(ay, fy, 0.45) - ((fx - ax) / l) * up * bend
      g.strokeStyle = ink.bg; g.lineWidth = 4.6 * s; g.beginPath(); g.moveTo(ax, ay); g.lineTo(mx, my); g.lineTo(fx, fy); g.stroke()
      g.strokeStyle = ink.text
      g.lineWidth = 2.1 * s; g.beginPath(); g.moveTo(ax, ay); g.lineTo(mx, my); g.stroke()
      g.lineWidth = 1.2 * s; g.beginPath(); g.moveTo(mx, my); g.lineTo(fx, fy); g.stroke()
    }
    spiderBody(g, ink, bx, by, dir, s)
    g.restore()
  }

  return {
    before(f) {
      wide = clamp((f.free / 2 / f.R) * 0.86, 1, 1.75)
      size = clamp(f.R / 140, 0.8, 1.5)
      cam = camera(f.cx, f.cy, f.R * 0.98, 0.3 * Math.sin(f.t * 0.17), -0.34 + 0.07 * Math.sin(f.t * 0.23), 3.4)
      const here = new Set(f.catches.map((c) => c.label))
      for (const l of slot.keys()) if (!here.has(l)) slot.delete(l)
      for (const c of f.catches) if (!slot.has(c.label)) {
        const used = new Set(slot.values()), free = SLOTS.findIndex((_, s) => !used.has(s))
        slot.set(c.label, free)
        waves.push({ ...KNOT[SLOTS[free]], at: f.t }) // a new catch shakes the web
      }
      if (f.still) { const last = f.catches[f.catches.length - 1]; if (last) { const k = KNOT[SLOTS[slot.get(last.label)!]]; bug.r = k.r; bug.a = k.a } feet.forEach((q) => { const [x, y] = flat(bug.r, bug.a), l = (q.len * size) / f.R; Object.assign(q, hold(x + Math.cos(bug.head + q.at) * l, y + Math.sin(bug.head + q.at) * l)) }) } else crawl(f)
      for (let j = 0; j < KNOTS; j++) {
        place(KNOT[j].r, KNOT[j].a, f.t); kx[j] = p.x; ky[j] = p.y
        if (j < KNOTS - 1) { place(SAG[j].r, SAG[j].a, f.t); sx[j] = p.x; sy[j] = p.y }
      }
    },
    aim(i, f, o) {
      if (i % 7 === 0) { // light running in along the radial threads
        const run = (f.t * 0.32 + Math.floor(rnd(i, 1) * 3) / 3 + rnd(i % SPOKES, 2) + rnd(i, 4) * 0.09) % 1
        place(1.5 - run * 1.42, spokeAt[(i / 7) % SPOKES | 0], f.t)
        o.x = p.x; o.y = p.y; o.light = 0.9 * Math.sin(run * Math.PI); o.ink = 2; o.size = 1.5
        return
      }
      const j = i % (KNOTS - 1), u = rnd(i, 6), v = 1 - u // dew on the spiral
      o.x = v * v * kx[j] + 2 * v * u * sx[j] + u * u * kx[j + 1]
      o.y = v * v * ky[j] + 2 * v * u * sy[j] + u * u * ky[j + 1]
      const big = rnd(i, 8) > 0.86
      o.light = big ? 0.55 + 0.45 * Math.sin(f.t * 2.2 + i) : 0.16 + 0.3 * Math.max(0, Math.sin(f.t * 1.1 + i * 0.7)); o.ink = i % 4 ? 0 : 1; o.size = big ? 2.5 : 1.2
    },
    under(f) {
      const { g, ink } = f, silk = new Path2D(), frame = new Path2D()
      silk.moveTo(kx[0], ky[0])
      for (let j = 0; j < KNOTS - 1; j++) silk.quadraticCurveTo(sx[j], sy[j], kx[j + 1], ky[j + 1])
      const rim: [number, number][] = []
      spokeAt.forEach((a, k) => {
        place(0.02, a, f.t); frame.moveTo(p.x, p.y)
        place(1, a, f.t); rim.push([p.x, p.y]); frame.lineTo(p.x, p.y)
        if (k % 3 === 0) { place(2.6, a, f.t); frame.lineTo(p.x, p.y) } // tied to something out of sight
      })
      rim.forEach(([x, y], k) => {
        const [x2, y2] = rim[(k + 1) % SPOKES]
        frame.moveTo(x, y); frame.quadraticCurveTo(mix((x + x2) / 2, f.cx, 0.05), mix((y + y2) / 2, f.cy, 0.05), x2, y2)
      })
      g.save()
      g.strokeStyle = ink.soft
      g.save(); g.translate(f.cx * 1.15, f.cy * 0.8); g.rotate(0.4); g.scale(2.1, 2.1); g.translate(-f.cx, -f.cy) // a second web, far behind and out of focus
      g.globalAlpha = 0.035 * f.a; g.lineWidth = 2; g.stroke(silk); g.stroke(frame)
      g.restore()
      g.globalAlpha = 0.3 * f.a; g.lineWidth = 0.8; g.stroke(silk)
      g.globalAlpha = 0.42 * f.a; g.lineWidth = 1; g.stroke(frame)
      g.restore()
    },
    over(f) {
      const { g, ink } = f, tags: Parameters<typeof chips>[1] = []
      g.save()
      for (const c of [...f.catches].reverse()) {
        const j = SLOTS[slot.get(c.label) ?? 0], x = kx[j], y = ky[j], live = c.state === 'now'
        g.globalAlpha = f.a
        g.fillStyle = c.state === 'found' ? ink.bg : ink.sand; g.strokeStyle = live ? ink.brand : c.state === 'found' ? ink.teal : ink.sand; g.lineWidth = 1.5
        g.beginPath(); g.arc(x, y, live ? 5 : 4, 0, TAU); g.fill(); g.stroke()
        if (live) { const k = f.still ? 0.4 : (f.t * 0.8) % 1; g.globalAlpha = (1 - k) * f.a; g.beginPath(); g.arc(x, y, 6 + k * 20, 0, TAU); g.stroke() }
        tags.push({ x, y, text: c.label, now: live, dim: c.state === 'found', gap: live ? 46 * size : 12 }) // the spider sits on the one open now
      }
      g.restore()
      spider(f)
      place(bug.r, bug.a, f.t)
      const near = 30 * size
      chips(f, tags.sort((a, b) => Number(b.now) - Number(a.now)), [p.x - near, p.y - near, near * 2, near * 2])
    },
  }
}

// ── the book ─────────────────────────────────────────────────────────────────

const TURN_S = 7.5, READ = 0.78, LINES = 12 // a spread is read in the first 78% of its time, then the page turns

function book(): Scene {
  let cam: Cam = () => {}, turn = 0, line = 0
  /** A point of a page: u from the spine to the edge, v from the top (0) to the foot (1), phi 0 lying right, pi lying left. */
  const page = (u: number, v: number, phi: number) => {
    const c = Math.cos(phi), s = Math.sin(phi)
    cam((u * c + 0.16 * s * Math.sin(u * Math.PI)) * 1.02, u * s * 0.9 + 0.13 * Math.sin(Math.min(1, u * 1.15) * Math.PI * 0.86) * Math.abs(c), (v - 0.5) * 1.34)
  }
  const sheet = (f: Frame, phi: number, drop = 0) => {
    const { g } = f
    g.beginPath()
    for (let k = 0; k <= 12; k++) { page(k / 12, 0, phi); if (k) g.lineTo(p.x, p.y + drop); else g.moveTo(p.x, p.y + drop) }
    for (let k = 12; k >= 0; k--) { page(k / 12, 1, phi); g.lineTo(p.x, p.y + drop) }
    g.closePath()
  }
  return {
    before(f) {
      const k = (f.t / TURN_S) % 1
      turn = clamp((k - READ) / (1 - READ)); line = (k / READ) * LINES * 2
      cam = camera(f.cx, f.cy + f.R * 0.16, f.R * 1.04, -0.08 + 0.1 * Math.sin(f.t * 0.31), 0.84 + 0.04 * Math.sin(f.t * 0.4), 4.2)
    },
    aim(i, f, o) {
      const group = i % 3, row = Math.floor(rnd(i, 1) * LINES), word = Math.floor(rnd(i, 2) * 6)
      const from = word / 6 + rnd(row * 7 + word, 3) * 0.035, u = 0.1 + 0.82 * (from + rnd(i, 4) * (0.09 + 0.05 * rnd(row * 5 + word, 6))), v = 0.09 + 0.83 * ((row + 0.12 * rnd(i, 5)) / LINES)
      const short = row % 4 === 3 && word > 3
      if (group === 2 && turn <= 0) { // what has been read lifts off the page
        const age = (f.t * 0.16 + rnd(i, 7)) % 1, at = Math.max(0, line - rnd(i, 8) * 3), left = at < LINES
        page(0.15 + 0.7 * rnd(i, 9), 0.09 + 0.83 * ((at % LINES) / LINES), left ? Math.PI : 0)
        const swirl = f.t * 0.7 + i * 0.4 + age * 5
        o.x = mix(p.x, f.cx, age * 0.75) + Math.cos(swirl) * age * f.R * 0.42; o.y = p.y - age * f.R * 1.35 + Math.sin(swirl) * age * 10
        o.light = 0.85 * Math.sin(Math.min(1, age * 1.3 + 0.08) * Math.PI); o.ink = rnd(i, 10) > 0.7 ? 1 : 0; o.size = 1.6
        return
      }
      page(short ? u * 0.5 : u, v, group === 2 ? smooth(turn) * Math.PI : group ? 0 : Math.PI)
      o.x = p.x; o.y = p.y - (group === 2 ? 1 : 0)
      const mine = row + (group ? LINES : 0), here = group < 2 && Math.floor(line) === mine
      o.light = here ? 1 : group === 2 ? 0.7 : mine < line ? 0.62 : 0.2; o.ink = here ? 2 : 0; o.size = here ? 2.3 : 1.5
    },
    under(f) {
      const { g, ink } = f
      g.save(); g.globalAlpha = f.a; g.lineWidth = 1
      for (let d = 5; d >= 0; d--) for (const phi of [0, Math.PI]) { // the thickness of the pages below
        sheet(f, phi, d * 3); g.fillStyle = d ? ink.bg : '#191719'; g.fill(); g.strokeStyle = ink.line; g.stroke()
      }
      page(0, 0, 0); const x = p.x, y = p.y; page(0, 1, 0)
      g.strokeStyle = ink.mute; g.beginPath(); g.moveTo(x, y); g.lineTo(p.x, p.y); g.stroke()
      if (turn > 0 && turn < 1) { sheet(f, smooth(turn) * Math.PI); g.globalAlpha = 0.86 * f.a; g.fillStyle = '#211e20'; g.fill(); g.globalAlpha = f.a; g.strokeStyle = ink.mute; g.stroke() }
      else if (turn <= 0) { // the line being read
        const at = Math.floor(line), phi = at < LINES ? Math.PI : 0, v = 0.09 + 0.83 * ((at % LINES) / LINES)
        g.beginPath()
        for (let k = 0; k <= 10; k++) { page(0.07 + 0.088 * k, v - 0.022, phi); if (k) g.lineTo(p.x, p.y); else g.moveTo(p.x, p.y) }
        for (let k = 10; k >= 0; k--) { page(0.07 + 0.088 * k, v + 0.04, phi); g.lineTo(p.x, p.y) }
        g.closePath(); g.globalAlpha = 0.2 * f.a; g.fillStyle = ink.sand; g.fill()
      }
      g.restore()
    },
  }
}

// ── the brain ────────────────────────────────────────────────────────────────

type Dot = { x: number; y: number; z: number; w: number }
/** Zero along the grooves of the surface: level lines of a rolling height, so they wind side by side and never cross. */
const fold = (x: number, y: number, z: number) => Math.sin(
  5 * x + 3.3 * Math.sin(6.2 * x + 3.1 * y + 0.4) + 3.1 * Math.sin(6.8 * y - 4.2 * x + 1.3 + 2 * z) + 2.7 * Math.sin(7.4 * x + 5.2 * z + 0.9) + 2.3 * Math.sin(9.1 * y + 5.3 * x + 2.2))
/** A point of a ball pushed into the shape of a brain, front to the right: x front, y up, z the side facing the viewer. */
function skull(x: number, y: number, z: number): Dot {
  const lobe = Math.exp(-(((x - 0.22) / 0.42) ** 2) - ((y + 0.62) / 0.34) ** 2) * Math.min(1, Math.abs(z) * 2.2), top = y > 0 // the temporal lobe hangs lower
  const cleft = top ? 0.13 * Math.exp(-((z / 0.08) ** 2)) : 0 // the gap between the halves
  return { x: x * (1.14 - 0.08 * x * smooth(y * 3)), y: y * (top ? 0.86 : 0.5) - 0.22 * lobe - cleft + 0.03, z: z * 0.84 * (1 + 0.1 * lobe), w: 1 }
}
/** The grooves as short lines, traced once (marching squares around the axis facing the viewer), then the cerebellum's level
 * stripes and the stem. */
function grooves(): [Dot, Dot][] {
  const A = 110, B = 230, out: [Dot, Dot][] = []
  const at = (a: number, b: number) => { const s = Math.sin((a / A) * Math.PI), q = (b / B) * TAU; return [s * Math.cos(q), s * Math.sin(q), Math.cos((a / A) * Math.PI)] as const }
  const v = Array.from({ length: A + 1 }, (_, a) => Array.from({ length: B + 1 }, (_, b) => fold(...at(a, b))))
  for (let a = 1; a < A - 1; a++) for (let b = 0; b < B; b++) {
    const c = [[a, b], [a + 1, b], [a + 1, b + 1], [a, b + 1]], cut: Dot[] = []
    c.forEach(([m, n], k) => { const [q, r] = c[(k + 1) % 4], u = v[m][n], w = v[q][r]; if (u * w < 0) { const e = u / (u - w); cut.push(skull(...at(m + (q - m) * e, n + (r - n) * e))) } })
    for (let k = 0; k + 1 < cut.length; k += 2) out.push([cut[k], cut[k + 1]])
  }
  const curve = (n: number, f: (u: number) => Dot) => { for (let k = 0; k < n; k++) out.push([f(k / n), f((k + 1) / n)]) }
  for (let k = 0; k < 10; k++) { const y = (k + 0.5) / 5 - 1, r = Math.sqrt(1 - y * y); curve(26, (u) => ({ x: -0.66 + Math.cos(u * TAU) * r * 0.31, y: -0.42 + y * 0.17 + Math.cos(u * TAU) * r * 0.14, z: Math.sin(u * TAU) * r * 0.5, w: 0.8 })) }
  for (let k = 0; k < 9; k++) { const a = (k / 9) * TAU; curve(8, (u) => ({ x: -0.3 - 0.14 * u * u + Math.cos(a) * (0.13 - 0.05 * u), y: -0.42 - 0.46 * u, z: Math.sin(a) * (0.13 - 0.05 * u), w: 0.6 * (1 - u) })) }
  return out
}

function brain(): Scene {
  let cam: Cam = () => {}
  const LINES = grooves()
  const BRAIN: Dot[] = Array.from({ length: N }, (_, i) => {
    if (i % 6 === 0) { const y = rnd(i, 4) * 2 - 1, a = rnd(i, 5) * TAU, r = Math.sqrt(1 - y * y); return { ...skull(r * Math.cos(a), y, r * Math.sin(a)), w: 0.3 } } // a thin dust between the grooves
    const [a, b] = LINES[Math.floor(rnd(i, 1) * LINES.length)], u = rnd(i, 2)
    return { x: mix(a.x, b.x, u), y: mix(a.y, b.y, u), z: mix(a.z, b.z, u), w: a.w * (0.35 + 0.65 * rnd(i, 3)) }
  })
  const fire = [0, 1, 2].map((k) => ({ at: BRAIN[0], since: -k * 0.8, n: k * 97 }))
  const pins = [0.5, 0.12, 0.82, 0.3, 0.66].map((k, i) => { // where a note's name hangs: on the near side, spread out
    const x = mix(-0.7, 0.8, k), y = [0.42, 0.1, 0.02, -0.2, 0.62][i]
    return BRAIN.reduce((b, q) => (q.z > 0.1 && Math.hypot(q.x - x, q.y - y) < Math.hypot(b.x - x, b.y - y) ? q : b), BRAIN[0])
  })
  return {
    before(f) {
      cam = camera(f.cx, f.cy - f.R * 0.06, f.R * 1.05, 0.5 * Math.sin(f.t * 0.21) + 0.08, 0.12, 4.4)
      for (const q of fire) if (f.t - q.since > 2.4) { q.n += 31; q.at = BRAIN[Math.floor(rnd(q.n, 9) * N * 0.8)]; q.since = f.t }
    },
    aim(i, f, o) {
      const b = BRAIN[i]
      cam(b.x, b.y, b.z)
      const near = smooth((p.z + 0.12) / 0.6)
      let hot = 0
      if (!f.still) for (const q of fire) {
        const d = Math.hypot(b.x - q.at.x, b.y - q.at.y, b.z - q.at.z) - (f.t - q.since) * 0.85
        if (d < 0 && d > -0.34) hot = Math.max(hot, (1 + d / 0.34) * (1 - (f.t - q.since) / 2.4))
      }
      if (f.scanning) hot = Math.max(hot, 1 - Math.abs(b.x - 1.2 * Math.sin(f.t * 1.3)) * 9) // searching the notes: a sheet of light passes through
      o.x = p.x; o.y = p.y; o.light = 0.72 * b.w * mix(0.05, 1, near) + hot * near * 0.8
      o.ink = hot > 0.45 ? 2 : b.x < -0.5 || (b.y < -0.42) ? 1 : 0; o.size = 1.1 + near * 0.75 + hot * 0.9
    },
    under(f) {
      const { g, ink } = f, near = [new Path2D(), new Path2D(), new Path2D()]
      for (const [a, b] of LINES) { // the near side only, brighter as it comes closer
        cam(a.x, a.y, a.z); const x = p.x, y = p.y, z = p.z
        if (z < 0.02) continue
        cam(b.x, b.y, b.z)
        const q = near[z > 0.5 ? 2 : z > 0.25 ? 1 : 0]; q.moveTo(x, y); q.lineTo(p.x, p.y)
      }
      g.save(); g.lineCap = 'round'; g.strokeStyle = ink.soft; g.lineWidth = 1.1
      near.forEach((q, k) => { g.globalAlpha = [0.14, 0.26, 0.42][k] * f.a; g.stroke(q) })
      if (f.still) { g.restore(); return }
      g.globalCompositeOperation = 'lighter'; g.strokeStyle = ink.text
      for (let k = 0; k < 6; k++) { // a thought crossing from one place to another
        const life = f.t * 0.55 + k / 6, run = life % 1, n = Math.floor(life) * 7 + k, a = BRAIN[Math.floor(rnd(n, 12) * N * 0.8)], b = BRAIN[Math.floor(rnd(n, 13) * N * 0.8)]
        cam(a.x, a.y, a.z); const ax = p.x, ay = p.y
        cam(b.x, b.y, b.z); const bx = p.x, by = p.y
        cam((a.x + b.x) * 0.72, (a.y + b.y) * 0.72 + 0.42, (a.z + b.z) * 0.72); const mx = p.x, my = p.y
        for (let s = 0; s < 14; s++) {
          const u = clamp(run * 1.35 - s * 0.022), v = clamp(u - 0.024)
          if (u <= 0 || u >= 1) continue
          const at = (q: number, m: number, c: number, e: number) => (1 - q) ** 2 * m + 2 * (1 - q) * q * c + q * q * e
          g.globalAlpha = f.a * 0.75 * (1 - s / 14); g.lineWidth = 2.2 * (1 - s / 18)
          g.beginPath(); g.moveTo(at(u, ax, mx, bx), at(u, ay, my, by)); g.lineTo(at(v, ax, mx, bx), at(v, ay, my, by)); g.stroke()
        }
      }
      g.restore()
    },
    over(f) {
      const { g, ink } = f
      const tags = f.notes.slice(-pins.length).reverse().map((text, k) => { const q = pins[k]; cam(q.x, q.y, q.z); return { x: p.x, y: p.y, text, dim: k > 0 } })
      g.save(); g.globalAlpha = f.a; g.fillStyle = ink.text; g.strokeStyle = ink.bg; g.lineWidth = 2
      for (const c of tags) { g.beginPath(); g.arc(c.x, c.y, 3.5, 0, TAU); g.stroke(); g.fill() }
      g.restore()
      chips(f, tags)
    },
  }
}

// ── the field of columns ─────────────────────────────────────────────────────

const COLS = 26, ROWS = 11

function field(): Scene {
  let cam: Cam = () => {}, wide = 1.6, shades: string[][] | null = null
  const topX = new Float32Array(COLS * ROWS), topY = new Float32Array(COLS * ROWS), high = new Float32Array(COLS * ROWS)
  const gx = (c: number) => ((c - (COLS - 1) / 2) / COLS) * 2 * wide, gz = (r: number) => ((r - (ROWS - 1) / 2) / ROWS) * 1.5
  const rgb = (hex: string) => [1, 3, 5].map((k) => parseInt(hex.slice(k, k + 2), 16))
  return {
    before(f) {
      wide = clamp((f.free / 2 / f.R) * 0.72, 0.9, 1.7)
      cam = camera(f.cx, f.cy + f.R * 0.26, f.R * 0.92, 0.36 + 0.1 * Math.sin(f.t * 0.2), 0.6, 5)
      const sweep = ((f.t * 0.42) % 1.5) * COLS // a pass of the sum runs across and the columns jump
      for (let r = 0; r < ROWS; r++) for (let c = 0; c < COLS; c++) {
        const wave = 0.5 + 0.28 * Math.sin(c * 0.42 + f.t * 1.1 + r * 0.3) + 0.22 * Math.sin(r * 0.8 - f.t * 0.9 + c * 0.17), jump = Math.exp(-(((c - sweep) / 1.4) ** 2))
        high[r * COLS + c] = clamp(0.08 + 0.62 * wave * (0.55 + 0.45 * rnd(r * COLS + c, 2)) + 0.36 * jump, 0.05, 1.05)
      }
    },
    aim(i, f, o) {
      const k = i % (COLS * ROWS), rise = (f.t * (0.18 + 0.3 * rnd(i, 3)) + rnd(i, 4)) % 1
      o.x = topX[k] + (rnd(i, 5) - 0.5) * f.R * 0.075 + Math.sin(f.t + i) * rise * 5; o.y = topY[k] - rise * rise * f.R * 0.75 * high[k]
      o.light = (1 - rise) * (0.2 + 0.8 * high[k]); o.ink = high[k] > 0.8 ? 2 : high[k] > 0.45 ? 0 : 1; o.size = 1.3 + high[k]
    },
    under(f) {
      const { g, ink } = f
      if (!shades) { // dark at the foot, teal, then sand at the top; three faces
        const lo = [27, 25, 27], mid = rgb(ink.teal), hi = rgb(ink.sand)
        shades = [1, 0.3, 0.16].map((lit) => Array.from({ length: 33 }, (_, q) => {
          const k = q / 32, c = lo.map((v, n) => (k < 0.5 ? mix(v, mid[n] * 0.8, k * 2) : mix(mid[n] * 0.8, hi[n], k * 2 - 1)))
          return `rgb(${c.map((v) => Math.round(v * lit)).join(' ')})`
        }))
      }
      const hw = (wide / COLS) * 0.76, hd = (0.75 / ROWS) * 0.76
      g.save(); g.globalAlpha = f.a
      for (let r = 0; r < ROWS; r++) for (let c = COLS - 1; c >= 0; c--) { // far to near for this side of the turn
        const k = r * COLS + c, x = gx(c), z = gz(r), y = high[k] * 0.92, q = Math.round(clamp(high[k]) * 32), v: number[] = []
        for (const [a, b, e] of [[-hw, y, -hd], [hw, y, -hd], [hw, y, hd], [-hw, y, hd], [-hw, 0, -hd], [-hw, 0, hd], [hw, 0, hd]]) { cam(x + a, b, z + e); v.push(p.x, p.y) }
        const face = (n: number, ...at: number[]) => { g.fillStyle = shades![n][q]; g.beginPath(); at.forEach((m, j) => (j ? g.lineTo(v[m * 2], v[m * 2 + 1]) : g.moveTo(v[m * 2], v[m * 2 + 1]))); g.fill() }
        face(1, 3, 2, 6, 5); face(2, 0, 3, 5, 4); face(0, 0, 1, 2, 3)
        cam(x, y, z); topX[k] = p.x; topY[k] = p.y
      }
      g.restore()
    },
  }
}

// ── the handwriting ──────────────────────────────────────────────────────────

const SCRIPT_S = 3 // one line
const SHOWN = 5
const HAND = '"Snell Roundhand", "Segoe Script", "Bradley Hand", cursive'

/** Writes this run's own words by hand: the note's lines while it writes one, else what it has done so far. */
function writing(): Scene {
  type Line = { text: string; wide: number; dots: [number, number][] } // dots on the ink, left to right: where its sparks sit
  const cache = new Map<string, Line>()
  let size = 0, at = 0, done = 0, x0 = 0, gap = 0, y0 = 0, tipX = 0, tipY = 0, rows: Line[] = []
  const ink = (text: string): Line => {
    const c = document.createElement('canvas'), g = c.getContext('2d', { willReadFrequently: true })!, font = `700 ${size}px ${HAND}`
    g.font = font
    const wide = Math.ceil(g.measureText(text).width) + 8
    c.width = wide + size; c.height = Math.ceil(size * 2)
    g.font = font; g.textBaseline = 'middle'; g.fillText(text, 0, size)
    const px = g.getImageData(0, 0, c.width, c.height).data, on: [number, number][] = []
    for (let y = 0; y < c.height; y++) for (let x = 0; x < c.width; x++) if (px[(y * c.width + x) * 4 + 3] > 140) on.push([x, y - size])
    const dots = Array.from({ length: 420 }, (_, i) => on[Math.floor(rnd(i, 21) * on.length)] ?? [0, 0] as [number, number]).sort((a, b) => a[0] - b[0])
    return { text, wide, dots }
  }
  const lineOf = (n: number): Line => {
    if (n < SHOWN - 1) return { text: '', wide: 1, dots: [] } // a clean sheet at first
    const text = lines[(n - SHOWN + 1) % Math.max(1, lines.length)] ?? ''
    let l = cache.get(text)
    if (!l) { if (cache.size > 30) cache.clear(); cache.set(text, (l = ink(text))) }
    return l
  }
  let from = -1, lines: string[] = [], set = ''
  const wrap = (f: Frame) => {
    const room = Math.max(160, f.free - 64), key = `${size} ${Math.round(room / 30)} ${f.words.join('\n')}`
    if (key === set) return
    set = key; lines = []
    f.g.save(); f.g.font = `700 ${size}px ${HAND}`
    for (const said of f.words) {
      let line = ''
      for (const word of said.split(/\s+/)) { if (line && f.g.measureText(line + ' ' + word).width > room) { lines.push(line); line = word } else line = line ? line + ' ' + word : word }
      if (line) lines.push(line)
    }
    f.g.restore()
  }
  return {
    before(f) {
      if (from < 0) from = f.t
      const big = Math.round(clamp(f.R * 0.24, 20, 40))
      if (big !== size) { size = big; cache.clear() }
      wrap(f)
      const run = f.still ? SHOWN * 2 - 2 + 0.7 : (f.t - from) / SCRIPT_S + SHOWN - 1
      at = Math.floor(run); done = clamp((run - at) * 1.15)
      rows = Array.from({ length: SHOWN }, (_, r) => lineOf(at - (SHOWN - 1) + r))
      gap = f.R * 0.36
      x0 = Math.max(f.cx - f.free / 2 + 24, f.cx - Math.max(...rows.map((l) => l.wide)) / 2)
      y0 = f.cy + f.R * 0.66 - (SHOWN - 1) * gap + (1 - smooth((run - at) / 0.12)) * gap // the sheet moves up as a new line starts
      const l = rows[SHOWN - 1], x = l.wide * done, near = l.dots.filter((d) => Math.abs(d[0] - x) < size * 0.3)
      const y = near.length ? near.reduce((a, d) => a + d[1], 0) / near.length : 0
      tipX = x0 + x; tipY = mix(tipY || f.cy, y0 + (SHOWN - 1) * gap + y + Math.sin(f.t * 17) * size * 0.16, f.still ? 1 : 0.4)
    },
    aim(i, f, o) {
      const row = i % (SHOWN + 3), l = rows[row], d = l?.dots[Math.floor(rnd(i, 1) * l.dots.length)]
      if (d && (row < SHOWN - 1 || d[0] <= l.wide * done)) {
        const last = row === SHOWN - 1, fresh = last ? clamp(1 - (l.wide * done - d[0]) / (f.R * 0.7)) : 0
        o.x = x0 + d[0]; o.y = y0 + row * gap + d[1]; o.size = last ? 1.6 : 1.2
        o.light = last ? 0.4 + 0.6 * fresh : 0.05 + 0.05 * row; o.ink = fresh > 0.5 ? 2 : 0
      } else if (row === SHOWN || row === SHOWN + 1) { // sparks thrown off the nib
        const age = (f.t * 1.25 + rnd(i, 2)) % 1, a = -Math.PI * (0.1 + 0.8 * rnd(i, 3)), v = f.R * (0.25 + 0.75 * rnd(i, 4)) * rnd(i, 8)
        o.x = tipX + Math.cos(a) * v * age * 0.8; o.y = tipY + Math.sin(a) * v * age * 0.7 + f.R * 0.8 * age * age
        o.light = done < 1 ? (1 - age) ** 1.6 : 0; o.ink = age < 0.3 ? 2 : 0; o.size = 2 * (1 - age * 0.5)
      } else { // what it has gathered streams in from both sides and down to the pen
        const age = (f.t * 0.16 + rnd(i, 5)) % 1, k = 1 - age, side = i % 2 ? 1 : -1, sway = rnd(i, 6) - 0.5
        o.x = tipX + side * k ** 1.5 * f.free * 0.5 + Math.sin(k * 6 + f.t * 0.6) * f.R * 0.12 * k; o.y = tipY - Math.sin(k * 2.2) * f.R * (0.9 + 0.5 * sway) * k
        o.light = 0.5 * Math.sin(age * Math.PI); o.ink = i % 3 ? 1 : 0; o.size = 1.3
      }
    },
    under(f) {
      const { g, ink: c } = f
      g.save(); g.textBaseline = 'middle'; g.font = `700 ${size}px ${HAND}`
      rows.forEach((l, row) => {
        const y = y0 + row * gap
        if (row < SHOWN - 1) { g.globalAlpha = (0.16 + 0.15 * row) * f.a; g.fillStyle = c.soft; g.fillText(l.text, x0, y); return }
        g.beginPath(); g.rect(x0 - 10, y - size * 1.2, l.wide * done + 10, size * 2.4); g.clip()
        g.globalAlpha = f.a; g.fillStyle = c.sand; g.fillText(l.text, x0, y)
      })
      g.restore()
    },
    over(f) { // the quill
      const { g, ink } = f, s = clamp(f.R / 150, 0.75, 1.4)
      g.save(); g.globalAlpha = f.a; g.translate(tipX, tipY); g.rotate(0.5 + 0.05 * Math.sin(f.t * 9)); g.scale(s, s)
      g.fillStyle = ink.text; g.strokeStyle = ink.bg; g.lineWidth = 1
      g.beginPath(); g.moveTo(0, 0); g.lineTo(-2.4, -13); g.quadraticCurveTo(-15, -34, -8, -66); g.quadraticCurveTo(-2, -88, 9, -98); g.quadraticCurveTo(15, -66, 9, -40); g.quadraticCurveTo(6, -24, 2.4, -13); g.closePath(); g.fill(); g.stroke()
      g.strokeStyle = ink.mute; g.beginPath(); g.moveTo(0, -4); g.quadraticCurveTo(-1, -50, 8, -94); g.stroke()
      g.strokeStyle = ink.bg // splits in the vane
      for (const [y, d] of [[-30, -1], [-52, -1], [-44, 1], [-68, 1]] as const) { g.beginPath(); g.moveTo(1, y); g.lineTo(1 + d * 11, y - 9); g.stroke() }
      g.restore()
    },
  }
}

// ── the helpers ──────────────────────────────────────────────────────────────

function team(): Scene {
  let cam: Cam = () => {}, wide = 1.5
  const spots: { x: number; y: number; k: number; on: boolean; done: boolean; name: string }[] = []
  const ring = (n: number) => 0.62 + 0.2 * n
  return {
    before(f) {
      wide = clamp((f.free / 2 / f.R) * 0.7, 1, 1.7)
      cam = camera(f.cx, f.cy, f.R * 1.04, 0.1 * Math.sin(f.t * 0.2), 0.78, 4.5)
      const list = f.helpers.length ? f.helpers : [{ name: 'helper', status: 'working' } as Lane]
      spots.length = 0
      list.forEach((l, i) => {
        const a = (i / list.length) * TAU + f.t * 0.09 + 0.5, r = ring(i % 3)
        cam(Math.cos(a) * r * wide, 0.05 * Math.sin(f.t * 1.2 + i), Math.sin(a) * r)
        spots.push({ x: p.x, y: p.y, k: p.k, on: l.status === 'working', done: l.status === 'done', name: l.name })
      })
    },
    aim(i, f, o) {
      const part = i % 10
      if (part < 2) { // the bot, a small turning globe
        const n = (i / 10 | 0) * 2 + part, y = 1 - (2 * (n + 0.5)) / 840, r = Math.sqrt(1 - y * y), a = n * GOLD + f.t * 0.8, z = Math.sin(a) * r, S = f.R * 0.25 * (1 + 0.04 * Math.sin(f.t * 3))
        o.x = f.cx + Math.cos(a) * r * S; o.y = f.cy + y * S; o.light = 0.15 + 0.85 * ((z + 1) / 2) ** 2; o.ink = z > 0.6 ? 2 : 0; o.size = 1.7
      } else if (part < 5) { // dust along the orbits
        const n = part - 2, a = rnd(i, 1) * TAU + f.t * (0.12 - n * 0.03), r = ring(n) + (rnd(i, 2) - 0.5) * 0.05
        cam(Math.cos(a) * r * wide, (rnd(i, 3) - 0.5) * 0.03, Math.sin(a) * r)
        o.x = p.x; o.y = p.y; o.light = (0.12 + 0.4 * rnd(i, 4)) * clamp(p.k, 0.7, 1.2); o.ink = 1; o.size = 1.3
      } else {
        const s = spots[(i / 10 | 0) % spots.length]
        if (part < 8 || !s.on) { // each helper, a ball that is lit while it works
          const a = i * GOLD + f.t * (s.on ? 1.6 : 0.3), u = rnd(i, 5) * 2 - 1, r = Math.sqrt(1 - u * u), S = f.R * (s.on ? 0.1 : 0.05) * s.k
          o.x = s.x + Math.cos(a) * r * S; o.y = s.y + u * S; o.light = (s.on ? 0.95 : s.done ? 0.6 : 0.16) * (0.3 + 0.7 * (Math.sin(a) * r + 1) / 2); o.ink = s.on ? 0 : 1; o.size = 1.6
        } else { // questions going out, answers coming back
          const back = part === 9, run = (f.t * 0.55 + Math.floor(rnd(i, 6) * 3) / 3 + rnd(i, 7) * 0.13) % 1, u = smooth(back ? 1 - run : run), v = 1 - u, my = (f.cy + s.y) / 2 + (back ? 1 : -1) * f.R * 0.3
          o.x = v * v * f.cx + 2 * v * u * ((f.cx + s.x) / 2) + u * u * s.x; o.y = v * v * f.cy + 2 * v * u * my + u * u * s.y
          o.light = 0.95 * Math.sin(run * Math.PI); o.ink = back ? 1 : 2; o.size = 1.9
        }
      }
    },
    under(f) {
      const { g, ink } = f
      g.save(); g.lineWidth = 1; g.strokeStyle = ink.mute
      for (let n = 0; n < 3; n++) {
        g.beginPath()
        for (let k = 0; k <= 72; k++) { const a = (k / 72) * TAU; cam(Math.cos(a) * ring(n) * wide, 0, Math.sin(a) * ring(n)); if (k) g.lineTo(p.x, p.y); else g.moveTo(p.x, p.y) }
        g.globalAlpha = 0.24 * f.a; g.stroke()
      }
      for (const s of spots) if (s.on) for (const d of [-1, 1]) { g.globalAlpha = 0.3 * f.a; g.beginPath(); g.moveTo(f.cx, f.cy); g.quadraticCurveTo((f.cx + s.x) / 2, (f.cy + s.y) / 2 + d * f.R * 0.3, s.x, s.y); g.stroke() }
      g.restore()
    },
    over(f) { if (f.helpers.length) chips(f, [...spots].sort((a, b) => Number(b.on) - Number(a.on)).map((s) => ({ x: s.x, y: s.y, text: s.name, now: s.on, dim: !s.done, gap: f.R * (s.on ? 0.15 : 0.1) }))) },
  }
}

// ── which picture for which work ─────────────────────────────────────────────

export type Picture = 'web' | 'page' | 'book' | 'brain' | 'field' | 'writing' | 'team'
export const PICTURE: Record<StepKind, Picture> = {
  crawl: 'web', search: 'web', read: 'book', scan: 'brain', think: 'brain', plan: 'brain', compute: 'field', tool: 'field', write: 'writing', say: 'writing', delegate: 'team',
}
export const MAKE: Record<Picture, () => Scene> = { web, page, book, brain, field, writing, team }
