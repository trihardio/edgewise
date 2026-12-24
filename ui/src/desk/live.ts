// What a running bot is doing, as the Desk shows it: the backend's events (GET /api/bots/live/<key>) folded into a list
// of steps. Pure functions, no React, so they are tested on their own (tests/live.test.ts).
export type LiveKind = 'search' | 'crawl' | 'read' | 'scan' | 'write' | 'delegate' | 'plan' | 'compute' | 'tool'
export type StepKind = LiveKind | 'think' | 'say'

/** `t`: when it happened, in ms on the backend's clock. */
export type LiveEvent = { t?: number } & (
  | { type: 'live'; key: string } // what GET /api/bots/live/<key> needs to follow this run again
  | { type: 'start'; bot: string; model: string; team: string[]; run_id?: string }
  | { type: 'step'; id: string; tool: string; kind: LiveKind; label: string; detail: string; sub: string | null; target?: string; lines?: string[] }
  | { type: 'step_done'; id: string; ok: boolean; detail?: string; out?: StepOut }
  | ({ type: 'doc'; id: string } & DocPage)
  | { type: 'think'; sub: string | null; text?: string }
  | { type: 'say'; chars: number; sub: string | null }
  | { type: 'result'; ok: boolean; result: string; duration_s: number; cost_usd: number | null }
  | { type: 'error'; status: number; message: string })

/** A line the backend's word rules marked (research/company_docs.py): `line` indexes DocPage.lines, start-end the word. */
export interface DocHit { line: number; start: number; end: number; cat: string; tone: '' | '+' | '-' }

/** One company page a run read: its marked lines with a line either side (null where text was left out), or why it was
 * not read. `found` counts every mark on the page; `hits` are the ones sent (at most 40). */
export interface DocPage {
  url: string
  source: string
  title?: string
  lines?: (string | null)[]
  hits?: DocHit[]
  found?: number
  tally?: Record<string, number>
  pages?: (number | null)[] // a PDF: the page each shown line is on
  pdf_pages?: number
  error?: string
  cached?: string // when the copy being replayed was read
}

/** What a finished tool call gave back (core/claude_cli.py _output), cut down: a note's lines from line `start`, a web
 * search's results, the matches or files of a vault search (`notes`: the vault notes among them), a command's last
 * lines. For a Write or Edit, the lines it wrote. Real text from the run's stream, never invented. */
export interface StepOut {
  lines?: string[]
  start?: number
  links?: { title: string; url: string }[]
  notes?: string[]
}

export interface Step {
  id: string
  kind: StepKind
  label: string
  detail: string
  sub: string | null // the teammate doing it, when it is not the bot itself
  status: 'running' | 'done' | 'failed'
  at: number
  end?: number
  docs?: DocPage[] // the company pages read so far (the `docs` step)
  target?: string // the whole file, query, address, pattern or command it works on (`detail` is cut short)
  out?: StepOut
  text?: string // thinking: the newest 700 characters, when the model sends its thinking
}

const THOUGHT = 700
const addThought = (had: string | undefined, text: string) => (had ? `${had} ${text}` : text).slice(-THOUGHT)

export const hostOf = (url: string) => { try { return new URL(url).hostname.replace(/^www\./, '') } catch { return url } }

const quiet = (k: StepKind) => k === 'think' || k === 'say'

/** Closes the trailing "thinking" or "writing" step, since a tool call (or the other of the two) takes over. */
function settle(steps: Step[], now: number): Step[] {
  const last = steps[steps.length - 1]
  return last && quiet(last.kind) && last.status === 'running' ? [...steps.slice(0, -1), { ...last, status: 'done', end: now }] : steps
}

