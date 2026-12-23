// `npm test`: Node's own runner on the pure parsers (no browser). Shapes come from real answers in logs/runs/.
import assert from 'node:assert/strict'
import { test } from 'node:test'
import { parseBlocks } from '../src/lib/markdown.ts'
import { followUp, onlyWhen } from '../src/desk/asks.ts'
import { hasVisuals, parseAnswer, rMultiples, sections, toReport } from '../src/desk/answer.ts'

test('splits the lemma block from the text and keeps valid fields only', () => {
  const src = [
    'BTC looks extended.',
    '',
    '```lemma',
    JSON.stringify({
      headline: 'Wait for a pullback.', verdict: 'wait', tone: 'warn',
      metrics: [{ label: 'Score', value: 6, unit: '/10' }, { label: 'Bad', value: null }, { value: 3 }],
      chart: { symbol: 'BINANCE:BTCUSDT', tf: '4h', levels: [
        { label: 'Entry', price: 100, kind: 'entry' }, { label: 'Stop', price: 95, kind: 'stop' },
        { label: 'T1', price: 110, kind: 'target' }, { label: 'Junk', price: -1 }, { label: 'Odd', price: 120, kind: 'nope' },
      ] },
      bars: [{ title: 'Win rate', unit: '%', ref_label: 'Break-even', items: [{ label: 'A', value: 42, ref: 52 }, { label: 'B', value: '40' }] }],
      scores: { title: 'Confluence', min: 6, items: [{ label: 'Trend', value: 3, max: 2 }, { label: 'Neg', value: -1, max: 2 }] },
      checks: [{ label: 'OOS trades', pass: false, note: '39' }, { label: 'No pass field' }],
    }),
    '```',
  ].join('\n')
  const { body, report, problem } = parseAnswer(src)
  assert.equal(body, 'BTC looks extended.')
  assert.equal(problem, undefined)
  assert.ok(report)
  assert.equal(report.verdict, 'WAIT')
  assert.deepEqual(report.metrics, [{ label: 'Score', value: 6, unit: '/10' }])
  assert.deepEqual(report.chart?.levels.map((l) => [l.label, l.kind]), [['Entry', 'entry'], ['Stop', 'stop'], ['T1', 'target'], ['Odd', 'level']])
  assert.deepEqual(report.bars[0].items, [{ label: 'A', value: 42, ref: 52 }]) // "40" as a string is dropped
  assert.equal(report.bars[0].refLabel, 'Break-even')
  assert.deepEqual(report.scores?.items, [{ label: 'Trend', value: 2, max: 2 }]) // capped at max, negative dropped
  assert.deepEqual(report.checks, [{ label: 'OOS trades', pass: false, note: '39' }])
  const r = rMultiples(report.chart!.levels)!
  assert.equal(r.get(report.chart!.levels[2]), 2) // (110 - 100) / (100 - 95)
})

test('an answer saved under the old name still draws', () => {
  const old = parseAnswer('Text\n```edgewise\n{"headline": "Kept."}\n```')
  assert.equal(old.report?.headline, 'Kept.')
  assert.equal(old.body, 'Text')
})

test('bad JSON, a bad symbol or no block never throws', () => {
  const bad = parseAnswer('Text\n```lemma\n{"headline": "x",}\n```')
  assert.equal(bad.report, null)
  assert.match(bad.problem ?? '', /not valid JSON/)
  assert.equal(bad.body, 'Text')
  assert.deepEqual(parseAnswer('Just text'), { body: 'Just text', report: null })
  assert.equal(toReport({ chart: { symbol: 'CSV:/etc/passwd x', tf: '4h' } }).chart, undefined)
  assert.equal(toReport({ chart: { symbol: 'BINANCE:哈基米USDT.P', tf: '4h' } }).chart?.symbol, 'BINANCE:哈基米USDT.P')
  assert.equal(toReport({ chart: { symbol: 'BINANCE:BTCUSDT', tf: '3m' } }).chart, undefined)
  assert.throws(() => toReport([1, 2]))
})

test('research: a checked symbol asks the report for the research pack', () => {
  assert.deepEqual(toReport({ research: { symbol: 'IDX:AYAM' } }).research, { symbol: 'IDX:AYAM' })
  assert.equal(toReport({ research: { symbol: '../etc/passwd' } }).research, undefined)
  assert.equal(hasVisuals(toReport({ research: { symbol: 'BINANCE:BTCUSDT.P' } })), true)
})

