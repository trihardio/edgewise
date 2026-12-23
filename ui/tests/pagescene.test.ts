// `npm test`: desk/pageScene.ts keeps drawing when the bot opens another page. A shorter page after a longer one used to
// throw in the first frame, and the Desk's picture stayed blank for the rest of the run (2026-12-24).
import assert from 'node:assert/strict'
import { test } from 'node:test'
import { registerHooks } from 'node:module'

registerHooks({ // as tests/livefeed.test.ts: extensionless imports
  resolve: (spec, ctx, next) => {
    try { return next(spec, ctx) } catch (e) { if (spec.startsWith('.') && !spec.endsWith('.ts')) return next(`${spec}.ts`, ctx); throw e }
  },
})
const { page } = await import('../src/desk/pageScene.ts')

const g = new Proxy({}, { get: (_, k) => (k === 'measureText' ? (s: string) => ({ width: s.length * 7 }) : () => {}), set: () => true })
const text = (rows: number, site: string) => ({ site, marks: [], asked: [], lines: Array.from({ length: rows }, (_, i) => `Row ${i} of ${site}: gold rose 1.${i}% while the dollar fell and yields slipped again`) })

for (const still of [false, true]) test(`a shorter page after a longer one draws${still ? ' with reduced motion' : ''}`, () => {
  for (let wait = 1; wait < 600; wait += 23) {
    const scene = page()
    let t = 0
    const frame = (p: ReturnType<typeof text>) => {
      const f = { g, w: 900, h: 250, free: 900, cx: 450, cy: 125, t: (t += 1 / 60), dt: still ? 0 : 1 / 60, a: 1, ink: {}, still, page: p } as never
      scene.before?.(f); scene.under?.(f); scene.over?.(f)
    }
    for (let i = 0; i < wait; i++) frame(text(120, 'a.com'))
    assert.doesNotThrow(() => { for (let i = 0; i < 20; i++) frame(text(2, 'b.com')) })
  }
})
