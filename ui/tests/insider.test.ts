// Insider screen (src/insider): numbers and words from the on-chain feeds, safe links, the neural core's layout.
import assert from 'node:assert/strict'
import { test } from 'node:test'
import type { OnchainMove, OnchainSide, OnchainSource } from '../src/api.ts'
import { bez, slot, slotCss, strands, sway } from '../src/insider/core.ts'
import { ago, flowWord, short, sourceLine, txUrl, usd, who } from '../src/insider/format.ts'

const side = (o: Partial<OnchainSide> = {}): OnchainSide => ({ addr: 'bc1qxy2kgdygjrsqtzq2n0yrf2493p83kkfjhx0wlh', owner: null, kind: null, learned: false, n: 1, times: 1, ...o })

test('dollars read like the reference: $13.0M, signed and negative with a real minus', () => {
  assert.equal(usd(13_000_000), '$13.0M')
  assert.equal(usd(-1_100_400_000, true, 2), '−$1.10B')
  assert.equal(usd(3_400_000, true), '+$3.4M')
  assert.equal(usd(950), '$950')
  assert.equal(usd(null), '—')
})

test('ages and feed lines', () => {
  assert.equal(ago(7.94), '7.9s ago')
  assert.equal(ago(35.2), '35s ago')
  assert.equal(ago(240), '4 min ago')
  assert.equal(ago(7200), '2 h ago')
  const s = (o: Partial<OnchainSource>): OnchainSource => ({ id: 'x', name: 'n', via: 'v', status: 'live', last: 100, note: null, count: 1, ...o })
  assert.equal(sourceLine(s({}), 107.9), 'last 7.9s ago')
  assert.equal(sourceLine(s({ status: 'down', note: 'TimeoutError' }), 0), 'down: TimeoutError')
  assert.equal(sourceLine(s({ status: 'idle', last: null }), 0), 'idle')
})

test('wallets: label, learned with a question mark, short address, other inputs counted', () => {
  assert.equal(who(side()), 'bc1qxy…0wlh')
  assert.equal(who(side({ owner: 'Binance', learned: true, n: 4 })), 'Binance? +3')
  assert.equal(short(null), 'unknown')
})

test('links only for well-formed transaction ids', () => {
  assert.equal(txUrl({ chain: 'btc', id: 'ab'.repeat(32) }), `https://mempool.space/tx/${'ab'.repeat(32)}`)
  assert.equal(txUrl({ chain: 'eth', id: `0x${'cd'.repeat(32)}` }), `https://etherscan.io/tx/0x${'cd'.repeat(32)}`)
  assert.equal(txUrl({ chain: 'btc', id: 'javascript:alert(1)' }), null)
  assert.equal(txUrl({ chain: 'eth', id: `0x${'cd'.repeat(32)}/../x` }), null)
})

test('flow words name the exchange', () => {
  const m = (o: Partial<OnchainMove>): OnchainMove => ({ chain: 'btc', asset: 'BTC', id: 'a', seen: 0, status: 'observed', block: null, amount: 1, usd: null,
    from: side(), to: side(), shape: 'batch', flow: null, ex_in: 0, ex_out: 0, risk: null, ...o })
  assert.equal(flowWord(m({ flow: 'to exchange', to: side({ owner: 'Binance' }) })), 'Into Binance')
  assert.equal(flowWord(m({ flow: 'from exchange', from: side({ owner: 'Okex' }) })), 'Out of Okex')
  assert.equal(flowWord(m({})), 'Batch payout')
})

test('neural core: strings grow with events and flatten, slots span the box, the curve ends on its points', () => {
  assert.equal(strands(0), 0)
  assert.ok(strands(1) < strands(10) && strands(10) < strands(1000))
  assert.equal(strands(100_000), 60)
  assert.equal(slot(0, 5, 300), 28)
  assert.equal(slot(4, 5, 300), 272)
  assert.equal(slot(0, 1, 300), 150)
  assert.equal(slotCss(2, 5), 'calc(28px + 2 * (100% - 56px) / 4)')
  assert.equal(bez(0, 1, 2, 3, 4), 1)
  assert.equal(bez(1, 1, 2, 3, 4), 4)
})

test('strings lean both ways, never past the limit, and neighbours lean nearly alike', () => {
  const leans = Array.from({ length: 400 }, (_, i) => sway(i / 4, i % 60, i % 15))
  assert.ok(Math.max(...leans) > 0.5 && Math.min(...leans) < -0.5 && leans.every((x) => Math.abs(x) <= 1))
  assert.ok(Math.abs(sway(3, 7, 2) - sway(3, 8, 2)) < 0.2)
})
