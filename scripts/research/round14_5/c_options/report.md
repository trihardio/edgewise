# Round 14.5, workstream C: V36 (weekly iron condor on BTC and ETH): plateau, execution cost, forward odds

Written 2026-12-13. Pre-registration: `PREREG.md` (sha256 in `PREREG.sha256`; deviations D1-D4 at its end). Code:
`run_plateau.py`, `plateau_report.py`, `forward.py`, `pace.py`, `paired.py`, `episodes.py`; outputs in `out/`. Engines and
caches are round 14 W3's, unchanged (`../../round14/w3_options/`). 12 versions (P00-P10, E1) of the 20 allowed. Nothing
outside this folder was edited. Free public data only; the only network calls were two Deribit help-centre pages and
one `get_combo_ids` call.

## Verdict
1. **V36 sits on a plateau, not a peak, but the whole plateau is thin.** All 10 neighbours (short delta 0.25/0.30/0.35,
   wing delta 0.05/0.10/0.15, F2 cut at the 45th/55th percentile) have a positive mean R in design, in validation and on
   prints, at 1x costs. At 2x costs in validation the neighbourhood is flat around zero (-0.081 to +0.031R; V36 +0.008R):
   by the pre-registered rule that reads PEAK (V36 is 2.7 times the median +0.003R) but the gap is 0.005R, so the honest
   reading is "no edge to speak of at 2x costs anywhere in the neighbourhood".
2. **No adjustment changes the paper rule.** The only documented execution change is Deribit's combo fee discount:
   +0.012R a trade (validation +0.060 to +0.072R; prints +0.118 to +0.129R). It needs an iron-condor combo book, and none
   is listed today. Details in `changes.md`.
3. **Forward odds at 30 trades** (0.25% risk, stop at -5R or average below 0R at trade 30, promotion at +0.15R):
   validation-priced 18% promotion due, 26% stopped, 56% still running; prints-priced 38% / 10% / 52%; at 2x costs
   6% / 44% / 50%. Median 37 weeks to 30 trades (5th to 95th percentile 28 to 49 weeks; 20 to 66 with 8-week blocks).
   Total R after 30 trades: validation 5th/50th/95th percentile -3.2 / +1.9 / +6.3. If left running, the rule as coded
   ("30+ closed trades averaging below 0R", checked every trade) stops it in 41% of tests by trade 60 even when the true edge
   is the validation +0.060R; 30 trades cannot tell +0.06R from 0R.
4. **In the bear episodes V36 made money in all four crypto bear windows of the label and was close to flat in the IDX
   bear windows**; most of the validation profit sits in one episode (2025-11 to 2026-08, +7.0R of +10.0R).

## Task 1: plateau (engine M design and validation, 2x costs, engine P prints)
Reading rule fixed in `PREREG.md`: PLATEAU if at least 7 of the 10 neighbours are above 0 and their median is at least
half of V36's; PEAK if V36 is more than twice the median or at most 3 neighbours are above 0; otherwise RIDGE.
P00 = V36 reproduced (47 design trades +0.2566R, 167 validation trades +0.0598R, engine P 86 trades +0.1180R: all equal
to round 14). The two F2 definitions (`pct_ok`, share-below >= 0.5) give the same 47 / 167 trades.

