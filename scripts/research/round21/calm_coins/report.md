# Lab calm_coins, round 21 (2026-12-24)

**In short:** the lead from D-240 is dead as it stood. Long the calmest fifth of coins and short the wildest, with the shorts held as sold, lost 14% a year on Binance perps after costs.
Something smaller came out of it: the same book **only while bitcoin is above its 200-day average**, with a stop on every short. Rolling 2022-26: **+10.7% a year at 1x,
Sharpe 0.87, worst fall 14.2%.** MOONSHOT, not WIN: 2024 and 2025 made all of it, the gate was thought of after seeing those years, and it did not repeat on 2017-20.

Data: 625 Binance coin perps with real funding, dead ones included, January 2020 to 22 December 2026 (round 17 panel, December from `data/cache/miner_all`). Fees 0.05% a side,
slippage 0.02% / 0.10% / 1.00% (majors / other coins / memecoins). Positions are held as traded; every resize and stop pays.

## 1. Why the lead fails
| 28 days, 100 most traded coins, % | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|
| Wild fifth, middle coin | -12.5 | -1.8 | -5.8 | -13.9 | -17.9 |
| Wild fifth, average coin | -8.5 | +3.6 | +0.6 | -2.4 | -1.6 |
| Calm fifth, average coin | -4.8 | +4.8 | +7.2 | -3.1 | -4.3 |
| Funding the wild shorts receive (+) or pay (-) | -0.6 | -0.1 | +1.2 | -2.5 | -2.8 |

The usual wild coin falls hard, but a few rise so much that the average hardly falls, and since 2025 the shorts pay about 2.5% every 28 days in funding. One coin cost the account 24% to 30% in a
month three times (PIPPIN, RAVE, RIVER). With 200 coins RAVE alone took 67% in April 2026, and that book ended the year at -99%.

| Plain book, July 2020 to 22 December 2026 | a year | Sharpe | worst fall |
|---|---|---|---|
| Wildness over 90 days, no stop | -14.2% | -0.26 | 82% |
| Shorts closed at +50% / +25% | +10.2% / +11.9% | 0.53 / 0.61 | 40% / 35% |
| Closed at +100% / cut back at 1.5x | -0.2% / -1.5% | 0.12 / 0.08 | 54% / 57% |
| Skip coins whose shorts pay funding | -13.7% | -0.21 | 87% |
| Twice as many shorts, stop at +50% | +15.9% | 0.81 | 24% |
| Short the whole market instead | +5.4% | 0.41 | 31% |
| Calm coins against bitcoin | +3.3% | 0.26 | 51% (2021 made it) |

A stop helps most, but not enough: choosing each year from 200 such versions gave **-8% to -2% a year in 2022-26**. Fresh: 1 to 22 December 2026 lost 0.4% to 3.1%.
On Binance's BTC pairs 2017-20 the plain spread made 8% to 25% a year, but nobody could short those coins.

## 2. Calm in Bulls (MOONSHOT)
**Rule.** At 00:00 UTC on closed days. Universe: the 100 (or 200) Binance coin perps with the highest 30-day median volume, at least $2m a day, 60 days old, no stablecoins, index or stock perps.
Wildness = standard deviation of daily log returns over 30, 90 or 180 days. Long the calmest 20% in equal parts with half the account; short the wildest 20% (or 40%) in equal parts with the
other half. Four accounts, each renewed every 28 days, 7 days apart, not resized in between. A short leaves when the price reaches 1.5x its entry. An account that is due while bitcoin's
last close is below its 200-day average goes to cash.
**Choice:** each 1 January the five best past Sharpes of 120 versions, in equal parts. The menu also holds "always", "bear" and two breadth gates, and no stop.
For 2027 (all bull, stop at +50%), as days/coins/short share: 90/100/40%, 180/100/40%, 90/200/40%, 180/100/20%, 30/100/40%.

| Rolling chain | 2022 | 2023 | 2024 | 2025 | 2026 (to 22 Dec) | a year | Sharpe | worst fall |
|---|---|---|---|---|---|---|---|---|
| As claimed, 1x | -2 | -1 | 41 | 21 | 0 | **10.7** | 0.87 | 14.2 |
| Twice the costs, stops 2% worse | -3 | -5 | 35 | 15 | -2 | 7.2 | 0.61 | 16.6 |
| Bull versions only, closed the day the gate shuts (hindsight on the gate) | 0 | 7 | 43 | 25 | 3 | 14.5 | 1.17 | 12.5 |

