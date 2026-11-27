// Named chart layouts and indicator templates, the pure part: what is saved and how a saved list is cleaned.
// Saving, loading and the menus live in LayoutMenu.tsx (localStorage, this browser only).
import type { DfpOpts } from './deltaflow'
import type { ChartType, IndCfg, PaneId } from './prefs'
import type { SmcOpts } from './smc'
import type { VpOpts } from './volprofile'

/** The indicators on the chart and their settings: an indicator template, and part of every layout. */
export interface IndSet {
  volume: boolean
  indicators: string[]
  panes: PaneId[]
  dfp: DfpOpts
  vp: VpOpts
  smc: SmcOpts
  indCfg: Record<string, IndCfg>
  indOff: Record<string, string[]>
  hidden: string[]
}
export interface Template { name: string; set: IndSet; saved: number }
export interface Layout { name: string; symbol: string; tf: string; type: ChartType; set: IndSet; compare: string[]; saved: number }

/** What a saved set is checked against: the app's known ids and its own cleaners (prefs.ts). */
export interface Known {
  types: string[]
  indicators: string[]
  panes: string[]
  defaults: Record<string, IndCfg> // IND_DEFAULTS: settings keep only known keys with the default's type
  dfp: (v: unknown) => DfpOpts
  vp: (v: unknown) => VpOpts
  smc: (v: unknown) => SmcOpts
}

const isNum = (v: unknown): v is number => typeof v === 'number' && Number.isFinite(v)
const strings = (v: unknown): string[] => (Array.isArray(v) ? v.filter((x): x is string => typeof x === 'string') : [])
const obj = (v: unknown): Record<string, unknown> => (v && typeof v === 'object' && !Array.isArray(v) ? v as Record<string, unknown> : {})
export const cleanName = (v: unknown): string => (typeof v === 'string' ? v.trim().replace(/\s+/g, ' ').slice(0, 60) : '')

export function cleanSet(raw: unknown, k: Known): IndSet {
  const r = obj(raw)
  const indCfg: Record<string, IndCfg> = {}
  for (const [id, cfg] of Object.entries(obj(r.indCfg))) {
    const d = k.defaults[id]
    if (!d) continue
    const c: IndCfg = {}
    for (const [key, x] of Object.entries(obj(cfg))) if (key in d && typeof x === typeof d[key] && (typeof x !== 'number' || isNum(x))) c[key] = x as IndCfg[string]
    indCfg[id] = c
  }
  return {
    volume: r.volume === true,
    indicators: [...new Set(strings(r.indicators).filter((id) => k.indicators.includes(id)))],
    panes: [...new Set(strings(r.panes).filter((id): id is PaneId => k.panes.includes(id)))],
    dfp: k.dfp(r.dfp), vp: k.vp(r.vp), smc: k.smc(r.smc),
    indCfg,
    indOff: Object.fromEntries(Object.entries(obj(r.indOff)).map(([id, v]) => [id, strings(v)])),
    hidden: strings(r.hidden),
  }
}

/** Saved templates: unnamed ones dropped, the first of two with the same name kept. */
export function cleanTemplates(raw: unknown, k: Known): Template[] {
  const out: Template[] = []
  for (const t of Array.isArray(raw) ? raw : []) {
    const name = cleanName(obj(t).name)
    if (!name || out.some((x) => x.name === name)) continue
    out.push({ name, set: cleanSet(obj(t).set, k), saved: isNum(obj(t).saved) ? obj(t).saved as number : 0 })
  }
  return out
}

export function cleanLayouts(raw: unknown, k: Known): Layout[] {
  const out: Layout[] = []
  for (const l of Array.isArray(raw) ? raw : []) {
    const o = obj(l), name = cleanName(o.name)
    if (!name || out.some((x) => x.name === name) || typeof o.symbol !== 'string' || !o.symbol || typeof o.tf !== 'string' || !o.tf) continue
    out.push({
      name, symbol: o.symbol, tf: o.tf,
      type: (k.types.includes(o.type as string) ? o.type : k.types[0]) as ChartType,
      set: cleanSet(o.set, k), compare: [...new Set(strings(o.compare))].filter((s) => s !== o.symbol),
      saved: isNum(o.saved) ? o.saved : 0,
    })
  }
  return out
}

/** Replaces the entry with the same name, or adds it at the end. */
export const upsert = <T extends { name: string }>(list: T[], item: T): T[] =>
  list.some((x) => x.name === item.name) ? list.map((x) => (x.name === item.name ? item : x)) : [...list, item]

/** `name`, or `name (2)`, `name (3)`… when it is taken. */
export function uniqueName(name: string, taken: string[]): string {
  if (!taken.includes(name)) return name
  let n = 2
  while (taken.includes(`${name} (${n})`)) n++
  return `${name} (${n})`
}
