// Reads the source for the two mistakes that made tabs "not load" (D-245): a request without a time limit, and a screen that
// asks for data and never says that it failed. And for style names that do not exist (D-250).
import assert from 'node:assert/strict'
import { readdirSync, readFileSync } from 'node:fs'
import { join, relative } from 'node:path'
import { test } from 'node:test'

const SRC = join(import.meta.dirname, '..', 'src')
const files = readdirSync(SRC, { recursive: true, encoding: 'utf8' }).filter((f) => /\.tsx?$/.test(f))
  .map((f) => ({ name: relative(SRC, join(SRC, f)).replaceAll('\\', '/'), text: readFileSync(join(SRC, f), 'utf8') }))

// What these ask for is an extra beside the real content, so a failure only leaves the extra out.
const EXTRA = ['quant/lab/OrderFlow.tsx', 'desk/Room.tsx', 'chart/Toolbar.tsx', 'chart/Compare.tsx', 'components/Ridge.tsx', 'components/UpNext.tsx', 'brief/Waiting.tsx', 'screener/ScanWait.tsx']

test('every request has a time limit: it goes through request() in api.ts, or carries its own', () => {
  const bare = files.filter((f) => f.name !== 'api.ts').flatMap((f) => f.text.split('\n')
    .filter((l) => /(?<![.\w])fetch\(/.test(l) && !/^\s*(\/\/|\*)/.test(l) && !l.includes('AbortSignal.timeout(')).map((l) => `${f.name}: ${l.trim()}`))
  assert.deepEqual(bare, [])
  assert.match(files.find((f) => f.name === 'api.ts')!.text, /export async function request[\s\S]{0,300}AbortSignal\.timeout\(LONGEST_GET\)/)
})

test('every screen that asks for data says when it failed', () => {
  const asks = files.filter((f) => f.name.endsWith('.tsx') && /useQuery(<[^(]*>)?\(/.test(f.text))
  assert.ok(asks.length > 60, 'useQuery was renamed: this test would pass without looking')
  const silent = asks.filter((f) => !/\.error|\berror[,} ]|<Ready/.test(f.text)).map((f) => f.name)
  assert.deepEqual(silent.filter((f) => !EXTRA.includes(f)), [])
})

test('every colour and size a style asks for exists: a missing name draws nothing, silently', () => {
  const all = readdirSync(SRC, { recursive: true, encoding: 'utf8' }).filter((f) => /\.(css|tsx?)$/.test(f)).map((f) => readFileSync(join(SRC, f), 'utf8')).join('\n')
  const set = new Set([...all.matchAll(/(?<!var\()(--[\w-]+)/g)].map((m) => m[1]))
  const missing = new Set([...all.matchAll(/var\((--[\w-]+)\)/g)].map((m) => m[1]).filter((n) => !set.has(n) && !n.endsWith('-')))
  assert.deepEqual([...missing], [])
})
