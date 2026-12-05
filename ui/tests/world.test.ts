// The maps' projection: Web Mercator and which tiles cover a view.
import assert from 'node:assert/strict'
import { test } from 'node:test'
import { mercX, mercY, tilesIn, unmercX, unmercY } from '../src/world/merc.ts'

test('the equator and Greenwich are the middle of the square; the poles are clamped to its edges', () => {
  assert.equal(mercX(0), 0.5)
  assert.ok(Math.abs(mercY(0) - 0.5) < 1e-12)
  assert.ok(Math.abs(mercY(90)) < 1e-6 && Math.abs(mercY(-90) - 1) < 1e-6)
})

test('a place comes back from the square where it went in', () => {
  for (const [lon, lat] of [[106.85, -6.2], [-74, 40.7], [-0.1, 51.5], [151.2, -33.9]]) {
    assert.ok(Math.abs(unmercX(mercX(lon)) - lon) < 1e-9)
    assert.ok(Math.abs(unmercY(mercY(lat)) - lat) < 1e-9)
  }
})

test('Jakarta sits in tile 6/50/33 (the tile grid every slippy map shares)', () => {
  const n = 2 ** 6 // x: (106.85 + 180) / 360 * 64 = 50.996, so column 50; y by the OpenStreetMap wiki's formula = 33.1
  assert.deepEqual([Math.floor(mercX(106.85) * n), Math.floor(mercY(-6.2) * n)], [50, 33])
})

test('tiles wrap around the date line and stop at the top and bottom of the square', () => {
  const t = tilesIn(-0.1, -0.2, 0.1, 0.3, 2)
  assert.deepEqual([...new Set(t.map((k) => k.x))], [3, 0])
  assert.deepEqual([...new Set(t.map((k) => k.y))], [0, 1])
  assert.equal(t.find((k) => k.col === -1)!.x, 3)
})

// ── the globe (src/world/ortho.ts) ──
import { project, unproject } from '../src/world/ortho.ts'

test('the globe puts its centre in the middle and hides the far side on the rim', () => {
  const v = { lon: 106.85, lat: -6.2 } // Jakarta
  const [x, y, front] = project(v, 106.85, -6.2)
  assert.ok(Math.abs(x) < 1e-12 && Math.abs(y) < 1e-12 && front)
  const back = project(v, 106.85 - 180, 6.2) // the antipode
  assert.equal(back[2], false)
  assert.ok(Math.abs(Math.hypot(back[0], back[1]) - 1) < 1e-9 || (back[0] === 0 && back[1] === 0))
  assert.equal(project(v, 106.85 + 30, -6.2)[0] > 0, true) // east is to the right
  assert.equal(project(v, 106.85, 20)[1] > 0, true) // north is up
})

test('a place on the near side comes back from the disc where it went in', () => {
  const v = { lon: -40, lat: 35 }
  for (const [lon, lat] of [[-74, 40.7], [-0.1, 51.5], [-40, 35], [10, 60], [-90, 10]]) {
    const [x, y, front] = project(v, lon, lat)
    assert.ok(front)
    const back = unproject(v, x, y)!
    assert.ok(Math.abs(back[0] - lon) < 1e-9 && Math.abs(back[1] - lat) < 1e-9, `${lon},${lat} -> ${back}`)
  }
  assert.equal(unproject(v, 0.8, 0.7), null) // off the disc
})
