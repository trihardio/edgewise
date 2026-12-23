// A Desk answer = Markdown + one ```lemma JSON block (format: agents/_desk/report.md; answers saved before 2026-12-24 say ```edgewise). This splits the two and
// checks the block (desk/Report.tsx draws it). The JSON comes from a model, so every field is validated and anything malformed is dropped,
// never drawn. Pure TypeScript (no React), so `npm test` runs it under Node.
import type { Block } from '../lib/markdown'

export type Tone = 'good' | 'bad' | 'warn' | 'neutral'
export type LevelKind = 'entry' | 'stop' | 'target' | 'level'
export interface Metric { label: string; value: number | string; unit?: string; tone?: Tone; note?: string }
export interface Level { label: string; price: number; kind: LevelKind }
export interface BarItem { label: string; value: number; ref?: number }
export interface Bars { title: string; unit?: string; refLabel?: string; items: BarItem[] }
export interface ScoreItem { label: string; value: number; max: number }
export interface Scores { title: string; min?: number; items: ScoreItem[] }
export interface Check { label: string; pass: boolean; note?: string }
// the written answer's sections as graphics (Rassam, 2026-12-04: "way too much text"): component grades, bull and
// bear case, a valuation range chart and dated catalysts
export interface Grade { label: string; grade: string; tone?: Tone; note?: string }
export interface CasePoint { point: string; value?: string }
export interface Cases { bull: CasePoint[]; bear: CasePoint[] }
export interface ValRange { label: string; low: number; high: number }
export interface Valuation { price: number; fair?: number; items: ValRange[]; title?: string } // title: e.g. "Gold: 1-year range" (Pip)
export interface Catalyst { date: string; label: string; tone?: Tone }
export interface Report {
  headline?: string
  verdict?: string
  tone?: Tone
  metrics: Metric[]
  chart?: { symbol: string; tf: string; levels: Level[] }
  bars: Bars[]
  scores?: Scores
  checks: Check[]
  research?: { symbol: string } // the report draws the research pack for this symbol (research/ResearchPack.tsx)
  grades?: Grade[]
  cases?: Cases
  valuation?: Valuation
  timeline?: Catalyst[]
}
export interface Parsed { body: string; report: Report | null; problem?: string }

const FENCE = /```(?:lemma|edgewise)[^\n]*\n([\s\S]*?)```/g
const SYMBOL = /^[A-Za-z0-9]+:[\p{L}\p{N}._/=^!-]+$/u // the API's own rule (api/app.py SYMBOL_RE); '!' for futures (COMEX:GC1!)
const TFS = ['15m', '1h', '4h', '1d', '1w']
const TONES: Tone[] = ['good', 'bad', 'warn', 'neutral']
const KINDS: LevelKind[] = ['entry', 'stop', 'target', 'level']

type Obj = Record<string, unknown>
const obj = (v: unknown): Obj | undefined => (v && typeof v === 'object' && !Array.isArray(v) ? (v as Obj) : undefined)
const list = (v: unknown, max: number): Obj[] =>
  Array.isArray(v) ? v.flatMap((x): Obj[] => { const o = obj(x); return o ? [o] : [] }).slice(0, max) : []
const str = (v: unknown, max = 160) => (typeof v === 'string' && v.trim() ? v.trim().slice(0, max) : undefined)
const num = (v: unknown) => (typeof v === 'number' && Number.isFinite(v) ? v : undefined)
const pick = <T extends string>(v: unknown, from: readonly T[]) => (from.includes(v as T) ? (v as T) : undefined)
const drop = <T extends object>(o: T) => Object.fromEntries(Object.entries(o).filter(([, v]) => v !== undefined)) as T

/** Split the answer; the last ```lemma block wins and every block is removed from the text. */
export function parseAnswer(src: string): Parsed {
  const blocks = [...src.matchAll(FENCE)]
  const body = src.replace(FENCE, '').trim()
  if (!blocks.length) return { body, report: null }
  try {
    return { body, report: toReport(JSON.parse(blocks[blocks.length - 1][1])) }
  } catch (e) {
    return { body, report: null, problem: `The chart data in this answer is not valid JSON (${e instanceof Error ? e.message : String(e)}).` }
  }
}

