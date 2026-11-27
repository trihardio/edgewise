// `npm test`: the startup splash timeline (src/splash/prism.ts) checked against its brief, frame by frame.
import assert from 'node:assert/strict'
import { test } from 'node:test'
import { COLS, DURATION, FADE_AT, GLYPHS, ROWS, alphaAt, frameText, keyframes } from '../src/splash/prism.ts'

const blank = ' '.repeat(COLS)
const visible = (t: number) => GLYPHS.filter((g) => alphaAt(g, t) > 0)

test('0-180 ms: only the centred word', () => {
  for (const t of [0, 90, 179]) {
    const rows = frameText(t)
    assert.equal(rows[5], '          Lemma_          ')
    assert.ok(rows.every((r, i) => i === 5 || r === blank))
    assert.ok(visible(t).every((g) => alphaAt(g, t) === 1))
  }
})

test('180-280 ms: the letters go, the underscore holds, then one line of = travels left', () => {
  assert.equal(frameText(214)[5].trim(), '_')
  let left = COLS
  for (let t = 216; t < 280; t += 4) {
    const rows = frameText(t)
    assert.match(rows[5], /^ *=+ *$/, `one unbroken line at ${t}`)
    assert.ok(rows.every((r, i) => i === 5 || r === blank))
    assert.ok(rows[5].indexOf('=') <= left, `never moves right at ${t}`)
    left = rows[5].indexOf('=')
  }
  assert.equal(frameText(279)[5].trimEnd(), '=======') // the incoming beam, columns 0-6
})

test('280-430 ms: outline before texture, right face lit only when the beam arrives', () => {
  const at = (ink: string) => Math.min(...GLYPHS.filter((g) => g.ink === ink).map((g) => g.on))
  assert.ok(at('edge') >= 280)
  assert.ok(Math.max(...GLYPHS.filter((g) => g.ink === 'edge').map((g) => g.on)) <= at('slate'))
  assert.equal(frameText(424)[5][14], '\\')
  assert.equal(frameText(424)[5].slice(0, 14), '=======/======') // the beam has crossed to the face
  assert.equal(frameText(425)[5][14], '+')
})

test('430-640 ms: three rays leave in turn and nothing starts after 640', () => {
  const start = (ink: string, row: (r: number) => boolean) =>
    Math.min(...GLYPHS.filter((g) => g.ink === ink && g.col > 14 && row(g.row) && g.off === Infinity).map((g) => g.on)) // off = Infinity leaves out the travelling line
  const mid = start('ivory', (r) => r === 5), up = start('rose', (r) => r < 5), down = start('coral', (r) => r > 5)
  assert.ok(430 <= mid && mid < up && up < down)
  assert.ok(GLYPHS.every((g) => g.on <= 640 && (g.off === Infinity || g.off <= 640)))
})

test('640-800 ms: a still frame with a triangle, one bright point and three separate rays, no word', () => {
  assert.deepEqual(frameText(640), frameText(799))
  assert.ok(visible(640).every((g) => alphaAt(g, 640) === 1))
  assert.deepEqual(frameText(700), [
    '                         .',
    '                       /  ',
    '          /\\         /    ',
    '         / .\\      /      ',
    '        /:  .\\   /        ',
    '=======/======*======== . ',
    '      / .  : . \\ \\        ',
    '     / :  . . : \\  \\      ',
    '    /============\\   \\    ',
    '                       \\  ',
    '                         .',
  ])
  const rays = visible(700).filter((g) => g.col > 14 && g.ink !== 'edge')
  assert.ok(rays.every((g) => g.ink === (g.row < 5 ? 'rose' : g.row > 5 ? 'coral' : 'ivory')))
  assert.equal(visible(700).filter((g) => g.glow).length, 1)
})

test('the keyframes given to the browser follow the same curve as alphaAt', () => {
  const lerp = (k: { opacity: number; offset: number }[], t: number) => {
    const x = t / DURATION
    let i = 0
    while (i < k.length - 2 && k[i + 1].offset <= x) i++ // at a hard switch the later keyframe wins
    const a = k[i], b = k[i + 1]
    return b.offset === a.offset ? b.opacity : a.opacity + ((b.opacity - a.opacity) * (x - a.offset)) / (b.offset - a.offset)
  }
  for (const g of GLYPHS) {
    const k = keyframes(g)
    assert.ok(k.every((f, i) => f.offset >= 0 && f.offset <= 1 && (i === 0 || f.offset >= k[i - 1].offset)))
    for (let t = 0; t < DURATION; t += 1.5) assert.ok(Math.abs(lerp(k, t) - alphaAt(g, t)) < 1e-9, `${g.ch} at ${t} ms`)
  }
})

test('800-900 ms: the hold leaves 100 ms for the fade; every cell holds one glyph at a time, inside the grid', () => {
  assert.equal(DURATION - FADE_AT, 100)
  assert.ok(GLYPHS.every((g) => g.row >= 0 && g.row < ROWS && g.col >= 0 && g.col < COLS))
  for (let t = 0; t <= DURATION; t += 3) {
    const cells = visible(t).map((g) => g.row * COLS + g.col)
    assert.equal(new Set(cells).size, cells.length, `two glyphs in one cell at ${t} ms`)
  }
})
