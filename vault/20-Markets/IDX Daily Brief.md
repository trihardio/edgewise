---
type: market
market: idx
tags: [market, idx, brief]
source: claude
updated: 2026-11-24
---
# IDX Daily Brief

An end-of-day summary of the Indonesian market with a next-day outlook, built by code from free data (no AI at runtime). Rassam gave two
CreepyStocks PDFs as the model: "CS MTTV" (the daily deck, 31 Aug 2026, 29 pages) and "CSCTA MAPA" (a single-stock report). Everything in a
brief was known at **16:30 Jakarta** on its day (the post-closing session ends 16:15). Decision and choices: [[Decision Log]] D-038.
Market facts (hours, fees, limits): [[IDX]]. Data: [[Data Sources]]. Daily briefs are generated into `vault/50-Journal/Briefs/`
(for example [[2026-11-23 IDX brief]]) and are rewritten whole each time, so do not edit them.

**In one line:** the index range and the US-night table are measured and usable; the picks lose money after costs and are shown as a
paper watchlist, "Not validated · paper only" ([[IDX Brief Picks]], [[2026-11-24 IDX Brief day-by-day]]).

## Where it lives
- **App:** the "Brief" screen in the left menu, after Screener (`ui/src/views/BriefView.tsx`, `ui/src/brief/`). Charts with drawings are there.
- **Commands:** `python -m edgewise brief [--date D] [--update]`, `python -m edgewise brief-backtest [--compare]`, `make brief`, `make brief-backtest`.
- **API:** `GET /api/brief[?date=][&refresh=1]`. **Tool:** `brief.idx`. **Config:** `config/brief.yaml` (every number in it is a rule the backtest replays).
- **Automatic:** a thread in the API process writes each weekday's brief from 16:35 Jakarta and retries every 20 minutes until the exchange's
  summary is out. `EDGEWISE_NO_SCHEDULER=1` turns it off.
- **Code:** `src/edgewise/brief/` (`data.py`, `signals.py`, `build.py`, `backtest.py`, `drawings.py`, `daily.py`, `report.py`). Tests: `tests/test_brief.py`.
- **Files:** the day's note in `vault/50-Journal/Briefs/`, the backtest report in `vault/40-Backtests/`, cached data in `data/cache/brief/`.

## How to read each section
| Section | What it shows | How to read it |
|---|---|---|
| IHSG | Close, high, low, MA20, MA50, a bias word, three supports, three resistances, a scenario sentence, the next-session 50% and 80% bands | Levels are confirmed swings (5 bars each side), MA20, MA50 and the 60- and 250-session extremes. The bands are the part to trust (below). |
| Tomorrow morning check | A table: how the IHSG closed after S&P 500 nights of each size | Read it at about 08:45 Jakarta, when the US close is known and the open has not happened. It is a frequency table, not a forecast of size. |
| Foreign flow | Foreign buy, sell, net, 5- and 20-session net, top five net buyers and sellers | Rupiah = foreign shares x close, a proxy within about 10% of news totals. It did not predict later returns by stock. |
| Breadth | Up, down and flat counts among liquid stocks, share above MA20 and MA50, value traded against its 20-session average | A description of the day. |
| Outside markets | US indices, VIX, US 10-year, an Indonesia ETF, gold, silver, WTI, copper, dollar index, USD/IDR, Nikkei, Hang Seng, Shanghai | Each row shows the bar date. Only closes that were final at 16:30 count; the US session of the same day comes later. |
| Intraday watchlist | Up to 5 stocks: entry reference, stop, target, R:R, lots, tier, flow label, holding time, the strongest case against | Rule A of [[IDX Brief Picks]]. Backtest: loses. |
| Swing watchlist | Up to 3 stocks from the priority tier, same fields, typical holding time | Rule B of [[IDX Brief Picks]]. Backtest: loses. "No candidates today" is a normal answer. |
| Priority and risk map | Every liquid stock in one of four tiers | Priority, measured speculative, wait for confirmation, defensive (below). The defensive and high-volatility tiers are the part with a use: as avoid lists. |
| Headlines | Titles and links from RSS feeds | Bloomberg's public headline feed, CNBC Indonesia, Google News searches for IHSG and Reuters, CNBC. Live brief only; old news cannot be replayed, so it is never part of the backtest. |
| Per-stock pages (in the app) | Chart with MA20, MA50, Fibonacci, flow label, 3 supports, 3 resistances, base swing, a view and a strategy sentence | 25 cards: picks first, then the watchlist, then the most traded. The two sentences are fixed templates, not analysis. |

**Risk-map tiers (fixed rules):**
- **Defensive:** a distribution label, or below both MA20 and MA50.
- **Priority:** above both MAs, an accumulation label, ATR at most 5% of the close, not more than 10% above MA20.
- **Measured speculative:** ATR above 5%, or extended more than 10% above MA20, or a 5-session gain of 10% or more.
- **Wait for confirmation:** everything else.

