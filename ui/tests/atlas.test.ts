import assert from 'node:assert/strict'
import { test } from 'node:test'
import { CENTRES, HOME, SLOT, dust, hash01, layout, project, tract, type V3 } from '../src/atlas/layout.ts'

const node = (id: string, region: string, links: number) =>
  ({ id, label: id, region, kind: 'note' as const, path: '', sub: '', links })

const atlas = (nodes: ReturnType<typeof node>[]) => ({
  nodes, regions: Object.keys(CENTRES).map((key) => ({ key, name: key, sub: '', count: nodes.filter((n) => n.region === key).length })),
})

const dist = (a: number[], b: number[]) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2])

test('layout is deterministic and keeps every node inside the brain', () => {
  const nodes = Array.from({ length: 60 }, (_, i) => node(`n${i}`, i % 2 ? 'parietal' : 'stem', i % 7))
  const a = layout(atlas(nodes)), b = layout(atlas(nodes))
  assert.deepEqual(a, b)
  nodes.forEach((n, i) => assert.ok(Math.abs(a[i][0]) < 1.65 && Math.abs(a[i][1]) < 1.3 && Math.abs(a[i][2]) < 1.6, n.id))
})

test('the most linked node of a region sits nearest its centre', () => {
  const nodes = [node('hub', 'frontal', 40), ...Array.from({ length: 30 }, (_, i) => node(`leaf${i}`, 'frontal', 1))]
  const p = layout(atlas(nodes)), c = CENTRES.frontal
  const hub = dist(p[0], c)
  assert.ok(p.slice(1).every((q) => dist(q, c) > hub))
})

test('a region that grows gets denser: it neither leaves its place nor the screen', () => {
  const far = (count: number) => Math.max(...layout(atlas(Array.from({ length: count }, (_, i) => node(`n${i}`, 'parietal', 1)))).map((p) => dist(p, CENTRES.parietal)))
  assert.ok(far(2000) < far(300) * 1.15, `${far(300)} to ${far(2000)}`)
})

test('lobes at the sizes the app had on 2026-12-24 keep apart', () => {
  const n: Record<string, number> = { frontal: 238, parietal: 469, temporal: 72, occipital: 91, cerebellum: 310, stem: 16 }
  const nodes = Object.entries(n).flatMap(([r, c]) => Array.from({ length: c }, (_, i) => node(`${r}${i}`, r, 1))), p = layout(atlas(nodes))
  const strays = nodes.filter((m, i) => nodes.some((o, j) => o.region !== m.region && dist(p[i], p[j]) < 0.02))
  assert.ok(strays.length < nodes.length * 0.01, `${strays.length} points touch another region's`)
})

test('links between the same two regions gather, and only their middles move', () => {
  const p: V3 = [0.9, 0.3, 0.4], q: V3 = [0.6, -0.4, 0], end: V3 = [-1, 0.2, 0.1]
  const [a] = tract(p, end, 'frontal', 'occipital', 3), [b] = tract(q, end, 'frontal', 'occipital', 3)
  assert.ok(dist(a, b) < dist(p, q) * 0.3)
})

test('every region wears a distinct colour slot; the camera and helpers behave', () => {
  assert.equal(new Set(Object.values(SLOT)).size, Object.keys(CENTRES).length)
  assert.ok(Object.keys(CENTRES).every((k) => k in SLOT))
  const h = hash01('note:Home'), h2 = hash01('note:Home', 1)
  assert.ok(h >= 0 && h < 1 && h !== h2)
  assert.equal(dust(50).length, 50)
  const [x, y, , k] = project([0, 0, 0], HOME, 100, 50, 10)
  assert.equal(x, 100); assert.equal(y, 50); assert.equal(k, 1)
  const front = project([1, 0, 0], HOME, 0, 0, 10) // anterior is drawn to the screen's left
  assert.ok(front[0] < 0)
})

test('ids that differ in one character still scatter (no lined-up decisions)', () => {
  const ids = Array.from({ length: 9 }, (_, i) => `decision:D-00${i + 1}`)
  const u = ids.map((id) => hash01(id, 1)).sort((a, b) => a - b)
  const gaps = u.slice(1).map((v, i) => v - u[i])
  assert.ok(u[u.length - 1] - u[0] > 0.5, `spread ${u[u.length - 1] - u[0]}`) // the plain FNV hash spread them over 0.05 (measured)
  assert.ok(Math.max(...gaps) < 0.5)
})
