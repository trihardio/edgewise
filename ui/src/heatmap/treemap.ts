// Squarified treemap (Bruls, Huizing & van Wijk, "Squarified Treemaps", 1999) as pure functions.
// Groups are laid out first by their total size, then the items inside each group's rectangle
// (minus a label strip at the top). No DOM, no React: `selfCheck()` below runs under plain node.

export interface Rect { x: number; y: number; w: number; h: number }

/**
 * Split `rect` into one rectangle per size, area proportional to the size. Sizes must be finite and
 * positive. The result is in input order; the layout itself works on the sizes sorted largest first.
 */
export function squarify(sizes: readonly number[], rect: Rect): Rect[] {
  const n = sizes.length
  const out: Rect[] = new Array(n)
  const total = sizes.reduce((a, b) => a + b, 0)
  if (n === 0 || !(total > 0) || !(rect.w > 0) || !(rect.h > 0)) return sizes.map(() => ({ x: rect.x, y: rect.y, w: 0, h: 0 }))

  const scale = (rect.w * rect.h) / total
  const order = sizes.map((_, i) => i).sort((a, b) => sizes[b]! - sizes[a]!)
  const areas = order.map((i) => sizes[i]! * scale)

  let { x, y, w, h } = rect
  let start = 0
  // worst aspect ratio of a row of `s` total area laid along a side of length `side`
  const worst = (rmin: number, rmax: number, s: number, side: number) =>
    Math.max((side * side * rmax) / (s * s), (s * s) / (side * side * rmin))

  while (start < n) {
    const side = Math.min(w, h)
    let end = start + 1
    let s = areas[start]!
    let rmin = s
    let rmax = s
    let cur = worst(rmin, rmax, s, side)
    while (end < n) {
      const a = areas[end]!
      const next = worst(Math.min(rmin, a), Math.max(rmax, a), s + a, side)
      if (next > cur) break
      s += a; rmin = Math.min(rmin, a); rmax = Math.max(rmax, a); cur = next; end++
    }
    // lay the row along the shorter side; it takes `thick` of the other side
    const last = end >= n // the final row takes whatever is left, so no sliver of float drift remains
    if (w >= h) {
      const thick = last ? w : s / h
      let cy = y
      for (let k = start; k < end; k++) {
        const hh = k === end - 1 ? y + h - cy : areas[k]! / thick
        out[order[k]!] = { x, y: cy, w: thick, h: hh }
        cy += hh
      }
      x += thick; w -= thick
    } else {
      const thick = last ? h : s / w
      let cx = x
      for (let k = start; k < end; k++) {
        const ww = k === end - 1 ? x + w - cx : areas[k]! / thick
        out[order[k]!] = { x: cx, y, w: ww, h: thick }
        cx += ww
      }
      y += thick; h -= thick
    }
    start = end
  }
  return out
}

export interface SizedItem { size: number }
export interface GroupIn<T extends SizedItem> { name: string; items: readonly T[] }
export interface LaidTile<T> { item: T; rect: Rect; rank: number } // rank: 0 = largest in its group
export interface LaidGroup<T> {
  name: string
  total: number
  rect: Rect // the whole group, label strip included
  label: Rect | null // the strip at the top; null when the group is too small to carry one
  tiles: LaidTile<T>[]
}

export interface LayoutOptions { labelH?: number; minLabelW?: number; minLabelH?: number }

/** Items with a missing, non-finite or non-positive size cannot be drawn; they are returned in `dropped`. */
export function layout<T extends SizedItem>(
  groups: readonly GroupIn<T>[], bounds: Rect, opts: LayoutOptions = {},
): { groups: LaidGroup<T>[]; dropped: T[] } {
  const { labelH = 20, minLabelW = 32, minLabelH = 30 } = opts
  const dropped: T[] = []
  const kept = groups
    .map((g) => {
      const items = g.items.filter((it) => {
        const ok = Number.isFinite(it.size) && it.size > 0
        if (!ok) dropped.push(it)
        return ok
      })
      return { name: g.name, items, total: items.reduce((a, it) => a + it.size, 0) }
    })
    .filter((g) => g.items.length > 0)

  const groupRects = squarify(kept.map((g) => g.total), bounds)
  const laid = kept.map((g, gi): LaidGroup<T> => {
    const rect = groupRects[gi]!
    const hasLabel = labelH > 0 && rect.w >= minLabelW && rect.h >= minLabelH
    const label = hasLabel ? { x: rect.x, y: rect.y, w: rect.w, h: labelH } : null
    const inner: Rect = label ? { x: rect.x, y: rect.y + labelH, w: rect.w, h: rect.h - labelH } : rect
    const items = [...g.items].sort((a, b) => b.size - a.size)
    const rects = squarify(items.map((it) => it.size), inner)
    return { name: g.name, total: g.total, rect, label, tiles: items.map((item, rank) => ({ item, rect: rects[rank]!, rank })) }
  })
  return { groups: laid, dropped }
}

// ── self-check ──────────────────────────────────────────────────────────────────────────────────
// Run: node --input-type=module -e "import('./src/heatmap/treemap.ts').then(m => console.log(m.selfCheck()))"
// (Node 24 strips the types itself.) Throws on the first failed property, otherwise returns a report.

function lcg(seed: number) { // deterministic pseudo-random numbers in (0, 1)
  let s = seed >>> 0
  return () => { s = (Math.imul(s, 1664525) + 1013904223) >>> 0; return (s + 1) / 4294967297 }
}

