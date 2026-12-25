# Lab costs_stocks: notes

Run a script with `./q.sh name.py args`. Outputs in `data/*.txt`.

- 07:25 `prep_ix.py`: my first run wrote its arrays into round22/review_idx_books_2/data/ix (star import replaced ME); moved here at once, nothing of theirs was touched, script fixed.
- `acc.c`, `ix.py`: one netted IDX account with own buy/sell prices, band per name and day, trading to the edge of the band, fees and ticks apart. Equal to round 22's reviewer engine to 1e-6 a day (vote and three, 1x and 2x).
- `decomp.py`: Vote Book pays 6.8 points a year at 9.2x turnover: 1.8 fees, 5.0 ticks. Neural Three 11.3 at 15.4x: 3.1 fees, 8.2 ticks. Ticks are three quarters. Resizing names already held is 46% (Vote) and 67% (Three) of the turnover.
  Wide-tick names earn as much as the others before costs: avoiding them saves little.
- `t1.py`: Vote: band 3% and trade only to the edge of the band +0.23 Sharpe (t 3.5) at 1x, +0.20 at 2x. Three: nothing over +0.06 from order rules.
- 07:40 `n3.py`, `n3b.py`: Neural Three pays 11.5 points a year. Averaging versions (3, 4, 5 names; keep rank 4 to 7 times that; looks every 5 or 10 sessions, all start days) in one account, trading to the edge of a 3-4% band:
  same return (43%), turnover 15.8 to 8-9x, cost 11.5 to 6, Sharpe +0.23 to +0.27 (t 2.0-2.8), at 2x costs 27.6 to 33-35% (t 3.6-4.1). A yearly pick gives +0.11 (t 0.9), 2x +0.42 (t 3.1).
  Tick filter or tick penalty in the ranking: nothing (best +0.10, larger ones negative).
- 07:45 `one.py`: Vote and Three netted in ONE account: turnover 11.8 against 11.6 for two accounts. Netting between the two books saves nothing (they rarely trade against each other). Dead as a saving.
- `proof.py`: Vote, trade to the edge, band chosen each January: 34.8 to 36.1% a year, Sharpe 2.31 to 2.56 (t 4.7), 2x costs 27.2 to 29.6% (t 4.9). Letting January also choose whether to trade to the edge: 34.4%, +0.13 (t 2.4), 2x +0.23 (t 4.1).
  Random refusals of the same turnover -0.16. Day average, close or open fills: gain the same; the day average itself saves nothing (34.0 against 34.8%).
- `nets2.py lab` (other nets): Vote +0.18 / 2x +0.24; Three averaged +0.04 / 2x +0.23. So Three's gain is mostly a gain at high costs.
- US: `us1.py` Filing Drift picks: wide-spread names earn more than their extra cost (0.9-1.6% a side: +10.2% over IWM in 21 sessions for 2.3% there and back): a spread filter loses.
- 07:47 `usfd.py`: Filing Drift fresh news as ONE account (usacct.c) = the reviewer's five pots (25.7% hedged both). Invested only 27%, turnover 9x, spread and commission 5.5 points a year, worse opening 0.4, IWM short 0.55 (0.35 trading, 0.20 borrow).
- `auc.py`: 39,815 closing auctions of 1,058 small companies that filed (38 months, 2013-26): the auction prints -0.000% from the last trade before it (typical gap 0.09%), median size $346,000. An order in the closing auction pays the commission, not the half-spread.
  Selling Filing Drift there would add 3.3 points a year before hedging. This is a cost assumption, to be proved on paper.
- `ea.py`: Engine A pays 2.2 points a year. Units left alone +0.05, wider bands -8 to +1.2 (t 1.2): dead, leave it.
- `us2.py` (running): short fund RWM/TWM bought with idle cash in place of the IWM short.
- 07:57 `us2.py`: TWM (twice short Russell 2000, bought with idle money, daily NAV, payouts back) in place of the IWM short: +0.5 a year, better in 11 of 11 years, 1x and 2x; RWM +0.2; futures +0.7 to +0.8 but one micro contract is about $12,500.
- `us3.py`: selling Filing Drift in the closing auction (0.06% + commission): +2.3 a year hedged (blend), +2.1 (live simple form), 2x +4.6 / +4.2; if a quarter of the half-spread is still lost +1.9 / +1.7. With TWM +2.8. Buying at the first close instead of the open: -2.6 (the first day earns +1.8%): dead.
- `other.py`: Crowd Clock pays 0.5 a year, bands only lose. Auction Clock pays 3.4 of 11 a year at 5 bps a side, bands lose. Discount Snapback: at the spread Yahoo shows (0.45%) 14.5% instead of 21.5%; a higher bar for a swap (4x) keeps 14.6% and at twice that spread 9.3 against 2.4%.
- `idxauc.py`: spread at the Jakarta close 1.65 ticks on average (79% one tick) for the stocks the books want: one tick a side is a fair, slightly high charge. Closing auction with half a tick: Vote new form +0.0, Three new form +3.4 a year.
- 08:02 `us4.py`: closing auctions of the book's own picks while held: +0.014% from the last trade (1,993 days, 117 companies) against 0.73% half-spread charged; half of them are small beside a $5,000 order.
- `idxauc2.py`: Jakarta's closing price is 0.33 ticks under the last trade before the auction (t -2.1) on days the books want the stock.
- `n10.py`: Neural Rank and Leaders gain nothing from averages or bands. `final.py`: January picks, continuous accounts, returns files. `port.py`: planner; three rules +0.2 to +0.3 planned points, +1.1 at double costs; with the auction as measured +0.7 to +0.8 and +1.4.
- 08:21 report written. Lab finished.
