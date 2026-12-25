# Round 23, lab idx_weak: IDX when the market is weak, and stocks to avoid (25 December 2026)

## Verdict
**Nothing here earns while IDX breadth is weak: cash stays the answer. Two things improve accounts that already run, and neither adds to the six books of the portfolio.**
1. **Do not hold a stock whose latest quarter earned little or nothing for its price** (lowest fifth of the liquid reports). Rescue, Event Book and Quarter Opener together: 20.6 to 24.4% a year, Sharpe 1.85 to 2.15.
2. **Recovery Leaders with all 128 versions in one account** instead of one rule: same 16.4% a year since 2013, worst fall 12.5% instead of 21.0%, Sharpe 1.88 against 1.43.

381 versions tried (`trials.csv`).

## 1. Dear or losing by its latest quarter: a flag, not a book (WIN for three books, no use in the portfolio)
**Rule.** When a company's report is up on idx.id and the stock traded Rp 1.5 bn a day or more (20-day mean), take quarter profit x 4 / market value from the numbers as first filed. Rank it among the liquid reports of the last 243 sessions.
15 versions: lowest 10, 20 or 30%, for 20, 40, 60, 90 sessions or until the next report (at most 140), and a better report ends the flag. A stock flagged by 8 or more of the 15 is not bought, and is sold at the next open.
Nothing is chosen between the versions. Reports: round 21's files, April 2019 on, dated by their upload.

| July 2019 to 21 Dec 2026 | Before | With the flag | t | 2x costs | Beats twins (60) on return / Sharpe |
|---|---|---|---|---|---|
| Rescue | 26.0% / 1.42 / 31 | **32.9% / 1.67 / 31** | 2.1 | 19.9 to 26.9% | 98% / 98% |
| Event Book (from 2021) | 30.7% / 2.01 / 30 | 32.9% / 2.20 / 23 | 1.5 | 27.8 to 30.1% | 100% / 100% |
| Quarter Opener (from 2020) | 15.4% / 0.95 / 17 | 18.7% / 1.13 / 19 | 1.3 | 9.3 to 12.7% | 100% / 100% |
| **Three, equal money** | **20.6% / 1.85 / 19.1** | **24.4% / 2.15 / 16.6** | **2.7** | 16.1 to 20.0% | 98% / 98% |

(a year / Sharpe / worst fall.) Gain by year, 2019 to 2026: +0.5, +1.2, +2.6, +8.0, +0.7, +4.8, +5.4, -0.2 points. Return with it: 3, 10, 43, 26, 12, 22, 95, -6%.
- **Months nobody had read** when the flag was found (July 2019 to December 2020): +1.2 points a year, t 1.2. Right sign, small.
- **Twins** are the same flags dealt to other liquid companies that filed in the same week. On average they cost 0.9 points.
- **All nine live books** (2021-26): eight of them, without Leaders Five, 43.5 to 47.0% (t 2.2), twins beaten 90% on return and only 78% on Sharpe. Used only in books where it had helped before: +2.7 a year since 2022, t 2.7.
  Leaders Five and Neural Three also gain, but their twins gain more: luck.
- **On top of the live do-not-hold list** (2021-26): Rescue 28.7 to 39.0%, Events 31.9 to 34.2%, Opener 24.0 to 22.6%.
- **Report Vote Book or flag?** The flag. The book made 4.5% a year without 2025. The flag is up in seven of eight years and needs two numbers a report instead of 48.
- **Not in the portfolio's two IDX books:** Vote Book sooner +0.9 a year, +0.04 Sharpe (t 0.6); Neural Three on five weekdays -1.2. A cut at half of all reports costs both about 5 points.
- **Weak spots.** I looked at five kinds of bad report and kept this one, and I picked these three books after seeing nine. The Event Book's whole gain is 2026. Only 7 of 15 versions help the Opener. The three simulators sell at Yahoo's open, which is 0.40% too high in 2020-24, with and without the flag.
  "Equal money" refills three pots every night; the single rows do not.
- **What it adds to the six books:** three flagged books as a seventh -0.4 / -0.5 points of planned growth (crypto 1x / 2x).
- **Live source.** idx.id `GetFinancialReport` (free, no robots.txt, answered today) lists every file with its upload time; `instance.zip` holds profit and shares, the daily summary the price. The reader exists in `../round21/idx_reports/`. Today's list: `data/flag_today.csv` (23 of 258 liquid stocks, reports to 17 December).

