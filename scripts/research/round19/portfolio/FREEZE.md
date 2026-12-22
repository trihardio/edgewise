# Portfolio lab: rules written before any combination was run (2026-12-22)

**Menu.** Every reviewed survivor, with the reviewer's own daily series, plus the five books already on paper. Left out before looking:
Flow machine (same bet as Flow Book v2), Leveraged Engine B (Engine A plus a bitcoin trend already in the rotation), Rotation alone (inside Rotation plus core),
Leaders 40-version average (not tradable at Rp 100m, the one-rule version is used). Trend Majors is inside Flow Book v2 and Rotation plus core.

**Forward haircut** = sample factor x hindsight factor, on return above cash.
Sample factor T / (T + 2), T = years of data (a prior that true Sharpe ratios spread 0.7 around zero).
Hindsight factor from the reviewer's text, in `lib.py`, column h. It is judgement. It is NOT used in the rolling chain.

**Rolling chain.** Each January 2022 to 2026, weights from data before that day only. A sleeve needs one year of history.
- M (main): maximise shrunk mean minus variance (half Kelly), means shrunk by T/(T+2), correlations shrunk 30% to zero,
  total units <= L, each sleeve <= 0.25 L, money limits below.
- E (control): equal risk with correlations halved (round 18's rule), scaled to the same L and limits.
- Q (control): equal units over all eligible sleeves, same L and limits.
L = 1, 1.5, 2, 3, 4, 5. One unit = one sleeve run at the size its lab calls 1x with 1 dollar.

**Money limits.** IDX: no borrowing, at most half the money. Crypto: at most half the money, peak notional <= 3x the crypto money. US broker: Engine A and funds paid in full.
Futures: 0.3 of a unit as margin. All money together <= 1. Money moves between the three places once a year: 0.5% for rupiah, 0.2% for the rest.
**Volatility target.** Tested as an overlay: each place scaled by its January volatility over its last 60 days, 0.5 to 1.5 (IDX never above 1), moved only when 15% off.

**Judged in dollars.** Rupiah also shown. Ends 2026-11-30; December 1-21 reported apart.
**Bootstrap.** Joint days, random blocks averaging 21 days, 3-year paths, three cases: as tested, planned (haircut), half of planned. 1.5% a year chance that the crypto exchange money is lost.

## Changes after the first run (`out_a2.txt`)
1. M, the frozen main rule, lost to both simple controls on risk (Sharpe 2.1 against 2.9 at 1x) and fell apart from 3x up. It is reported, not used.
2. The controls' scaling to L above 1.5 did not reach L: the money limits stopped it. Replaced by a plainer model: money is split over the three places at 1x, and only the crypto place is levered
   (IDX has no margin; US brokers ask 75-90% margin on 3x funds). "Total leverage" = all sleeve units over all money.
3. Menu cut to what one person can hold at about $50,000, by reviewer text and overlap, not by portfolio result: out are flow1, listing1 (old versions; they stand in for 2022 only), v10, altv4, rescue (overlap 0.6+),
   mlbook, unlock, cascade, lockup, insider (thin, or nothing since 2022), macro and tcarry (whole contracts need a far larger account).
4. Planned return starts from the lower of the full-history mean and the 2022-26 mean, then takes both haircuts.
5. Half the money on one exchange makes its failure the largest risk. Crypto money is held on two exchanges; the failure draw is 1.5% a year each and takes half of the crypto place.
   Steady caps crypto at 35%.
6. Flow Book needs about $10,000 of notional, so 13 books do not fit in $50,000. CORE keeps the books with a planned return of 8% or more (options out: full result needs $100,000).
   HOT keeps the high-volatility ones of those. FULL stays as the "later, when the account is larger" version.
7. Crypto place at most 2.5x. On 2025-10-10, with every coin at its own worst price at the same moment, Flow Book v2 was down 27% per 1x (reviewer) and
   Listing Short 2 46% (`crash.py`: shorts +11% at their highs, hedge altcoins -64% and BTC -16.5% at their lows, 0.90x short). That is about 85% of the crypto money at 2.5x and all of it at 3x.