export function toReport(raw: unknown): Report {
  const r = obj(raw)
  if (!r) throw new Error('the block is not a JSON object')
  const c = obj(r.chart)
  const symbol = str(c?.symbol, 60), tf = pick(c?.tf, TFS)
  const chart = c && symbol && SYMBOL.test(symbol) && tf
    ? {
        symbol, tf,
        levels: list(c.levels, 8).flatMap((l): Level[] => {
          const price = num(l.price), label = str(l.label, 40)
          return price !== undefined && price > 0 && label ? [{ label, price, kind: pick(l.kind, KINDS) ?? 'level' }] : []
        }),
      }
    : undefined
  const rs = str(obj(r.research)?.symbol, 60)
  const s = obj(r.scores)
  const scoreItems = list(s?.items, 12).flatMap((i): ScoreItem[] => {
    const value = num(i.value), max = num(i.max), label = str(i.label, 80)
    return label && value !== undefined && max !== undefined && max > 0 && value >= 0 ? [{ label, value: Math.min(value, max), max }] : []
  })
  const grades = list(r.grades, 8).flatMap((g): Grade[] => {
    const label = str(g.label, 40), grade = str(g.grade, 24)
    return label && grade ? [drop({ label, grade, tone: pick(g.tone, TONES), note: str(g.note, 80) })] : []
  })
  const points = (v: unknown) => list(v, 4).flatMap((p): CasePoint[] => {
    const point = str(p.point, 140)
    return point ? [drop({ point, value: str(p.value, 24) })] : []
  })
  const cs = obj(r.cases), bull = points(cs?.bull), bear = points(cs?.bear)
  const v = obj(r.valuation), price = num(v?.price), fair = num(v?.fair)
  const ranges = list(v?.items, 6).flatMap((i): ValRange[] => {
    const label = str(i.label, 40), low = num(i.low), high = num(i.high)
    return label && low !== undefined && high !== undefined && low > 0 && high >= low ? [{ label, low, high }] : []
  })
  const timeline = list(r.timeline, 8).flatMap((t): Catalyst[] => {
    const date = str(t.date, 24), label = str(t.label, 100)
    return date && label ? [drop({ date, label, tone: pick(t.tone, TONES) })] : []
  })
  return drop({
    headline: str(r.headline, 240),
    verdict: str(r.verdict, 16)?.toUpperCase(),
    tone: pick(r.tone, TONES),
    metrics: list(r.metrics, 6).flatMap((m): Metric[] => {
      const label = str(m.label, 40), value = num(m.value) ?? str(m.value, 24)
      return label && value !== undefined
        ? [drop({ label, value, unit: str(m.unit, 8), tone: pick(m.tone, TONES), note: str(m.note, 80) })]
        : []
    }),
    chart,
    bars: list(r.bars, 3).flatMap((b): Bars[] => {
      const items = list(b.items, 12).flatMap((i): BarItem[] => {
        const label = str(i.label, 40), value = num(i.value)
        return label && value !== undefined ? [drop({ label, value, ref: num(i.ref) })] : []
      })
      const title = str(b.title, 80)
      return title && items.length ? [drop({ title, unit: str(b.unit, 8), refLabel: str(b.ref_label, 30), items })] : []
    }),
    scores: scoreItems.length ? drop({ title: str(s?.title, 60) ?? 'Score', min: num(s?.min), items: scoreItems }) : undefined,
    checks: list(r.checks, 20).flatMap((k): Check[] => {
      const label = str(k.label, 80)
      return label && typeof k.pass === 'boolean' ? [drop({ label, pass: k.pass, note: str(k.note, 80) })] : []
    }),
    research: rs && SYMBOL.test(rs) ? { symbol: rs } : undefined,
    grades: grades.length ? grades : undefined,
    cases: bull.length || bear.length ? { bull, bear } : undefined,
    valuation: price !== undefined && price > 0 && ranges.length
      ? drop({ price, fair: fair !== undefined && fair > 0 ? fair : undefined, items: ranges, title: str(v?.title, 80) }) : undefined,
    timeline: timeline.length ? timeline : undefined,
  })
}

/** A verdict arrives in capitals ("NO EDGE"); on screen it reads as words ("No edge"). */
export const sayVerdict = (v: string) => {
  const t = v.split(' ').map((w) => (/^[A-Z]{2,}$/.test(w) ? w.toLowerCase() : w)).join(' ')
  return t.charAt(0).toUpperCase() + t.slice(1)
}

export interface Section { title: string; blocks: Block[] }
/** The written answer cut at its highest heading level: what comes before the first heading, then one section each. */
export function sections(blocks: Block[]): { intro: Block[]; list: Section[] } {
  const top = Math.min(...blocks.flatMap((b) => (b.kind === 'h' ? [b.level] : [])))
  const intro: Block[] = [], list: Section[] = []
  for (const b of blocks) {
    if (b.kind === 'h' && b.level === top) list.push({ title: b.text, blocks: [] })
    else (list.length ? list[list.length - 1].blocks : intro).push(b)
  }
  return { intro, list }
}

/** Reward in R for each target when the levels hold exactly one entry and one stop; null otherwise. */
export function rMultiples(levels: Level[]): Map<Level, number> | null {
  const entry = levels.filter((l) => l.kind === 'entry'), stop = levels.filter((l) => l.kind === 'stop')
  if (entry.length !== 1 || stop.length !== 1) return null
  const risk = entry[0].price - stop[0].price
  if (risk === 0) return null
  return new Map(levels.filter((l) => l.kind === 'target').map((t) => [t, (t.price - entry[0].price) / risk]))
}

/** True when the report has anything to draw. */
export const hasVisuals = (r: Report) =>
  !!(r.metrics.length || r.chart || r.bars.length || r.scores || r.checks.length || r.research
    || r.grades || r.cases || r.valuation || r.timeline)
