# Carry lab, round 20: earning funding without a view on price (2026-12-23)

Two survivors. All returns are on every dollar tied up (coin, margin on both sides, idle cash at the T-bill rate), after fees, slippage and real funding.

| | Small-coin carry (WIN) | Reverse carry (MOONSHOT) |
|---|---|---|
| Position | own the coin, short the same number on a perp | borrow and sell the coin, long the perp, one OKX account |
| Who pays | longs who want leverage in small coins | shorts who cannot borrow cheaply |
| Rolling proof | 2021 to 21 Dec 2026: **18.2% a year**, 12.7% from 2022 | 2025 to 21 Dec 2026: **45.1% a year** on a $20,000 account |
| Over T-bills | 13.4 a year, 7.9 from 2022 | 33.5 a year |
| Worst fall, worst day | 2.1%, 1.5% (daily closes) | 1.4%, 0.5% (daily closes) |
| Sharpe over T-bills | 5.7, and 3.2 in 2025-26 | 4.7 |
| At 2x costs | 11.9%; 2025-26 only 2.6 and 2.5, under T-bills | 24.7% (no loan limits) |
| One day late | 16.6% | 16.0% (no loan limits) |
| Random pairs | lose 3.5 to 5.1 a year against T-bills | lose 12 to 17 |
| Trades | 409 trades, 226 coins, 351 entry days, 68.7% won | 151 trades, 43 coins, 128 entry days, 41.7% won |

By year, %: small-coin 50.2 / 0.8 / 9.6 / 27.0 / 13.4 / 13.7 (2021 to 2026). Reverse 27.8 / 62.9 (2025, 2026). December 2026 to the 21st: -1.61 and +0.63.
Cash in 2025 and 2026: T-bills 4.2 and 3.9, Aave USDC 4.1 and 3.4, sUSDe 6.5 and 4.3, Bitfinex USDT lending 6.8 and 6.5.

## 1. Small-coin carry
Rule, each day at 00:00 UTC. Pairs: spot on Binance, Gate or Bybit against a perp on Binance, Bybit or Hyperliquid. Both legs liquid (30-day median: perp over $5m, spot over
$0.5m a day) and the two prices within 3%. Expected funding = the smaller of the 3-day and 7-day mean. Open when 20 days of it beats the full round trip of all four fills plus
the T-bill rate on the money used; best first, 10 equal slots, one pair a coin, margin one third of the short. Close when expected funding falls below zero. When full, swap the
weakest for a new pair that pays 2% more. Trim a pair that has grown 35%. These are the settings the procedure picks for 2027; it chose among 96, each year from earlier years only.
- All 96 settings beat T-bills in 2022-26 (3.4 to 9.2 a year).
- Costs were measured on live books on 23 December: Gate 35 bps a side, Bybit spot 20, others 10. Gate at 100 bps a side: 16.4%.
- Binance spot alone gave 4.5% in 2025 and 3.9% in 2026: about cash. The extra comes from coins that trade only on Gate and Bybit. **In 2025-26 four fifths of the coins sat there, so
  the pay is for trusting those exchanges.** Gate alone held 54 to 60% of the coins: if it failed, about 40% of the account would be gone, and no backtest shows that.
- Days when both legs broke: EVAA, 3-4 December 2026, Gate spot fell from 15 to 2.9 while the perp stayed at 14.8. That pair lost 68% of its coin value, about 2% of the account. REEF
  in January 2025 lost 55%. If exchanges close the winning shorts in every crash (coin down 30% in a day, 10% lost), the book loses 5.9% a year.
- "Leave when the perp closes 5% above the spot" would have cut December to -0.3%, but it was added after that loss, so it is not in the numbers above.

