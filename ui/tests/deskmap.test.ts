// The Workflow map's overview in two columns (desk/mapGeometry.ts twoColumns): no box covers another, no line crosses a box.
import assert from 'node:assert/strict'
import { test } from 'node:test'
import type { MapCanvas } from '../src/api.ts'
import { edgePath, twoColumns } from '../src/desk/mapGeometry.ts'

const canvas = (n: number) => ({
  id: 'overview', group: 'Overview', title: '', subtitle: '', file: '',
  nodes: [{ id: 't', kind: 'trigger', label: 'When you ask', x: 142, y: 92, w: 96, h: 96, info: {} },
    ...Array.from({ length: n }, (_, i) => ({ id: `b${i}`, kind: 'bot', label: `b${i}`, x: 360, y: i * 128, w: 220, h: 84, info: { bot: `b${i}` } }))],
  edges: Array.from({ length: n }, (_, i) => ({ from: 't', to: `b${i}`, type: 'main' })),
}) as unknown as MapCanvas

test('the overview fits in two columns and its lines run between the boxes', () => {
  for (const n of [12, 11]) {
    const c = twoColumns(canvas(n), (id) => -Number(id.slice(1))) // ranked backwards: the last bot comes first
    const bots = c.nodes.slice(1)
    assert.equal(bots[0].id, `b${n - 1}`)
    assert.equal(new Set(bots.map((b) => b.x)).size, 2)
    for (const a of bots) for (const b of bots) if (a !== b) assert.ok(a.x + a.w <= b.x || b.x + b.w <= a.x || a.y + a.h <= b.y || b.y + b.h <= a.y)
    const first = Math.min(...bots.map((b) => b.x))
    for (const e of c.edges) {
      const to = c.nodes.find((x) => x.id === e.to)!, y = to.y + to.h / 2
      if (to.x === first) { assert.equal(e.via, undefined); continue }
      assert.ok(bots.every((b) => b.x !== first || y < b.y || y > b.y + b.h)) // level with a gap
      assert.match(edgePath(e, c.nodes[0], to), new RegExp(`,${y} H${to.x - 6}$`))
    }
  }
})

test('a map of another shape is left as it came', () => {
  const c = canvas(3)
  assert.equal(twoColumns(c, () => 0), c)
})
