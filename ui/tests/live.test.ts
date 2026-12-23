import assert from 'node:assert/strict'
import { test } from 'node:test'
import { applyEvent, askedFor, catches, current, finishAll, focusOf, inWords, lanes, lately, notesTouched, pageText, phases, plainHead, plainRows, plainText, tally, type LiveEvent, type Step } from '../src/desk/live.ts'

const run = (events: LiveEvent[]) => events.reduce<Step[]>((steps, ev, i) => applyEvent(steps, ev, 1000 + i), [])
const step = (id: string, kind: 'read' | 'crawl' = 'read', sub: string | null = null): LiveEvent =>
  ({ type: 'step', id, tool: 'x', kind, label: id, detail: '', sub })

test('a tool call starts a running step and its result closes it', () => {
  const s = run([step('a'), { type: 'step_done', id: 'a', ok: true }])
  assert.equal(s.length, 1)
  assert.equal(s[0].status, 'done')
  assert.equal(s[0].end, 1001)
})

test('a failed tool call is marked failed, and an unknown id changes nothing', () => {
  const s = run([step('a'), { type: 'step_done', id: 'zzz', ok: true }, { type: 'step_done', id: 'a', ok: false }])
  assert.equal(s[0].status, 'failed')
})

test('thinking and writing keep one running step each, and a tool call closes them', () => {
  const s = run([
    { type: 'think', sub: null }, { type: 'think', sub: null },
    { type: 'say', chars: 10, sub: null }, { type: 'say', chars: 25, sub: null },
    step('a'),
  ])
  assert.deepEqual(s.map((x) => [x.kind, x.status]), [['think', 'done'], ['say', 'done'], ['read', 'running']])
  assert.equal(s[1].detail, '25 characters')
})

test('steps run in parallel stay open, and the stage follows the latest one running', () => {
  const s = run([step('a'), step('b', 'crawl'), { type: 'step_done', id: 'b', ok: true }])
  assert.deepEqual(s.map((x) => x.status), ['running', 'done'])
  assert.equal(current(s)?.id, 'a') // b finished, a is still going
  assert.equal(current(finishAll(s, 2000))?.id, 'b') // run over: the last step that ran
  assert.equal(current([]), null)
})

test('work done by a teammate keeps its name', () => {
  assert.equal(run([step('a', 'read', 'research-technicals')])[0].sub, 'research-technicals')
})

// ── the run at a glance (2026-11-24) ──

test('lanes follow each teammate from waiting to done, and phases track the run', () => {
  const team = ['fundamentals', 'technicals', 'news.collector']
  let s: Step[] = []
  const at = (ev: LiveEvent, t: number) => { s = applyEvent(s, ev, t) }
  at({ type: 'step', id: 'pack', tool: 'pack', kind: 'crawl', label: 'Gathering the data pack', detail: '', sub: null }, 0)
  assert.deepEqual(phases(s, 'running', true).map((p) => p.status), ['active', 'pending', 'pending', 'pending'])
  at({ type: 'step_done', id: 'pack', ok: true }, 2)
  at({ type: 'step', id: 'a1', tool: 'Agent', kind: 'delegate', label: 'Asking a teammate', detail: 'research-fundamentals', sub: null }, 3)
  at({ type: 'step', id: 'a2', tool: 'Agent', kind: 'delegate', label: 'Asking a teammate', detail: 'news-collector', sub: null }, 3)
  at({ type: 'step', id: 'w1', tool: 'WebSearch', kind: 'search', label: 'Searching the web', detail: 'RAJA', sub: 'research-fundamentals' }, 4)
  at({ type: 'step_done', id: 'w1', ok: false }, 5)
  let l = lanes(s, 'research', team)
  assert.deepEqual(l.map((x) => [x.key, x.status]), [['research-fundamentals', 'working'], ['news-collector', 'working'], ['research-technicals', 'waiting']])
  assert.equal(l[0].tally.search, 1)
  assert.equal(tally(s).failed, 1)
  assert.equal(phases(s, 'running', true).find((p) => p.id === 'team')?.status, 'active')
  at({ type: 'step_done', id: 'a1', ok: true }, 9)
  at({ type: 'step_done', id: 'a2', ok: true }, 9)
  l = lanes(s, 'research', team)
  assert.equal(l[0].status, 'done')
  assert.equal(phases(s, 'running', true).find((p) => p.id === 'answer')?.status, 'active')
  assert.ok(phases(s, 'done', true).every((p) => p.status === 'done'))
})

