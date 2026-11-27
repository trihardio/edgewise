// `npm test`: the startup splash scene (src/splash/prism.ts) read as text and colour, frame by frame.
import assert from 'node:assert/strict'
import { test } from 'node:test'
import { ART_MS, ART_START, COLS, CURSOR_COL, DURATION, FADE_AT, MID, RAMP, ROWS, WORD, WORD_COL, frame, frameText } from '../src/splash/prism.ts'

const blank = ' '.repeat(COLS)
const lit = (ms: number) => frame(ms).code.reduce((n, c) => n + (c ? 1 : 0), 0)

test('the word is typed one letter at a time behind the cursor, alone on the screen', () => {
  assert.equal(frameText(0)[MID], ' '.repeat(WORD_COL) + '_' + ' '.repeat(COLS - WORD_COL - 1))
  let settled = 0
  for (let ms = 0; ms < ART_START; ms += 5) {
    const rows = frameText(ms), line = rows[MID].trim()
    assert.ok(rows.every((r, i) => i === MID || r === blank), `only the word's row at ${ms} ms`)
    assert.equal(rows[MID].indexOf(line), WORD_COL, `starts at the same column at ${ms} ms`)
    assert.match(line, /^\S{0,5}_$/)
    const now = [...WORD].findIndex((ch, i) => line[i] !== ch) // letters that have settled, from the left
    assert.ok((now < 0 ? WORD.length : now) >= settled, `no settled letter changes back at ${ms} ms`)
    settled = now < 0 ? WORD.length : now
  }
  for (const ms of [330, 380, ART_START - 1]) assert.equal(frameText(ms)[MID].trim(), 'Lemma_')
  assert.equal(frameText(380)[MID].indexOf('_'), CURSOR_COL)
  assert.equal(WORD_COL, COLS - CURSOR_COL - 1) // as many empty columns on the left as on the right
})

test('when the film starts the letters break up and the cursor leaves', () => {
  const letters = new Set([...'Lema_'].map((c) => c.charCodeAt(0)))
  const { code } = frame(ART_START + 300)
  for (let c = WORD_COL; c <= CURSOR_COL; c++) assert.ok(!letters.has(code[MID * COLS + c]))
})

test('late in the film: a prism, a beam from the left and a spectrum from red (above) to violet (below)', () => {
  const { code, rgb } = frame(ART_START + 0.9 * ART_MS)
  let red = 0, redRow = 0, violet = 0, violetRow = 0, glass = 0, beam = 0
  for (let n = 0; n < code.length; n++) {
    if (!code[n]) continue
    const r = rgb[n * 3], g = rgb[n * 3 + 1], b = rgb[n * 3 + 2], row = Math.floor(n / COLS), col = n % COLS
    if (r > 180 && g < 120 && b < 140) { red++; redRow += row }
    if (b > 180 && r < 200 && g < 150) { violet++; violetRow += row }
    if (b > 150 && g > 120 && b >= r && col < COLS / 2) glass++
    if (col < 25 && r > 120 && r >= b) beam++
  }
  assert.ok(lit(ART_START + 0.9 * ART_MS) > 1200)
  assert.ok(glass > 300 && beam > 10 && red > 20 && violet > 20, JSON.stringify({ glass, beam, red, violet }))
  assert.ok(redRow / red < violetRow / violet - 3)
})

test('every frame is repeatable and uses only the known glyphs', () => {
  const known = new Set([...RAMP.slice(1), ...WORD, ...'#%&@$*+=x?<>_'].map((c) => c.charCodeAt(0)))
  for (let ms = 0; ms < DURATION; ms += 37) {
    const a = frame(ms), text = a.code.slice(), colour = a.rgb.slice()
    assert.ok(a.code.every((c, n) => !c || (known.has(c) && a.level[n] >= 1 && a.level[n] <= 16)), `glyphs at ${ms} ms`)
    const b = frame(ms)
    assert.deepEqual(b.code, text)
    assert.deepEqual(b.rgb, colour)
  }
})

test('the picture thins out before the fade ends, inside three seconds', () => {
  assert.ok(ART_START + ART_MS <= FADE_AT && FADE_AT < DURATION && DURATION <= 3000)
  assert.ok(lit(FADE_AT - 150) > 1200)
  assert.ok(lit(DURATION - 60) === 0)
})