|ID|short/wing/F2 cut|design mean R (n)|validation (n)|validation 2x costs|prints, engine P (n)|prints 2x|val win% / break-even%|val BTC / ETH|
|---|---|---|---|---|---|---|---|---|
|P00 = V36|0.30/0.10/50|+0.257 (47)|+0.060 (167)|+0.008|+0.118 (86)|+0.069|71 / 65|+0.076 / +0.047|
|P01|0.25/0.05/50|+0.159 (47)|+0.031 (167)|+0.002|+0.093 (75)|+0.066|77 / 72|+0.046 / +0.019|
|P02|0.25/0.10/50|+0.215 (47)|+0.037 (167)|-0.019|+0.076 (86)|+0.022|75 / 72|+0.049 / +0.028|
|P03|0.25/0.15/50|+0.197 (47)|+0.014 (167)|-0.081|+0.071 (86)|-0.029|74 / 73|+0.020 / +0.009|
|P04|0.30/0.05/50|+0.185 (47)|+0.045 (167)|+0.018|+0.120 (75)|+0.094|75 / 69|+0.062 / +0.033|
|P05|0.30/0.15/50|+0.276 (47)|+0.052 (167)|-0.030|+0.143 (86)|+0.057|69 / 64|+0.064 / +0.043|
|P06|0.35/0.05/50|+0.213 (47)|+0.056 (167)|+0.027|+0.148 (74)|+0.120|73 / 65|+0.070 / +0.045|
|P07|0.35/0.10/50|+0.298 (47)|+0.084 (167)|+0.031|+0.158 (85)|+0.107|70 / 61|+0.100 / +0.071|
|P08|0.35/0.15/50|+0.348 (47)|+0.086 (167)|+0.004|+0.190 (85)|+0.106|66 / 59|+0.089 / +0.083|
|P09|0.30/0.10/45|+0.205 (53)|+0.020 (186)|-0.030|+0.081 (95)|+0.034|68 / 66|+0.040 / +0.004|
|P10|0.30/0.10/55|+0.243 (37)|+0.083 (146)|+0.031|+0.134 (76)|+0.086|73 / 64|+0.109 / +0.066|

Pre-registered verdict, V36 against its 10 neighbours:

|Slice|V36|neighbours above 0|median of the 10|verdict|
|---|---|---|---|---|
|design 1x|+0.257|10/10|+0.214|PLATEAU|
|design 2x|+0.207|10/10|+0.174|PLATEAU|
|validation 1x|+0.060|10/10|+0.049|PLATEAU|
|validation 2x|+0.008|6/10|+0.003|PEAK (all neighbours within 0.03R of zero except P03, -0.081)|
|prints 1x|+0.118|10/10|+0.127|PLATEAU|
|prints 2x|+0.069|9/10|+0.076|PLATEAU|

What the grid shows, and what it does not:
- The 10 neighbours trade the same Fridays and mostly the same weeks, so "10 of 10 positive" is one piece of evidence
  seen ten ways, not ten confirmations. It says V36 is not an accident of one strike pair or one percentile cut. It does
  not say the edge is large.
- The F2 cut is monotone: a higher cut gives a higher mean R and fewer trades (validation 45th +0.020 on 186 trades, 50th
  +0.060 on 167, 55th +0.083 on 146; round 14: 40th +0.017 on 198, 60th +0.090 on 128). The median is on the slope, not at
  a top. Design is flat from the 50th up (+0.257, +0.243, +0.243 at 60th). A higher cut is slower: the 55th cut gives about
  12% fewer trades.
- Short delta 0.35 with a 0.10 or 0.15 wing (P07, P08) has the highest mean R of the nine grid cells in design, in
  validation and on prints at 1x costs; 0.35/0.05 (P06) does not in design. Paired on the same coin-Fridays (week-clustered bootstrap, `out/paired.csv`), 0.35/0.10 minus V36 is +0.042R in design
  (5th to 95th percentile +0.020 to +0.062), +0.024R in validation (+0.010 to +0.038) and +0.030R on prints (+0.015 to
  +0.044); 0.35/0.15 minus V36 is +0.092R (+0.023 to +0.153), +0.026R (-0.002 to +0.053), +0.063R (+0.025 to +0.098).
  Tail cost: validation full-1R losses 14 (0.35/0.10) and 21 (0.35/0.15) against 17 for V36; demo max drawdown at 1% risk
  4.3% and 5.1% against 3.9%; worst 3 months -2.00R and -2.89R against -2.94R. The design window has no full-1R loss for any
  cell (0 of 47), so it says nothing about the tail.
- Engine P has fewer trades for 0.05 wings and 0.35 shorts (74 to 75 against 86): on those Fridays the strike falls outside
  the traded strikes of that Friday and engine P skips it (round 14 rule). Those cells are not on exactly the same sample.
- V36's validation mean +0.060R has a week-clustered bootstrap 5th percentile of -0.010R (95th +0.128R); the round 14
  pass rule needed only a positive mean. On prints the 5th percentile is +0.028R.

