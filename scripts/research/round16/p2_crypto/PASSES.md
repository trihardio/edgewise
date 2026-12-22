# Phase 2, crypto (X1 noise-band trend days, X2 Listing Decay Short): the five passes (append-only log)

Every candidate below is written here BEFORE it is run. Results are appended under each pass after the run; nothing
above a results block is edited afterwards. Times are UTC (the Mac's clock, `date -u`).

## Fixed method (written 2026-12-21T18:50Z, before any pass candidate ran)
- X1 = noise-band trend-day capture, **candidate, not a finalist** (W2 F1: all 12 W2 versions lost on BTC/ETH/SOL
  design data). v0 = W2 `params/F1_V01.json` (30-minute marks, VWAP trail, UTC day session), run on 15m bars for every
  coin (`x1.py`; proof against W2's 1m trades in `out/prove_x1.json`).
- X2 = Crypto Listing Decay Short, **existing rule** (live YAML). v0 = the YAML through the official engine, reproduced
  trade for trade by `x2.py` (`out/prove_x2.json`).
- Slices. X1: design = before 2023-01-01, choose = odd calendar months of the entry, check = even; validation =
  2023-01-01 on. X2 (lead's deviation): design = before 2024-07-01, choose = odd calendar quarters (Q1, Q3) of the
  entry, check = even (Q2, Q4); final read = 2024-07-01 on. No new version is simulated on validation until `FREEZE.md`
  exists (`core._guard` refuses it).
- Score (`lib.score`): demo account (`lib.demo`, round3.demo logic) at 0.25% risk, 1x costs, on the slice's trades
  only; 100,000 USDT, config/risk.yaml account limits (open risk 5%, daily loss 3%, drawdown halt 15%), one position a
  coin, same-time entries ordered by crc32 of the symbol. Return a year = (end / start) ^ (1 / years) - 1, years =
  slice months / 12 (X1 choose 1.5, check 1.5; X2 choose 2.25, check 2.25). Max drawdown and trades a year (all the
  rule's trades in the slice / years) beside it. The no-halt demo is reported beside it, never used to pick.
- Pick: among the pass's candidates that meet the choose half of the rule (return a year >= parent + 5% of |parent|
  with drawdown not worse, OR drawdown <= parent - 5 points with return not lower) AND keep trades a year >= 80% of
  the parent's, the highest return a year. When the parent's return is negative, "+5%" means the loss shrinks by at
  least 5% of its size. If none meets it, the highest return a year is "the best candidate" and the pass is "no change
  found" (it is not run on check). The pick only is run on check: it counts if the figure that qualified it on choose
  (return, or drawdown) moves the same way on check versus the parent's check figure, and check trades a year >= 80%
  of the parent's check trades a year.
- Budget: at most 6 candidates a pass, at most 30 versions a strategy (v0 counts as one).

## X2 pass 1 (candidates written 2026-12-21T18:41Z, before any of them ran)
Parent X2-v0: choose +4.105%/yr, max dd 2.46%, 58.2 trades/yr, +0.280R; check +5.411%/yr, dd 3.00%, 76.9 trades/yr.
Choose-slice anatomy of v0 (131 trades, `out/v0_x2_design.parquet` slice = choose): stops 71 trades -0.53R, targets 41
+1.51R, time stops 17 +0.67R; regime bull 100 +0.35R, bear 18 +0.39R, mixed 13 -0.39R; Binance 96 +0.24R, Bybit-only
35 +0.39R; memecoins 15 -0.24R; tier "new" (no 15 days of volume yet) 122 of 131; age 10-15 +0.33/+0.44R, 16-24 lower;
stop width quintiles +0.66 / +0.39 / +0.43 / -0.03 / -0.07R; trades over in 3 days or less -0.19R; no half-off -0.83R
(56), half-off +1.11R (75). Mean real funding +0.023R a trade (shorts receive).
Candidates (`cands/p1_x2.json`):
- **X2-p1a**: mixed-regime signals lose (choose: 13 trades -0.39R); skip a signal when the signal day's round 14 label is mixed. Change: {"gates": ["no_mixed"]}
- **X2-p1b**: memecoin signals lose (choose: 15 trades -0.24R) and pay 100 bps slippage; drop the meme class. Change: {"cls_ok": ["alt", "major"]}
- **X2-p1c**: stops wider than ~24% of price earn about 0R (choose: 52 trades); cap the stop at 30% of the close so wide-stop trades risk less price room and the 2R target sits closer. Change: {"p": {"stop_max": 0.3}}
- **X2-p1d**: narrow-stop trades earn most (S<=15%: +0.5R) and wide ones ~0R; risk weight 1.3 / 1.0 / 0.7 by stop width (mean weight about 1). Change: {"size": "tilt_S"}
- **X2-p1e**: targets and long time-stop exits carry the edge (time-stop exits +0.67R after 30-60 days); a 3R target lets the half that rides after 1R run further. Change: {"p": {"target_r": 3.0}}
- **X2-p1f**: the widest stops (top fifth, median 45%) earn -0.07R; skip a signal whose stop is wider than 45% of the close (removes about a tenth of trades). Change: {"p": {"skip_wide": 0.45}}

### X2 pass 1 results (run 2026-12-21T18:45:07Z)
Parent X2-v0: choose +4.105%/yr, dd 2.46%, 58.2 tr/yr, +0.2802R (no-halt +4.11%/yr); check +5.411%/yr, dd 3.00%, 76.9 tr/yr, +0.2821R (no-halt +5.41%/yr).
- X2-p1a: choose +4.747%/yr, dd 2.46%, 53.3 tr/yr, +0.3520R (no-halt +4.75%/yr); meets the choose rule: ret
- X2-p1b: choose +4.521%/yr, dd 1.50%, 51.6 tr/yr, +0.3478R (no-halt +4.52%/yr); meets the choose rule: ret
- X2-p1c: choose +4.976%/yr, dd 2.56%, 61.8 tr/yr, +0.3190R (no-halt +4.98%/yr); meets the choose rule: no
- X2-p1d: choose +4.924%/yr, dd 2.33%, 58.2 tr/yr, +0.2802R (no-halt +4.92%/yr); meets the choose rule: ret
- X2-p1e: choose +3.891%/yr, dd 2.82%, 54.2 tr/yr, +0.2861R (no-halt +3.89%/yr); meets the choose rule: no
- X2-p1f: choose +4.831%/yr, dd 2.58%, 58.7 tr/yr, +0.3259R (no-halt +4.83%/yr); meets the choose rule: no
Pick X2-p1d (qualified on ret); check +5.479%/yr, dd 3.28%, 76.9 tr/yr, +0.2821R (no-halt +5.48%/yr); same way on check: True; check trades kept: True. **Pass 1 counted: True.**

## X1 pass 1 (candidates written 2026-12-21T18:45Z, before any of them ran)
Parent X1-v0: choose -6.507%/yr, max dd 15.14% (HALTED by the 15% drawdown rule in the first weeks of 2020), 102,563
trades/yr, -0.131R; check -10.592%/yr, dd 15.46% (halted), 103,975 trades/yr, -0.157R. Parent return is negative:
"+5%" means the loss a year shrinks by 5% of its size (to -6.181%/yr or better) with drawdown not worse.
Choose-slice anatomy of v0 (153,844 trades): gross -0.245% a trade, net -0.348%; every cell has negative gross: majors
-0.007% (3,062 trades, -0.07R), alts -0.22% (-0.12R), memes -2.02% (-0.64R); tiers 1-40 -0.14R, 41-100 -0.12R, 101-250
-0.13R, new -0.14R; Bybit-only -0.21R; exits: trail 128,880 trades -0.72% gross (-0.22R), stop 10,273 -1.14R, time
(full-day trends) 14,691 +5.26% gross (+1.39R); regimes bear -0.14R, bull -0.13R, mixed -0.09R; first trade of the day
-0.21R, later ones -0.09 to -0.10R; noise band in round trips, quintiles: -0.26 / -0.14 / -0.10 / -0.08 / -0.07R.
Controls (design, mean net % a trade): rule -0.378%, random -0.341%, shift -0.351% (the controls' R is distorted by
tiny stop distances: -1.36R / -1.07R). Note D7: the halt decides the score within weeks; read the no-halt figure beside it.
Candidates (`cands/p1_x1.json`):
- **X1-p1a**: trailing exits lose -0.72% gross a trade (128,880 of 153,844 choose trades): the 30-minute VWAP/band check whipsaws; check the trailing exit every 2 hours instead (entries stay on 30-minute marks). Change: {"ver": {"exit_every": 120}}
- **X1-p1b**: the VWAP part of the trail sits close to price and cuts trends early; trail on the noise band only. Change: {"ver": {"trail": "band"}}
- **X1-p1c**: entries just past the band are noise; a band 1.25x wider keeps fewer false breaks (time exits, the real trend days, earn +5.3% gross). Change: {"ver": {"band_mult": 1.25}}
- **X1-p1d**: days whose noise band is under ~3.7 round trips lose most (-0.26R, lowest fifth); no entry when sigma at the mark is under 3 round trips. Change: {"ver": {"min_sig_rt": 3.0}}
- **X1-p1e**: memecoins lose -2.0% gross a trade and pay 100 bps slippage; drop the meme class. Change: {"cls_ok": ["alt", "major"]}
- **X1-p1f**: as p1a with a 1-hour trailing-exit check (a smaller step). Change: {"ver": {"exit_every": 60}}

## X2 pass 2 (candidates written 2026-12-21T18:49Z, before any of them ran)
Parent X2-p1d (v0 + risk weight 1.3 / 1.0 / 0.7 by stop width): choose +4.924%/yr, dd 2.33%, 58.2 tr/yr; check
+5.479%/yr, dd 3.28%, 76.9 tr/yr. Choose anatomy (131 trades, weighted R = w x R): mixed regime 13 trades -0.31 wR;
memes 15 -0.23 wR; weight 0.7 (stop > 24%) 53 trades -0.012 wR, weight 1.0 29 +0.52, weight 1.3 49 +0.60; age 10-14
+0.40, 15-19 +0.33, 20-24 +0.08 wR (20 trades); stops 71 trades -0.50 wR; Thursdays and Sundays about 0 (not used: no
reason found beyond the sample).
Candidates (`cands/p2_x2.json`):
- **X2-p2a**: mixed-regime signals still lose (13 trades -0.39R, weighted -0.31R); skip a signal when the signal day's label is mixed. Change: {"gates": ["no_mixed"]}
- **X2-p2b**: memecoins still lose (15 trades, weighted -0.23R); drop the meme class. Change: {"cls_ok": ["alt", "major"]}
- **X2-p2c**: the 0.7-weight wide-stop group earns -0.02R; skip the widest (stop > 45% of the close). Change: {"p": {"skip_wide": 0.45}}
- **X2-p2d**: the wide-stop group (53 trades) earns about 0R at weight 0.7; cut its weight to 0.4. Change: {"size": "tilt_S2"}
- **X2-p2e**: signals at age 20-24 earn +0.07R (20 trades) against +0.27 to +0.34R younger; end the age window at 19 days. Change: {"p": {"amax": 19}}
- **X2-p2f**: cap the stop at 30% of the close (pass 1: return up, drawdown slightly worse on v0); the weights now cushion the wide group. Change: {"p": {"stop_max": 0.3}}

### X1 pass 1 results (run 2026-12-21T18:50:10Z)
Parent X1-v0: choose -6.506%/yr, dd 15.14%, 102562.7 tr/yr, -0.1314R, HALTED (no-halt -99.99%/yr); check -10.591%/yr, dd 15.46%, 103975.3 tr/yr, -0.1571R, HALTED (no-halt -100.00%/yr).
- X1-p1a: choose -4.613%/yr, dd 15.36%, 80329.3 tr/yr, -0.1308R, HALTED (no-halt -99.96%/yr); meets the choose rule: no
- X1-p1b: choose -1.833%/yr, dd 15.08%, 94617.3 tr/yr, -0.1317R, HALTED (no-halt -99.99%/yr); meets the choose rule: ret
- X1-p1c: choose -8.454%/yr, dd 15.15%, 82934.0 tr/yr, -0.1056R, HALTED (no-halt -99.95%/yr); meets the choose rule: no
- X1-p1d: choose -6.403%/yr, dd 15.03%, 93270.0 tr/yr, -0.1059R, HALTED (no-halt -99.97%/yr); meets the choose rule: no
- X1-p1e: choose -6.506%/yr, dd 15.14%, 100847.3 tr/yr, -0.1228R, HALTED (no-halt -99.99%/yr); meets the choose rule: no
- X1-p1f: choose -5.831%/yr, dd 15.07%, 91839.3 tr/yr, -0.1310R, HALTED (no-halt -99.98%/yr); meets the choose rule: ret
Pick X1-p1b (qualified on ret); check -10.366%/yr, dd 15.19%, 97082.7 tr/yr, -0.1780R, HALTED (no-halt -100.00%/yr); same way on check: True; check trades kept: True. **Pass 1 counted: True.**
Note (written after the run, not a rule change): both X1-p1b and its parent halt at the 15% drawdown in the first
weeks of each slice, so the counted change measures when the halt came, not a better rule: check mean R fell from
-0.157R to -0.178R a trade. It counts under the fixed rule and is reported as such, with this note (DEVIATIONS D7).

### X2 pass 2 results (run 2026-12-21T18:54:33Z)
Parent X2-p1d: choose +4.924%/yr, dd 2.33%, 58.2 tr/yr, +0.2802R (no-halt +4.92%/yr); check +5.479%/yr, dd 3.28%, 76.9 tr/yr, +0.2821R (no-halt +5.48%/yr).
- X2-p2a: choose +5.403%/yr, dd 2.33%, 53.3 tr/yr, +0.3520R (no-halt +5.40%/yr); meets the choose rule: ret
- X2-p2b: choose +5.313%/yr, dd 1.60%, 51.6 tr/yr, +0.3478R (no-halt +5.31%/yr); meets the choose rule: ret
- X2-p2c: choose +5.661%/yr, dd 2.41%, 58.7 tr/yr, +0.3259R (no-halt +5.66%/yr); meets the choose rule: no
- X2-p2d: choose +4.965%/yr, dd 1.88%, 58.2 tr/yr, +0.2802R (no-halt +4.96%/yr); meets the choose rule: no
- X2-p2e: choose +4.758%/yr, dd 1.76%, 49.3 tr/yr, +0.3176R (no-halt +4.76%/yr); meets the choose rule: no
- X2-p2f: choose +5.661%/yr, dd 2.55%, 61.8 tr/yr, +0.3190R (no-halt +5.66%/yr); meets the choose rule: no
Pick X2-p2a (qualified on ret); check +5.378%/yr, dd 3.28%, 74.7 tr/yr, +0.2870R (no-halt +5.38%/yr); same way on check: False; check trades kept: True. **Pass 2 counted: False.**

## X2 pass 3 (candidates written 2026-12-21T18:56Z, before any of them ran)
Parent X2-p1d (pass 2 kept it). Extra choose anatomy of its 131 trades (quartiles, weighted R): signal-day fall
-9% or more +0.24, to -4.9% +0.20, to -3% +0.20, under -3% +0.70; distance below the coin's high since listing
+0.30 / -0.14 / +0.55 / +0.64; signal-day volume / mean of 5 days before: bottom quarter (< 0.60) +0.02, others +0.29 to
+0.71 (10th / 15th / 20th percentile 0.46 / 0.51 / 0.55); day range / close: lowest quarter +0.66, highest +0.26.
Candidates (`cands/p3_x2.json`):
- **X2-p3a**: down days on volume under ~0.5x the 5 days before (bottom fifth) earn about 0R (+0.02 wR in the bottom quarter): skip them. Change: {"gates": ["vol_ok"]}
- **X2-p3b**: 56 trades that never reach the half-off lose -0.83R; take half off at 0.75R so more of them bank something. Change: {"p": {"part_r": 0.75}}
- **X2-p3c**: as p3b, with the stop to break-even also from 0.75R. Change: {"p": {"part_r": 0.75, "be_r": 0.75}}
- **X2-p3d**: positions held 30-60 days tie up the coin while the listing effect has faded; time stop at 30 days. Change: {"p": {"tstop": 30}}
- **X2-p3e**: small down days (fell under 3%) earn +0.70 wR against +0.20 to +0.24 for larger drops: weight x1.25 on those, x0.92 on the rest, on top of the stop-width tilt. Change: {"size": "tilt_S_ret1"}
- **X2-p3f**: targets carry +1.71 wR; a 2.5R target (between pass 1's 3R, which lowered return, and 2R). Change: {"p": {"target_r": 2.5}}

### X2 pass 3 results (run 2026-12-21T18:57:21Z)
Parent X2-p1d: choose +4.924%/yr, dd 2.33%, 58.2 tr/yr, +0.2802R (no-halt +4.92%/yr); check +5.479%/yr, dd 3.28%, 76.9 tr/yr, +0.2821R (no-halt +5.48%/yr).
- X2-p3a: choose +5.224%/yr, dd 2.63%, 56.9 tr/yr, +0.2966R (no-halt +5.22%/yr); meets the choose rule: no
- X2-p3b: choose +4.599%/yr, dd 2.29%, 58.2 tr/yr, +0.2625R (no-halt +4.60%/yr); meets the choose rule: no
- X2-p3c: choose +4.541%/yr, dd 1.60%, 60.0 tr/yr, +0.2437R (no-halt +4.54%/yr); meets the choose rule: no
- X2-p3d: choose +4.886%/yr, dd 2.38%, 58.2 tr/yr, +0.2836R (no-halt +4.89%/yr); meets the choose rule: no
- X2-p3e: choose +5.395%/yr, dd 2.42%, 58.2 tr/yr, +0.2802R (no-halt +5.39%/yr); meets the choose rule: no
- X2-p3f: choose +4.199%/yr, dd 2.28%, 55.1 tr/yr, +0.2580R (no-halt +4.20%/yr); meets the choose rule: no
No candidate met the choose rule; best candidate X2-p3e. **Pass 3: no change found** (not run on check).

## X1 pass 2 (candidates written 2026-12-21T18:57Z, before any of them ran)
Parent X1-p1b (band-only trail): choose -1.833%/yr, dd 15.08% (halted), 94,617 tr/yr, -0.132R; check -10.366%/yr, dd
15.19% (halted), 97,083 tr/yr, -0.178R. Choose anatomy (141,926 trades; gross -0.230%, net -0.333% a trade): majors
+0.012% gross (-0.05R), alts -0.21% (-0.13R), memes -1.94% (-0.63R); tiers -0.12 to -0.15R; trail exits 112,781 -0.92%
gross (-0.32R), stops 12,368 -1.14R, time exits 16,777 +5.85% gross (+1.87R); first trade of a day -0.20R, later
ones about -0.10R. The demo halts on its 536th trade (January-February 2020 had 199 trades on 8 coins at -0.18R).
Candidates (`cands/p2_x1.json`):
- **X1-p2a**: band-trail exits still lose -0.92% gross (112,781 trades); check the trailing exit every 2 hours. Change: {"ver": {"exit_every": 120}}
- **X1-p2b**: narrow-band days lose most (pass 1 anatomy); no entry when sigma at the mark is under 3 round trips. Change: {"ver": {"min_sig_rt": 3.0}}
- **X1-p2c**: a 1.25x wider band keeps fewer false breaks; time exits (+5.85% gross) are the edge. Change: {"ver": {"band_mult": 1.25}}
- **X1-p2d**: memecoins lose -1.94% gross a trade (2,380 trades, -0.63R); drop the meme class. Change: {"cls_ok": ["alt", "major"]}
- **X1-p2e**: a 14-day sigma swings with single wild days on alts; a 30-day lookback gives a steadier band. Change: {"ver": {"look": 30}}
- **X1-p2f**: a trailing exit that also flips the position doubles the costs on chop days; exit without the immediate reversal. Change: {"ver": {"no_reverse": true}}

## X2 pass 4 (candidates written 2026-12-21T18:59Z, before any of them ran)
Parent X2-p1d (passes 2 and 3 kept it); anatomy as in passes 2 and 3 (same 131 choose trades). Not re-proposed: the
pass 2 and 3 candidates (each already measured on choose; re-proposing the runner-up of a failed check would spend a
second check look on one family).
Candidates (`cands/p4_x2.json`):
- **X2-p4a**: stops 71 trades -0.50 wR and narrow stops earn the most R; a stop above the 3-day high (floor 5%) instead of the 5-day high. Change: {"p": {"stop_n": 3}}
- **X2-p4b**: the opposite reading of the stops: many stop-outs are new-coin noise; a stop above the 7-day high. Change: {"p": {"stop_n": 7}}
- **X2-p4c**: age 10-14 earns +0.40 wR, 20-24 +0.08 wR (20 trades); weight x1.15 young, x0.7 old, on top of the stop-width tilt. Change: {"size": "tilt_S_age"}
- **X2-p4d**: the 5% floor puts some stops inside one day's noise on new coins (day range median above 10%); floor the stop at 8%. Change: {"p": {"stop_min": 0.08}}
- **X2-p4e**: only the most extreme stops (over 60% of price) are hopeless; skip those (a few percent of trades). Change: {"p": {"skip_wide": 0.6}}
- **X2-p4f**: moving the stop to break-even right at 1R scratches trades that later reach 2R; move it at 1.5R (half still comes off at 1R). Change: {"p": {"be_r": 1.5}}
Measured before the run (choose, X2-p1d trades): median signal-day range / close 14.3%; 9.2% of trades have a stop at or under 8% of the entry (the ones p4d widens).

### X1 pass 2 results (run 2026-12-21T19:09:12Z)
Parent X1-p1b: choose -1.833%/yr, dd 15.08%, 94617.3 tr/yr, -0.1317R, HALTED (no-halt -99.99%/yr); check -10.366%/yr, dd 15.19%, 97082.7 tr/yr, -0.1780R, HALTED (no-halt -100.00%/yr).
- X1-p2a: choose -4.579%/yr, dd 15.45%, 76294.7 tr/yr, -0.1299R, HALTED (no-halt -99.97%/yr); meets the choose rule: no
- X1-p2b: choose -6.600%/yr, dd 15.03%, 86076.0 tr/yr, -0.1061R, HALTED (no-halt -99.97%/yr); meets the choose rule: no
- X1-p2c: choose -8.447%/yr, dd 15.07%, 77656.7 tr/yr, -0.1041R, HALTED (no-halt -99.95%/yr); meets the choose rule: no
- X1-p2d: choose -1.833%/yr, dd 15.08%, 93030.7 tr/yr, -0.1232R, HALTED (no-halt -99.99%/yr); meets the choose rule: no
- X1-p2e: choose -0.877%/yr, dd 15.58%, 90968.0 tr/yr, -0.1280R, HALTED (no-halt -99.98%/yr); meets the choose rule: no
- X1-p2f: choose -1.833%/yr, dd 15.08%, 94617.3 tr/yr, -0.1317R, HALTED (no-halt -99.99%/yr); meets the choose rule: no
No candidate met the choose rule; best candidate X1-p2e. **Pass 2: no change found** (not run on check).
Note (after the run): X1-p2f equals its parent trade for trade. In the UTC-day session the stop sits at the anchor open,
which lies between the upper and lower band, so a position is always stopped before the opposite band is crossed: the
reversal never fires and "no reversal" changes nothing. The version is counted in the budget all the same. X1-p2d
(no memes) also has the parent's score: the demo halts in January-February 2020, before any memecoin perp traded.

### X2 pass 4 results (run 2026-12-21T19:14:13Z)
Parent X2-p1d: choose +4.924%/yr, dd 2.33%, 58.2 tr/yr, +0.2802R (no-halt +4.92%/yr); check +5.479%/yr, dd 3.28%, 76.9 tr/yr, +0.2821R (no-halt +5.48%/yr).
- X2-p4a: choose +6.412%/yr, dd 2.63%, 71.1 tr/yr, +0.2865R (no-halt +6.41%/yr); meets the choose rule: no
- X2-p4b: choose +5.043%/yr, dd 1.40%, 51.6 tr/yr, +0.3563R (no-halt +5.04%/yr); meets the choose rule: no
- X2-p4c: choose +5.424%/yr, dd 2.34%, 58.2 tr/yr, +0.2802R (no-halt +5.42%/yr); meets the choose rule: no
- X2-p4d: choose +4.785%/yr, dd 2.52%, 56.9 tr/yr, +0.2793R (no-halt +4.79%/yr); meets the choose rule: no
- X2-p4e: choose +5.442%/yr, dd 2.40%, 58.2 tr/yr, +0.3092R (no-halt +5.44%/yr); meets the choose rule: no
- X2-p4f: choose +5.548%/yr, dd 1.59%, 56.0 tr/yr, +0.3177R (no-halt +5.55%/yr); meets the choose rule: ret
Pick X2-p4f (qualified on ret); check +5.920%/yr, dd 3.49%, 71.6 tr/yr, +0.3329R (no-halt +5.92%/yr); same way on check: True; check trades kept: True. **Pass 4 counted: True.**

## X1 pass 3 (candidates written 2026-12-21T19:16Z, before any of them ran)
Parent X1-p1b (pass 2 kept it); anatomy as in pass 2. Five candidates (budget).
Candidates (`cands/p3_x1.json`):
- **X1-p3a**: band-trail exits lose -0.92% gross; a 1-hour trailing-exit check (pass 2's 2-hour check cut trades past the 20% limit). Change: {"ver": {"exit_every": 60}}
- **X1-p3b**: the 14-day sigma is noisy on alts; a 90-day lookback (W2's V11 had the better design mean with it) gives a steadier band. Change: {"ver": {"look": 90}}
- **X1-p3c**: the index-futures finalist I1g3 trades the NYSE cash session; crypto's intraday trend flow may sit in US hours too: anchor 13:30 UTC, 390-minute session (W2's V08 shape), with the band trail. Change: {"ver": {"A": 810, "L": 390}}
- **X1-p3d**: stops lose -1.14R on 12,368 trades, some after being +1R; move the stop to entry plus costs once +1R is reached. Change: {"ver": {"be": true}}
- **X1-p3e**: first entries of a day lose most (-0.20R): decide entries and exits every 60 minutes instead of 30 so fewer noise breaks are taken. Change: {"ver": {"interval": 60}}

## X2 pass 5 (candidates written 2026-12-21T19:19Z, before any of them ran)
Parent X2-p4f (v0 + stop-width weights + break-even at 1.5R): choose +5.548%/yr, dd 1.59%, 56.0 tr/yr, +0.318R; check
+5.920%/yr, dd 3.49%, 71.6 tr/yr, +0.333R. Choose anatomy (126 trades, weighted R): stops 63 -0.58, targets 44 +1.73,
time stops 19 +0.50; mixed regime 13 -0.36 (the mixed gate already failed its check in pass 2: not re-proposed);
memes 13 -0.10; Bybit-only 34 +0.45, Binance 92 +0.37; weight 0.7 group 54 -0.03, 1.0 +0.53, 1.3 +0.81; age 20-24
+0.23 (17); trades over within 3 days -0.09; signal-day fall -5% to -9% +0.02 (27).
Candidates (`cands/p5_x2.json`):
- **X2-p5a**: stops still cost -0.58 wR on 63 trades and narrow stops earn the most R; a stop above the 3-day high (on the old parent it lifted return but deepened drawdown slightly). Change: {"p": {"stop_n": 3}}
- **X2-p5b**: memecoins still lose (13 trades, -0.10 wR) and pay 100 bps slippage; drop them. Change: {"cls_ok": ["alt", "major"]}
- **X2-p5c**: pass 4's later break-even helped; move the stop to break-even only at 2R (the target), i.e. the second half keeps its first stop until the target or time stop. Change: {"p": {"be_r": 2.0}}
- **X2-p5d**: 73 trades that bank the half earn +1.21 wR; take the half at 1.25R so each banked half is worth more. Change: {"p": {"part_r": 1.25}}
- **X2-p5e**: the 0.7-weight wide-stop group still earns about 0 (-0.03 wR); skip the widest (stop over 45% of the close). Change: {"p": {"skip_wide": 0.45}}
- **X2-p5f**: as p5a with a 4-day high (a smaller step). Change: {"p": {"stop_n": 4}}
Correction (2026-12-21T19:22Z, before any pass 5 run): X2-p5f is withdrawn, never run. The budget is 30 versions with v0 counted, so pass 5 holds 5 candidates (1 + 6 + 6 + 6 + 6 + 5 = 30).

### X1 pass 3 results (run 2026-12-21T19:26:58Z)
Parent X1-p1b: choose -1.833%/yr, dd 15.08%, 94617.3 tr/yr, -0.1317R, HALTED (no-halt -99.99%/yr); check -10.366%/yr, dd 15.19%, 97082.7 tr/yr, -0.1780R, HALTED (no-halt -100.00%/yr).
- X1-p3a: choose -4.482%/yr, dd 15.04%, 85548.7 tr/yr, -0.1292R, HALTED (no-halt -99.98%/yr); meets the choose rule: no
- X1-p3b: choose -10.349%/yr, dd 15.11%, 76686.0 tr/yr, -0.1178R, HALTED (no-halt -99.97%/yr); meets the choose rule: no
- X1-p3c: choose -10.301%/yr, dd 15.05%, 25680.7 tr/yr, -0.1886R, HALTED (no-halt -99.43%/yr); meets the choose rule: no
- X1-p3d: choose -1.881%/yr, dd 15.18%, 101706.7 tr/yr, -0.1332R, HALTED (no-halt -99.99%/yr); meets the choose rule: no
- X1-p3e: choose -4.883%/yr, dd 16.03%, 65608.0 tr/yr, -0.1072R, HALTED (no-halt -99.91%/yr); meets the choose rule: no
No candidate met the choose rule; best candidate X1-p3d. **Pass 3: no change found** (not run on check).

## X1 pass 4 (candidates written 2026-12-21T19:28Z, before any of them ran)
Parent X1-p1b (passes 2 and 3 kept it); anatomy as in pass 2 (tier "new" 3,571 trades -0.47% gross, -0.15R).
Candidates (`cands/p4_x1.json`):
- **X1-p4a**: coins without 15 days of volume yet (tier new) lose -0.47% gross a trade, double the rest; trade a coin only once it has a liquidity rank. Change: {"tier_ok": ["1-40", "41-100", "101-250", "251+"]}
- **X1-p4b**: the opposite of pass 3's 90-day band (which lowered return): a 7-day sigma tracks volatility regime changes faster, so the band widens before the chop. Change: {"ver": {"look": 7}}
- **X1-p4c**: the 1.25x band lowered return (pass 1 and 2); test the other side: a 0.8x band enters trend days earlier, closer to the open where the time-exit trades start. Change: {"ver": {"band_mult": 0.8}}
- **X1-p4d**: full-day trends earn +5.85% gross but most trades give back their move at the band; bank a 2R target while keeping the band trail. Change: {"ver": {"target_r": 2.0}}

### X2 pass 5 results (run 2026-12-21T19:31:18Z)
Parent X2-p4f: choose +5.548%/yr, dd 1.59%, 56.0 tr/yr, +0.3177R (no-halt +5.55%/yr); check +5.920%/yr, dd 3.49%, 71.6 tr/yr, +0.3329R (no-halt +5.92%/yr).
- X2-p5a: choose +6.494%/yr, dd 2.19%, 65.8 tr/yr, +0.3213R (no-halt +6.49%/yr); meets the choose rule: no
- X2-p5b: choose +5.696%/yr, dd 1.32%, 50.2 tr/yr, +0.3765R (no-halt +5.70%/yr); meets the choose rule: no
- X2-p5c: choose +5.152%/yr, dd 2.27%, 55.6 tr/yr, +0.2965R (no-halt +5.15%/yr); meets the choose rule: no
- X2-p5d: choose +5.985%/yr, dd 1.53%, 56.0 tr/yr, +0.3318R (no-halt +5.98%/yr); meets the choose rule: ret
- X2-p5e: choose +6.343%/yr, dd 1.67%, 56.0 tr/yr, +0.3711R (no-halt +6.34%/yr); meets the choose rule: no
Pick X2-p5d (qualified on ret); check +6.696%/yr, dd 3.73%, 71.6 tr/yr, +0.3728R (no-halt +6.70%/yr); same way on check: True; check trades kept: True. **Pass 5 counted: True.**

### X1 pass 4 results (run 2026-12-21T19:42:37Z)
Parent X1-p1b: choose -1.833%/yr, dd 15.08%, 94617.3 tr/yr, -0.1317R, HALTED (no-halt -99.99%/yr); check -10.366%/yr, dd 15.19%, 97082.7 tr/yr, -0.1780R, HALTED (no-halt -100.00%/yr).
- X1-p4a: choose -0.994%/yr, dd 15.41%, 92236.7 tr/yr, -0.1312R, HALTED (no-halt -99.99%/yr); meets the choose rule: no
- X1-p4b: choose -5.821%/yr, dd 15.06%, 101194.0 tr/yr, -0.1436R, HALTED (no-halt -99.98%/yr); meets the choose rule: no
- X1-p4c: choose -10.294%/yr, dd 15.04%, 109982.0 tr/yr, -0.1626R, HALTED (no-halt -100.00%/yr); meets the choose rule: no
- X1-p4d: choose -0.518%/yr, dd 15.13%, 104236.0 tr/yr, -0.1356R, HALTED (no-halt -99.99%/yr); meets the choose rule: no
No candidate met the choose rule; best candidate X1-p4d. **Pass 4: no change found** (not run on check).

## X1 pass 5 (candidates written 2026-12-21T19:44Z, before any of them ran)
Parent X1-p1b (passes 2-4 kept it). Pass 4 near misses: X1-p4d (2R target) -0.518%/yr but dd 15.13% vs 15.08%; X1-p4a
(ranked coins only) -0.994%/yr but dd 15.41%. Both halted like the parent.
Candidates (`cands/p5_x1.json`):
- **X1-p5a**: pass 4's two near misses address separate losses (unranked new coins; trend moves given back at the band): combine the ranked-coins gate and the 2R target. Change: {"ver": {"target_r": 2.0}, "tier_ok": ["1-40", "41-100", "101-250", "251+"]}
- **X1-p5b**: a 2R target lifted return (pass 4) with a slightly deeper drawdown; a nearer 1.5R target banks more of the trades that reverse at the band. Change: {"ver": {"target_r": 1.5}}
- **X1-p5c**: the other side: a 3R target keeps more of the full-day trends (+5.85% gross). Change: {"ver": {"target_r": 3.0}}
- **X1-p5d**: drop both cost sinks at once: unranked new coins and memecoins (100 bps slippage). Change: {"tier_ok": ["1-40", "41-100", "101-250", "251+"], "cls_ok": ["alt", "major"]}

### X1 pass 5 results (run 2026-12-21T19:50:09Z)
Parent X1-p1b: choose -1.833%/yr, dd 15.08%, 94617.3 tr/yr, -0.1317R, HALTED (no-halt -99.99%/yr); check -10.366%/yr, dd 15.19%, 97082.7 tr/yr, -0.1780R, HALTED (no-halt -100.00%/yr).
- X1-p5a: choose +2.623%/yr, dd 15.20%, 101643.3 tr/yr, -0.1356R, HALTED (no-halt -99.98%/yr); meets the choose rule: no
- X1-p5b: choose -4.678%/yr, dd 16.26%, 108750.0 tr/yr, -0.1344R, HALTED (no-halt -99.99%/yr); meets the choose rule: no
- X1-p5c: choose +4.631%/yr, dd 16.01%, 100112.7 tr/yr, -0.1344R, HALTED (no-halt -99.98%/yr); meets the choose rule: no
- X1-p5d: choose -0.994%/yr, dd 15.41%, 90728.0 tr/yr, -0.1227R, HALTED (no-halt -99.98%/yr); meets the choose rule: no
No candidate met the choose rule; best candidate X1-p5c. **Pass 5: no change found** (not run on check).
