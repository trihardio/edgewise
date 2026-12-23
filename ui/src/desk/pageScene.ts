// The page crawler: the text a bot is reading, with the web's spider walking down it. Its feet hold on to words and light
// them, and the word it goes for (a figure, a name, a line the backend marked) is caught in red and pulled by a thread.
// The text is this run's own (live.ts pageText); which words it picks is decoration.
import type { PageText } from './live'
import { clamp, mix, rnd, smooth, spiderBody, TAU, type Frame, type Scene } from './scenes'

const SANS = '-apple-system, BlinkMacSystemFont, "Segoe UI", system-ui, sans-serif', MONO = 'ui-monospace, "SF Mono", Menlo, Consolas, monospace'
const BODY = `13px ${SANS}`, ROW = 23, TOP = 48, MAX_ROWS = 90
const FADE_S = 3.4 // how long a word keeps its light after the last foot left it
const LEGS = Array.from({ length: 8 }, (_, k) => ({ side: k < 4 ? -1 : 1, n: k % 4, at: (k < 4 ? -1 : 1) * [0.4, 1.02, 1.8, 2.55][k % 4], len: [88, 68, 70, 94][k % 4] }))

interface Word { text: string; x: number; y: number; w: number; row: number; key: boolean; lit: number; caught: number }
interface Row { text: string; y: number }