export function applyEvent(steps: Step[], ev: LiveEvent, now: number): Step[] {
  switch (ev.type) {
    case 'step':
      return [...settle(steps, now), {
        id: ev.id, kind: ev.kind, label: ev.label, detail: ev.detail, sub: ev.sub, status: 'running', at: now,
        ...(ev.target ? { target: ev.target } : {}), ...(ev.lines?.length ? { out: { lines: ev.lines } } : {}),
      }]
    case 'doc': {
      const { type: _type, id, ...page } = ev
      return steps.map((s) => (s.id === id ? { ...s, docs: [...(s.docs ?? []), page], detail: hostOf(page.url) } : s))
    }
    case 'step_done':
      return steps.map((s) => (s.id === ev.id && s.status === 'running'
        ? { ...s, status: ev.ok ? 'done' : 'failed', end: now, ...(ev.detail ? { detail: ev.detail } : {}), ...(ev.out ? { out: ev.out } : {}) } : s))
    case 'think':
    case 'say': {
      const kind: StepKind = ev.type === 'think' ? 'think' : 'say'
      const last = steps[steps.length - 1]
      if (last && last.kind === kind && last.status === 'running' && last.sub === ev.sub) {
        if (ev.type === 'say') return [...steps.slice(0, -1), { ...last, detail: `${ev.chars} characters` }]
        return ev.text ? [...steps.slice(0, -1), { ...last, text: addThought(last.text, ev.text) }] : steps
      }
      return [...settle(steps, now), {
        id: `${kind}-${steps.length}`, kind, label: kind === 'think' ? 'Thinking it through' : 'Writing the answer',
        detail: ev.type === 'say' ? `${ev.chars} characters` : '', sub: ev.sub, status: 'running', at: now,
        ...(ev.type === 'think' && ev.text ? { text: addThought(undefined, ev.text) } : {}),
      }]
    }
    default:
      return steps
  }
}

/** The run is over: nothing is still in progress. */
export const finishAll = (steps: Step[], now: number): Step[] =>
  steps.map((s) => (s.status === 'running' ? { ...s, status: 'done', end: s.end ?? now } : s))

/** What the stage shows: the latest step still running, else the last one that ran, else thinking. */
export function current(steps: Step[]): Step | null {
  for (let i = steps.length - 1; i >= 0; i--) if (steps[i].status === 'running') return steps[i]
  return steps[steps.length - 1] ?? null
}

/** "research-technicals" as shown to a person. */
export const prettySub = (name: string) => name.replace(/[-_]/g, ' ')

const cut = (t: string, n = 70) => (t.length > n ? t.slice(0, n - 1).trimEnd() + '…' : t)
const fileName = (path: string) => (path.split('/').pop() ?? path).replace(/\.(md|ya?ml|json|csv|py|txt)$/, '')

/** A step as a person would say it: what the bot is reading or asking now, never a tool's name. The labels compared here
 * are the backend's (core/claude_cli.py); one it words well already is kept. */
export function inWords(s: Step): string {
  const t = (s.target || s.detail).trim()
  switch (s.kind) {
    case 'search': return t ? `Searching the web for “${cut(t)}”` : 'Searching the web'
    case 'crawl': return s.label === 'Reading a web page' && t ? `Reading a page on ${hostOf(t)}` : s.label
    case 'read': return t ? `Reading “${cut(fileName(t))}”` : s.label
    // a search pattern full of symbols means nothing to a reader
    case 'scan': return t && s.label === 'Searching the vault' && !/[\\^$*+?()[\]{}|]/.test(t) ? `Looking through the notes for “${cut(t)}”` : 'Looking through the notes'
    case 'write': return t ? `Writing “${cut(fileName(t))}”` : s.label
    case 'delegate': return t ? `Asking the ${prettySub(t)} helper` : 'Asking a helper'
    case 'compute': return s.label !== 'Running a command' ? s.label : /(lemma|edgewise) app\b/.test(t) ? "Reading the app's own numbers" : 'Working out the numbers'
    default: return s.label
  }
}

// ── what a step gave back, in words a friend can read ────────────────────────
// A tool answers in JSON, YAML, Markdown, paths and code. Only the run's own words are shown: the marks go, nothing is added.

