# Round 16 W1: NASDAQ / index futures, low timeframe: preregistration

Written 2026-12-22 by the W1 workstream, before any backtest result of this round. Binds every number in `report.md`.
Rules of the round: `scripts/research/round16/BRIEF.md` and the sections "Costs", "Method", "Pass rule for the paper
route", "Already failed" of `scripts/research/round15/BRIEF.md`. Harness reused: `scripts/research/lit_amd/` (`lib.py`
loader and cost model, `sim.py` fills and exits, `stats.py` summary / gates / Monte Carlo, `round3.py` demo account and
verdict). Sources of every rule element: `SOURCE.md`.

## Data, sessions, roll
- LSE Data 1m bars, CME E-mini Nasdaq-100 (NQ) and E-mini S&P 500 (ES) continuous front month, 2017-01-02 to
  2026-12-11 (`data/cache/lit_amd/raw`). Sanity (lit_amd `sanity.py`, run for both, `sanity_out.txt`): no bad OHLC, no
  duplicates, no non-positive prices, no jump > 40x the median 1m range; flat bars 12% in 2017 (thin overnight hours).
- Times in New York. RTH = 09:30-16:00. The daily RTH close = close of the last bar starting before 16:00.
- **Roll:** the continuous contract jumps 0.8-1.4% at the start of the expiry week in 2023-26 (measured: the break
  jumps of the Sunday/Monday session of the week of the third Friday of Mar/Jun/Sep/Dec). No rule here holds a position
  across the 17:00 halt (the simulator exits at the last close before any gap > 30 minutes). **Every New York date in
  the expiry week (Monday-Friday of the week holding the third Friday of Mar/Jun/Sep/Dec) is dropped from trading**
  (its bars still count in look-backs that do not span two days). For the daily regime label the closes are
  back-adjusted: at each roll the largest absolute break jump between the Saturday before and the Tuesday of the expiry
  week is subtracted from all earlier closes (that jump includes one session's market gap; stated as a limit).
- ADR14 = mean of the prior 14 RTH days' high - low (no prior close, so no roll effect).

## Splits and regime
- Design = signal before 2023-01-01. Validation = 2023-01-01 to 2026-12-11, whole and per year. The validation years
  were read by LIT AMD (D-197) for another rule on NQ; no clean holdout; the paper forward test is the held-back test.
- Regime label of NY date d (per instrument, from closes up to d-1 only): **bull** = C(d-1) > SMA200 and
  C(d-1)/C(d-31) - 1 > 0; **bear** = C(d-1) < SMA200 and 30-day return < 0; **mixed** = otherwise; **none** before 200
  days exist. Every version is reported per regime in design and validation.

## Costs (lit_amd `lib.side_cost`; every result also at 2x)
- NQ: 1 tick (0.25 pt) slippage + $2.25 commission a side, $20 a point = 0.3625 pt a side.
- ES: the same formula at ES's contract, 1 tick 0.25 pt + $2.25 / $50 = 0.295 pt a side (lib.py has no ES entry; the
  same broker placeholder).
- Fills and exits: `sim.py` unchanged: market = next bar open after the decision bar closes; limit fills only on a
  trade through by one tick; stop entries at max(open, level); stop first when stop and target share a bar; targets need
  a trade through; R = net P&L / planned risk. F-IM's trailing exit is not in sim.py: its own loop `im.py` uses the same
  fill and cost code and is checked against sim.run with the trail off (identical trades required).

## Families and versions (R1 = literal, design only; 25 versions)
Count of versions in all rounds <= 40. "Pooled" = NQ and ES traded side by side, one position per instrument.

### F-SB-P: Powell Trades' 10 AM key-open model (NQ only; ES only as the correlation partner) — `SOURCE.md` §1
Per day: K = open of the 10:00 bar. From 10:00, running high H and low L. Bearish setup (long = mirror):
- manipulation: H - K >= M, M = 0.05 x ADR14 (inferred: "2 points is not a manipulation");
- trigger: the first clock-aligned 5m bar starting 10:00..10:55 that closes below K, with H - K >= M reached by its
  close and at least two 1m closes below K since the bar that made H; decision = close of that 5m bar;
