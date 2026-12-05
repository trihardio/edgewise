// The brain a bot goes through: every node of the Brain Atlas as a faint dot (a side view of atlas/layout.ts, the
// Atlas's own positions, so the brain's shape reads), the vault notes this run read or wrote lit and joined in the
// order it reached them, and the notes a vault search found ringed. Only notes the run's stream names light up (Read
// and Write paths, Grep and Glob results; live.ts notesTouched). Hidden until the run touches the vault, and if the
// Atlas cannot be loaded.
import { useEffect, useMemo, useState } from 'react'
import { api, type Atlas } from '../api'
import { layout } from '../atlas/layout'
import { notesTouched, type Step } from './live'

let once: Promise<Atlas> | null = null // one fetch per page; a failed one is tried again next time
const loadAtlas = () => (once ??= api.atlas().catch((e) => { once = null; throw e }))

const W = 320, H = 120, PAD = 8

export function BrainTrail({ steps, running }: { steps: Step[]; running: boolean }) {
  const touched = notesTouched(steps)
  const want = touched.length > 0
  const [atlas, setAtlas] = useState<Atlas | null>(null)
  useEffect(() => { if (want && !atlas) loadAtlas().then(setAtlas, () => {}) }, [want, atlas])

  // left side view: anterior (+x) to the left, superior (+z) up, scaled to fit
  const at = useMemo(() => {
    if (!atlas) return null
    const pos = layout(atlas)
    if (!pos.length) return null
    const xs = pos.map((p) => -p[0]), ys = pos.map((p) => -p[2])
    const x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys)
    const s = Math.min((W - 2 * PAD) / (x1 - x0 || 1), (H - 2 * PAD) / (y1 - y0 || 1))
    const ox = (W - s * (x1 - x0)) / 2, oy = (H - s * (y1 - y0)) / 2
    const all = atlas.nodes.map((n, i) => ({ path: n.path, label: n.label, x: ox + (xs[i] - x0) * s, y: oy + (ys[i] - y0) * s }))
    return { all, notes: new Map(all.filter((d) => d.path.startsWith('vault/') && d.path.endsWith('.md')).map((d) => [d.path, d])) }
  }, [atlas])
  const dust = useMemo(() => at?.all.map((d, i) => <circle key={i} className="act-brain-dot" cx={d.x} cy={d.y} r="1.1" />), [at])
  if (!want || !at) return null

  const lit = touched.flatMap((t) => { const p = at.notes.get(t.path); return p ? [{ ...t, x: p.x, y: p.y, label: p.label }] : [] })
  const trail = lit.filter((t) => t.how !== 'found')
  const last = trail[trail.length - 1]
  const count = (how: string) => touched.filter((t) => t.how === how).length
  const read = count('read'), wrote = count('wrote'), found = count('found')
  const words = [read && `${read} read`, wrote && `${wrote} written`, found && `${found} found by a vault search`].filter(Boolean).join(' · ')
  return (
    <figure className="act-brain">
      <svg viewBox={`0 0 ${W} ${H}`} role="img" aria-label={`Vault notes this run went through: ${words}`}>
        {dust}
        {trail.length > 1 && <polyline className="act-brain-path" points={trail.map((t) => `${t.x.toFixed(1)},${t.y.toFixed(1)}`).join(' ')} />}
        {lit.map((t) => (
          <circle key={t.path} className="act-brain-note" data-how={t.how} data-cur={(running && t === last) || undefined}
            cx={t.x} cy={t.y} r={t.how === 'found' ? 2.4 : 3}><title>{t.label}</title></circle>
        ))}
      </svg>
      <figcaption className="mute">Brain: {words}{last && <> · last <b>{last.label}</b></>}</figcaption>
    </figure>
  )
}