const FILE = String.raw`(?:[\w.,&()'’ -]+/)*[\w.,&()'’ -]+\.(?:md|ya?ml|json|jsonl|csv|py|tsx?|js|sh|txt|css|html)`
const MATCH = new RegExp(`^(${FILE})(?::|-)(\\d+)(?::|-)\\s?(.*)$`) // a search match: file:line:text
const PATH = new RegExp(`^/?${FILE}(?::\\d+)?$`)
const CODE_FILE = /\.(py|tsx?|js|sh|css|html)$/
const DATA_FILE = /\.(json|jsonl|ya?ml|toml|csv)$/
const CODE = /^(import|from|export|const|let|var|def|class|return|async|await|function|if|elif|else|for|while|try|except|with|raise|assert|print|interface|type|echo|cd|sed|grep|git)\b.*[=(){}[\];:'"]|=>|\)\s*[;{:]$|[;{]$|^[\w.\][]+\s*[+\-*/|]?=\s*\S|^[@$}\])]|^Traceback|^File "|&&|\$\(|^\w+(\.\w+)*\(.*\)$|^import [\w.]+$|\w\.\w+\(|\w\([[{]| [=!]= /
const YES_NO = /^(true|false|null|none|yes|no|~|""|\[\]|\{\})$/i
const WORDS_ONLY = /^(title|headline|name|summary|text|note|reason|description|message|quote|verdict|source|publisher|question|answer|about)s?$/i

/** "stop_pct" and "openInterest" as a person writes them. */
const keyWords = (k: string) => { const w = k.replace(/([a-z\d])([A-Z])/g, '$1 $2').replace(/[_-]+/g, ' ').trim().toLowerCase(); return w.charAt(0).toUpperCase() + w.slice(1) }

/** Unix time (seconds or milliseconds) or an ISO time, as a date; anything else stays as it is. */
function dated(v: string): string {
  const n = /^\d{10}(\d{3})?(\.\d+)?$/.test(v) ? Number(v) * (v.replace(/\..*/, '').length === 13 ? 1 : 1000) : /^\d{4}-\d\d-\d\d[T ]\d\d:\d\d/.test(v) ? Date.parse(v.replace(' ', 'T')) : NaN
  return n > 6e11 && n < 4.2e12 ? new Date(n).toLocaleString('en-GB', { day: 'numeric', month: 'short', year: 'numeric', hour: '2-digit', minute: '2-digit' }) : v
}

/** Markdown, links and paths out of a piece of prose. */
export function plainText(t: string): string {
  return t.replace(/<!--.*?-->|<\/?[a-z][^>]*>/gi, ' ').replace(/!\[[^\]]*\]\([^)]*\)/g, ' ').replace(/!?\[\[(?:[^\]|]*\|)?([^\]]*)\]\]/g, '$1')
    .replace(/\[([^\]]+)\]\([^)]*\)/g, '$1').replace(/https?:\/\/[^\s)>"']+/g, (u) => hostOf(u)).replace(/^\s*(#{1,6}|>+|[-*+•])\s+/, '').replace(/^\[[ xX]\]\s+/, '')
    .replace(/(\*\*|__|~~|`+)/g, '').replace(/(^|\s)[*_](\S[^*_]*\S|\S)[*_](?=\W|$)/g, '$1$2')
    .replace(/(?<![\w/])(?:~?\/|(?:src|vault|config|data|ui|scripts|agents|strategies|tests|docs|workflows|desktop)\/)[\w./-]*\w\/?/g, (p) => fileName(p.replace(/\/$/, '')))
    .replace(/\b(?=[a-f\d]*\d)[a-f\d]{12,}\b/g, ' ').replace(/(?<=[a-z\d])_(?=[a-z\d])/gi, ' ').replace(/\\n/g, ' ').replace(/\s+/g, ' ').trim()
}

/** A file's name without the ids and underscores a program puts in it. */
const noteName = (path: string) => fileName(path).replace(/(^|[._-])(?=[a-f\d]*\d)[a-f\d]{12,}(?=[._-]|$)/g, '').replace(/^batch\./, '').replace(/_+/g, ' ').trim()

/** One `key: value` of a data file, or '' when it says nothing to a reader. */
function pair(key: string, raw: string): string {
  const v = raw.trim().replace(/,$/, '').replace(/^["']|["']$/g, '').trim()
  if (!v || /^[[{|>]/.test(v) || YES_NO.test(v) || /^[0-9a-f]{16,}$/i.test(v)) return ''
  const said = plainText(dated(v))
  return !said ? '' : WORDS_ONLY.test(key) && /[a-z]{2}/i.test(said) ? said : `${keyWords(key)}: ${said}`
}

/** One line of a tool's answer, or '' when nothing in it is for a reader. */
function plainLine(line: string, data: boolean, code: boolean): string {
  let t = line.trim()
  if (!/[\p{L}\d]/u.test(t)) return '' // rules, brackets, table borders
  const pairs = [...t.matchAll(/"([\w .-]+)"\s*:\s*("(?:[^"\\]|\\.)*"|[^,{}[\]]+)/g)]
  if (pairs.length && /^[{["]/.test(t)) return [...new Set(pairs.map((m) => pair(m[1], m[2])).filter(Boolean))].slice(0, 4).join(' · ')
  if (/^"[\w .-]+"\s*:/.test(t)) return ''
  if (PATH.test(t)) return noteName(t.replace(/:\d+$/, ''))
  if (code) return /^(#|\/\/|\*|\/\*\*?)\s*\S+ \S+/.test(t) ? plainText(t.replace(/^(#|\/\/|\*|\/\*\*?)\s*/, '').replace(/\*\/$/, '')) : ''
  if (/^\|.*\|$/.test(t)) return t.slice(1, -1).split('|').map(plainText).filter((c) => /[\p{L}\d]/u.test(c)).join(' · ')
  t = t.replace(/^-\s+(?=[\w"'])/, '')
  const yaml = /^([a-z][\w-]*)\s*:(?:\s+(.*))?$/.exec(t)
  if (yaml && (data || /_/.test(yaml[1]))) return yaml[2] ? pair(yaml[1], yaml[2]) : ''
  if (data) { t = t.replace(/^#\s*/, '').replace(/,$/, '').replace(/^(["'])(.*)\1$/, '$2'); if (YES_NO.test(t)) return '' }
  if (CODE.test(t)) return ''
  t = plainText(t.split(/\s+/).map(dated).join(' '))
  const words = t.replace(/[^\p{L}\d]/gu, '').length, marks = t.replace(/[\p{L}\d\s.,:%()'’"+-]/gu, '').length
  return words < t.replace(/\s/g, '').length * 0.5 || marks > t.length * 0.25 ? '' : t
}

export interface PlainRow { text: string; from?: string } // `from`: the note a match came from

/** What came back from a step, as rows a friend can read. Empty when it was all figures, code or marks. */
export function plainRows(s: Pick<Step, 'kind' | 'target' | 'out'>): PlainRow[] {
  const target = s.kind === 'compute' ? '' : (s.target ?? ''), out: PlainRow[] = []
  let front = s.kind !== 'compute' && (s.out?.lines ?? [])[0]?.trim() === '---' && (s.out?.start ?? 1) === 1, fence = false
  for (const [i, raw] of (s.out?.lines ?? []).entries()) {
    if (front) { if (i && raw.trim() === '---') front = false; continue } // a note's frontmatter
    if (/^\s*(```|~~~)/.test(raw)) { fence = !fence; continue }
    if (fence) continue
    const m = MATCH.exec(raw.trim()), file = m?.[1] ?? target
    const text = plainLine(m ? m[3] : raw.replace(s.kind === 'scan' ? /^\s*\d+(:(?!\d)|-(?=\s))/ : /^\s*\d+:(?!\d)/, ''), DATA_FILE.test(file), CODE_FILE.test(file))
    const from = m && s.kind === 'scan' ? noteName(m[1]) : undefined
    if (text && !out.some((r) => r.text === text && r.from === from)) out.push(from ? { text, from } : { text })
  }
  return out
}

