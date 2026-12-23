# crypto_regime notes
Second agent, from 2026-12-23 12:15 (the first lost its line at 09:34).
## Done by the first agent (sound, kept; logs in data/*.log)
- `facts.py` 28 daily market facts; `w1.py` simple weights; `w2.py` learned tilts with a slid-facts luck check; `map1.py` fact/book map; `bad1.py` when the mix does badly;
  `dip1.py` buying drops on the spot panel 2017 on; `zoo1.py` 70 plain daily books split by the state "coins move as one" (corr90).
- Base = the nine books at equal risk, sized each January: 23.7% a year, Sharpe 3.54, worst fall 4.1% (2023 to Nov 2026). No learned tilt, book momentum or fact tilt beat it.
  Trailing 250-day risk weights 3.74, same thing with lower vol. The yearly chooser picks "base" every year.
- The mix is weakest when coins move as one (0.48% a week in the low third of corr90, 0.16% in the high third), and in weeks when alts beat bitcoin.
- No zoo book held in that state in both halves except thin ones (illiq 3.49/0.72, buy drops 1.19/2.01, carry14 1.35/1.26).
## Next (second agent)
- Fresh check of those three outside the panel; market-wide UP spikes (round 17 found shorting them loses 2.99% a basket and nobody tested the long side).
- (2) Up-spike rider (`th1-3, tb, tlib, tg, tr`): buy the alt basket after a market-wide hourly jump. 480 versions; rolling 2022-26 Sharpe 0.0 to 0.3, dies in bear years. DEAD. Adds 0.1 Sharpe to the mix at most.
- (2) Options (`op1-op4`): bought straddles pay worst, sold wings best, when coins move as one, and that state is unrelated to DVOL (corr 0.0). Round 19 options book with the state as a second
  key: Sharpe 0.98 -> 1.21, worst fall 21 -> 15%, 2x costs 0.68 -> 0.98, slid-gate luck p 0.014. Same bet (corr 0.82), an upgrade. To check: SOL, December.
- (2) Fresh check of the state finding on 235 ALT/BTC spot pairs 2018 to Aug 2020 (`fr1.py`, prediction written first): illiquid-minus-liquid and alts-minus-bitcoin did NOT switch sign with the
  state there. The zoo's high-state winners do not persist either (rank correlation 0.02 between halves). DEAD: illiq switch, small, buydrop.
- (2) Macro lead (`mc1.py`, 54 looks): Nasdaq, yen and euro moves lead bitcoin and alts by 1 to 8 bp in 2020-23, nothing in 2024-26, under cost. DEAD.
- (2) Surge leaders (`ls1.py`, 60 versions): after an up spike the hour's strongest coins beat the weakest by 0.5% in 24 h and 0.9% in 72 h, positive all 7 years, but costs eat it. Best Sharpe below 0. DEAD.
- (2) Best complement by yearly non-negative ridge over the 70 zoo books (`cp1.py`, 16 versions): Sharpe -0.1 to -0.9 out of sample, worse when trained on as-one days. DEAD.
- (2) Going on with the options gate ("two keys"): legs, SOL as fresh market, December, difference test.
- (2) Two keys (`op5.py`, `facts_dec.py`): fixed gate 16.5% a year, Sharpe 1.21 (one key 18.9%, 0.98), fall 15 v 21, 2x costs 13.1 v 12.1; Dec 1-21 0.0 v -3.9%; SOL (fresh) 7.2 v 3.8%, Sharpe 0.54 v 0.28.
  But paired test of the gain: 0.24, chance it is not above zero 16%; gate chosen each January gives no gain (1.06 v 1.04). File returns_two_key_options.csv. Upgrade of an old book, not a new bet.
- (2) Alt decay (`ad1.py`, 29 versions): short alts, long bitcoin, with alt-season gates, 2018 on. Rolling 2021-26 4.1% a year, Sharpe 0.38, 2026 -24%. DEAD.
- (2) Next: the SELL leg of the two-key options book on its own (Sharpe 1.03, all six years up): it trades mainly when coins move as one, the state where the mix is weakest.
- (2) The seller (`op6.py`): capped option selling on BTC and ETH pays only with BOTH keys. DVOL high alone Sharpe 0.63, state alone 0.51, both 1.03, DVOL high with state low -0.01. All 10 structures positive,
  stricter thresholds better (0.6/0.6: 1.59), slid state p 0.006, 2x costs 0.66. SOL loses (-0.59; it lost without the key too). Next: 2019-20 as fresh years, rolling choice, weeks counted.
- (2) FRESH PROOF of the seller (`op7.py`): July 2019 to Dec 2020, state from spot pairs: both keys Sharpe 1.50 (DVOL only 0.57), strict 0.6/0.6 2.35, state low -0.50. Iron fly 7d with both keys >= 0.6: positive in every
  year for BTC (32 Fridays) and ETH (46). This is the new book. Next: reviewer's cost corrections of round 19, rolling choice, other weekdays, luck, sameness, report.
- (2) `sl1.py`: same rule on the round 19 reviewer's independent trade table (real listed strikes): all 16 versions (4 structures x 4 thresholds) Sharpe 1.05 to 1.88, July 2019 to Dec 2026. ROLLING 2021-26:
  5.9% a year at 1x, vol 4, Sharpe 1.45, fall 3.9, 52 weeks traded; 2x costs 4.9; real prints at the hour's low 5.2. Scale is the user's choice (worst week -3.9% at 1x). SURVIVOR "As-One Seller".
- (2) `sl2.py`: slid state p 0.000 (fixed rule), 0.007 (rolling). Eight simpler second keys (realised vol, bitcoin fell, breadth, liquidity, dispersion...) give Sharpe 0.3 to 0.7, the state 1.37. 23 episodes in 2021-26.
  Daily marks in the lab engine: rolling 5.4% a year, Sharpe 0.87, fall 6.3. Correlation with every round 19 book 0.18 or less, with the mix 0.03; it earns when as-one is high, where the mix is weak. File returns_as_one_seller.csv.
  To try: entries on other weekdays, 3x size table, then report.md.
- (2) `wd1.py`, `final.py`: entering on every weekday works too (state key lifts all 7 weekdays). 32 versions all positive (Sharpe 0.82 to 1.84). ROLLING 2021-26: 7.0% a year at 1x, Sharpe 1.47, fall 4.1; 2x costs 5.3;
  3x size 21.5% a year, fall 12.2. Adds to the nine-book mix: Sharpe 3.54 -> 3.96 at 30% of risk. Left: neighbours (`rob.py`), final weights table (`wfin.py`), report.md.
- (2) `rob.py`: edge fades smoothly as the state gets older (Sharpe 1.73, 1.69 one day late, 1.46 five, 0.84 ten, 0.51 twenty), each fact alone 1.2 to 1.7, BTC alone 1.49, ETH alone 1.60, wrong side -0.06.
- (2) DONE: report.md written. Survivor: As-One Seller. Nothing left running.
