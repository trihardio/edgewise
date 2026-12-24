---
type: strategy
status: retired        # idea | spec | backtesting | rejected | forward-testing | live | retired
family: Quant
markets: [idx]
timeframes: [1d]
code: strategies/idx-foreign-accumulation.yaml
backtests: ['2026-11-26 IDX Foreign Accumulation IDX All IDX swing']
tags: [strategy, idx, foreign-flow, swing]
source: claude
updated: 2026-11-26
---
# IDX Foreign Accumulation

**Retired on 2026-12-25 (round 22, D-247):** 2026-12-25 (round 22), do not trade: 7.0% a year since 2022 with a 23.6% worst fall, 841 trades, only 20% win and the average trade makes +0.08R; the Foreign Tide paper account covers the idea better. Was: backtesting

## Edge hypothesis
Foreign funds buy IDX stocks in size over many sessions, and their orders are large against the daily turnover of
most names. Steady net buying of a meaningful share of a stock's trading, while price already holds above its 50-day
average, marks a stock that a large buyer is still building. Retail sellers into that flow are on the other side.
The Indonesian research desks read exactly this on their "flow" pages ([[Analyst Report Playbook]]); this strategy is
that reading turned into a rule and tested.

**How strong the evidence is:** weak to moderate. It was the only one of four new ideas that cleared a bar fixed in
advance ([[2026-11-26 Four new IDX ideas, event study]]), and it did not separate from "any liquid stock above its
50-day average on the same days" (excess +1.33 points, 95% interval -2.32 to +4.60). One month, August 2025, carries
the out-of-sample result. Treat it as a candidate for a forward test.

## Concepts used
- Foreign flow: [[IDX Stock Analysis Metrics]] section 4, `lemma.data.foreign` (DSL `foreign_net(n)`, `foreign_buy_days(n)`)
- [[Market Breadth]] (`breadth(50)`)
- [[Sector Contribution]] (context: foreigners are 13% to 27% of traded volume over the period)

## Universe & timeframes
IDX stocks, daily bars, long only. Official test: All IDX with the junk filter on. The event study used the Brief's
liquid list (about 110 stocks a day). Foreign-flow history starts 2021-11-23, so tests start 2022-01-01.

## Session / time filter
None. The signal is read at the close, after the exchange publishes the day's foreign buy and sell figures.

## HTF bias rule
Market filter: more than 40% of IDX stocks above their own 50-day average (`breadth(50) > 0.4`).

## Setup conditions (all must be true, all computable)
1. Foreign net buy over the last 20 sessions is at least 5% of the stock's traded value over those sessions
   (`foreign_net(20) >= 0.05`). Net buy = (foreign buy shares - foreign sell shares) x that session's close.
2. Foreign net buying on at least 12 of those 20 sessions (`foreign_buy_days(20) >= 12`).
3. Close above the 50-day average.
4. Market breadth above 40%.

## Entry trigger
The first session on which conditions 1 to 3 all hold (the day before they did not), with condition 4 true that day.
Buy at the next session's open.

## Stop loss
3 x ATR(14) below the entry, acting on a touch. (Measured the same day: a stop on a close is no better on IDX,
[[2026-11-26 Stop on close and scale-in on IDX]].)

## Exits (targets, time stop, opposite signal)
No fixed target. Exit at the next open after a close below the 50-day average, or after 60 sessions.

## Trade management (break-even, partials, trailing)
None. One entry, no scaling in (buying in steps did not beat one entry in the same study).

## Position sizing
Risk % per trade via `risk.size` (see `config/risk.yaml`).

## Known weaknesses (edge-critic checklist)
- **Lookahead:** none found. Foreign figures for a session are published after its close and the fill is the next
  open; `tests/test_foreign.py` checks that later sessions never change an earlier reading, and the functions are in
  the engine's causality test.
- **Proxy:** the exchange gives foreign buy and sell in shares. Value uses the day's close, not the prices paid.
- **Fat tail dependence:** median trade -4.2% and a 26% win rate in the event study. A few large winners pay for
  everything, so missing them (a limit-up open, a skipped signal) removes the result.
- **Regime:** below 35% breadth the out-of-sample mean was -3.7% a trade. The breadth rule is what keeps it out.
  On 2026-11-25 breadth read about 15%: the strategy stands aside today.
- **Sample:** five years, one out-of-sample regime, intervals built on 3 to 16 entry months.
- **Costs:** tick size and the daily price limits are not modelled.
- **Not controlled for:** foreign buying concentrates in large, liquid names; part of the result may be a size effect.

## Results
Official All IDX batch, junk filter on, 2026-11-26 (job `38e753967f8e`,
[[2026-11-26 IDX Foreign Accumulation IDX All IDX swing]]). Foreign-flow data starts 2021-11, so every trade is from
2022 on; the batch's out-of-sample part is the last 30% of each stock's bars.

| Measure | Value |
|---|---|
| Grade | **C** (score 56.9), 5 of 6 gates |
| Out-of-sample trades | 851 on 262 stocks; 105 stocks positive (40%) |
| Expectancy | +0.28R a trade; median stock -0.17R |
| Win rate, profit factor | 25.5%, 1.74 |
| Average trade | +4.0%; average winner +31.5%; 13.6% of trades reach +10% |
| At doubled costs | +0.12R: passes |
| Pooled drawdown | 41.1% against a 25% limit: **fails** |
| Demo account (Rp 100M, `config/risk.yaml` sizing) | +5.9%, max drawdown -14.3%, 244 trades taken, 607 skipped for no room |
| Liquid stocks only (158) | +0.35R over 520 trades |

Reading it: the pooled trades are positive after costs and the result is a little better in liquid stocks, which is
the right way round for a flow signal. It is a fat-tail strategy: three trades in four lose and the median stock
loses. The demo account earns far less than the pooled figure because signals bunch on the same days and most are
skipped. Against the core 52-Week High family (demo +98% to +122% over a longer window) this is a small addition,
not a replacement.

**Rejected the same day, with the reason** ([[2026-11-26 Foreign flow as a filter on IDX trend entries]]): using
foreign buying as a filter on the existing trend entries. For the one-year-high signal the foreign-buying group was
worse in sample (-1.5% against +1.6%) and better out of sample (+4.0% against +0.2%): the sign flips. For the 60-day
high in a broad market it passed on the letter (+0.4 points out of sample, interval -5.6 to +6.4), failed with a
60-session window and reversed in smaller stocks. Entries with foreign DISTRIBUTION were much worse in both samples
(about -9 to -11 points on the one-year high) but on 6 and 8 trades, too few to act on. No existing strategy was changed.

**Next:** forward test on paper when `breadth(50)` is back above 40% (it read about 15% on 2026-11-25, so the
strategy stands aside now). Re-run both studies after another year of exchange data.

## Concepts used (linked 2026-12-05)
From the rules' DSL calls, joined to the concept library (`config/concepts.yaml`, `python -m lemma concepts`).
- `strategies/idx-foreign-accumulation.yaml`: [[Time-Series Momentum]]
