---
type: market
market: world
tags: [market, world, brief, weekly, cross-asset]
source: claude
updated: 2026-12-08
---
# World Week Report

"This week in world markets": one report a week on every market Lemma follows, built by code from free data (no AI at
runtime), with an optional written thesis from the World Desk bots. Asked by Rassam on 2026-12-08 with seven reference
screens of a research site (a resource library, a "Themes" page that sets what was written against what happened, and
research papers with charts). Decision: [[Decision Log]] D-176. Measured record: [[2026-12-08 Weekly direction model]].

**In one line:** the tables, charts and cross-market readings describe the week and are reliable; the next-week ranges
hold about 8 weeks in 10 as built; the next-week direction leans have no measured edge and are printed with that label.

## Where it lives
- **App:** Brief → World week (`ui/src/brief/WorldWeek.tsx`). A week picker keeps every saved week.
- **Command:** `python -m edgewise week [--update] [--date FRIDAY] [--json]`. Plain text by default: the same figures the
  bots read.
- **API:** `GET /api/brief/week[?date=][&refresh=1]`. **Tool:** `brief.week`.
- **Code:** `src/edgewise/brief/week.py`. Tests: `tests/test_brief_week.py`.
- **Files:** `data/briefs/week/<Friday>.json` (one per week, rewritten on rebuild), prices in
  `data/cache/brief/week_daily.parquet`, the written thesis in `vault/30-Research/World Week/<year>-W<week> World week.md`.
- **Bots:** the `world` bot (World Desk) and the `world-week` workflow write the thesis. See [[Agent Map]].

## The week
Friday close to Friday close for every market, crypto included, so rows compare. The report belongs to the last Friday
whose New York session has closed. Opened on a Tuesday it shows last week and scores the leans against the days so far.

## How to read each part
| Part | What it shows | How to read it |
|---|---|---|
| Headline | The two largest moves for their size, the risk-gauge count, the clearest signal | A summary, nothing more |
| Sections | Stocks, rates and credit, the dollar, commodities, crypto, volatility, US sectors, Indonesia. Per market: last, week, 4 weeks, 13 weeks, year to date, and the week in units of its own usual move | "Usual move" = the standard deviation of the 156 weeks before. 2 or more is a rare week |
| What happened / What it means | Two sentences per section, written by rules from that section's own rows | The second sentence is the textbook reading of the pattern, not a forecast |
| Cross-market signals | Two markets that both moved at least half their usual week, the quadrant they fell in (for example oil down, gold up), and what the subject market did the week after every earlier week like it | Read the "after" line: most pairings are followed by an ordinary week |
| Risk gauges | Nine gauges vote risk-on, risk-off or neutral; the score is their sum | Describes the week. The S&P 500's next week does not depend on the score (measured) |
| Next week | For 19 markets: a lean (up, down or no call under 55%), the chance, the out-of-sample hit rate against the commoner side, the shuffle p-value, the 80% range and the move so far | A lean without "measured edge" is a coin flip with a label. The range is the usable part |
| Scoreboard | The last 12 weeks of leans against outcomes | Honest bookkeeping: it is often below 50% |
| Positioning | CFTC speculators' net position and 3-year index per futures market | An extreme means crowded, not finished |
| Sentiment | 17 risk-appetite gauges as percentiles since 2007 | Today's mood. No 1 to 3 month direction (D-168) |
| Calendar | High-impact releases of the calendar week | What can move the ranges |
| Thesis | The World Desk's written view, when one was run for the week | Opinion with sources; scored the week after |

## The cross-market readings
Thirteen pairs, four quadrants each (`week.py → THEMES`): stocks and yields (growth repricing, easing bid, rates shock,
growth scare), oil and gold (growth worry with a safety bid, inflation or geopolitical hedge, reflation without fear,
disinflation), dollar and emerging markets, gold and yields, large against small caps, credit and stocks, VIX and
stocks, copper and gold, Bitcoin and the Nasdaq, the 5s30s curve (bull or bear, steepener or flattener), yen and
stocks, IHSG and rupiah, cyclicals against defensives. Background: [[Yield Curve]], [[Real Yields and Gold]],
[[Dollar and Emerging Markets]], [[Liquidity and Credit]], [[Time-Series Momentum]].

## Pitfalls
- A week is five sessions: one print moves it. The "usual move" column says how unusual it was.
- Commodity rows are front-month futures and jump at a contract roll. The commodities paragraph says so when Brent and WTI part by
  3 points or more in a week (week 49 of 2026: Brent −4.0% was the January to February roll, not selling).
- USD/IDR and USD/CNY are European Central Bank reference rates, not Yahoo: Yahoo's rupiah series has bad ticks that
  turned a 0.2% week into 1.8%.
- IDX sector moves are weighted by full market value, so one large thinly floated stock can carry a sector (BREN in
  Infrastructures). The exchange's IDX-IC indexes use free float and read smaller. Foreign net buying is an estimate
  valued at closes; press totals for the same week ranged from −Rp 458 bn to −Rp 1,760 bn.
- Foreign net buying on IDX is shares bought minus sold by foreigners valued at each stock's close; the exchange does
  not publish the traded value, so it is an approximation.
- The Forex Factory export is the calendar's current week. Built on a weekend it still lists the week just ended.
- IDX sector moves use full market cap and today's sector labels ([[2026-11-26 IDX sector contribution to index moves]]).