## 2. Recovery Leaders, all versions in one account (WIN alone, close to the Vote Book)
**Rule.** The market was weak within the last 20, 40, 60 or 90 sessions and is not weak now. Weak: the app's index label, or under 30% of stocks above their 50-day average (over 50% to end it). Buy a liquid stock closing above its earlier 120- or 250-session closing high and its 50-day average,
strength over 0 or 0.7, 5 or 10 slots. Out: under the 50-day average, 3 ATR stop or 60 sessions; or under the 100-day average or a 3 ATR trail. Every version writes down its wishes at the close; the account holds their mean, 0.5% no-trade band, next open. No yearly choice.

| From 2013, repaired table, average price 2020-24 | A year | Sharpe (over bills) | Fall | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 26 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| As written, ten slots | 16.4% | 1.43 (1.05) | 21.0 | 1 | 11 | 6 | 23 | 3 | 11 | 10 | 10 | 40 | 3 | 45 | 20 | 60 | 4 |
| **All 128 in one account** | **16.4%** | **1.88 (1.37)** | **12.5** | 3 | 10 | 3 | 33 | 8 | 10 | 11 | 17 | 47 | -1 | 26 | 5 | 66 | 10 |
| All 128, 2x costs | 14.0% | 1.62 | 13.2 | 2 | 8 | 2 | 29 | 6 | 8 | 8 | 13 | 44 | -2 | 24 | 1 | 60 | 7 |
| Picked each January (table's open) | 18.2% | 1.51 | 16.5 | 4 | 11 | -1 | 33 | 3 | 4 | 4 | 13 | 86 | 0 | -9 | 14 | 123 | 25 |

- t 2.3 against the rule as written at equal swings. Rupiah bills made 4.3% a year, and the account is only 22% invested, so bills are a good part of its calm.
- **Luck:** the same wishes dealt to other liquid stocks 5.8% a year (best of 30: 8.9%). Random strong stocks on the same days 9.3% (best of 20: 12.7%). One session late 16.2%. Without 2025 13.3%.
- As written since 2013: 160 trades on 77 days, 44% won, +1.03R. The good years are a handful of recoveries.
- **What it adds: nothing to the portfolio.** Weekly correlation with the Vote Book 0.62 in rupiah and 0.72 in dollars, because that book is full in the same rallies. As a seventh book -1.1 points of planned growth, in place of Neural Three -1.4. On the Vote Book's idle money it lowers Sharpe by 0.09 to 0.22.

## 3. What failed
| Idea | Result |
|---|---|
| Stocks thrown out of the sharia index (324) as a flag | Rescue 0.0, Events -0.1; eight books +1.0 a year, all but Trend State under 1.3. The books hardly ever own them |
| Any trait on weak days (breadth under 40%): 28 traits at both ends, ridge | None beats bills. Best: many years with a dividend, -4.2 a year. State-owned -8.5, ridge -7 to -10, random -36 |
| The same picks with a short in EIDO, in dollars | -8 to -14 a year over bills |
| Buying big or dividend stocks when breadth collapses | 60 versions, yearly choice -0.4 a year over bills, mean of all -0.4 |
| Idle rupiah of the Vote Book in dollars or gold | Sharpe in dollars +0.08 to +0.10 at 0.5% a side, below zero at 1.5%; in rupiah always lower |
| Rights issues, tender offers, buybacks, mergers | Rights issues finished: 16 cases, -10% in 60 sessions. Tender offers +1.0% in 20 (t 0.4). On weak days nothing pays |

## Sameness (`same.py`)
Recovery, all versions: different; closest Leaders plus Recovery of round 22, 0.58 daily and 0.66 weekly. Three books with the flag: same bet as Rescue (0.74, 0.79), as it must be.

## Rebuild
`flags.py`, `books.py`, `badflags.py`, `pooled.py`; `eyflag.py` (the flag), `books2.py`, `pooled2.py`, `perbook.py`, `fresh.py`, `two_books.py`; `recovery.py`, `overlay.py`, `final.py`; `adds.py`, `adds3.py` (portfolio); `weak.py`, `hedge.py`, `dip.py`, `idle.py`, `rights.py`. Outputs `out_*.txt`.
