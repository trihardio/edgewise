import assert from 'node:assert/strict'
import { existsSync, mkdirSync, mkdtempSync, utimesSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import test from 'node:test'
import { keepOlderChunks } from '../keep-older-chunks.js'

test('a build keeps last week\'s screen files for windows already open, and drops older ones', () => {
  const dir = mkdtempSync(join(tmpdir(), 'dist-')), assets = join(dir, 'assets')
  mkdirSync(assets)
  const days = (n: number) => new Date(Date.now() - n * 86_400_000)
  for (const [f, age] of [['Now-a.js', 9], ['Yesterday-b.js', 1], ['Old-c.js', 9]] as const) {
    writeFileSync(join(assets, f), '')
    utimesSync(join(assets, f), days(age), days(age))
  }
  const plugin = keepOlderChunks()
  plugin.writeBundle({ dir }, { 'assets/Now-a.js': {}, 'index.html': {} })
  plugin.closeBundle()
  assert.deepEqual(['Now-a.js', 'Yesterday-b.js', 'Old-c.js'].map((f) => existsSync(join(assets, f))), [true, true, false])
})