test('a teammate never briefed in a finished run shows as not used', () => {
  const s = applyEvent([], { type: 'step', id: 'r', tool: 'Read', kind: 'read', label: 'r', detail: '', sub: null }, 1)
  assert.equal(lanes(s, 'research', ['tokenomics'], false)[0].status, 'unused')
  assert.equal(lanes(s, 'research', ['news.collector'])[0].name, 'news collector')
})

test('a failed run marks the phase it failed in, and a teammate briefed twice keeps one lane over the whole span', () => {
  let s: Step[] = []
  const at = (ev: LiveEvent, t: number) => { s = applyEvent(s, ev, t) }
  at({ type: 'step', id: 'a1', tool: 'Agent', kind: 'delegate', label: 'b', detail: 'research-peers', sub: null }, 10)
  at({ type: 'step_done', id: 'a1', ok: true }, 20)
  at({ type: 'step', id: 'a2', tool: 'Agent', kind: 'delegate', label: 'b', detail: 'research-peers', sub: null }, 30)
  const l = lanes(s, 'research', ['peers'])[0]
  assert.equal(l.status, 'working')
  assert.equal(l.at, 10)
  assert.equal(l.end, undefined)
  assert.deepEqual(phases(s, 'error', true).map((p) => p.status), ['done', 'failed', 'pending'])
  assert.equal(phases([], 'done', true).find((p) => p.id === 'team')?.note, 'not used')
})

test('a company page attaches to its step, shows its site as the detail, and counts as a page fetched', () => {
  const page = { url: 'https://www.acme.co.id/tentang', source: 'company website', lines: ['Laba naik 30%'], hits: [], found: 1 }
  const s = run([
    { type: 'step', id: 'docs', tool: 'docs', kind: 'crawl', label: 'Reading', detail: 'website', sub: null },
    { type: 'doc', id: 'docs', ...page },
    { type: 'doc', id: 'docs', url: 'https://www.acme.co.id/b', source: 'company website', error: 'HTTP 404' },
    { type: 'doc', id: 'nope', ...page },
  ])
  assert.equal(s[0].docs?.length, 2)
  assert.equal(s[0].docs?.[0].url, page.url)
  assert.equal(s[0].detail, 'acme.co.id')
  assert.equal(tally(s).crawl, 1) // the page not read is not counted
})

test('reading the company pages is part of the data pack phase', () => {
  const s = run([{ type: 'step', id: 'docs', tool: 'docs', kind: 'crawl', label: 'Reading', detail: '', sub: null }])
  const ph = phases(s, 'running', true)
  assert.equal(ph[0].id, 'pack')
  assert.equal(ph[0].status, 'active')
})

test('a step keeps its whole target and what the tool gave back; a Write keeps the lines it wrote', () => {
  const s = run([
    { type: 'step', id: 'r', tool: 'Read', kind: 'read', label: 'Reading a note', detail: 'vault/…', sub: null, target: 'vault/a/Long Note.md' },
    { type: 'step_done', id: 'r', ok: true, out: { start: 5, lines: ['x', 'y'] } },
    { type: 'step', id: 'w', tool: 'Write', kind: 'write', label: 'Writing a note', detail: '', sub: null, target: 'vault/b.md', lines: ['# B'] },
  ])
  assert.equal(s[0].target, 'vault/a/Long Note.md')
  assert.deepEqual(s[0].out, { start: 5, lines: ['x', 'y'] })
  assert.deepEqual(s[1].out, { lines: ['# B'] })
})

test('thinking text gathers in one step and keeps only its newest 700 characters', () => {
  const long = 'a'.repeat(690)
  const s = run([{ type: 'think', sub: null, text: 'first' }, { type: 'think', sub: null }, { type: 'think', sub: null, text: long + ' end' }])
  assert.equal(s.length, 1)
  assert.equal(s[0].text?.length, 700)
  assert.ok(s[0].text?.endsWith(' end'))
  assert.equal(run([{ type: 'think', sub: null }])[0].text, undefined) // no text sent, none shown
})

test('the content view follows the step under way, and holds the last content while the bot thinks in silence', () => {
  const s = run([
    { type: 'step', id: 'r', tool: 'Read', kind: 'read', label: 'r', detail: '', sub: null, target: 'vault/a.md' },
    { type: 'step_done', id: 'r', ok: true, out: { lines: ['x'] } },
    { type: 'think', sub: null },
  ])
  assert.equal(focusOf(s, current(s))?.id, 'r')
  const t = run([{ type: 'think', sub: null, text: 'hm' }])
  assert.equal(focusOf(t, current(t))?.kind, 'think')
  const d = run([step('a'), { type: 'step', id: 'p', tool: 'TodoWrite', kind: 'plan', label: 'p', detail: '', sub: null }])
  assert.equal(focusOf(d, current(d)), undefined) // a plan has no content: its scene plays
})