export function page(): Scene {
  let from: PageText | null = null, col = 0, left = 0, size = 1, scroll = 0, goal = -1, wait = 0
  let words: Word[] = [], rows: Row[] = [], seen: number[] = []
  const bug = { x: 0, y: 0, head: 1 }
  const feet = LEGS.map(() => ({ x: 0, y: 0, fx: 0, fy: 0, go: 1, on: -1 }))

  function lay(g: CanvasRenderingContext2D, p: PageText) {
    const marks = new Set(p.marks.flatMap((m) => m.toLowerCase().split(/\s+/)))
    words = []; rows = []
    g.save(); g.font = BODY
    let y = TOP
    for (const line of p.lines) {
      if (rows.length >= MAX_ROWS) break
      let text = ''
      const close = () => { if (text) { rows.push({ text, y }); y += ROW; text = '' } }
      for (const t of line.split(/\s+/).filter(Boolean)) {
        if (text && g.measureText(`${text} ${t}`).width > col) close()
        const x = text ? g.measureText(text + ' ').width : 0, bare = t.replace(/^[^\p{L}\p{N}$]+|[^\p{L}\p{N}%]+$/gu, '')
        words.push({ text: t, x, y, w: g.measureText(t).width, row: rows.length, key: marks.has(bare.toLowerCase()) || /\d/.test(bare) || /^\p{Lu}.{5,}/u.test(bare), lit: -99, caught: -99 })
        text = text ? `${text} ${t}` : t
      }
      close()
      y += 9
    }
    g.restore()
    goal = -1; wait = 0; scroll = 0
    bug.x = col * 0.3; bug.y = TOP - 30; bug.head = 1.2
    feet.forEach((q, k) => plant(q, k, 0, true))
  }

  /** Where a foot wants to be, and the word nearest to it. */
  function want(k: number) {
    const l = LEGS[k], x = bug.x + Math.cos(bug.head + l.at) * l.len * size, y = bug.y + Math.sin(bug.head + l.at) * l.len * size
    let best = -1, near = 34
    for (const i of seen) {
      const w = words[i], d = Math.hypot(clamp(x, w.x, w.x + w.w) - x, w.y - y)
      if (d < near) { near = d; best = i }
    }
    return best < 0 ? { x, y, on: -1 } : { x: clamp(x, words[best].x + 3, words[best].x + words[best].w - 3), y: words[best].y, on: best }
  }
  function plant(q: (typeof feet)[number], k: number, t: number, now = false) {
    const p = want(k)
    q.fx = now ? p.x : q.x; q.fy = now ? p.y : q.y; q.x = p.x; q.y = p.y; q.on = p.on; q.go = now ? 1 : 0
    if (now && p.on >= 0 && t) words[p.on].lit = t
  }

  /** The next word to go for: further down, on the other side when there is one, a figure or a name before anything else. */
  function next() {
    const at = words[goal]?.y ?? TOP - ROW, ahead = words.map((_, i) => i).filter((i) => words[i].y > at + 4 && words[i].y < at + ROW * 3.6)
    if (!ahead.length) return goal < 0 ? 0 : words.findIndex((w) => w.key) // the end of the page: from the top again
    const worth = (i: number) => (words[i].key ? 2 : 0) + Math.min(1, Math.abs(words[i].x + words[i].w / 2 - bug.x) / (col * 0.5)) + rnd(i, 21) * 0.6
    return ahead.reduce((a, b) => (worth(b) > worth(a) ? b : a))
  }

  function walk(f: Frame) {
    if (goal < 0) goal = next()
    const w = words[goal]
    if (!w) return
    const dx = w.x + w.w / 2 - bug.x, dy = w.y - 4 - bug.y, far = Math.hypot(dx, dy)
    if (far > 5) {
      const pace = (120 + far * 0.55) * size * clamp(0.55 + 0.8 * Math.sin(f.t * 3.1) + 0.45 * Math.sin(f.t * 7.3), 0.08, 1.4) // it scuttles and stops
      const go = Math.min(far, pace * f.dt)
      bug.x += (dx / far) * go; bug.y += (dy / far) * go
      bug.head += Math.atan2(Math.sin(Math.atan2(dy, dx) - bug.head), Math.cos(Math.atan2(dy, dx) - bug.head)) * Math.min(1, f.dt * 5)
    } else {
      if (!wait) w.caught = f.t
      wait += f.dt
      if (wait > 0.75) { goal = next(); wait = 0 }
    }
    feet.forEach((q, k) => {
      if (q.go < 1) { q.go = Math.min(1, q.go + f.dt / 0.14); return }
      if (q.on >= 0) words[q.on].lit = f.t
      const l = LEGS[k], reach = l.len * size, x = bug.x + Math.cos(bug.head + l.at) * reach, y = bug.y + Math.sin(bug.head + l.at) * reach
      const busy = feet[(k + 4) % 8].go < 1 || (k % 4 > 0 && feet[k - 1].go < 1), off = Math.hypot(x - q.x, y - q.y)
      if (off > reach * 0.55 && (!busy || off > reach * 1.1)) plant(q, k, f.t)
    })
  }

  const edge = (y: number, h: number) => clamp((y - 34) / 26) * clamp((h - y - 6) / 44) // rows fade out at the top and the bottom
  const near = (y: number, f: Frame) => 0.3 + 0.7 * (1 - smooth(Math.abs(y - (bug.y - scroll)) / (f.h * 0.6))) // the light is where it reads

  function legs(f: Frame) {
    const { g, ink } = f, s = size, bx = left + bug.x, by = bug.y - scroll
    g.lineCap = 'round'; g.lineJoin = 'round'
    const drawn = feet.map((q, k) => {
      const l = LEGS[k], e = smooth(q.go), x = left + mix(q.fx, q.x, e), y = mix(q.fy, q.y, e) - scroll - Math.sin(e * Math.PI) * (q.go < 1 ? 9 : 0) * s
      const out = bug.head + l.at, ax = bx + Math.cos(bug.head) * (4 - l.n * 2) * s + Math.cos(out) * 4 * s, ay = by + Math.sin(bug.head) * (4 - l.n * 2) * s + Math.sin(out) * 4 * s
      const d = Math.hypot(x - ax, y - ay) || 1, bone = l.len * s * 0.62, up = Math.sqrt(Math.max(36, bone * bone - (d * d) / 4)), bend = (l.n < 2 ? 1 : -1) * l.side
      return { ax, ay, x, y, kx: mix(ax, x, 0.48) + ((y - ay) / d) * up * bend, ky: mix(ay, y, 0.48) - ((x - ax) / d) * up * bend, held: q.on >= 0 && q.go >= 1 }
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

  return {
    before(f) {
      const c = Math.max(200, Math.min(680, Math.floor((f.free - 56) / 40) * 40))
      size = clamp(f.h / 330, 0.72, 1.2)
      if (f.page && (from?.site !== f.page.site || from.lines[0] !== f.page.lines[0] || from.lines.length !== f.page.lines.length || c !== col)) { from = f.page; col = c; lay(f.g, from) }
      left = f.cx - col / 2
      const end = Math.max(0, (rows[rows.length - 1]?.y ?? 0) - f.h + 60)
      if (f.still) { // one settled frame: it stands on the first words worth catching
        goal = Math.max(0, words.findIndex((w) => w.key && w.y > f.h * 0.4))
        const w = words[goal]
        if (w) { bug.x = w.x + w.w / 2; bug.y = w.y - 4; w.caught = f.t }
      }
      const to = clamp(bug.y - f.h * 0.52, 0, end)
      scroll = f.still ? to : scroll + (to - scroll) * (1 - Math.exp(-f.dt * 2.2))
      seen = []
      for (let i = 0; i < words.length; i++) if (words[i].y - scroll > 20 && words[i].y - scroll < f.h + 10) seen.push(i)
      if (f.still) feet.forEach((q, k) => plant(q, k, f.t, true)); else walk(f)
    },
    aim(i, f, o) { // sparks spell the page while it opens, then rest under the words and rise from the ones just read
      const w = words[seen[i % Math.max(1, seen.length)]]
      if (!w) { o.x = f.cx; o.y = f.cy; o.light = 0; return }
      const age = f.t - Math.max(w.lit, w.caught), long = w.key ? FADE_S : 1.3, glow = age < long ? 1 - age / long : 0, y = w.y - scroll, u = rnd(i, 2)
      o.x = left + w.x + u * w.w + (glow ? Math.sin(f.t * 1.7 + i) * 3 * (1 - glow) : 0)
      o.y = y + (rnd(i, 3) - 0.5) * 9 - (glow && !f.still ? (1 - glow) * 26 * rnd(i, 4) : 0)
      o.light = (glow ? 0.65 * glow : mix(0.6, 0.05, f.a) * near(y, f)) * edge(y, f.h)
      o.ink = i % 5 === 0 ? 2 : i % 2 ? 0 : 1
      o.size = glow ? 1.6 : 1.2
    },
    over(f) {
      const { g, ink } = f
      g.save()
      g.textBaseline = 'middle'; g.font = BODY
      g.strokeStyle = ink.line; g.lineWidth = 1; g.globalAlpha = f.a * 0.8 // the sheet
      const l = Math.round(left - 20) + 0.5, r = Math.round(left + col + 20) + 0.5
      g.beginPath(); g.moveTo(l, 0); g.lineTo(l, f.h); g.moveTo(r, 0); g.lineTo(r, f.h); g.stroke()
      g.fillStyle = ink.soft
      for (const q of rows) {
        const y = q.y - scroll
        if (y < 20 || y > f.h) continue
        g.globalAlpha = f.a * near(y, f) * edge(y, f.h) * 0.85
        g.fillText(q.text, left, y)
      }
      // what the feet hold: a teal box, a sand underline, or the word itself grown in the machine's type
      const late = seen.filter((i) => f.t - words[i].caught < FADE_S)
      for (const i of seen) {
        const w = words[i], k = 1 - smooth((f.t - w.lit) / (w.key ? FADE_S : 1.3)), y = w.y - scroll, a = f.a * k * edge(y, f.h), x = left + w.x
        if (a < 0.02 || late.includes(i)) continue
        const how = w.key ? (rnd(i, 9) < 0.45 ? 2 : 0) : 1
        g.globalAlpha = a
        if (how === 2) {
          const big = 13 + 8 * smooth(k * 1.4)
          g.font = `600 ${big}px ${MONO}`
          const wide = g.measureText(w.text).width, at = clamp(x + w.w / 2 - wide / 2, left - 14, left + col + 14 - wide)
          g.fillStyle = ink.bg; g.fillRect(at - 4, y - big * 0.62, wide + 8, big * 1.24)
          g.fillStyle = ink.text; g.fillText(w.text, at, y); g.font = BODY
        } else {
          g.fillStyle = how ? ink.sand : ink.teal; g.fillText(w.text, x, y)
          if (how) g.fillRect(x, y + 8, w.w, 1); else { g.strokeStyle = ink.teal; g.strokeRect(Math.round(x - 4) + 0.5, Math.round(y - 9) + 0.5, Math.round(w.w + 8), 18) }
        }
      }
      // what it caught: red, torn a little loose, on a thread that follows it
      for (const i of late) {
        const w = words[i], age = f.t - w.caught, k = 1 - smooth(age / FADE_S), y = w.y - scroll, cx = left + w.x + w.w / 2, by = bug.y - scroll, bx = left + bug.x
        const pull = f.still ? 0 : Math.min(18, Math.hypot(bx - cx, by - y) * 0.12) * k, dir = Math.atan2(by - y, bx - cx), px = cx + Math.cos(dir) * pull, py = y + Math.sin(dir) * pull
        g.globalAlpha = f.a * k * edge(y, f.h)
        g.strokeStyle = ink.sand; g.lineWidth = 1
        g.beginPath(); g.moveTo(px, py); g.quadraticCurveTo((px + bx) / 2, (py + by) / 2 + 16 * k, bx, by); g.stroke()
        g.save(); g.translate(px, py); g.rotate((rnd(i, 13) - 0.5) * 0.5 * smooth(age / 0.9))
        g.font = `600 14px ${MONO}`
        const wide = g.measureText(w.text).width + 14, open = f.still ? 1 : smooth(age / 0.28)
        g.fillStyle = ink.brand; g.fillRect(-wide / 2, -11, wide * open, 22)
        g.fillStyle = ink.bg; g.beginPath(); g.rect(-wide / 2, -11, wide * open, 22); g.clip(); g.fillText(w.text, 7 - wide / 2, 0.5)
        g.restore()
      }
      g.globalAlpha = f.a
      legs(f)
      spiderBody(g, ink, left + bug.x, bug.y - scroll, bug.head, size * 1.05)
      // whose page it is, on solid ground over the sheet
      g.fillStyle = ink.bg; g.fillRect(l, 0, r - l, 27)
      g.strokeStyle = ink.line; g.lineWidth = 1; g.beginPath(); g.moveTo(l, 27.5); g.lineTo(r, 27.5); g.stroke()
      g.fillStyle = ink.brand; g.fillRect(left - 8, 10, 7, 7)
      g.font = `600 12px ${SANS}`; g.fillStyle = ink.text; g.fillText(from?.site ?? '', left + 8, 14.5, col - 16)
      g.restore()
    },
  }
}