/** The name over a step's text: the note, the site, or the words it looks for; '' when only the sentence above the picture can say it. */
export function plainHead(s: Pick<Step, 'kind' | 'target' | 'detail'>): { name: string; place: string } {
  const t = (s.target || s.detail).trim()
  if (s.kind === 'read' || s.kind === 'write') {
    const dirs = t.split('/').slice(0, -1), vault = dirs.lastIndexOf('vault')
    return { name: fileName(t), place: vault < 0 ? '' : dirs.slice(vault + 1).map((d) => d.replace(/^\d+-/, '').replace(/-/g, ' ')).join(', ') }
  }
  if (s.kind === 'crawl') return { name: t ? hostOf(t) : '', place: '' }
  if (s.kind === 'search') return { name: t.replace(/\bsite:(\S+)/g, 'on $1').replace(/"/g, '').replace(/\s+/g, ' '), place: '' }
  if (s.kind === 'scan') {
    if (/\*\.|\*\*|^[\w./-]+\/[\w./*-]*$/.test(t)) return { name: '', place: '' } // file names, not words
    const words = t.replace(/\(\?[:=!i<]*|\\[a-zA-Z]|\[[^\]]*\]|\{[^}]*\}/g, ' ').split(/[^\p{L}\d'’ -]+/u).map((w) => w.trim()).filter((w) => /\p{L}{2}/u.test(w))
    return { name: [...new Set(words)].slice(0, 6).join(', '), place: '' }
  }
  return { name: '', place: '' }
}

/** The last few things it finished, newest first, said once each. */
export function lately(steps: Step[], n = 3): string[] {
  const out: string[] = []
  for (let i = steps.length - 1; i >= 0 && out.length < n; i--) {
    const s = steps[i]
    if (s.status !== 'done' || quiet(s.kind) || s.kind === 'plan') continue
    const w = inWords(s)
    if (!out.includes(w)) out.push(w)
  }
  return out
}

// ── the run at a glance: tallies, one lane per teammate, the phases ─────────

export interface Tally { search: number; crawl: number; read: number; compute: number; write: number; failed: number }

/** How much work of each kind the steps did (searches, pages fetched, notes read, commands, notes written, refusals). */
export function tally(steps: Step[]): Tally {
  const t: Tally = { search: 0, crawl: 0, read: 0, compute: 0, write: 0, failed: 0 }
  for (const s of steps) {
    if (s.id === 'pack') continue
    if (s.docs) { t.crawl += s.docs.filter((d) => !d.error).length; continue } // one step, many pages
    if (s.kind === 'search') t.search++
    else if (s.kind === 'crawl') t.crawl++
    else if (s.kind === 'read' || s.kind === 'scan') t.read++
    else if (s.kind === 'compute') t.compute++
    else if (s.kind === 'write') t.write++
    if (s.status === 'failed') t.failed++
  }
  return t
}

/** The name a teammate runs under: "fundamentals" of bot "research" is "research-fundamentals"; a borrowed
 * "research.fundamentals" keeps its owner's name. Same rule as the backend (claude_cli._claude_name). */
export const laneKey = (botId: string, name: string) => (name.includes('.') ? name.replace('.', '-') : `${botId}-${name}`)

export interface Lane {
  key: string
  name: string
  status: 'waiting' | 'working' | 'done' | 'failed' | 'unused'
  at?: number
  end?: number
  doing: Step | null // its latest step still running, else its latest step
  tally: Tally
  steps: number
}

/** One lane per teammate: waiting until the bot briefs it, working, then done (or failed); a teammate never briefed in a
 * finished run was not used. Briefed teammates come first, in the order they were briefed. */
export function lanes(steps: Step[], botId: string, team: string[], running = true): Lane[] {
  const out: Lane[] = team.map((name) => {
    const key = laneKey(botId, name)
    const briefs = steps.filter((s) => s.kind === 'delegate' && s.detail === key) // briefed again: one lane, the whole span
    const last = briefs[briefs.length - 1]
    const busy = briefs.some((b) => b.status === 'running')
    const own = steps.filter((s) => s.sub === key)
    const live = [...own].reverse().find((s) => s.status === 'running')
    return {
      key, name: prettySub(name.replace('.', ' ')),
      status: !last ? (running ? 'waiting' : 'unused') : busy ? 'working' : last.status === 'failed' ? 'failed' : 'done',
      at: briefs[0]?.at, end: busy ? undefined : last?.end, doing: live ?? own[own.length - 1] ?? null, tally: tally(own), steps: own.length,
    }
  })
  return out.sort((a, b) => (a.at ?? Infinity) - (b.at ?? Infinity))
}

export interface Phase { id: 'pack' | 'plan' | 'team' | 'answer'; label: string; status: 'pending' | 'active' | 'done' | 'failed'; note: string }

/** Where the run is: the data pack (when there was one), planning, the team at work (bots with a team), the answer.
 * One phase is current; the ones before it are done, the ones after pending. */
export function phases(steps: Step[], status: 'running' | 'done' | 'error', hasTeam: boolean): Phase[] {
  const running = status !== 'done' // a failed run keeps the phase it failed in
  const pack = steps.find((s) => s.id === 'pack')
  const docs = steps.find((s) => s.id === 'docs') // the company's own pages: part of the data pack
  const briefs = steps.filter((s) => s.kind === 'delegate' && !s.sub)
  const done = briefs.filter((b) => b.status !== 'running').length
  const last = steps[steps.length - 1]
  const list: Omit<Phase, 'status'>[] = [
    ...(pack || docs ? [{ id: 'pack' as const, label: 'Gathering the data', note: pack?.status === 'failed' ? 'not available' : '' }] : []),
    { id: 'plan', label: hasTeam ? 'Planning' : 'Working', note: '' },
    ...(hasTeam ? [{ id: 'team' as const, label: 'Helpers at work', note: briefs.length ? `${done} of ${briefs.length} done` : '' }] : []),
    { id: 'answer', label: 'Writing the answer', note: '' },
  ]
  let cur: Phase['id'] | null = null
  if (running) {
    if (pack?.status === 'running' || docs?.status === 'running') cur = 'pack'
    else if (hasTeam && done < briefs.length) cur = 'team'
    else if (hasTeam && briefs.length) cur = 'answer'
    else if (!hasTeam && last && !last.sub && last.kind === 'say' && last.status === 'running' && steps.some((s) => s.kind !== 'say' && s.kind !== 'think' && s.id !== 'pack' && s.id !== 'docs')) cur = 'answer'
    else cur = 'plan'
  }
  const at = cur ? list.findIndex((p) => p.id === cur) : list.length
  return list.map((p, i): Phase => {
    if (p.id === 'pack' && pack?.status === 'failed') return { ...p, status: 'failed' }
    if (p.id === 'team' && status === 'done' && !briefs.length) return { ...p, status: 'pending', note: 'not used' }
    return { ...p, status: i < at ? 'done' : i > at ? 'pending' : status === 'error' ? 'failed' : 'active' }
  })
}

// ── the content view and the brain (Activity's StepView and BrainTrail) ──────

const VIEWED: StepKind[] = ['read', 'write', 'search', 'crawl', 'scan', 'compute']
/** A step whose content the live view can show: a note, a search, a page, matches, a command, or thinking text. */
export const hasView = (s: Step) => (s.kind === 'think' ? !!s.text : VIEWED.includes(s.kind) && !!(s.out || s.target))

/** What the content view shows: the step under way when it has content; while the bot thinks without sending its
 * thoughts, the last step that had some (what it is thinking about); otherwise nothing (the animated scene plays). */
export function focusOf(steps: Step[], cur: Step | null): Step | undefined {
  if (!cur) return undefined
  if (hasView(cur)) return cur
  if (cur.kind !== 'think') return undefined
  for (let i = steps.length - 1; i >= 0; i--) if (hasView(steps[i])) return steps[i]
  return undefined
}

export interface Touch { path: string; how: 'read' | 'wrote' | 'found' }
/** The vault notes a run went through, in the order it reached them: read, written, or found by a vault search. A
 * note found first and read later moves to where it was read. */
export function notesTouched(steps: Step[]): Touch[] {
  const seen = new Map<string, Touch>()
  for (const s of steps) {
    const path = s.target
    if ((s.kind === 'read' || s.kind === 'write') && path?.startsWith('vault/') && path.endsWith('.md')) {
      const had = seen.get(path)
      if (!had || had.how === 'found') { seen.delete(path); seen.set(path, { path, how: s.kind === 'read' ? 'read' : 'wrote' }) }
    }
    for (const n of s.out?.notes ?? []) if (!seen.has(n)) seen.set(n, { path: n, how: 'found' })
  }
  return [...seen.values()]
}

export interface Catch { label: string; state: 'found' | 'read' | 'now' }
/** The page the crawler walks (pageScene.ts): the company page being read, else the newest page or list of search results
 * that gave text back. Null while there is too little of it to walk on. */
export interface PageText { site: string; lines: string[]; marks: string[]; asked: string[] } // asked: the coin or stock of the question, lower case

const SAME = [['btc', 'bitcoin', 'xbt'], ['eth', 'ethereum', 'ether'], ['sol', 'solana'], ['xrp', 'ripple'], ['doge', 'dogecoin'], ['ada', 'cardano'], ['avax', 'avalanche'], ['link', 'chainlink'], ['ltc', 'litecoin'], ['trx', 'tron'], ['hype', 'hyperliquid'],
  ['gold', 'xau', 'xauusd', 'emas'], ['silver', 'xag', 'xagusd'], ['oil', 'crude', 'brent', 'wti'], ['ihsg', 'jci', 'composite'], ['dxy', 'dollar'], ['bbri', 'bri'], ['bbca', 'bca'], ['bmri', 'mandiri'], ['bbni', 'bni'], ['aapl', 'apple'], ['nvda', 'nvidia'], ['tsla', 'tesla'], ['msft', 'microsoft'], ['googl', 'google', 'alphabet'], ['amzn', 'amazon']]
const NOT_A_TICKER = new Set('AI API ATH ATR BUY CEO CPI ETF EPS EUR FED FOMC GDP IDR IDX IPO LONG MACD NOT NYSE OI PE ROE RSI SELL SHORT THE TP US USA USD USDT UTC WIB YOY'.split(' '))
/** The words that name what a question is about: tickers as typed (BBRI, IDX:BBRI, BTCUSDT, $sol), a coin, stock or metal named in
 * plain words, and the other names of each. */
export function askedFor(task: string): string[] {
  const said = new Set<string>()
  for (const m of task.matchAll(/\$([a-z][a-z0-9]{1,11})\b|\b(?:[A-Z]{2,8}:)?([A-Z][A-Z0-9]{1,14})(?:\.P)?\b/gi)) {
    const t = m[1] ?? m[2], typed = m[1] || t === t.toUpperCase() ? t.toUpperCase().replace(/(?<=..)(USDT|USDC)$/, '') : ''
    if (typed && !NOT_A_TICKER.has(typed)) said.add(typed.toLowerCase())
    else if (SAME.some((g) => g.includes(t.toLowerCase()))) said.add(t.toLowerCase())
  }
  return [...new Set([...said].flatMap((w) => SAME.find((g) => g.includes(w)) ?? [w]))]
}

export function pageText(steps: Step[], task = ''): PageText | null {
  const asked = askedFor(task)
  for (const s of [...steps].reverse()) {
    const doc = [...(s.docs ?? [])].reverse().find((d) => d.lines?.some(Boolean))
    if (doc) return { site: hostOf(doc.url), lines: doc.lines!.filter((l): l is string => !!l), marks: (doc.hits ?? []).flatMap((h) => doc.lines![h.line]?.slice(h.start, h.end) ?? []), asked }
    if (s.kind !== 'crawl' && s.kind !== 'search') continue
    const links = s.out?.links ?? [], lines = links.length ? links.map((l) => `${l.title} (${hostOf(l.url)})`) : plainRows(s).map((r) => r.text)
    if (lines.join(' ').length > 160) return { site: links.length ? 'Search results' : hostOf(s.target ?? ''), lines, marks: [], asked }
  }
  return null
}

/** The sites a run has come across, one per site in the order it met them: found by a search, opened, or open now. Past
 * `max` the oldest ones it never opened go first. A page that failed to open stays only found. */
export function catches(steps: Step[], max = 12): Catch[] {
  const seen = new Map<string, Catch['state']>()
  const RANK = { found: 0, read: 1, now: 2 }
  const add = (url: string, state: Catch['state']) => {
    const site = hostOf(url), had = seen.get(site)
    if (site && (!had || RANK[state] > RANK[had])) seen.set(site, state)
  }
  for (const s of steps) {
    for (const l of s.kind === 'search' ? s.out?.links ?? [] : []) add(l.url, 'found')
    for (const d of s.docs ?? []) if (!d.error) add(d.url, 'read')
    if (s.kind === 'crawl' && s.target?.startsWith('http') && s.status !== 'failed') add(s.target, s.status === 'running' ? 'now' : 'read')
  }
  const all = [...seen].map(([label, state]) => ({ label, state }))
  while (all.length > max) all.splice(Math.max(0, all.findIndex((c) => c.state === 'found')), 1)
  return all
}