test('the brain lists vault notes in the order the run reached them; a found note moves to where it is read', () => {
  const s = run([
    { type: 'step', id: 'g', tool: 'Grep', kind: 'scan', label: 'g', detail: '', sub: null, target: 'gate' },
    { type: 'step_done', id: 'g', ok: true, out: { lines: [], notes: ['vault/b.md', 'vault/c.md'] } },
    { type: 'step', id: 'r', tool: 'Read', kind: 'read', label: 'r', detail: '', sub: null, target: 'vault/b.md' },
    { type: 'step', id: 'x', tool: 'Read', kind: 'read', label: 'x', detail: '', sub: null, target: 'config/risk.yaml' },
  ])
  assert.deepEqual(notesTouched(s), [{ path: 'vault/c.md', how: 'found' }, { path: 'vault/b.md', how: 'read' }])
})

test('progress is told in words, never as a command, and only finished steps are listed as done', () => {
  const s = run([
    { type: 'step', id: 'a', tool: 'Bash', kind: 'compute', label: 'Running a command', detail: '', sub: null, target: 'python -m lemma app /api/candles?symbol=IDX:BRIS' },
    { type: 'step_done', id: 'a', ok: true },
    { type: 'step', id: 'b', tool: 'WebSearch', kind: 'search', label: 'Searching the web', detail: '', sub: null, target: 'gold price' },
  ])
  assert.doesNotMatch(inWords(s[0]), /python|api/)
  assert.match(inWords(s[1]), /gold price/)
  assert.deepEqual(lately(s), [inWords(s[0])])
})

test('the web holds each site once: found, then read, then the one open now; a page that failed stays found', () => {
  const search = (id: string, ...urls: string[]): LiveEvent[] => [
    { type: 'step', id, tool: 'WebSearch', kind: 'search', label: 's', detail: '', sub: null, target: 'q' },
    { type: 'step_done', id, ok: true, out: { links: urls.map((url) => ({ title: 't', url })) } },
  ]
  const open = (id: string, url: string): LiveEvent => ({ type: 'step', id, tool: 'WebFetch', kind: 'crawl', label: 'c', detail: '', sub: null, target: url })
  const s = run([
    ...search('a', 'https://www.reuters.com/1', 'https://reuters.com/2', 'https://idx.co.id/x', 'https://kontan.co.id/y'),
    open('b', 'https://reuters.com/2'), { type: 'step_done', id: 'b', ok: true },
    open('c', 'https://idx.co.id/x'), { type: 'step_done', id: 'c', ok: false },
    open('d', 'https://kontan.co.id/y'),
  ])
  assert.deepEqual(catches(s), [{ label: 'reuters.com', state: 'read' }, { label: 'idx.co.id', state: 'found' }, { label: 'kontan.co.id', state: 'now' }])
  assert.deepEqual(catches(s, 2).map((c) => c.label), ['reuters.com', 'kontan.co.id']) // the unopened one makes room
})

const texts = (kind: Step['kind'], lines: string[], target = '', start?: number) => plainRows({ kind, target, out: { lines, start } }).map((r) => r.text)

test('a search in a data file shows the headline, its source and a date, never the code around them', () => {
  const rows = texts('scan', ['54: "title": "BBRI bagi dividen interim",', '55: "published": 1798012570,', '56: "source": "CNBC Indonesia",', '57: "about": true', '58: },'], '"(title|source|published|about)":')
  assert.equal(rows[0], 'BBRI bagi dividen interim')
  assert.match(rows[1], /^Published: 2\d Dec 2026/)
  assert.deepEqual(rows.slice(2), ['CNBC Indonesia'])
  assert.deepEqual(plainHead({ kind: 'scan', target: '"(title|source|published|about)":', detail: '' }), { name: 'title, source, published, about', place: '' })
})