- one bearish and one bullish trigger a day at most (his "two losses in a day I get off": at most 2 trades);
- entry E1: sell limit at K from the decision to 11:00 (fill through by a tick); E2: market at the next open;
  E3 rejection block: after the decision, the first 1m bar up to 11:00 with high >= K, close < K and close < open;
  market at the next open, stop = that bar's high + 1 tick;
- stop (E1, E2): H at the decision + 1 tick ("the protected high");
- target: the nearest draw on liquidity below the entry reference among the 09:30-10:00 low, the overnight low
  (18:00-09:30) and the prior RTH day's low; trades with planned reward:risk < 1 skipped; none below → 5R;
- flat by 14:00 (the close of the 10:00 4-hour candle) or the target / stop;
- Powell's filters ("full"): skip Mondays; skip a day whose overnight range (18:00-09:30) > 2x its 20-day median ("Asia
  or London expands like 600 points"); skip FOMC days and the day before NFP; skip when ES has NOT also traded beyond its
  own 10:00 open in the manipulation direction by the decision ("no correlation"). PPI dates are not on disk: not applied.
Versions: **P1** E1, no filters · **P2** E1 + full filters · **P3** E2 + full · **P4** E3 + full · **P5** E1 + full,
stop sized for 1:5 to the target (stop = K +/- max(|K - target| / 5, 0.03 x ADR14)) · **P6** P2 + break-even at +1R.

