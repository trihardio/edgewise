// A long/short position copied from TradingView (ALII's LineToolRiskRewardLong) is painted but was never a drawing, so it
// could not be pressed, edited or removed. positionOf reads it as the plan it stands for; pressing it makes it the plan's box.
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { test } from 'node:test'
import { registerHooks } from 'node:module'

registerHooks({
  resolve: (spec, ctx, next) => {
    try { return next(spec, ctx) } catch (e) { if (spec.startsWith('.') && !spec.endsWith('.ts')) return next(`${spec}.ts`, ctx); throw e }
  },
})
const { positionOf } = await import('../src/chart/shapes.ts')

const alii = JSON.parse(readFileSync(new URL('../../config/tradingview/drawings-2026-11-27.json', import.meta.url), 'utf8')).symbols['IDX:ALII']
const long = alii.shapes.find((s: { tool: string }) => s.tool === 'LineToolRiskRewardLong')

test('ALII long copy: entry 820, stop 15 ticks of 5 below, target 79 ticks above, the box between its two times', () => {
  assert.deepEqual(positionOf(long, alii.mintick), { side: 'long', entry: 820, stop: 745, target: 1215, t: 1787018400, end: 1794103200 })
})

test('a short copy puts the stop above and the target below', () => {
  const short = { ...long, tool: 'LineToolRiskRewardShort' }
  assert.deepEqual(positionOf(short, 5), { side: 'short', entry: 820, stop: 895, target: 425, t: 1787018400, end: 1794103200 })
})

test('no tick size, no levels or a box with no width: not a position', () => {
  assert.equal(positionOf(long, null), null)
  assert.equal(positionOf({ ...long, props: { ...long.props, stopLevel: 0, profitLevel: 0 } }, 5), null)
  assert.equal(positionOf({ ...long, points: [long.points[0], long.points[0]] }, 5), null)
  assert.equal(positionOf({ ...long, tool: 'LineToolTrendLine' }, 5), null)
})
