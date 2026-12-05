---
type: research
status: draft
market: idx
tags: [research, idx, strategies, breadth, brief, screener, fundamentals, bug]
source: claude
updated: 2026-11-28
---
# Why the IDX strategies gave no picks (2026-11-28)

Rassam saw no strategy signal for several days and asked for a review of every strategy, new confluences, and
fundamentals combined with the technical and quant rules. Decision: [[Decision Log]] D-092. Follows
[[2026-11-26 Why known setups fail on IDX]] and [[2026-11-26 Four new IDX ideas, event study]].

## Verdict
- **The market is the main reason.** [[Market Breadth]] (IDX stocks above their 50-day average) has been under 40%
  since 2026-10-07 and between 7% and 19% all of November. Eleven of the fifteen graded IDX strategies carry a rule
  `breadth(50) > 0.4` or `> 0.5`, so they stand aside. That rule is deliberate (D-076) and the 2026-11-26 event study
  found no long-only idea that pays under 40% breadth. The other four need a one-year high, a calm uptrend or a
  finished pattern, and almost no liquid stock has one.
- **Two real bugs hid signals as well.** Neither changes November (with both fixed the newest brief still has no
  pick), but both would have cost picks once breadth recovers:
  1. `breadth()` raised an error on bars without a timezone. The Brief's panel and the Screener's Yahoo bars have
     none. The Screener logged it (52 errors a run). The Brief counted it as "this stock cannot run" and said nothing,
     so its four breadth-gated daily strategies could never make a pick.
  2. `foreign_net()` finds the stock by a tag on the bars. The Brief and the Screener built bars without the tag, so
     the rule read NaN. IDX Foreign Accumulation gave 0 signals on the Brief's bars in 2026; with the tag it gives 97.
- **Fundamentals do not improve these strategies.** Three annual-report flags, fixed in advance, were tested on 1,869
  real trades. None passed; in the later half, trades in loss-making companies did slightly better (not significant).
- **No strategy was re-tuned.** The same data has carried four tuning rounds since 2026-11-26 and no IDX strategy
  survives the deflated Sharpe test ([[2026-11-27 Quant anomalies on IDX]]). A fifth pass would fit noise.

## What stops each strategy
Rule states on the last closed bar, 45 LQ45 stocks, Yahoo bars to 2026-11-26.

| strategy | tightest rules (stocks that pass) |
|---|---|
| 52-Week High Hold v7 / Alt v3 | `close > year_high` 0 of 45; `ma50 > ma200` 6; 12-month gain above 26.9% 3 |
| Calm Uptrend v3 | `uptrend` 1; 12-month gain above 26.9% 3; `calm` 13 |
| Elliott Wave 3 Swing v8 | `breadth(50) > 0.5` 0; `bos_up(5)` 0 |
| Foreign Accumulation | `breadth(50) > 0.4` 0; `acc` 3 |
| Harmonic PRZ Swing v2 | `breadth(50) > 0.4` 0; `harmonic_zone` 0; `close > ma200` 7 |
| Elliott ABC Pullback v2 | `abcd('bull', 5)` 0 |
| 8 hourly strategies | `breadth(50) > 0.4` or `> 0.5`: 0 |

New signals per month in 2026 on the 59 stocks the Brief calls liquid (its own panel, after both fixes):

| strategy | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 52-Week High Hold v7 | 6 | 0 | 0 | 3 | 0 | 0 | 0 | 1 | 5 | 0 | 0 |
| 52-Week High Hold Alt v3 | 2 | 0 | 3 | 2 | 0 | 0 | 0 | 1 | 4 | 0 | 0 |
| Calm Uptrend v3 | 3 | 0 | 1 | 2 | 2 | 0 | 0 | 2 | 4 | 3 | 0 |
| Foreign Accumulation | 35 | 5 | 0 | 9 | 2 | 0 | 12 | 15 | 18 | 1 | 0 |
| Elliott Wave 3 Swing v8 | 18 | 0 | 0 | 1 | 0 | 0 | 1 | 1 | 0 | 0 | 0 |
| Elliott ABC Pullback v2 | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Harmonic PRZ Swing v2 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

