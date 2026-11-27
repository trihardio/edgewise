---
type: moc
status: draft
tags: [theories, quant, evidence]
source: claude
updated: 2026-11-26
---
# Market Theories

What Edgewise believes about markets, how strongly, and on what evidence. One row per belief. A belief changes only
when a measurement changes it, and the row says which one. This is the note to read before trusting any signal, and
the note to update after every study or backtest.

## How a belief earns its place
1. **Studied**: a concept note exists with an exact rule and the published evidence.
2. **Tested on history**: measured on real data, in-sample and out-of-sample apart, against the baseline for the same
   asset and horizon, with an interval. Most ideas stop here with "no edge".
3. **On trial**: recorded with every paper decision of the screener (`src/edgewise/screener/trial.py`) and scored by
   lift in [[Screener Lessons]]. It changes no score, gate or weight.
4. **Confirmation**: moved into `hunter.confirmations` (`config/screener.yaml`) by Rassam, once its lift holds over
   30 or more true cases. The learning loop then tunes its weight within 0.5x to 1.5x.
5. **Strategy rule**: only through a backtest that passes `config/risk.yaml` gates and a forward test.

Win rate alone is not edge. Every row below compares with a baseline: a 60% hit rate means nothing where every day
wins 59%. Rassam's targets are per trade, net: intraday 3-5%, swing 10-15%.

## The ledger (study of 2026-11-25, D-067)
Four areas, about 480 tested cells plus the CAPM quintile sorts, real data to 2026-11-23. Out-of-sample (OOS) is the last 30% of each history.