### F-SB-S: ICT Silver Bullet, literal windows (NQ) — `SOURCE.md` §2
Window W (03:00-04:00, 10:00-11:00, 14:00-15:00). Liquidity = high / low of the 60 minutes before W. Bearish: a bar in W
trades above that high (sweep); the first bearish FVG completed in W from bars at/after the sweep (low[a] > high[c] by
>= 1 tick); sell limit at high[c] (the gap's near edge) resting to W's end; stop = highest high since the sweep + 1
tick; target = the prior hour's low (skip if reward:risk < 1); flat by W end + 60 min. Long = mirror. First setup per
window per side; one trade at a time.
Versions: **S1** 10:00 window, 1m FVG · **S2** all three windows, 1m · **S3** 10:00 window, FVG on 5m bars (decision on
the 5m close) · **S4** S1 with a fixed 2R target.

### F-IM: intraday momentum with noise bands (Zarattini, Aziz, Barbon 2024), pooled NQ + ES — `SOURCE.md` §3
O = 09:30 open; Cp = prior RTH close; for each minute m, sigma(m) = mean over the prior 14 RTH days of
|close(m) / open - 1|. UB = max(O, Cp)(1 + sigma), LB = min(O, Cp)(1 - sigma). At each check time from 10:00 to 15:30
(decision = close of the bar ending at the check): long if close > UB, short if close < LB; market entry at the next
open. Exit at a later check if a long closes below max(UB, VWAP) (short: above min(LB, VWAP)); a close beyond the opposite
band reverses; all flat at 16:00. VWAP = RTH typical price x volume from 09:30. **1R = O x sigma at the entry check**
(the band half-width; a position is sized from it, the paper's volatility sizing in R units). Paper's own metric (the
daily % on 1x notional) reported beside it.
Versions: **I1** 30-minute checks (the paper) · **I2** 15-minute checks · **I3** 10-minute checks · **I4** 1-minute checks.

### F-ORB: opening range break, pooled NQ + ES — `SOURCE.md` §4
Form A (Zarattini and Aziz 2023, QQQ): opening range = first N minutes from 09:30; bullish (close > open of the range)
→ long at the next open, stop = range low - 1 tick, target 10R, else flat 16:00; bearish mirror; equal → none.
Form B (Zarattini and Aziz 2024): buy stop at the range high (bullish range) / sell stop at the range low, valid to
16:00; stop = 10% of ADR14 from the order level; flat 16:00.
Versions: **O1** A, N=5 · **O2** B, N=5 · **O3** A, N=1 · **O4** A, N=10 · **O5** A, N=15 · **O6** A, N=30 · **O7** B, N=15.

### F-MIM (own family): market intraday momentum, pooled NQ + ES — `SOURCE.md` §5
Cause it avoids: F4 (costs eat the move): the last half-hour of NQ moves ~0.3% against a 0.004% round trip; and F1
(regime): the effect is two-sided and tied to dealer gamma and leveraged-ETF rebalancing flows at the close, not to
trend. Entry market at 15:30 open (decision = 15:29 bar close), exit at 16:00 (flat_by). Stop = entry -/+ A30, A30 = mean
high - low of the 15:30-16:00 window over the prior 14 days; no target.
Versions: **M1** side = sign(prior close → 15:30 close) (Baltussen et al. 2021) · **M2** side = sign(prior close →
10:00) only when sign(15:00 → 15:30) agrees (Gao et al. 2018) · **M3** M1 only when |prior close → 15:30| > 1 x the
14-day standard deviation of daily close-to-close returns · **M4** M1 with the decision at 15:49 close, entry 15:50
(10-minute hold), stop = A30.

## R2 refinements (design data only; at most 15; each a named hypothesis)
On each family's R1 pick (highest design mean R at 1x among versions with >= 100 design trades; fewer: the most
trades), at most 3 levers from this menu, chosen after R1 on design numbers only:
G1 regime agree (longs only bull or mixed, shorts only bear or mixed) · G2 break-even at +1R · G3 shorter window or
earlier flat (named per family) · G4 costs <= 10% of planned risk (LIT L7) · G5 target change (2R, 3R or the DOL) ·
G6 skip FOMC / CPI / NFP days · G7 entry type change (limit at a named level with the fill-through rule).
A lever is kept if it raises design mean R by >= 0.03R and keeps >= 100 design trades (F-SB-P: >= 30). The stack of
kept levers is one more version. Every R2 version is listed.

## Finalists (at most 3, at most 1 per family)
Eligible: design passes the D-188 design items (>= 30 trades; mean R > 0 with the day-clustered bootstrap 5th
percentile > 0; PF >= 1.2; mean > 0 at 2x costs) and beats both controls. Ranked by the bootstrap 5th percentile.
A family with none gets no validation read and is reported as failed on design.

## Controls (design and validation, per finalist; design for any version that meets the other design items)
(a) random: each trade re-drawn 20 times on another day of the same split, same instrument, same regime label, same
side, same New York hour (random minute of it), same stop distance in ADR14 units, same planned reward:risk (or the same
exit rule for time-exit and F-IM trades), same flat-by time of day; (b) shift: the signal moved 1-7 days at the same
time of day (5 draws), same stop distance in ADR14 units and exits.

## Validation read (once per finalist) and pass rule (D-188, round 15 wording, never looser)
- Design: >= 30 trades; mean R > 0 and bootstrap 5th pct > 0; PF >= 1.2; > 0 at 2x costs; beats both controls.
- Validation: >= 30 trades; mean R > 0; > 0 at 2x; PF >= 1.1; > 0 without its best instrument and without its best
  10 days; beats the random control; positive in >= 3 of the 4 validation years it traded (2026 with 10+ trades).
- Grade-B gates beside it (`config/risk.yaml → backtest_gates`): 100 trades, PF 1.3, drawdown <= 25% at 1% risk,
  +0.15R, OOS/IS >= 0.5, > 0 at 2x costs, Monte Carlo dd95 <= 35% at 1% risk. Claimed only when met.
- Monte Carlo: day-clustered bootstrap, 5,000 draws (`stats.monte_carlo`). Demo account: 100,000 USD at 0.25% and 1%
  risk, `config/risk.yaml` limits (`round3.demo`), 1x and 2x costs. Win rate beside break-even win rate, trades a year.

## Causality
A sample of signals per family is recomputed on bars cut at the decision bar; the same signal must come back.