Breadth by month (lowest, mean, highest): Aug 0.68 / 0.75 / 0.79, Sep 0.34 / 0.65 / 0.83, Oct 0.07 / 0.24 / 0.43,
Nov 0.07 / 0.13 / 0.19. Signals follow breadth: January and August to September were the open windows.

Elliott ABC Pullback and Harmonic PRZ are rare by design on liquid stocks (5 and 1 signals in 2026); their grades
rest on the All IDX universe (77 and 34 out-of-sample trades). Looser versions were rejected in D-079.

## Fundamentals test
Code: `scripts/research/idx_fundamental_flags.py` (rules in its header, written before the first result).
Trades: the official All IDX batches of the seven live daily strategies, entries from 2023-05-01: 2,120 trades, 462
stocks. Statements: Yahoo annual reports, free. A statement counts as known 120 days after its fiscal year-end.
1,869 trades (88%) had a known statement; 100 stocks have none on Yahoo.

Difference in mean R, trades with the flag minus trades without, 95% interval:

| flag | first half (to 2025-02) | second half (from 2025-03) |
|---|---|---|
| Profitable last year | +0.33R [-0.16, +0.79], n 373 / 33 | -0.23R [-0.80, +0.24], n 1,239 / 224 |
| Profitable and cash-backed | -0.09R [-0.90, +0.58], n 319 / 78 | -0.24R [-0.64, +0.14], n 1,095 / 368 |
| Profit growing | -0.27R [-0.87, +0.26], n 220 / 168 | -0.09R [-0.48, +0.28], n 909 / 544 |

Pass rule: second-half difference above 0 with the interval clear of 0, and the same sign in the first half. **All
three fail.** Per strategy the picture is the same; the one positive reading (Calm Uptrend with "profitable", +0.45R,
interval -0.09 to +1.11) is not clear of zero and is one of 15 strategy-by-flag cells.

Reading: these are momentum and flow strategies, and on IDX a large share of their best trades are in companies with
weak or negative earnings. A filter on these flags would remove 15% to 37% of the trades and not lift the rest. Fundamentals
stay where they already are: the earnings-quality and exchange-notation warnings on a stock's page
([[2026-11-26 IDX earnings-quality sweep]]), as a risk check before a trade, not as an entry rule.

Limits: Yahoo shows today's listed companies and may show restated figures; the batches split in sample and out of
sample by a share of bars, so a calendar split at the middle of the window was used here; trades are not independent,
so the intervals understate the uncertainty. Three flags are three looks.

## Other markets (review only, IDX is the priority)
Every crypto, US and gold strategy ran on fresh bars without an error. Last signals: the hourly and 4-hour crypto
strategies fired within the last three weeks; `crypto-trend-donchian` last fired 2026-09-25;
`crypto-capitulation-reversal` needs a crash and last fired on ETH 2026-10-30. `nasdaq-gap-drift` needs a 4% gap on
three times normal volume, which AAPL and NVDA have not printed in the bars loaded: it needs a wide universe, not
three megacaps. `gold-daily-range-breakout` places stop orders and has no rule signal, so a signal scan cannot show it.
Grades are unchanged: nothing outside IDX is above D.

## What changed in the app
- `data/breadth.py`: bars without a timezone are read as UTC, like every stored time.
- `brief/picks.py`, `screener/hunt.py`: the bars a strategy sees carry their symbol.
- The Brief no longer hides a rule that cannot run: the pick note counts such checks and names the first reason.
- The Brief says why it is quiet. The pick note names the market gate ("market breadth is 19% ... 11 of 15 strategies
  only buy above 40% to 50%"), and the strategy table has a "This session" column: the setups each strategy fired,
  or the entry rule the fewest stocks met.

## Open
- A forward test is still the only proof for the C grades; the next window opens when breadth is back above 40%.
- Yahoo's daily IDX bars ended 2026-11-26 at 02:00 Jakarta time on 2026-11-28, a session behind the exchange data in
  the Brief's panel. The Screener and the Tester read Yahoo, so their newest bar can lag a day.
- The hourly strategies are scanned by the Brief only; the Screener's hunt reads daily bars.