## 2. Reverse carry (new in this run)
In 2025-26 the average liquid perp paid -12 and -21% a year: shorts pay longs. OKX publishes the hourly rate it charges to borrow each coin, and that was about a third of the funding.
Rule, each day at 00:00 UTC, on the 80 coins with an OKX loan history: edge = yesterday's funding received less the 3-day mean borrow rate. Open when 5 days of it beats the round trip plus
1% (0.5% in the 2025 pick) plus the T-bill rate; 5 slots of 20% of the account (coin value 30%), never above OKX's loan limit; close when the edge is under half the T-bill rate.
Only open when the last rate seen is above 6% a year (someone is borrowing) and not at a ceiling (100, 200 or 365%: the pool is empty).
- For 2027 the procedure picks: weaker of 3 and 7-day funding, minimum edge 0.5%, close when the edge is below zero.
- 144 settings, all above T-bills in 2025-26 (10 to 37 a year). Each year's pick used earlier data only, but 2025 had just six months behind it.
- **Replayed on OKX's own hourly numbers, filling one hour later (01:00): 1.98% a trade against 1.89% in the engine,** correlation 0.99, all 151 trades found. Funding 3.84, borrow 1.16, gap
  +0.35, costs 1.04. In 145 of 151 trades the loan rate was at neither ceiling nor floor at the hour of entry, and those made over 99% of the profit.
- Slippage 37 bps a side for both legs, measured today for $2,000 pieces. In $5,000 pieces (66 bps): 28%. Borrowing twice as dear: 19%.
- Loan limits, today's for a basic account (median $5,800 a coin): $5,000 account 46.7%, $50,000 40.2%, $100,000 30.9%.
- Thin: only two test years, January to March 2026 made about half, BARD alone 28% (46.6% a year without loan limits, 37.4% without BARD, 21.6% without BARD, AXS and BERA).
- **Not proven: that a loan was really there.** OKX publishes the rate and the limit, not what is left in the pool, and it can call a loan back. On 21 December the only coin
  worth opening was BARD, and its pool was empty. Check this by hand on a small real account before trusting the return.

The two books have a correlation of 0.01. 60% main and 40% reverse in one account: 48.9% a year in 2025-26, worst fall 1.3%.

## What did not work
- Dated futures (Binance quarterlies on BTC, ETH, SOL, XRP): from 0.4 under to 2.5 over T-bills a year, with falls of 2 to 22% on the way.
- Perp against perp across venues: 0.4 to 6.8 over T-bills with falls of 7 to 30%, and a loss in 2026. BTC, ETH, SOL plain or staked: about cash in 2025-26.
- Stock and commodity perps, Hyperliquid against Binance: 4.4 a year under T-bills. OKX as a fourth short venue: no gain.
- Ridge and boosting models of future funding: no better than the 7 to 14-day mean. 
  How long funding lasts: after a week above 12 bps a day it still paid about half as much 1 to 2 months later in 2020-22, a quarter in 2023-24 and nothing in 2025-26. Very negative
  funding (under -20 bps) faded to a third over the same time in 2025-26, so it outlives the positive kind.
- Margin of one tenth instead of one third: -30% a year, from forced closes.

## Sameness
Nearest round 19 book: small-coin carry with trend/rotation_plus_core, 0.05 daily and 0.45 weekly. Reverse carry with shorts/delist_short, 0.11 and 0.33. Both are new bets.

## Live feed
All free and without a key: funding history and daily bars from Binance, Bybit, Hyperliquid and OKX; spot bars from Binance, Gate and Bybit; OKX lending-rate history, loan limits and order
books. Missing: how much is left in OKX's loan pool.

## Limits of the test
- `trials.csv` has 657 rows, stress runs included. A few early versions were overwritten before they were logged, so the real count is a little higher.
- Reverse carry leaves out coins OKX no longer lends or lists; the effect on the return is unknown. Its loan rates were sampled about half the hours, then checked in full for the trades.
- Falls are measured at daily closes. Hour-by-hour margin was not simulated inside the single OKX account.

Code: `eng.py`, `roll.py`, `final.py`, `stress.py`, `stress2.py` (main); `rev.py`, `rev2.py`, `rev4.py`, `rev5.py`, `rev_final.py`, `rev_check.py`, `rev_cap.py`, `rev_books.py` (reverse); `fut.py` (dated).
