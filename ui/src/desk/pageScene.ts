// The page crawler: the text a bot is reading, with the web's spider racing down it and a camera that rides along. It skims
// from the top to the bottom, brakes at a figure, a name or a line the backend marked, zooms in while it catches the word in
// red, pulls out and runs on (Rassam, 2026-12-24: the first version was "like a stale page"). The page is an endless roll of
// this run's own text (live.ts pageText); it goes for the coin or stock of the question first (live.ts askedFor).
import type { PageText } from './live'
import { clamp, mix, rnd, smooth, spiderBody, TAU, type Frame, type Scene } from './scenes'

const SANS = '-apple-system, BlinkMacSystemFont, "Segoe UI", system-ui, sans-serif', MONO = 'ui-monospace, "SF Mono", Menlo, Consolas, monospace'
const BODY = `13px ${SANS}`, ROW = 23, MIN_ROWS = 64, MAX_ROWS = 160
const FADE_S = 2.6 // how long a word keeps its light after the last foot left it
const ABOVE = 30 // it stops this far over the word it catches, so the word stays in sight
const TOP_SPEED = 2300 // of the page under the spider, px a second
const LEGS = Array.from({ length: 8 }, (_, k) => ({ side: k < 4 ? -1 : 1, n: k % 4, at: (k < 4 ? -1 : 1) * [0.4, 1.02, 1.8, 2.55][k % 4], len: [88, 68, 70, 94][k % 4] }))

interface Word { text: string; x: number; y: number; w: number; key: boolean; asked: boolean; lit: number; caught: number }
interface At { i: number; n: number } // word i on the n-th turn of the roll