| Belief tested | Result | Evidence (OOS unless said) | Status |
|---|---|---|---|
| A Stochastic RSI cross up through 20 marks a buy | **No edge** on crypto 1h, IDX and Nasdaq; inconclusive on crypto 4h and 1d | Win rate vs baseline -8.9 to +3.4 points over 10 bars, every interval covers 0 (n 75 to 1,752). My own check, BTC 4h: 50.3% vs 50.1% | On trial (`stoch_rsi_turn`) |
| The same, only above the 200-bar average | No edge | -4.5 to +1.6 points | Dropped |
| Stochastic RSI adds confluence to RSI | **No**: it is the same information | Correlation 0.46-0.54 with RSI, 0.75-0.80 with slow %K; adding it to RSI < 30 raised no win rate, crypto 1h got worse by 3.9 points | Belief kept: same-family indicators do not stack ([[Indicators]]) |
| RSI(14) under 30 marks a bounce | Unstable lead on IDX only | IDX +19.6 points and +2.9% over 10 bars OOS, but +3.4 in-sample; negative on crypto 4h and 1d | On trial (`rsi_extreme`) |
| High-beta stocks earn more (CAPM) | Not shown | IDX top-minus-bottom beta quintile +0.28% a month (interval -2.8 to +3.2); Nasdaq-100 +4.59% OOS but flat in-sample (one AI-led regime) | Beta = risk information only |
| Low-beta stocks have better risk-adjusted returns | No edge: the sign flips | Sharpe gap IDX +0.37 in-sample, -0.08 OOS; Nasdaq-100 +0.43, -0.63 | Dropped as a filter |
| Past alpha persists | Inconclusive | Every interval covers 0 at 1 and 3 months | Not used |
| 12-1 momentum picks next month's winners | Inconclusive | IDX +0.13% a month, Nasdaq-100 +2.79% (interval -0.8 to +6.3); 42 OOS months cannot see a spread under about 3% | On trial (`momentum_12_1`, daily bars) |
| In crypto, a high-beta alt is a leveraged BTC | **Only on the way down** | In BTC-up weeks alts gained less than beta implies (slope gap -2.03, interval -3.2 to -0.7); in down weeks beta held | Sizing rule for the Risk Monitor; on trial (`high_beta`) |
| Put/call extremes are a contrarian signal | No edge on SPY or QQQ | Top decile +0.29 points over 10 days, hit 63-65% vs 59-61%, interval covers baseline (n=65) | Context only |
| VIX backwardation, and the first day back in contango, mark a low | Inconclusive | +4.49% and 80% hit after the first day back, on **5** cases | Context; too rare to trust |
| High SKEW warns of a drop | **Wrong direction** | High SKEW was followed by shallower drawdowns, in-sample and OOS | Belief dropped |
| Deribit DVOL predicts BTC | Size of move yes, direction no | Next-day absolute move 2.52% vs 1.52% when DVOL is high; no difference in direction | Use for stop width and sizing, not bias |
| An inverted yield curve is bad for stocks next month | No edge at 1 month; too few cases beyond | S&P 500 +0.99 points OOS after inversion, sign flipped from in-sample | Context: a quarters-long flag |
| Rising real yields push gold down next month | No edge forward | -0.58 points, interval -2.7 to +1.6; the same-day correlation is about -0.5 | Explains moves, does not predict them |
| A strong dollar hurts gold, BTC and IHSG | No edge | Every interval covers 0; the BTC in-sample result was a bull-market artefact | Context |
| Rising net liquidity lifts BTC | Same sign twice, underpowered | +6.0 points in-sample, +6.5 OOS (interval -0.6 to +13.4, n=25) | On trial (`macro_liquidity_rising`) |
| Widening credit spreads precede weak stocks | Not shown: if anything a rebound | +2.16 points, interval -0.4 to +4.7 | On trial (`macro_credit_widening`) |
| A positive earnings surprise drifts for weeks | No edge on large caps | 2,476 events, 30 Nasdaq names; the 60-day gain vanished after subtracting QQQ | [[NASDAQ Gap Drift]] stays on its own backtest |
| Cheap or high-quality stocks outperform | **Untested here** | No free point-in-time fundamentals; today's ratios would be lookahead | Published evidence only ([[Valuation Ratios]], [[Quality and Profitability]]) |
| A GARCH model forecasts volatility better than "last month repeats" (study of 2026-11-26, D-070) | **Only on gold** | Error over the next 21 sessions, volatility points: S&P 500 7.0 vs 6.4, Nasdaq 100 7.9 vs 7.7, Bitcoin 28.4 vs 19.2, gold 6.0 vs 7.2, IHSG 9.0 vs 8.9 (63 to 71 windows, no intervals) | Shown with its own error in Quant → Stochastic; realised volatility stays the default for sizing |
| A VIX spike fades towards its long-run level | **Yes for VIX and VXN**, no for VVIX | 21 sessions ahead, error in points: VIX 5.5 vs 6.2 for "stays where it is" (132 steps), VXN 5.2 vs 5.6 (92), VVIX 14.2 vs 13.3 (71). Half-life 34 sessions for VIX | Context for volatility, not a trade: it gives no timing |
| Options price falls above what a bell curve implies (Heston fit) | Yes: a fact of today's quotes, not a forecast | Heston misses the surface by 1.0 to 1.7 volatility points against 7 to 8 for a flat volatility; price-volatility correlation −0.30 to −0.66 | Risk map for stops and size ([[Stochastic Models]]); untested as a forecast |
| Tomorrow's range can be forecast; tomorrow's direction cannot (study of 2026-11-26, D-071) | **Yes for the range, on all nine assets** | Next-session high-low range, error against "tomorrow = today": NQ −23.4% (5,503 sessions), ES −23.5%, SPX −24.2%, oil −23.5%, RTY −22.1%, BTC −21.2%, gold −20.9%, IHSG −18.1%; Newey-West t 6.9 to 25.2. Against the 5-day mean the gain is only 6 to 10%. Return today→tomorrow: −0.03 to −0.09 (IHSG +0.125), under 1% of variance | A sizing input ([[Range Forecast]]): stop width and position size in Quant → Volatility and the Trade Planner. Not a signal; no strategy has been tested with it |
| The IHSG's next close can be called from what is known at 16:30 (study of 2026-11-26, D-072) | **No**, at any horizon | 2020-2026, 1,662 sessions: 52.9% against 52.3% for always up (next session), 52.7% (session after), 54.2% = 54.2% (5 sessions). 16 drivers incl. dollar, rupiah, rates, VIX, Asia | Shown as "no edge" in the brief |
| The US night calls the IHSG's next close | **Yes, through the opening gap** | At 08:45: 59.0% against 52.3% (interval 57.1 to 60.9, edge +6.7 pts, +4.5 to +9.0); 72% when the model is 70% sure (15% of days); 64.6% on days that moved 2% or more | Brief → IHSG call; tool `brief.ihsg_call`. Not a trade from the prior close |
| A day-ahead model can warn of a crash | Only when it starts abroad | Right on 9 of the 12 largest moves since 2020; wrong on 16 Oct 2026 (−11.6%), 28 Jan 2026 (−7.3%), 10 Sep 2020 (−5.0%), all local or mid-session | Not a crash warning |
| Fibonacci, swing and pivot levels turn the IHSG | **No** | Held 40 to 44% of touches, the same as a random price at the same distance (2010-2026). Only the 200-session average held more (44.1% vs 38.3%); 60-session extremes gave way more | Levels are places to watch and to put stops beyond ([[2026-11-26 IHSG direction model]]) |