## Task 2: execution changes
**(a) Deribit combo-order fee.** Pages read 2026-12-12 19:14 UTC (2026-12-13 local), Deribit Support help centre:
"Fees" (https://support.deribit.com/hc/en-us/articles/25944746248989-Fees, text taken from the help-centre JSON API,
`updated_at` 2026-12-11T05:52:45Z; the HTML page returns 403 to scripts) and "Combo Books"
(https://support.deribit.com/hc/en-us/articles/31424954956061-Combo-Books, "Updated September 07, 2026"). What they say:
- Fee table, Standard tier: options 3 / 3 bp (maker / taker), fee cap 12.5% of premium. "Fees on options trades or
  deliveries, cannot exceed 12.5% of the option's value."
- "Option combos that contain both at least one buy leg and at least one sell leg benefit from a fee discount ... The fees
  from all the buy legs are summed together. Then all the fees from the sell legs are summed together. Whichever direction
  has the lowest fees, the fees for the legs in that direction are reduced to zero." It applies to "option combinations
  executed as option combos, as well as those executed as block trades"; all-same-direction combos (straddle, strangle) get
  nothing. "Fee discounts are applied to regular trading fees, but are not applied to delivery fees or liquidation fees."
- Delivery fee: BTC/ETH Options 0.015%, never above 12.5% of the option's value; "BTC/ETH Daily Options 0%". The page's
  footnote: "Daily expiry is any option that doesn't expire on a Friday", so V36's Friday expiries pay the 3 bp trading fee
  and the 0.015% delivery fee, as in round 14.
- Combo Books lists "Iron Condor ICOND-E1-X1_X2_X3_X4" as an allowed combo type: +1 put X1, -1 put X2, -1 call X3, +1 call X4,
  the same shape as V36 (long wing put, short put, short call, long wing call).
For a 4-leg iron condor entered as one ICOND combo order (or one block trade): fees of the two bought wing legs and of the
two sold legs are each summed and the smaller group pays nothing. In every one of V36's 167 validation trades the 12.5%
cap does not bind (combo entry fee / per-leg entry fee = 0.500 on all 167), so the entry fee is exactly halved: mean $37.0
to $18.5 a unit (2.25% of 1R to 1.14%). Delivery fees are unchanged. This is `sim.trade_m(..., combo=True)`, which the
round 14 report already used; engine P was re-run with the same rule (D4).

E1 = V36 with the combo fee, mean R (n):

|Slice|per-leg fees (V36)|combo fee (E1)|change|
|---|---|---|---|
|Engine M design 1x|+0.2566 (47)|+0.2651|+0.0085|
|Engine M validation 1x|+0.0598 (167)|+0.0718|+0.0120|
|Engine P prints 1x|+0.1180 (86)|+0.1291|+0.0111|
|Engine M design 2x|+0.2073|+0.2231|+0.0158|
|Engine M validation 2x|+0.0083|+0.0301|+0.0218|
|Engine P prints 2x|+0.0693|+0.0896|+0.0203|

(2x = 2x fees and 2x half-spread; combo then halves the doubled fee.) Every plateau cell gains +0.005 to +0.022R at 1x
validation (`out/plateau_tables.md`). The discount does not change any pass or fail, and does not reach the +0.15R
promotion bar.

What is not shown: whether the combo order fills at mark minus the same half-spread. On 2026-12-12 19:18 UTC Deribit had
88 active combo books on BTC (78 futures spreads, 5 call spreads, 2 strangles, 1 call diagonal, 1 put spread, 1 risk
reversal) and 88 on ETH (78 futures spreads, 3 call spreads, 3 strangles, 2 put spreads, 1 call calendar, 1 call diagonal):
no ICOND. A client may create a combo (20 creations per 168 hours; soft limit 10 and hard limit 50 open option combo books;
books under 5 contracts in 2 hours are deactivated once the soft limit is passed), but a book created for one weekly
condor has no resting quotes until a market maker answers it. A block trade (RFQ) also gets the discount. The combo
price is a quote nobody has measured, so the fee cut is real but the fill price is not shown to be as good.

**(b) Skip a coin-week when a quoted leg spread is wider than a cut: not run, not testable.** Option prints start
2024-11-21, so there is no spread observation before the validation window opens (2023-01-01); the design window
(2021-04 to 2022-12) has none, and the Tardis monthly files that reached the design period were only three (2019-06/07/08).
Any cut chosen from the prints would be chosen inside validation, which the brief forbids. The paper spec already logs
each leg's bid and ask at entry, so the forward test can score a pre-registered cut later (see `changes.md`).

## Task 3: forward odds of the paper test
Setup as pre-registered: week (Friday) is the resampling unit, including weeks with no trade, so pace is part of the answer;
one draw brings that week's BTC and ETH trades; 20,000 simulated tests per row; rules: stop at -5R total at any trade, at
trade 30 stop if the average is below 0R, promotion flagged if the average is +0.15R or more, between = still running.
Sources: S1 engine M validation 2023-01..2026-12 (167 trades in 205 Fridays), S2 engine P prints 2024-11..2026-12 (86
trades in 107 Fridays), S3 = S1 at 2x costs, S4 = S1 with the combo fee, S5 = S2 at 2x costs (D1). Resampling: `iid` weeks;
`block8` = 8 consecutive Fridays at a time; `nested` = each test first draws its own history (parameter uncertainty).
`forward.py` runs self-tests first (constant R gives a certain outcome; a sparse source gives a long wait).

Sources in numbers (`out/forward_sources.csv`): S1 mean +0.060R, sd 0.475, 71% won, 0.815 trades a Friday, bootstrap 5th
to 95th percentile of the mean -0.010 to +0.128; S2 +0.118R, sd 0.424, 78% won, 0.804 a Friday, +0.028 to +0.199; S3
+0.008R, -0.058 to +0.073; S4 +0.072R, +0.001 to +0.141; S5 +0.069R, -0.016 to +0.147. Worst trade about -1.00R in each.

|Source / resampling|stopped by -5R before 30|stopped at 30 (avg<0)|stopped, total|promotion due at 30|still running at 30|weeks to 30: median (p5-p95)|total R after 30: p5 / p50 / p95|
|---|---|---|---|---|---|---|---|
|S1 iid|3.1%|23.0%|26.1%|18.0%|55.9%|37 (28-49)|-3.2 / +1.9 / +6.3|
|S1 block8|1.1%|24.6%|25.7%|17.4%|56.8%|37 (20-66)|-2.5 / +1.8 / +6.5|
|S1 nested|4.2%|23.6%|27.9%|20.0%|52.2%|37 (27-50)|-3.8 / +2.0 / +6.6|
|S2 iid|0.8%|8.9%|9.7%|37.9%|52.4%|37 (28-49)|-1.1 / +3.7 / +7.5|
|S2 block8|0.2%|9.4%|9.7%|38.8%|51.5%|41 (23-66)|-1.0 / +3.8 / +7.6|
|S2 nested|2.1%|11.4%|13.4%|40.9%|45.7%|37 (27-51)|-2.1 / +3.8 / +7.9|
|S3 iid (2x costs)|6.1%|38.2%|44.3%|5.6%|50.0%|37 (28-49)|-4.5 / +0.4 / +4.6|
|S3 block8|3.3%|43.3%|46.7%|5.9%|47.5%|37 (20-66)|-3.9 / +0.2 / +4.7|
|S3 nested|7.6%|37.3%|44.9%|6.5%|48.5%|37 (27-50)|-5.1 / +0.4 / +4.8|
|S4 iid (combo fee)|2.7%|20.2%|22.9%|21.8%|55.3%|37 (28-49)|-3.0 / +2.3 / +6.7|
|S4 block8|1.0%|20.6%|21.5%|20.7%|57.7%|37 (20-66)|-2.2 / +2.1 / +6.8|
|S4 nested|4.0%|20.4%|24.4%|24.6%|51.1%|37 (27-50)|-3.5 / +2.4 / +7.1|
|S5 iid (prints, 2x)|1.5%|18.6%|20.0%|16.8%|63.2%|37 (28-49)|-2.4 / +2.2 / +5.8|
|S5 block8|0.8%|19.5%|20.2%|18.7%|61.1%|41 (23-66)|-2.3 / +2.3 / +6.0|
|S5 nested|3.3%|19.1%|22.4%|20.8%|56.8%|37 (27-51)|-3.3 / +2.3 / +6.3|

Return at 0.25% risk: R after 30 trades of +1.9 is +0.5% of equity (5th percentile -3.2R = -0.8%). At the measured 42.7
trades a year the expected return is about +0.6% a year of equity on the validation figure (+0.060R) and about +1.3% a year
on the prints figure (+0.118R).

Longer horizons, same simulated tests (first event wins; `out/forward_table.csv`, columns `*_by_60`, `*_by_100`). Here the
rule is read the way `config/risk.yaml -> paper_route` words it: "once it has 30+ closed trades averaging below
kill_mean_r", i.e. checked after every trade from trade 30 on, with the -5R stop at any trade, and a promotion flag at the
first trade from 30 on whose average is +0.15R or more. The 30-trade table above reads the registered question (state at
exactly trade 30); this one is what the coded rule does if the test is left running:

|Source (iid weeks)|stopped by 60 trades|promotion flagged by 60|still running at 60|stopped by 100|promotion flagged by 100|still running at 100|median weeks to 60 / 100 trades|
|---|---|---|---|---|---|---|---|
|S1 validation, 1x|41%|29%|30%|45%|31%|25%|74 / 123|
|S2 prints, 1x|16%|57%|27%|17%|62%|22%|75 / 125|
|S3 validation, 2x|66%|9%|26%|72%|9%|19%|74 / 123|
|S4 validation, combo fee|37%|35%|29%|39%|37%|24%|74 / 123|
|S5 prints, 2x|33%|26%|41%|35%|28%|37%|75 / 124|

(block8 and nested rows are within 4 points of these; see the csv.) The coded rule stops a real +0.06R edge about two
times in five before trade 60, because a mean of +0.06R with a per-trade sd of 0.475 sits below zero at some trade between
30 and 100 often. 30 trades cannot tell +0.06R from 0R (standard error of the mean 0.475 / sqrt(30) = 0.087); telling +0.06R
from 0R at 95% would take about 170 trades, roughly four years at 42.7 trades a year.

**Pace from today.** Historical replay (`out/pace.csv`; overlapping starts, not independent): from a Friday when F2 was on
for both coins (the state on 2026-12-04 and 2026-12-11), the 30th trade came a median 21 weeks later (range 16 to 53, 47
starts); from a one-coin Friday 33.5 weeks (44 starts); from a Friday with no trade 37 weeks (64 starts); all starts: median
31, p5 to p95 19 to 55 (155 of 205 starts have 30 later trades). Five to nine months is the fair statement; the 37-week
bootstrap figure averages over the dead 2023.

What to expect, in order of likelihood: (1) still running, below +0.15R, after 30 trades: about one case in two on every
source; (2) stopped by the average-below-zero rule at trade 30: about one in four on validation pricing, one in ten on
prints pricing, nearly one in two at 2x costs; (3) promotion due: about one in five on validation pricing, two in five on
prints pricing, one in sixteen at 2x costs. A stop at -5R before trade 30 is rare (1% to 8%); a full-1R loss (about one trade
in ten) is -1R, so the -5R stop needs several together.

Limits of these odds: (i) the bootstrap resamples the validation trades, so it assumes the edge seen in 2023-2026 is the
true edge; V36 was the best of 38 on design and one of 3 on validation, so its validation figure is mildly flattered, and
the 2x-costs line (S3) is the low case; (ii) one episode carries the sample: the 2025-11 to 2026-08 bear window gives +7.0R of
the 167 trades' +10.0R (29 trades), and the prints window 2024-11 to 2026-12 contains that same episode, which is why S2 is
the high case; (iii) iid weeks understate runs of F2 on and off and crash clusters, which `block8` partly restores
(wider pace range, fewer early stops); (iv) the paper fill is the measured mark-minus-half-spread, not a real fill.

## Task 4: V36 in each bear episode, against the books' losses
V36 = engine M, 1x costs, 0.25% risk (sum of R x 0.25%); the 1% column is for comparison with the demo returns of the IDX
books (1% risk, Rp 100 m). Crypto windows from `fin_episodes.csv`; IDX windows are calendar slices of the same trade list
(`out/episodes_v36.csv`; V36 does not use the IDX label). Book numbers are quoted from round 14 W1 (`w1_idx_bear/report.md`,
Tasks 2 and 4) and W2 (`w2_crypto_bear/report.md`, "What switching longs off in bear would have saved").

|Bear window (label, dates)|Market move|V36 trades, mean R, sum R|V36 % equity at 0.25% / 1%|Losing V36 trades|The books in that window|
|---|---|---|---|---|---|
|crypto 2024-08-10..2024-10-13 (validation)|BTC +3.2%|11, +0.065, +0.71|+0.18% / +0.71%|3 (one -1.00R)|swing limit long +0.400R (461 fills); intraday limit long -0.118R (4,197; stopped for the bot, D-175)|
|crypto 2025-11-16..2026-08-18 (validation)|BTC -31.3%|29, +0.241, +7.00|+1.75% / +7.00%|5 (worst -0.56R)|swing limit long -0.080R (1,814 fills); intraday limit long -0.132R (21,123)|
|crypto 2026-12-04..2026-12-11 (live stub)|n/a|2, +0.010, +0.02|+0.01% / +0.02%|1|paper only: 10 intraday long +0.178R, 2 swing long +0.653R|
|crypto 2021-06-19..2021-08-18 (design)|BTC +26.0%|9, +0.201, +1.81|+0.45% / +1.81%|2|swing limit long +0.591R (257); intraday long +0.071R (3,346)|
|crypto 2022-01-14..2023-01-12 (design)|BTC -56.2%|24, +0.257, +6.17|+1.54% / +6.17%|4 (worst -0.22R)|swing limit long -0.149R (2,488 fills); intraday limit long -0.088R (25,522)|
|IDX 2025-01-03..2025-07-11 (validation)|IHSG -1.6%|27, +0.017, +0.45|+0.11% / +0.45%|8 (one -1.00R)|demo account: v10 +17.1%, Alt v4 +3.5% (bear trades only); IHSG -1.6%|
|IDX 2026-04-07..2026-12-11 (validation)|IHSG -25.5%|11, +0.016, +0.18|+0.05% / +0.18%|4 (one -1.00R)|v10 -0.329R (18 trades), -4.3%; Alt v4 -0.344R (27), -0.4%; Calm v5 -0.360R (25); Elliott v11 -0.860R (20); Near-High Squeeze -0.430R (15); Foreign Accumulation -0.357R (105); Turtle -0.062R (44)|
|IDX 2022-12-07..2023-07-18 (validation)|IHSG +0.2%|0 (F2 off)|0|0|not quoted|

Reading: in the crypto bear windows V36 was positive in all four finished episodes and the live stub (+0.18% to +1.75% of
equity at 0.25% risk) while the swing limit long lost in the 2022 and 2025-26 windows; in the IDX bear windows V36 was
close to flat (+0.05% to +0.11%), so it does not offset the IDX book's 2026 losses (v10 and Alt v4 lost -0.33R and -0.34R a
trade; a V36 sleeve at 0.25% risk made +0.18R in total over the same months). V36 is a small, mostly independent income
stream, not a hedge: in each IDX window that had trades, one trade lost about -1R. The one-episode concentration (7.0R of 10.0R) is the
caution; by label in validation V36 made +0.176R on 42 bear trades, +0.052R on 101 bull trades and -0.110R on 24 mixed trades.

## Faults, limits, what could not be tested
- Engine M is model-priced (round 14 report: credit 0.98 of engine P's on matched Fridays). Engine P is hold-only and only
  from 2024-11-22. Neither is a real fill; the book fill (bid for sold legs, ask for bought legs) was never tested.
- A combo book fill is untested and no ICOND book exists today (see Task 2a).
- Spread-skip rule (2b): untestable, no pre-validation spread data.
- The plateau cells share weeks and coins, so they are not independent; the plateau verdict is about parameter
  sensitivity, not about independent replication. P01, P04 and P06 miss 11 to 12 Fridays in engine P.
- The forward bootstrap does not model selection bias and does not know the present volatility state beyond the pace replay.
- Margin, collateral, the inverse (coin-margined) exposure and the 0.1 BTC / 1 ETH minimum contract size are not modelled
  (round 14 `PAPER_SPEC.md`); at 0.25% risk a real condor is below the inverse book's minimum size.
- The Mac clock read 2026-12-12 UTC for the documentation reads; local date 2026-12-13.