export function page(): Scene {
  let from: PageText | null = null, col = 0, size = 1, turn = 1, midY = 0
  let words: Word[] = [], rows: { text: string; y: number }[] = [], seen: At[] = [], keys: number[] = []
  let goal: At | null = null, hold = 0, near = false, hops = 0, stops = 0
  const bug = { x: 0, y: 0, vx: 0, vy: 0, head: 1.4 }
  const cam = { x: 0, y: 0, z: 1, tilt: 0, vy: 0 }
  const feet = LEGS.map(() => ({ x: 0, y: 0, fx: 0, fy: 0, go: 1, on: null as At | null }))
  const yOf = (a: At) => words[a.i].y + a.n * turn, midOf = (a: At) => words[a.i].x + words[a.i].w / 2

  function lay(g: CanvasRenderingContext2D, p: PageText) {
    const asked = new Set(p.asked), marks = new Set(p.marks.flatMap((m) => m.toLowerCase().split(/\s+/)))
    words = []; rows = []; seen = [] // `seen` points into `words`: left over from a longer page it crashed the picture
    g.save(); g.font = BODY
    let y = 0
    for (let copy = 0; rows.length < MIN_ROWS && (copy === 0 || rows.length); copy++) { // a short page goes round until there is something to race down
      for (const line of p.lines) {
        if (rows.length >= MAX_ROWS) break
        let text = ''
        const close = () => { if (text) { rows.push({ text, y }); y += ROW; text = '' } }
        for (const t of line.split(/\s+/).filter(Boolean)) {
          if (text && g.measureText(`${text} ${t}`).width > col) close()
          const x = text ? g.measureText(text + ' ').width : 0, bare = t.replace(/^[^\p{L}\p{N}$]+|[^\p{L}\p{N}%]+$/gu, '')
          const own = bare.toLowerCase().split(/[^\p{L}\p{N}]+/u).some((b) => asked.has(b) || asked.has(b.replace(/(usdt|usdc|usd)$/, '')))
          words.push({ text: t, x, y, w: g.measureText(t).width, asked: own, key: own || marks.has(bare.toLowerCase()) || /\d/.test(bare) || /^\p{Lu}.{5,}/u.test(bare), lit: -99, caught: -99 })
          text = text ? `${text} ${t}` : t
        }
        close()
        y += 10
      }
      y += 26
    }
    g.restore()
    turn = Math.max(y, 1); keys = words.map((_, i) => i).filter((i) => words[i].key)
    if (!keys.length) keys = words.map((_, i) => i)
    goal = null; hold = 0; near = false; hops = 0; stops = 0
    Object.assign(bug, { x: col * 0.45, y: -40, vx: 0, vy: 0, head: 1.4 })
    Object.assign(cam, { x: col / 2, y: 60, z: 0.92, tilt: 0, vy: 0 })
    feet.forEach((q, k) => plant(q, k, 0, true))
  }

  /** The key word nearest to `y` on the roll, preferring the other side of the page. The coin or stock of the question wins from
   * well over a screen away, unless it was caught a moment ago: then a figure or a name gets its turn. */
  function keyNear(y: number, t: number): At {
    let best: At = { i: keys[0], n: 0 }, least = Infinity
    for (const i of keys) {
      const n = Math.round((y - words[i].y) / turn), off = Math.abs(words[i].y + n * turn - y) + 70 * (1 - Math.min(1, Math.abs(words[i].x + words[i].w / 2 - bug.x) / (col * 0.5))) + rnd(i, stops + 20) * 40 - (words[i].asked && t - words[i].caught > 9 ? ROW * 16 : 0)
      if (off < least) { least = off; best = { i, n } }
    }
    return best
  }
  /** First the whole page, top to bottom. Then a long run, sometimes a short hop to a word close by, and now and then back up. */
  function next(t: number): At {
    stops++
    if (stops === 1) return keyNear(Math.max(ROW * 14, turn * 0.92), t)
    if (hops > 0) { hops--; return keyNear(bug.y + ROW * 2.6, t) }
    const r = rnd(stops, 31)
    if (r > 0.6) hops = 1
    return keyNear(bug.y + (rnd(stops, 32) < 0.2 ? -ROW * (12 + 8 * r) : ROW * (20 + 26 * r)), t)
  }

  function want(k: number) {
    const l = LEGS[k], x = bug.x + Math.cos(bug.head + l.at) * l.len * size, y = bug.y + Math.sin(bug.head + l.at) * l.len * size + bug.vy * 0.03 // it reaches ahead when it runs
    let on: At | null = null, least = 34
    for (const a of seen) {
      const w = words[a.i], d = Math.hypot(clamp(x, w.x, w.x + w.w) - x, yOf(a) - y)
      if (d < least) { least = d; on = a }
    }
    return on ? { x: clamp(x, words[on.i].x + 3, words[on.i].x + words[on.i].w - 3), y: yOf(on), on } : { x, y, on }
  }
  function plant(q: (typeof feet)[number], k: number, t: number, now = false) {
    const p = want(k)
    q.fx = now ? p.x : q.x; q.fy = now ? p.y : q.y; q.x = p.x; q.y = p.y; q.on = p.on; q.go = now ? 1 : 0
    if (now && p.on && t) words[p.on.i].lit = t
  }

  function run(f: Frame) {
    goal ??= next(f.t)
    const gy = yOf(goal) - ABOVE * size, gx = midOf(goal), dy = gy - bug.y, dx = gx - bug.x, far = Math.hypot(dx, dy)
    if (far < 7 || hold > 0) {
      if (!hold) words[goal.i].caught = f.t
      hold += f.dt
      bug.vx *= 0.7; bug.vy *= 0.7
      if (hold > (hops ? 0.45 : 0.75)) { goal = next(f.t); hold = 0 }
    } else {
      const top = TOP_SPEED * (hops || Math.abs(dy) < ROW * 5 ? 0.3 : 1), v = clamp(far * 5.5, 70, top), sway = Math.sin(f.t * 5.2) * col * 0.22 * smooth((Math.abs(dy) - 120) / 400)
      const tx = dx + sway, l = Math.hypot(tx, dy) || 1, k = 1 - Math.exp(-f.dt * 7)
      bug.vx += ((tx / l) * v - bug.vx) * k; bug.vy += ((dy / l) * v - bug.vy) * k
    }
    bug.x += bug.vx * f.dt; bug.y += bug.vy * f.dt
    const fast = Math.hypot(bug.vx, bug.vy)
    if (fast > 20) { const a = Math.atan2(bug.vy, bug.vx) - bug.head; bug.head += Math.atan2(Math.sin(a), Math.cos(a)) * (1 - Math.exp(-f.dt * 7)) }
    near = hold > 0 || far < 130
    const legTime = mix(0.13, 0.045, clamp(fast / 900)) // the faster it runs, the quicker each step
    feet.forEach((q, k) => {
      if (q.go < 1) q.go = Math.min(1, q.go + f.dt / legTime)
      if (q.go >= 1 && q.on) words[q.on.i].lit = f.t
      const l = LEGS[k], reach = l.len * size, off = Math.hypot(bug.x + Math.cos(bug.head + l.at) * reach - q.x, bug.y + Math.sin(bug.head + l.at) * reach - q.y)
      const busy = feet[(k + 4) % 8].go < 1 || (k % 4 > 0 && feet[k - 1].go < 1)
      if (off > reach * 1.5 || (q.go >= 1 && off > reach * 0.55 && (!busy || off > reach * 1.05))) plant(q, k, f.t)
    })
    // the camera: wide while it runs, close and a little tilted on a catch
    const z = near ? (hops ? 1.7 : 2.15) + Math.min(0.25, hold * 0.22) : mix(1.25, 0.88, clamp(fast / 1000)), ease = (r: number) => 1 - Math.exp(-f.dt * r), was = cam.y
    cam.z += (z - cam.z) * ease(near ? 5.5 : 4)
    cam.tilt += ((near ? (rnd(stops, 41) - 0.5) * 0.13 : clamp(bug.vx / 9000, -0.03, 0.03)) - cam.tilt) * ease(4)
    cam.x += (mix(col / 2, near ? gx : bug.x, clamp((cam.z - 0.95) / 0.9)) - cam.x) * ease(6)
    cam.y += (bug.y + (near ? ABOVE * 0.7 * size : 0) + clamp(bug.vy * 0.05, -70, 70) - cam.y) * ease(11)
    cam.vy = f.dt ? (cam.y - was) / f.dt : 0
  }

  const toX = (x: number, y: number, cx: number) => cx + ((x - cam.x) * Math.cos(cam.tilt) - (y - cam.y) * Math.sin(cam.tilt)) * cam.z
  const toY = (x: number, y: number) => midY + ((x - cam.x) * Math.sin(cam.tilt) + (y - cam.y) * Math.cos(cam.tilt)) * cam.z
  const edge = (y: number, h: number) => clamp((y - 30) / 30) * clamp((h - y - 4) / 40) // rows fade out at the top and the bottom

  function legs(f: Frame) {
    const { g, ink } = f, s = size, bx = bug.x, by = bug.y
    g.lineCap = 'round'; g.lineJoin = 'round'
    const drawn = feet.map((q, k) => {
      const l = LEGS[k], e = smooth(q.go), out = bug.head + l.at
      let x = mix(q.fx, q.x, e), y = mix(q.fy, q.y, e) - Math.sin(e * Math.PI) * (q.go < 1 ? 9 : 0) * s
      const ax = bx + Math.cos(bug.head) * (4 - l.n * 2) * s + Math.cos(out) * 4 * s, ay = by + Math.sin(bug.head) * (4 - l.n * 2) * s + Math.sin(out) * 4 * s
      const bone = l.len * s * 0.62, long = Math.hypot(x - ax, y - ay) || 1, most = bone * 1.96
      if (long > most) { x = ax + ((x - ax) / long) * most; y = ay + ((y - ay) / long) * most } // a leg is as long as it is
      const d = Math.min(long, most), up = Math.sqrt(Math.max(36, bone * bone - (d * d) / 4)), bend = (l.n < 2 ? 1 : -1) * l.side
      return { ax, ay, x, y, kx: mix(ax, x, 0.48) + ((y - ay) / d) * up * bend, ky: mix(ay, y, 0.48) - ((x - ax) / d) * up * bend, held: !!q.on && q.go >= 1 }
    })
    const line = (width: number, color: string, part: (q: (typeof drawn)[number]) => void) => { g.lineWidth = width * s; g.strokeStyle = color; g.beginPath(); drawn.forEach(part); g.stroke() }
    line(5, ink.bg, (q) => { g.moveTo(q.ax, q.ay); g.lineTo(q.kx, q.ky); g.lineTo(q.x, q.y) })
    line(2.2, ink.text, (q) => { g.moveTo(q.ax, q.ay); g.lineTo(q.kx, q.ky) })
    line(1.3, ink.soft, (q) => { g.moveTo(q.kx, q.ky); g.lineTo(q.x, q.y) })
    for (const q of drawn) {
      g.fillStyle = ink.sand; g.beginPath(); g.arc(q.kx, q.ky, 2.3 * s, 0, TAU); g.fill()
      g.fillStyle = q.held ? ink.teal : ink.soft; g.beginPath(); g.arc(q.x, q.y, (q.held ? 2.6 : 1.8) * s, 0, TAU); g.fill()
    }
  }

  /** Every row between two heights of the roll. */
  function each(top: number, bottom: number, draw: (text: string, y: number) => void) {
    for (let n = Math.floor(top / turn); n <= Math.floor(bottom / turn); n++) for (const q of rows) { const y = q.y + n * turn; if (y > top && y < bottom) draw(q.text, y) }
  }

  return {
    before(f) {
      const c = Math.max(200, Math.min(600, Math.floor((f.free - 56) / 40) * 40))
      size = clamp(f.h / 330, 0.72, 1.1)
      midY = f.h * 0.52
      if (f.page && (from?.site !== f.page.site || from.lines[0] !== f.page.lines[0] || from.lines.length !== f.page.lines.length || c !== col)) { from = f.page; col = c; lay(f.g, from) }
      if (!words.length) return
      if (f.still && keys.length) { // one settled frame: close on the first word worth catching
        goal = { i: keys.find((i) => words[i].asked) ?? keys[Math.min(keys.length - 1, 3)], n: 0 }
        words[goal.i].caught = f.t
        bug.x = midOf(goal); bug.y = yOf(goal) - ABOVE * size
        Object.assign(cam, { x: mix(col / 2, bug.x, 0.6), y: bug.y, z: 1.35, tilt: 0, vy: 0 })
      }
      const half = f.h / cam.z / 2 + 60
      seen = []
      for (let n = Math.floor((cam.y - half) / turn); n <= Math.floor((cam.y + half) / turn); n++) for (let i = 0; i < words.length; i++) { const y = words[i].y + n * turn; if (y > cam.y - half && y < cam.y + half) seen.push({ i, n }) }
      if (f.still) feet.forEach((q, k) => plant(q, k, f.t, true)); else run(f)
    },
    aim(i, f, o) { // sparks spell the page while it opens, rest under the words, rise from the ones just read and trail behind when the page races
      const a = seen[i % Math.max(1, seen.length)]
      if (!a) { o.x = f.cx; o.y = f.cy; o.light = 0; return }
      const w = words[a.i], age = f.t - Math.max(w.lit, w.caught), long = w.key ? FADE_S : 1, glow = age < long ? 1 - age / long : 0, rush = clamp(Math.abs(cam.vy) / 1400)
      const x = w.x + rnd(i, 2) * w.w, y = yOf(a) + (rnd(i, 3) - 0.5) * 9 - (glow && !f.still ? (1 - glow) * 26 * rnd(i, 4) : 0)
      o.x = toX(x, y, f.cx); o.y = toY(x, y)
      o.light = Math.max(glow * 0.6, mix(0.6, 0.05, f.a), rush * 0.42 * rnd(i, 5)) * edge(o.y, f.h)
      o.ink = i % 5 === 0 ? 2 : i % 2 ? 0 : 1
      o.size = (glow ? 1.6 : 1.2) * (0.6 + 0.4 * cam.z)
    },
    under(f) { // the same page far closer and out of focus, so the sides are not empty and the speed shows
      const { g, ink } = f
      g.save()
      g.beginPath(); g.rect(f.cx - f.free / 2, 0, f.free, f.h); g.clip()
      g.translate(f.cx, midY); g.scale(3.1, 3.1); g.translate(-col / 2, 0)
      g.font = BODY; g.textBaseline = 'middle'; g.fillStyle = ink.text; g.globalAlpha = f.a * 0.045
      const y0 = cam.y * 0.62
      each(y0 - f.h / 5.6, y0 + f.h / 5.6, (text, y) => g.fillText(text, 0, y - y0))
      g.restore()
    },
    over(f) {
      const { g, ink } = f, half = f.h / cam.z / 2 + 40, blur = clamp((Math.abs(cam.vy) * cam.z - 420) / 1500)
      g.save()
      g.beginPath(); g.rect(f.cx - f.free / 2, 0, f.free, f.h); g.clip()
      g.save()
      g.translate(f.cx, midY); g.rotate(cam.tilt); g.scale(cam.z, cam.z); g.translate(-cam.x, -cam.y)
      g.textBaseline = 'middle'; g.font = BODY
      g.strokeStyle = ink.line; g.lineWidth = 1 / cam.z; g.globalAlpha = f.a * 0.8 // the sheet
      g.beginPath(); g.moveTo(-20, cam.y - half * 1.3); g.lineTo(-20, cam.y + half * 1.3); g.moveTo(col + 20, cam.y - half * 1.3); g.lineTo(col + 20, cam.y + half * 1.3); g.stroke()
      g.fillStyle = ink.soft
      const echoes = blur > 0.02 ? 4 : 0, stretch = cam.vy * 0.018 // racing rows smear along the way they came
      each(cam.y - half, cam.y + half, (text, y) => {
        const sy = toY(col / 2, y), a = f.a * edge(sy, f.h) * mix(0.35 + 0.55 * (1 - smooth(Math.abs(y - bug.y) / (half * 1.1))), 0.6, blur)
        for (let e = echoes; e > 0; e--) { g.globalAlpha = a * blur * 0.2; g.fillText(text, 0, y + (stretch * e) / echoes) }
        g.globalAlpha = a * (1 - 0.62 * blur); g.fillText(text, 0, y)
      })
      // what the question is about stands out on the page before it is caught
      for (const a of seen) {
        const w = words[a.i], y = yOf(a)
        if (!w.asked) continue
        g.globalAlpha = f.a * edge(toY(w.x, y), f.h) * (1 - 0.4 * blur)
        g.fillStyle = ink.text; g.fillText(w.text, w.x, y); g.fillStyle = ink.brand; g.fillRect(w.x, y + 8, w.w, 1.5)
      }
      // what the feet hold: a teal box, a sand underline, or the word itself grown in the machine's type
      const late = seen.filter((a) => f.t - words[a.i].caught < FADE_S && Math.abs(yOf(a) - bug.y) < turn / 2), caught = new Set(late.map((a) => a.i))
      for (const a of seen) {
        const w = words[a.i], y = yOf(a), k = (1 - smooth((f.t - w.lit) / (w.key ? FADE_S : 0.9))) * (1 - 0.5 * blur), l = f.a * k * edge(toY(w.x, y), f.h)
        if (l < 0.02 || caught.has(a.i)) continue
        const how = w.key ? (rnd(a.i, 9) < 0.45 ? 2 : 0) : 1
        g.globalAlpha = l
        if (how === 2) {
          const big = 13 + 7 * smooth(k * 1.4)
          g.font = `600 ${big}px ${MONO}`
          const wide = g.measureText(w.text).width, at = clamp(w.x + w.w / 2 - wide / 2, -14, Math.max(-14, col + 14 - wide))
          g.fillStyle = ink.bg; g.fillRect(at - 4, y - big * 0.62, wide + 8, big * 1.24)
          g.fillStyle = ink.text; g.fillText(w.text, at, y); g.font = BODY
        } else {
          g.fillStyle = how ? ink.sand : ink.teal; g.fillText(w.text, w.x, y)
          if (how) g.fillRect(w.x, y + 8, w.w, 1); else { g.strokeStyle = ink.teal; g.lineWidth = 1; g.strokeRect(w.x - 4, y - 9, w.w + 8, 18) }
        }
      }
      // what it caught: red, torn a little loose, on a thread that follows it
      for (const a of late) {
        const w = words[a.i], age = f.t - w.caught, k = 1 - smooth(age / FADE_S), y = yOf(a), cx = midOf(a), lead = Math.hypot(bug.x - cx, bug.y - y)
        const pull = f.still ? 0 : Math.min(34, lead * 0.14) * k, dir = Math.atan2(bug.y - y, bug.x - cx), px = cx + Math.cos(dir) * pull, py = y + Math.sin(dir) * pull
        g.globalAlpha = f.a * k
        g.strokeStyle = ink.sand; g.lineWidth = 1
        g.beginPath(); g.moveTo(px, py); g.quadraticCurveTo((px + bug.x) / 2, (py + bug.y) / 2 + 16 * k, bug.x, bug.y); g.stroke()
        g.save(); g.translate(px, py); g.rotate((rnd(a.i, 13) - 0.5) * 0.5 * smooth(age / 0.9))
        g.font = `600 14px ${MONO}`
        const wide = g.measureText(w.text).width + 14, open = f.still ? 1 : smooth(age / 0.22)
        g.fillStyle = ink.brand; g.fillRect(-wide / 2, -11, wide * open, 22)
        g.fillStyle = ink.bg; g.beginPath(); g.rect(-wide / 2, -11, wide * open, 22); g.clip(); g.fillText(w.text, 7 - wide / 2, 0.5)
        g.restore()
      }
      g.globalAlpha = f.a
      legs(f)
      spiderBody(g, ink, bug.x, bug.y, bug.head, size * 1.05)
      g.restore()

      // on the glass, not on the page: whose page it is, and how far down the roll it is
      const l = Math.round(f.cx - f.free / 2), r = Math.round(f.cx + f.free / 2), at = (((cam.y % turn) + turn) % turn) / turn, tall = Math.max(24, (f.h - 40) * Math.min(0.5, f.h / turn))
      g.globalAlpha = f.a
      g.fillStyle = ink.bg; g.fillRect(l, 0, r - l, 27)
      g.strokeStyle = ink.line; g.lineWidth = 1; g.beginPath(); g.moveTo(l, 27.5); g.lineTo(r, 27.5); g.stroke()
      g.fillStyle = ink.brand; g.fillRect(l + 12, 10, 7, 7)
      g.textBaseline = 'middle'; g.font = `600 12px ${SANS}`; g.fillStyle = ink.text; g.fillText(from?.site ?? '', l + 28, 14.5, f.free - 48)
      g.fillStyle = ink.line; g.fillRect(r - 9, 34 + (f.h - 40 - tall) * at, 4, tall)
      g.restore()
    },
  }
}
