# Review of lab idx52w (2026-12-22)

I wrote my own price panel and simulator from the claim text before reading the lab's code; I had only looked up which raw files it loads.
After reading it I changed three things in mine: the constant Rp 100m account, Wilder's ATR, and ticks on quoted prices. Then I reran all 1,440 grid 4 versions
and the yearly picking. Grid 4 fills 33 to 40 of the lab's 40 picks in every year, so grids 1 to 3 were not rerun in my simulator.
Chaining the lab's own saved returns with my code gives its headline back (correlation 0.9997).

| Rolling 2011 to 21 Dec 2026 | Lab: a year / Sharpe / worst fall | Rebuilt | Rebuilt, 2x costs | Fills at the day's average price from 2020 |
|---|---|---|---|---|
| Leaders Book, best 40 | 40.2% / 1.96 / -30.5% | **35.1% / 1.79 / -30.8%** | 23.7% / 1.27 / -42.9% | 34.8% / 1.76 |
| Leaders, one rule a year | 41.9% / 2.02 / -23.4% | **37.8% / 1.64 / -33.2%** | 27.3% / 1.24 / -51.2% | 35.4% / 1.57 |
| Five with pyramid | 56.7% / 1.79 / -36.7% | **35.8% / 1.30 / -40.7%** | 25.6% / 0.98 / -52.6% | 41.9% / 1.44 |

Rebuilt by year, 2011 to 2026:
- Best 40: 22 71 14 12 -10 56 26 12 10 20 218 2 14 21 261 5
- One rule: 21 56 16 4 -18 62 16 10 11 11 355 0 27 47 237 20
- Five with pyramid: 11 67 -1 23 -19 85 20 37 1 11 93 21 37 33 387 -1

## Verdicts
**Leaders Book: HOLDS.** The edge is there in separate code. Expect about 35%, not 40%, before the doubts below.
**Five with pyramid: WEAKER.** Same edge, more risk. 56.7% is a lucky path: my chain gives 35.8%, no more than the ten-name book.

## What I tried to break
- **Future data:** none found. My signals use only the previous close and agree with the lab's on about 95% of signal days.
  On one fixed rule the two simulators' daily returns correlate 0.935.
- **Dead names:** from 2020 the exchange files hold them. Taking the 74 dead or idle names out changes the fixed rule from 47.3% to 44.2%,
  so they do not hurt it. Before 2020 only survivors exist; that part cannot be repaired.
- **Fills:** the exchange gives no open on most rows before 2025. The lab uses Yahoo's, and the previous close held inside the day's range
  where Yahoo has none (4.8% of tradable rows). That stand-in is a little kind, but swapping in the average price costs the lab's fixed rule only 0.4 points.
  Average price on every fill from 2020: 50.8% to 48.5%. No sale at a lower-limit open: no change.
- **Bad bars:** 190 impossible jumps remain in the lab's panel from 2011. None falls inside a trade of the fixed ten-name or five-name rule.
- **Costs:** charged. At 2x the falls get much deeper: -43% to -53%.
- **Market exposure or leverage:** no. Beta to IHSG 0.39 a day, 0.53 a month; IHSG made 2.1% a year. No borrowing.
- **Luck:** random names near their high in an uptrend, same gate, slots and exits: 15.0% median, 20.8% at the 95th percentile
  (five names: 14.4% and 24.9%).
- **A few trades and years:** the main weakness. Best 40 makes 26.5% without its best year and 18.4% without 2021 and 2025.
  On the fixed rule the average trade falls from 8.4% to 0.1% without the best 5% of trades. Without its ten best names it makes 28.4%.
- **Hindsight:** the yearly choice adds nothing. The median grid 4 version (every seventh one sampled) made 39.9%, more than the chain that picked among them.
  The return comes from the family, and the family was designed after seeing all years. The lab's first leaders grid, 32.3%, is the fairer figure.

## Why my numbers differ
- **Path luck.** Slots are few, so one different fill changes later holdings. Missing one signal in ten at random moves the fixed five-name rule between
  45% and 66% a year (5th to 95th percentile), the ten-name rule only between 43% and 49%.
- **ATR.** The claim does not say it is Wilder's. With a simple average the fixed ten-name rule makes 41.7%, with Wilder's 47.3%.
- **The yearly pick.** For five names, averaging all 180 versions gives 49.5% (lab) and 45.1% (mine); picking one gives 56.6% and 35.8%.
- I also skip opens within 1.5% of the upper limit and sales at a lower-limit open. The sale rule changes nothing in the lab's simulator; the buy rule was not measured alone.
- I had one fault of my own and fixed it: ticks before 2020 were first charged on dividend-adjusted prices.

## What to know before using it
- Lots and the volume limit are judged at a constant Rp 100m. If the account really grows from Rp 100m in 2011, the fixed rule makes
  33.7% instead of 47.3%, five names 38.8% instead of 63.6%. At a constant Rp 5bn: 24.5% and 33.6%.
- The best-40 average is a yardstick, not an order list: a slice is about Rp 250,000 at Rp 100m. Trade the one-rule version.
- December 2026: rebuilt best 40 -10.5%, of which -4.3% on 14 to 21 December. IHSG -3.8% and -0.1%.

## NOT_CHECKED
Call-auction board and exchange warnings (no flag in the files), order-book depth at the open, survivor bias before 2020,
grids 1 to 3 in my simulator, the best-40 average with real lots.

Code: `panel.py`, `mysim.py`, `grid.py`, `chain.py`, `compare.py`, `gaps.py`, `cost2.py`, `badbars.py`, `luck.py`, `five.py`.
Daily returns: `returns_rebuilt_best_40.csv`, `returns_rebuilt_single_rule.csv`, `returns_rebuilt_five_pyramid.csv`.
