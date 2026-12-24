import { readdirSync, rmSync, statSync } from 'node:fs'
import { join } from 'node:path'

/** A window opened before a build still asks for the screen files of its own build. Emptying dist/ took them away, and every
 *  screen not opened yet stayed blank until a full reload. So a build keeps older files, and drops those over a week old. */
export function keepOlderChunks(days = 7) {
  let dir = '', built = new Set()
  return {
    name: 'keep-older-chunks',
    apply: 'build',
    writeBundle(options, bundle) {
      dir = join(options.dir ?? 'dist', 'assets')
      built = new Set(Object.keys(bundle).map((f) => f.replace(/^assets\//, '')))
    },
    closeBundle() {
      if (!dir) return // the build failed before it wrote anything
      for (const f of readdirSync(dir)) {
        const path = join(dir, f)
        if (!built.has(f) && Date.now() - statSync(path).mtimeMs > days * 86_400_000) rmSync(path)
      }
    },
  }
}