export function selfCheck(): string {
  const lines: string[] = []
  const area = (r: Rect) => r.w * r.h
  const EPS = 1e-6

  const checkTiling = (label: string, sizes: number[], rects: Rect[], bounds: Rect) => {
    const sum = sizes.reduce((a, b) => a + b, 0)
    let worstErr = 0
    let covered = 0
    rects.forEach((r, i) => {
      const want = (sizes[i]! / sum) * area(bounds)
      worstErr = Math.max(worstErr, Math.abs(area(r) - want) / want)
      covered += area(r)
      if (r.x < bounds.x - EPS || r.y < bounds.y - EPS || r.x + r.w > bounds.x + bounds.w + EPS || r.y + r.h > bounds.y + bounds.h + EPS) {
        throw new Error(`${label}: rect ${i} outside bounds ${JSON.stringify(r)}`)
      }
    })
    if (worstErr > 0.01) throw new Error(`${label}: area off by ${(worstErr * 100).toFixed(3)}% (limit 1%)`)
    if (Math.abs(covered - area(bounds)) > 1e-6 * area(bounds)) throw new Error(`${label}: rects cover ${covered}, bounds ${area(bounds)}`)
    let overlaps = 0
    for (let i = 0; i < rects.length; i++) {
      for (let j = i + 1; j < rects.length; j++) {
        const a = rects[i]!, b = rects[j]!
        const ox = Math.min(a.x + a.w, b.x + b.w) - Math.max(a.x, b.x)
        const oy = Math.min(a.y + a.h, b.y + b.h) - Math.max(a.y, b.y)
        if (ox > EPS && oy > EPS) overlaps++
      }
    }
    if (overlaps) throw new Error(`${label}: ${overlaps} overlapping pairs`)
    lines.push(`${label}: ${rects.length} rects, worst area error ${(worstErr * 100).toExponential(2)}%, covered ${(covered / area(bounds) * 100).toFixed(4)}% of bounds, 0 overlaps, all inside bounds`)
  }

  const rnd = lcg(42)
  for (const [w, h] of [[1428, 850], [1000, 600], [300, 900], [120, 80]] as const) {
    const sizes = Array.from({ length: 60 }, () => Math.exp(rnd() * 8)) // heavy-tailed, like market caps
    checkTiling(`squarify ${w}x${h}`, sizes, squarify(sizes, { x: 5, y: 7, w, h }), { x: 5, y: 7, w, h })
  }
  const skew = [1e6, 5e5, 1e3, 10, 1, 1, 1]
  checkTiling('squarify skewed 7 sizes', skew, squarify(skew, { x: 0, y: 0, w: 800, h: 500 }), { x: 0, y: 0, w: 800, h: 500 })
  checkTiling('squarify one size', [3], squarify([3], { x: 2, y: 2, w: 50, h: 40 }), { x: 2, y: 2, w: 50, h: 40 })

  // groups: 11 groups, ~500 items, like the S&P 500 by sector
  const bounds: Rect = { x: 3, y: 3, w: 1434, h: 844 }
  const groups: GroupIn<{ id: number; size: number }>[] = Array.from({ length: 11 }, (_, g) => ({
    name: `Group ${g}`,
    items: Array.from({ length: 20 + Math.floor(rnd() * 60) }, (_, i) => ({ id: g * 1000 + i, size: Math.exp(rnd() * 9) })),
  }))
  groups[3]!.items = [...groups[3]!.items, { id: -1, size: 0 }, { id: -2, size: Number.NaN }] // must be dropped, not drawn
  const { groups: laid, dropped } = layout(groups, bounds, { labelH: 20 })
  if (dropped.length !== 2) throw new Error(`layout: expected 2 dropped items, got ${dropped.length}`)
  checkTiling('layout groups (area vs group total)', laid.map((g) => g.total), laid.map((g) => g.rect), bounds)
  let tilesChecked = 0
  for (const g of laid) {
    const inner: Rect = g.label ? { x: g.rect.x, y: g.rect.y + g.label.h, w: g.rect.w, h: g.rect.h - g.label.h } : g.rect
    checkTiling(`layout ${g.name} tiles (area vs size)`, g.tiles.map((t) => t.item.size), g.tiles.map((t) => t.rect), inner)
    tilesChecked += g.tiles.length
  }
  // all tiles of all groups together: none may overlap a tile of another group, none may sit under a label strip
  const all = laid.flatMap((g) => g.tiles.map((t) => t.rect))
  let cross = 0
  for (let i = 0; i < all.length; i++) {
    for (let j = i + 1; j < all.length; j++) {
      const a = all[i]!, b = all[j]!
      if (Math.min(a.x + a.w, b.x + b.w) - Math.max(a.x, b.x) > EPS && Math.min(a.y + a.h, b.y + b.h) - Math.max(a.y, b.y) > EPS) cross++
    }
  }
  if (cross) throw new Error(`layout: ${cross} overlapping tile pairs across groups`)
  for (const g of laid) if (g.label) for (const t of g.tiles) if (t.rect.y < g.label.y + g.label.h - EPS) throw new Error(`layout: a tile under the label of ${g.name}`)
  lines.push(`layout: ${laid.length} groups, ${tilesChecked} tiles, ${all.length * (all.length - 1) / 2} tile pairs tested, 0 overlaps, no tile under a label strip, ${dropped.length} unusable sizes dropped`)
  return lines.join('\n')
}
