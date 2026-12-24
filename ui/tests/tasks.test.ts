// The Build panel's task string: what the Strategy Lab reads (agents/strategy-lab/prompt.md → "From the Build panel").
import assert from 'node:assert/strict'
import { test } from 'node:test'
import { codedTask, forwardTask, nextVersion, reworkTask } from '../src/tester/tasks.ts'

const s = { path: 'strategies/idx-52w-high-hold-v3.yaml' } as Parameters<typeof reworkTask>[0]

test('replace names the save mode and every ticked run, newest backtest as the latest result', () => {
  const t = reworkTask(s, 'replace', [{ kind: 'batch', id: 'ab12' }, { kind: 'backtest', id: 'idx-52w__IDX-BBRI__1d' }], 'cut losers faster')
  assert.match(t, /^Improve strategy: strategies\/idx-52w-high-hold-v3\.yaml \(latest result idx-52w__IDX-BBRI__1d\)\./)
  assert.match(t, /Save: replace/)
  assert.match(t, /Runs to learn from: batch ab12; backtest idx-52w__IDX-BBRI__1d\./)
  assert.match(t, /Request: cut losers faster$/)
})

test('new strategy carries its name; symbols lose the colon so no data pack is fetched', () => {
  const t = reworkTask(s, 'new', [], 'test it on IDX:BBRI too', 'Breakout IDX:BBRI')
  assert.match(t, /Save: new strategy named "Breakout IDX-BBRI"/)
  assert.match(t, /latest result none/)
  assert.match(t, /Runs to learn from: none ticked/)
  assert.ok(!/[A-Z]+:[A-Z]/.test(t.replace('Improve strategy:', '').replace(/Save:|Runs to learn from:|Request:/g, '')))
})

test('the next version is the next unused number in the file family', () => {
  const all = ['strategies/idx-52w-high-hold.yaml', 'strategies/idx-52w-high-hold-v3.yaml', 'strategies/idx-52w-high-hold-v4.yaml',
    'strategies/idx-calm-uptrend.yaml']
  assert.equal(nextVersion('strategies/idx-52w-high-hold-v3.yaml', all), 5) // v4 exists: v3 becomes v5, not v4
  assert.equal(nextVersion('strategies/idx-calm-uptrend.yaml', all), 2)
})

test('a forward-test task names the traded market\'s own backtest, a batch as a batch, and never EXCH:TICKER', () => {
  const ask = (id: string | null) => forwardTask('strategies/x.yaml', id, 'crypto', '1h', 'Lost on BINANCE:BTCUSDT.')
  assert.equal(ask('x__BINANCE-BTCUSDT__1h'),
    'Improve strategy: strategies/x.yaml (latest result x__BINANCE-BTCUSDT__1h). Request: Test only on crypto, 1h. Lost on BINANCE-BTCUSDT.')
  assert.match(ask('c4b5a26c57ea'), /\(latest result none\)\. Runs to learn from: batch c4b5a26c57ea\. Request:/)
  assert.match(ask(null), /\(latest result none\)\. Request: Test only on crypto, 1h\./)
})

test('a strategy in code gives its idea, never its file, and no symbol starts a data pack', () => {
  const t = codedTask({ rule: 'crypto-x', name: 'X', what: 'Holds BINANCE:BTCUSDT.', warning: 'Few trades.' }, 'daily bars')
  assert.match(t, /^Build a strategy: .*rule crypto-x.*BINANCE-BTCUSDT.*Few trades\..*Request: daily bars$/)
  assert.match(t, /leave that code and its account alone/)
})