Sources: `vault/10-Strategies/assets/concepts/learn-{stochastic,capm,optionsflow,fundamentals}.json`, written by
`scripts/learn_*.py`. Notes: [[Stochastic RSI]], [[Stochastic Oscillator]], [[CAPM and Beta]], [[Factor Models]],
[[Low-Beta Anomaly]], [[Cross-Sectional Momentum]], [[Put-Call Ratio]], [[Options Flow]],
[[Implied Volatility Skew]], [[VIX Term Structure]], [[Max Pain]], [[Yield Curve]], [[Real Yields and Gold]],
[[Dollar and Emerging Markets]], [[Liquidity and Credit]], [[Earnings Surprise and Drift]].

## What changed in how Edgewise reads a market
- **No new confirmation was added.** Nothing studied here beat its baseline out-of-sample with in-sample agreement,
  so none of it was allowed to raise a score. Adding an untested indicator to a checklist makes the checklist feel
  stronger while the win rate stays where it was.
- **Oscillators are one vote.** RSI, Stochastic and Stochastic RSI measure the same thing; count at most one.
- **Beta and DVOL are for sizing.** They say how much a position can move, not which way.
- **Macro is weather, not a trigger.** Curve, real yields, dollar, liquidity and credit go into reports as context.
- **Large-cap news is priced fast.** The earnings-surprise sign carried nothing after the reaction day.

## Limits of this study
- Stock universes are today's index members: every average return is biased upward (survivorship).
- 42 out-of-sample months cannot detect a monthly spread under about 3%: "inconclusive" often means underpowered.
- No shorts, no intraday IDX (Yahoo's 09:00 bar has no volume, see [[IDX]]), no crypto funding, no parameter sweeps.
- Several citations were checked on abstracts only and are marked `(unverified)` in their notes.
- With hundreds of cells, a few pass by chance. The handful that passed were not the declared hypotheses.

## Next tests worth their cost
- Let the trial signals collect 30+ resolved paper decisions each, then read their lift in [[Screener Lessons]].
- Point-in-time fundamentals (SEC EDGAR company facts with filing dates, including delisted names) for value and quality.
- RSI under 30 on IDX with a survivorship-free universe.

## From the statistical tests (2026-11-27)
Two new research notes test the classic statistical tests and the published anomalies on IDX data: [[2026-11-27 Time-series tests on IDX]] and [[2026-11-27 Quant anomalies on IDX]]. The results are measured in those notes, not here, so read them before using any claim in this ledger. The concepts behind them are listed in [[Quant]] under "Statistical tests and anomalies (2026-11-27)", starting at [[Time-Series Tests for Trading]]. The second note is still being written.