test('a command shows no command line, and only the readable part of its answer', () => {
  assert.equal(plainHead({ kind: 'compute', target: '.venv/bin/python -m lemma pack IDX:BBRI', detail: '' }).name, '')
  assert.deepEqual(texts('compute', ['{', '  "last_price": 2990,', '  "verdict": "Hold",', '  "raw": null', '}', 'import json', 'BBRI closed at 2,990, down 0.33%']),
    ['Last price: 2990', 'Hold', 'BBRI closed at 2,990, down 0.33%'])
  assert.deepEqual(texts('compute', ['{}', '[', '];']), [])
})

test('a match names its note, a file list names the files, and a note loses its marks', () => {
  assert.deepEqual(plainRows({ kind: 'scan', target: 'GARCH', out: { lines: ['vault/30-Research/GARCH forecasts, measured.md:14:- **Range** is [[Volatility|easier]] than `direction`', 'vault/20-Markets/IDX.md'] } }),
    [{ text: 'Range is easier than direction', from: 'GARCH forecasts, measured' }, { text: 'IDX' }])
  assert.deepEqual(texts('read', ['---', 'tags: [x]', '---', '# Lot size', '', '| Market | Lot |', '|---|---|', '| IDX | 100 |', '```', 'x = 1', '```'], '/a b/vault/20-Markets/Lots.md', 1), ['Lot size', 'Market · Lot', 'IDX · 100'])
  assert.deepEqual(plainHead({ kind: 'read', target: '/a b/vault/10-Strategies/Concepts/Lots.md', detail: '' }), { name: 'Lots', place: 'Strategies, Concepts' })
})

test('data and code files give sentences, not keys and brackets', () => {
  assert.deepEqual(texts('read', ['name: Turtle breakout', 'stop_pct: 8', 'enabled: true', 'rules:', '  - Close above the 20-day high'], 'strategies/turtle.yaml'), ['Turtle breakout', 'Stop pct: 8', 'Close above the 20-day high'])
  assert.deepEqual(texts('read', ['import os', '# Fees are charged both ways.', 'def f(x):', '    return x * 2'], 'src/lemma/costs.py'), ['Fees are charged both ways.'])
})

test('ordinary prose is left as it was written', () => {
  for (const t of ['Buy/sell pressure rose at 10:30 (up 3%).', 'Verdict: hold, because price is below the 200-day average.', '5 of 7 banks beat the index', "It's a \"wait\" for now"]) assert.equal(plainText(t), t)
  assert.deepEqual(texts('crawl', ['Verdict: hold, for now.', '2026-12-23 was quiet.']), ['Verdict: hold, for now.', '2026-12-23 was quiet.'])
})

test('the crawler walks real text only: the newest page, else search results, else nothing', () => {
  const step = (over: Partial<Step>): Step => ({ id: 'x', kind: 'crawl', label: '', detail: '', sub: null, status: 'done', at: 0, ...over })
  const long = 'Net debt stood at US$ 112 million at the end of September, the lowest since 2010, and the board proposes no dividend for this year or the next one, it said in Jakarta on Monday.'
  assert.equal(pageText([step({ target: 'https://www.kontan.co.id/a', out: { lines: ['Not found'] } })]), null)
  const found = step({ kind: 'search', out: { links: [{ title: long, url: 'https://idx.co.id/x' }] } })
  assert.deepEqual(pageText([found]), { site: 'Search results', lines: [`${long} (idx.co.id)`], marks: [], asked: [] })
  assert.equal(pageText([found, step({ target: 'https://www.kontan.co.id/a', out: { lines: [long] } }), step({ status: 'running' })])!.site, 'kontan.co.id')
  const doc = step({ docs: [{ url: 'https://bumi.com/ir', source: 'Site', lines: [null, long], hits: [{ line: 1, start: 0, end: 8, cat: 'Debt', tone: '' }] }] })
  assert.deepEqual(pageText([doc])!.marks, ['Net debt'])
})

test('the crawler knows which coin or stock was asked about, and its other names', () => {
  for (const [task, want] of [['Is BTC going up this week?', 'btc'], ['is bitcoin a buy', 'btc'], ['Look into BINANCE:BTCUSDT.P', 'btc'], ['what about $sol', 'solana'], ['Full report on IDX:BBRI', 'bri'], ['analyse IDX:RAJA', 'raja'], ['is gold too high?', 'xau']]) assert.ok(askedFor(task).includes(want), `${task}: ${askedFor(task)}`)
  for (const task of ['What does the FED say about US CPI?', 'What should I read today?', 'Is the IDX open']) assert.deepEqual(askedFor(task), [], task)
  assert.deepEqual(askedFor('compare BBRI and NVDA'), ['bbri', 'bri', 'nvda', 'nvidia'])
})