- **Without 2024: 4.1% a year**, about what cash paid. Without the best 10 days: 3.0%. 48% of months positive.
- **Leverage:** 1.5x 15.8% (fall 20.7%), 2x 20.7% (fall 26.8%). Same Sharpe, no edge. Chance of losing half within five years: 0.2% and 0.9%.
- **Luck.** One fixed version (180 days, 100 coins, 20%, stop, bull) has Sharpe 1.36 in 2022-26. Random coins under the same gate: middle -0.29, best of 16 0.22. The same on/off pattern moved in
  time: 0 of 30 shifts did as well. All 96 bull versions (averages of 100 to 300 days, stop or none) made money in 2022-26. After bitcoin and the coin market, the bull-only chain keeps +10% a year, t 2.0.
- **Why it may work.** In a bull market the wild shorts receive funding (+8% a year) and calm large coins rise. In a bear market the wild shorts pay 16% a year in funding and get squeezed.
- **Fresh coins, only Bybit has them (174, 2023-26):** all four bull versions positive, +0.4% to +15.2% a year, but just 11 to 54 coins a day.
- **Fresh years, Binance's BTC pairs 2017-20 (282 pairs, dead ones included):** -3.1% to +6.6% a year with the claimed exit, +4.3% to +9.9% when closed at once from 2018. The *bear* gate did better there.
  **The gate did not repeat.**
- **Sameness:** highest 0.38 daily, 0.50 weekly (Failed-bounce Short, Miner All). A different bet.
- **Engine check:** working out each hold from entry and exit prices agrees with the simulator within 0.4% over six years. The fixed version without a stop makes 21% a year when held
  and 11% when resized every day: about half the profit is letting positions run.

**What could break it:** few independent bets (about 55 holding periods, 17 bull spells, two good years); a squeeze that jumps past the stop, which was tested on daily highs only; wild
shorts paying funding in a bull market too. Bitcoin's last day above the average was 11 November 2026, so a paper account would hold nothing today.
**Live source:** Binance futures public daily bars, funding and volumes, which the app already reads.

## 3. Calmness inside the books we have: no
Judged at equal risk against 40 random changes of the same size, 2022 to November 2026 (Big Money Lean from December 2023). A vetoed coin's money goes to the others on its side.
| Book | Change | Gain a year |
|---|---|---|
| Flow Book v2 (Sharpe 1.90) | no wild shorts / no wild longs / neither | -6.3% / -4.0% / -9.8% |
| Winner Picker (2.10) | no wild shorts / no wild longs / neither | -3.1% / -7.5% / -10.3% |
| Winner Picker | hedge leaning on the wild coins | +2.5%, t 1.4, beats 40 of 40 random leanings. Chosen year by year with 1% memecoin costs: **+0.1%**, t 0.2 |
| Big Money Lean (1.91) | leaning to calm longs and wild shorts | -11.0%, t -1.2 |
| Big Money Lean | no wild shorts / no wild longs / neither | -5.6% / -9.1% / -15.4% |

The wild coins are where all three books earn. Do not filter them out.

## Faults found
- `round17/data/fund_pnl.parquet` starts one day before the price tables. Joined by row instead of by date, funding is a day off. My first run did that; it is redone (`data/trials_misaligned_funding.csv`).
- `fund_pnl` has no funding at all for ANTUSDT, MDTUSDT and NUUSDT: any book on that panel holds them free.

## Rebuild
`fetch_btc.py 60`, `test_sim.py`, `s1.py` to `s3.py`, `grid.py`, `chain.py`, `fresh.py`, `gate.py`, `gate2.py` (vol30, vol90, vol180, random), `chain2.py`, `bull.py`, `bull2.py`, `final.py`,
`check_engine.py`, `dec.py`; books: `filt.py`, `tilt.py`, `hedge.py`. Every version is in `trials.csv`; random controls are not counted (849 versions, plus 42 of the first run with misaligned funding).
