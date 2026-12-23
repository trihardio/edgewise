---
type: strategy
status: backtesting
market: crypto
kind: intraday
symbols: [Binance USDT perps of a coin Binance has just said it will delist]
timeframe: 1h
yaml: strategies/crypto-delisting-notice-short.yaml
tags: [strategy, short, crypto, delisting, event]
source: claude
updated: 2026-12-10
---
# Crypto Delisting Notice Short

Built 2026-12-07 from crypto round 10 (event shorts, D-173). In the paper forward test at Rassam's ask
(2026-12-07: "add the delisting short to the forward test bot"). It has **not** passed a backtest gate: the rule it
comes from failed its holdout look on one item (t 1.83 against 2.5), and "delistings only" is a split chosen after
that look. December 2026 onward is its first clean data.

## Hypothesis
When Binance says it will delist a coin (its spot pairs or its USDT perpetual), holders must sell before the date and
market makers leave. The first minutes take most of the fall; the perp tends to keep falling for days after.

## Rules (signal on bar close, fill at next open)
- Short only, 1h bars, a coin with a Binance USDT perpetual.
- `delisting_notice()`: Binance announced the delisting at least 5 minutes before this bar closed. Monitoring Tag
  notices do not count.
- Stop 2 ATR above the entry; the ATR is the mean true range of the 24 hourly bars that had closed when the notice
  came (`notice_atr(24)`).
- No target. Whatever is left closes after 72 hours.
- One short a coin; tested at 0.5% risk a trade.

## Evidence
The tested rule shorted Monitoring Tag notices too ("pooled, 72 hours, stop"). Costs: 0.05% fee and 30 bps slippage a
side, real funding. Source: `scripts/research/crypto_round10/event_shorts/`, results in
`data/results/research/crypto_round10/event_shorts/`.

| Sample | Trades / days | Avg R (2x costs) | Win % (break-even) | Day-clustered t |
|---|---|---|---|---|
| Design, notices before 2025 | 59 / 28 | +1.00 (+0.67) | 42.4 (23.3) | 2.17 |
| Holdout, 2025-01 to 2026-10, one look | 182 / 59 | +0.53 (+0.29) | 30.8 (21.5) | 1.83 |

Holdout: profit factor 1.63, +0.13R without the best 5 days, margin over volume-matched coins on the same day
+0.75R (t 2.67), demo account +56.7% with a -14.2% drawdown and a -7.1% worst month at 0.5% risk and no position cap.
By year: 2025 +0.73R on 75 trades, 2026 +0.39R on 107.

Holdout by notice type (a breakdown made after the look, not a test):

| Type | Trades / days | Avg R |
|---|---|---|
| Perp delisting notice only | 51 / 22 | +0.99 |
| Spot and perp delisted in one notice | 44 / 14 | +0.69 |
| Spot delisting only | 11 / 4 | +1.45 |
| Monitoring Tag | 76 / 20 | -0.00 |

This strategy is the first three rows. Checked 2026-12-07: on the research's 106 held-out and 43 design delisting
trades, the strategy file fires on the same entry bar with the same stop distance.

## The case against
- It failed the pass rule written before the look. The t of 1.83 means luck alone gives a result like this about 1
  time in 15, after nine rounds of searching.
- Leaving out the tags was decided after seeing they made nothing. That choice is untested.
- It fades: 2026 is about half of 2025, and +0.12R at doubled costs.
- About a third of trades win and 124 of 182 stopped out, most within a day (median hold 14.5 hours). This is the
  opposite of a high-win-rate strategy.
- Speed: a spot delisting notice falls about 15% in its first minute. The research entered at the next hourly open.
  The bot entered when its scan next ran, up to an hour later; round 15 W3 measured that late entry at +0.50R against
  +0.86R for the tested entry (validation 2023-26, 142 trades, 55 days; the gap is not significant, bootstrap 5th
  percentile -0.87R). Since round 15 the bot starts a check at the tested entry and takes every signal outside the
  picker at 0.25%. One minute after the notice scored +1.37R, but that version failed its design check (14 trades,
  one event, YFII 2022-04-04, decides it). The older "+3.15R one bar earlier" figure was a lookahead leak: round 10
  entered at the open of the hour that holds the notice, before the notice was public
  (`scripts/research/round15/w3_events/report.md`).
- A short on a delisted coin can gap far past its stop. With no stop, ANC on 2022-05-13 lost 112% of the position.
- Funding on a falling coin is often paid by the short. The paper broker charges a flat rate, not the real one.
- The research list missed two notices (2024-03-25 ANT, DGB, CTK; 2026-10-21 PTB, MITO): its filter took a contract
  name ending in "BUSDT" for a BUSD contract. The live parser reads them. The tables above do not include them.

## Live wiring
- Notices: Binance's announcement feed, "Delisting" catalog, read at most once a minute
  (`src/lemma/data/binance_notices.py`); see [[Data Sources]].
- The intraday crypto scan lists it when a notice is on the last closed 1h bar; the forward bot offers it to its
  picker like any strategy setup. No target, so the bot's own position guard leaves it alone.
- Grade A since 2026-12-23 (batch 5411575d97dd: 131 announced coins, dead ones included, 1h bars from 2022-03, out of sample from
  2025). 112 trades on 43 days, +1.27R, profit factor 2.75, 30% win. Fragile: +0.29R without the best five days, and it charges 10 bps
  slippage, not the 30 above. 104 trades match the research (+1.08R against +0.95R there). These years were already read once, so it
  is not new proof.

## Forward test
Running from 2026-12-07 on paper. Gate: 30 days and 30 trades (`config/risk.yaml` → `forward_test_gates`). The held-out
22 months had 106 delisting trades, about 58 a year, so 30 trades may take about half a year.
Rassam, 2026-12-07: "way too long". Options are on the [[Dev Board]] Inbox; no choice yet, gate unchanged.

### Size, measured 2026-12-08 (round 11, D-177)
On the 182 held-out trades no pre-declared size keeps the 95th-percentile drawdown within 25% once the edge is halved:
0.5% (this file's size) gives 30.1%, with a 30.8% win rate and long losing runs. 0.25%, run after the results, gives
16.3%. Halving the edge by shrinking only the winners keeps 0.5% at 24.3%, so the cut may be too cautious. Cutting to
0.25% until this forward test passes is an open call on the [[Dev Board]]; nothing was changed. No trade has come from
this strategy yet (ledger read 2026-12-08). Source: [[2026-12-08 Crypto strategies round 11]], section 5.

### Bybit and OKX notices, measured 2026-12-10 (round 12)
The Dev Board option "use other exchanges' notices to speed the test" was run: this file's rule, unchanged, on every
Bybit (2022-08 to 2026-12-09) and OKX (2024-01 to 2026-12-09) coin delisting notice their public APIs return, shorting
the Binance perp. 159 independent trades (no Binance notice within 7 days) on 85 days: +0.41R (2x +0.16R), win 35.8%
against 26.8% break-even, profit factor 1.53, day t 1.47, -0.10R without the best 5 days. It **fails** the rule written
before the look (t 2.5). 2025 made +0.80R on 90 trades; 2026 lost -0.25R on 53. OKX notices +0.72R, Bybit notices
+0.06R. These events do not shorten the Binance forward test, and their 2026 is a warning. Source:
[[2026-12-10 Crypto strategies round 12]], section 5; [[2026-12-10 Crypto round 12 design and holdout]].