test('markdown: tables, nested lists with a tail, notes and rules', () => {
  const blocks = parseBlocks([
    '`★ Insight ─────────────────────────────────────`',
    '- Costs scale as 1/stop%.',
    '- The grids sit at their edges.',
    '`─────────────────────────────────────────────────`',
    '',
    '| Input | State |',
    '|---|---|',
    '| Live data | None, `planned` |',
    '| Cap \\| note | 5% |',
    '',
    '3. **ICT Sweep:** expectancy is -0.13R. The changes are:',
    '',
    '   - move the grid off its edges;',
    '   - skip stops under 1%.',
    '',
    '   Iterate once.',
    '4. **SMC SR Flip:** iterate.',
    '',
    '---',
  ].join('\n'))
  assert.deepEqual(blocks.map((b) => b.kind), ['note', 'table', 'ol', 'hr'])
  assert.deepEqual(blocks[0], { kind: 'note', title: 'Insight', lines: ['Costs scale as 1/stop%.', 'The grids sit at their edges.'] })
  assert.deepEqual(blocks[1], { kind: 'table', head: ['Input', 'State'], rows: [['Live data', 'None, `planned`'], ['Cap | note', '5%']] })
  const ol = blocks[2]
  assert.ok(ol.kind === 'ol')
  assert.equal(ol.start, 3)
  assert.equal(ol.items.length, 2)
  assert.deepEqual(ol.items[0].sub, ['move the grid off its edges;', 'skip stops under 1%.'])
  assert.equal(ol.items[0].tail, 'Iterate once.')
})

test('futures symbols with "!" pass the symbol check (COMEX:GC1!)', () => {
  assert.deepEqual(toReport({ research: { symbol: 'COMEX:GC1!' } }).research, { symbol: 'COMEX:GC1!' })
  assert.equal(toReport({ chart: { symbol: 'NYMEX:CL1!', tf: '1h' } }).chart?.symbol, 'NYMEX:CL1!')
})

test('the written answer as graphics: grades, cases, valuation, timeline keep valid fields only', () => {
  const r = toReport({
    grades: [{ label: 'Margin', grade: 'falling', tone: 'bad', note: '26.7% to 3.9%' }, { label: 'No grade' }, { label: 'Flow', grade: 'weak', tone: 'odd' }],
    cases: { bull: [{ point: 'Cash covers the 2027 bonds', value: '213.7%' }, { value: 'no point' }], bear: 'not a list' },
    valuation: { price: 176, fair: -5, items: [{ label: 'P/B 0.8-1.2x', low: 130, high: 195 }, { label: 'Reversed', low: 300, high: 200 }, { label: 'Zero', low: 0, high: 10 }] },
    timeline: [{ date: '2027-02-15', label: 'Bonds due', tone: 'warn' }, { date: '', label: 'No date' }, { date: 'Q1 2027', label: 'FY2026 report' }],
  })
  assert.deepEqual(r.grades, [{ label: 'Margin', grade: 'falling', tone: 'bad', note: '26.7% to 3.9%' }, { label: 'Flow', grade: 'weak' }])
  assert.deepEqual(r.cases, { bull: [{ point: 'Cash covers the 2027 bonds', value: '213.7%' }], bear: [] })
  assert.deepEqual(r.valuation, { price: 176, items: [{ label: 'P/B 0.8-1.2x', low: 130, high: 195 }] }) // bad fair value dropped
  assert.deepEqual(r.timeline, [{ date: '2027-02-15', label: 'Bonds due', tone: 'warn' }, { date: 'Q1 2027', label: 'FY2026 report' }])
  assert.equal(hasVisuals(r), true)
  // no price or no valid range: no chart; empty lists: keys left out
  const none = toReport({ valuation: { items: [{ label: 'A', low: 1, high: 2 }] }, grades: [], cases: { bull: [], bear: [] }, timeline: [] })
  assert.equal(none.valuation, undefined)
  assert.equal(none.grades, undefined)
  assert.equal(none.cases, undefined)
  assert.equal(none.timeline, undefined)
  assert.equal(hasVisuals(none), false)
})

test('an answer folds at its headings and keeps every block', () => {
  const blocks = parseBlocks('Hold.\n\n## Why\n\nWeak breadth.\n\n- one\n\n## What to do\n\nWait.')
  const { intro, list } = sections(blocks)
  assert.equal(intro.length, 1)
  assert.deepEqual(list.map((s) => s.title), ['Why', 'What to do'])
  assert.equal(intro.length + list.reduce((n, s) => n + 1 + s.blocks.length, 0), blocks.length)
})

test('a follow-up quotes the question without its blanks; a condition reads as words, an unknown one stays', () => {
  assert.doesNotMatch(followUp('I hold ___ lots', 'Hold'), /___/)
  assert.equal(onlyWhen('market in [idx, us]'), 'Only for Indonesian stocks and US stocks.')
  assert.equal(onlyWhen('mode == build'), 'Only when the mode is build.')
  assert.equal(onlyWhen('learn_first'), 'Only when learn first.')
})