## The deck's pages and what Edgewise does instead
| Deck page | Edgewise |
|---|---|
| IHSG daily view (close, levels, scenario) | The exchange's composite figures. Levels from confirmed swings, MA20, MA50, 60- and 250-session extremes. Adds a next-session range forecast the deck does not have. |
| Foreign flow (buy, sell, net, 1-month bars; Stockbit's screen) | The exchange's own daily stock summary lists foreign buy and sell in **shares** per stock. Rupiah = shares x close. 23 Nov 2026: ours -Rp746B, InvestorTrust -Rp673B. 17 Nov: -Rp428.5B against Kontan's regular-market -Rp440.13B. |
| Per-stock page: "Big Money Flow" (Stockbit broker summary, a Big Dist to Big Acc gauge, top buyer and seller broker codes) | Same layout, but the broker summary needs paid data. The label comes from Chaikin money flow (0.6 x 20-session + 0.4 x 5-session; cut-offs +-0.10 and +-0.30) plus the foreign net figures. Levels and base swing are computed. |
| Per-stock page: chart with MA20, MA50, Fibonacci, 3 supports, 3 resistances, label, strategy | Same elements. View and strategy sentences from fixed templates. |
| Priority & risk map (priority / measured speculative / wait for confirmation / defensive) | Four tiers from the fixed rules above. |
| CSCTA MAPA: 0 to 100 rating from five weighted parts (25/15/15/20/25%), a three-step buy plan (705 / 685 / 665), a hard stop, two targets with R:R | Not rebuilt here. The bar labels are not in the PDF, so the rating's mapping is unknown. The Research Analyst's pack ([[Decision Log]] D-032, [[Position Cost Distribution]]) already covers single-stock reports. |
| Hand-drawn trend lines and targets | Not reproducible. Edgewise computes its own drawings (below). |
| Reading which broker bought | Not reproducible: needs Stockbit or another paid feed. The exchange's broker summary gives only each broker's total value, with no per-stock or buy and sell split. |

## What is accurate and what is not
**Accurate (measured, [[2026-11-24 IDX Brief day-by-day]]):**
- **The IHSG next-session range.** Built to hold 80% of sessions: low and high both held 78.8% in-sample (703 sessions) and 82.4%
  out-of-sample (358). The 50% band held 50.2% and 52.0%.
- **The US-night table.** After the S&P 500 fell 1% or more the IHSG closed up 39% of the time (158 sessions); after it rose 1% or more, 65%
  (177 sessions). "Follow the sign of the S&P 500's night" called the IHSG's direction 57.5% in-sample (515 sessions) and 60.9% out-of-sample (258).
  No paper found tested the S&P 500's close against the next-day JCI directly. Danila et al. (SAGE Open, 2023; 2014 to 2019 daily) found
  foreign flows and the S&P 500 did not move the IDX index in their model, so treat this as a measured regularity on Yahoo data, not a settled law.
- **Avoid signals.** High ATR, far above MA20, and a low foreign share of trading all did worse (the lowest foreign-share tenth lost 2.3% over
  10 sessions after fees, the highest 0.5%).

**Not accurate:**
- **The picks.** Intraday: out-of-sample 1,790 trades, 26.7% wins, -0.34R. Swing: 892 trades, 33.3% wins, -0.36R, median 6 sessions held.
  Every gate in `config/risk.yaml → backtest_gates` fails except the trade count. The brief prints these odds beside the picks.
- **The IHSG's direction at the close.** Closed up 53.2% in-sample and 49.2% out-of-sample; a walk-forward model at the close scored 48.4%,
  worse than always saying "up". Use the US-night table instead.
- **The risk-map tiers as a buy list.** In-sample they did not separate (priority -0.52% over 10 sessions, defensive -0.50%). Out-of-sample,
  gross: priority -0.34%, speculative +0.20%, wait +0.22%, defensive -1.03%.
- **The flow label** is Chaikin money flow, not the broker summary. **Cash dividends are not adjusted** in the price history.

## Data used
- **Exchange daily summaries** from `www.idx.id`: 1,200 sessions (2021-11-23 to 2026-11-23), 982 stock codes (756 listed on the first day, 945 on
  the last), so delisted stocks appear in past days and there is no survivorship bias. Prices are back-adjusted for splits and rights using the
  exchange's own `Previous` reference price (172 corporate-action days found); adjusted closes equal Yahoo's for BBCA and TLKM on all 1,200 sessions.
- **Yahoo** for outside markets, each with the UTC time its daily bar becomes known, and as the fallback for IDX bars.
- Endpoints, fields, limits and the note that Rassam has not reviewed this source: [[Data Sources]].

## Chart drawings
Computed and painted on Edgewise's own charts only, never written to TradingView (`src/edgewise/brief/drawings.py`):
- support and resistance rays;
- Fibonacci retracement of the main swing over the last 120 sessions;
- a trend line through the last two confirmed swing lows or highs;
- the XABCD pattern on the last five confirmed swings, with its four ratios; named Gartley, Bat, Butterfly or Crab when the ratios fit within 8%;
- a long position box (entry, stop, target, R:R) for each pick.

All are display only. None was tested as a signal. Related maps: [[Other Frameworks]], [[Fibonacci Retracement]], [[Support and Resistance]].

## Open
Forward test (30 sessions, filled by the scorecard); Rassam's review of the `www.idx.id` source; whether to pay for broker-summary data; live
intraday data for intraday entries. See the Dev Board and [[IDX Brief Picks]] for what a retest would need.

## Correction 2026-11-25
The stock bars behind the pick backtest were wrong before 2025 (flat bars where the exchange published no opening
price). Fixed and rerun; the corrected figures and the cause are in [[IDX Brief Picks]]. Picks out-of-sample now:
intraday 1,791 trades, 27.9% wins, -0.33R; swing 897 trades, 33.9% wins, -0.35R. The verdict (not validated, paper
only) is unchanged, and the IHSG range and US-night figures above are unaffected (82.5% and 61.0% with one more session).
