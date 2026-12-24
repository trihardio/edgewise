// chart/drawings.ts and chart/mini.ts with two windows of the app open, and undo: what is saved when, whose change is a step,
// and what Cancel and Remove drawings leave for ⌘Z.
import assert from 'node:assert/strict'
import { registerHooks } from 'node:module'
import { test } from 'node:test'

registerHooks({
  resolve: (spec, ctx, next) => { // the app imports without '.ts' (Vite resolves it); Node needs the extension
    try { return next(spec, ctx) } catch (e) { if (spec.startsWith('.') && !spec.endsWith('.ts')) return next(`${spec}.ts`, ctx); throw e }
  },
  load: (url, ctx, next) => url.endsWith('/tvpresets.ts') // it reads his TradingView files with Vite's glob
    ? { format: 'module', shortCircuit: true, source: "import { fromTradingView } from './drawstyle.ts'\nexport const TV_DEFAULTS = fromTradingView(null), TV_TEMPLATES = {}" }
    : next(url, ctx),
})
const kept = new Map<string, string>(), writes: string[] = []
const heard: ((e: { type: string; key: string; newValue: string }) => void)[] = []
Object.assign(globalThis, {
  location: { hash: '' },
  localStorage: { getItem: (k: string) => kept.get(k) ?? null, setItem: (k: string, v: string) => { kept.set(k, v); writes.push(k) } },
  addEventListener: (_: string, f: (typeof heard)[number]) => { heard.push(f) },
})
const { addDrawing, clearDrawings, closeEditor, draw, drawingsOf, openEditor, setStyle, undo, undoAt } = await import('../src/chart/drawings.ts')
const { createStore, saveFailed } = await import('../src/chart/mini.ts')
const { getState, setPlan, setState } = await import('../src/lib/store.ts')

const KEY = 'terminal.drawings.v1', A = 'IDX:BBCA', B = 'IDX:TLKM'
const prices = (sym: string) => drawingsOf(draw.get(), sym).map((d) => (d.kind === 'hline' ? d.p : null))
/** Another window saves `value`: the browser hands this one a storage event, readable as window.event while it is handled. */
function otherWindow(key: string, value: unknown) {
  const e = { type: 'storage', key, newValue: JSON.stringify(value) }
  kept.set(key, e.newValue)
  Object.assign(globalThis, { event: e })
  heard.forEach((f) => f(e))
  Object.assign(globalThis, { event: undefined })
}
const line = (id: string, p: number) => ({ id, kind: 'hline', p })
const pause = () => new Promise((r) => setTimeout(r, 520)) // changes within 500 ms are one step
setState({ symbol: A })

test('a hover writes nothing; a drawing does', () => {
  writes.length = 0
  draw.set({ hover: 'x' })
  assert.deepEqual(writes, [])
  addDrawing(A, { kind: 'hline', p: 1 })
  assert.deepEqual(writes, [KEY])
})

test('another window\'s drawings and plans arrive, are no step here, and ⌘Z leaves them alone', async () => {
  await pause()
  addDrawing(A, { kind: 'hline', p: 2 })
  const at = undoAt()
  otherWindow(KEY, { ...JSON.parse(kept.get(KEY)!), drawings: { ...draw.get().drawings, [B]: [line('b', 50)] } })
  otherWindow('terminal.v1', { ...JSON.parse(kept.get('terminal.v1')!), plans: { [B]: { side: 'long', entry: '10', stop: '9', targets: ['12'], thesis: '', invalidation: '', against: '', confluence: '' } } })
  assert.deepEqual(prices(B), [50])
  assert.equal(getState().plans[B].entry, '10')
  assert.equal(undoAt(), at)
  undo()
  assert.deepEqual(prices(A), [1])
  assert.deepEqual(prices(B), [50])
  assert.equal(getState().plans[B].entry, '10')
})

test('Cancel in the settings takes its own steps back, so ⌘Z goes to the change before them', async () => {
  await pause()
  const id = addDrawing(A, { kind: 'hline', p: 3 }), at = undoAt()
  openEditor(id)
  closeEditor(false) // nothing changed
  assert.equal(undoAt(), at)
  await pause()
  openEditor(id)
  await pause()
  setStyle(id, { width: 4 })
  closeEditor(false)
  assert.equal(undoAt(), at)
  assert.equal(drawingsOf(draw.get(), A).find((d) => d.id === id)?.style, undefined)
  undo()
  assert.deepEqual(prices(A), [1])
})

test('undoing Remove drawings brings the TradingView copies back too', async () => {
  await pause()
  clearDrawings(false)
  assert.equal(draw.get().tvGone[A], true)
  undo()
  assert.deepEqual(prices(A), [1])
  assert.equal(draw.get().tvGone[A], undefined)
})

test('an undone plan is still an undo step of this window', async () => {
  await pause()
  setPlan(A, { entry: '100' })
  undo()
  assert.equal(getState().plans[A].entry, '')
})

test('a full storage is said, not swallowed', () => {
  let said = 0
  saveFailed.notify = () => { said++ }
  const s = createStore({ n: 0 }, { key: 'k', pick: (x) => x })
  const { setItem } = localStorage
  localStorage.setItem = () => { throw new DOMException('full', 'QuotaExceededError') }
  s.set({ n: 1 })
  s.set({ n: 1 }) // nothing new to save
  localStorage.setItem = setItem
  assert.equal(said, 1)
})
