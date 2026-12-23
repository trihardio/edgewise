// `npm test`: the Desk's people (src/cabin). Every bot is drawn and has a place, every kind of work has a move of its own,
// and no joint or corner is ever a broken number. No browser: only the shapes and the poses.
import assert from 'node:assert/strict'
import { readdirSync } from 'node:fs'
import { test } from 'node:test'
import { registerHooks, stripTypeScriptTypes } from 'node:module'

registerHooks({ // as tests/charttimeout.test.ts
  resolve: (spec, ctx, next) => { try { return next(spec, ctx) } catch (e) { if (spec.startsWith('.') && !spec.endsWith('.ts')) return next(`${spec}.ts`, ctx); throw e } },
  load: (url, ctx, next) => { const r = next(url, ctx); return url.includes('/src/') && url.endsWith('.ts') ? { ...r, format: 'module', source: stripTypeScriptTypes(String(r.source), { mode: 'transform' }) } : r },
})
const { CAST, person } = await import('../src/cabin/cast.ts')
const { SEATS, cabin } = await import('../src/cabin/cabin.ts')
const { SAY, SIGNS, sayAt } = await import('../src/cabin/signs.ts')
const { I, Kit, STRIDE } = await import('../src/cabin/mesh.ts')
const { joints, pose, TOOLS } = await import('../src/cabin/moves.ts')

const WORK = ['read', 'search', 'crawl', 'scan', 'think', 'plan', 'compute', 'tool', 'write', 'say', 'delegate'] as const
const REST = ['stand', 'sit', 'mug', 'sitread', 'warm', 'lean', 'hold', 'sithold', 'cards', 'done', 'failed'] as const
const sound = (v: number[]) => v.length > 0 && v.length % STRIDE === 0 && v.every(Number.isFinite)

test('every bot in agents/ is drawn, and all but the Screener (it has its own screen) sit in the room', () => {
  const bots = readdirSync(new URL('../../agents', import.meta.url), { withFileTypes: true }).filter((d) => d.isDirectory() && !d.name.startsWith('_')).map((d) => d.name)
  for (const id of bots) { assert.ok(CAST[id], `${id} is not drawn`); if (id !== 'screener') assert.ok(SEATS[id], `${id} has no place`) }
})
test('shapes are whole: people, tools and the cabin', () => {
  for (const [id, o] of Object.entries(CAST)) { const k = new Kit(); person(k, o); assert.ok(sound(k.v), id) }
  for (const [name, parts] of Object.entries(TOOLS)) for (const build of parts) { const k = new Kit(); build(k); assert.ok(sound(k.v), name) }
  const k = new Kit(); cabin(k); assert.ok(sound(k.v))
})
test('work has its own tool, and every pose holds at every moment', () => {
  const tools = WORK.filter((w) => w !== 'say').map((w) => pose(w, 0.5).tool)
  assert.equal(new Set(tools).size, tools.length)
  for (const m of [...WORK, ...REST]) for (let t = 0; t < 12; t += 0.125) { const j = joints(pose(m, t, 3), I); assert.equal(j.length, 16, m); assert.ok(j.flat().every(Number.isFinite), `${m} at ${t}`) }
})
test('every person has a bubble of their own, drawn whole', () => {
  for (const id of Object.keys(CAST)) if (!id.startsWith('_')) {
    const s = SIGNS[id]; assert.ok(s, `${id} has no bubble`)
    assert.ok(s.mark.length === 7 && s.mark.every((r) => /^[#o.]{9}$/.test(r)), `${id}: emblem`); assert.ok(s.trim.every((r) => /^[#o.]{8}$/.test(r)), `${id}: trim`)
  }
  assert.equal(new Set(Object.values(SIGNS).map((s) => s.color)).size, Object.keys(SIGNS).length)
})
test('a bubble never leaves the room, whoever it belongs to and however small the room is', () => {
  for (const w of [620, 900, 1200, 1440, 2200]) for (const h of [150, 170, 190, 280, 340]) for (let x = 0.03; x < 1; x += 0.02) for (const head of [-40, 0, 60, 140]) {
    const at = sayAt(x * w, head, w * 0.034, w, h), left = at.side === 'right' ? x * w + at.away : x * w - at.away - at.width
    assert.ok(at.top >= 0 && at.top + SAY.h <= h && left >= 0 && left + at.width <= w && at.width >= 200, JSON.stringify({ w, h, x, head, at }))
  }
})
