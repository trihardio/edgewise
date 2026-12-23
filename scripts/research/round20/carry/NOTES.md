# Carry lab: working notes

Second agent took over on 2026-12-23 10:50 (the first lost its connection at 09:28). Files below are the first agent's unless marked (2).

## What exists
- Data: daily panels `data/p_<venue>_<field>.parquet` (`panel.py`): Binance, Bybit, Hyperliquid perps with funding; Binance, Gate, KuCoin, Bybit spot; delisted coins
  included. Benchmarks: T-bill, Aave USDC/USDT, sUSDe, Bitfinex and OKX lending. Deribit perp funding. OKX funding.
- `eng.py`: the engine (docstring explains the money accounting). `test_eng.py` checks it. `roll.py`: 96 settings and the rolling chain. `final.py`: survivor file.

## Findings so far (first number: rolling chain 2021 to 21 Dec 2026, % a year on ALL money tied up)
- Spot against perp, small coins, spot leg on Binance, Gate or Bybit, short leg on Binance, Bybit or Hyperliquid: 18.2% a year (13.4 over T-bills), 2022-26 12.7% (7.9 over).
  By year 50.2, 0.8, 9.6, 27.0, 13.4, 13.7. 2x costs 11.9% (2022-26: 1.5 over T-bills). Random pairs lose 4 to 5 a year against T-bills.
- December 2026 was the worst month: -1.61% (corrected) (EVAA: Gate spot fell from 15 to 2.9 while the perp stayed at 14.8). The "leave when the perp is 5% above the spot" rule came
  AFTER that loss, so the December number without it is the honest one.
- Perp against perp across venues: weak (0.4 to 6.8 over T-bills, drawdown 7 to 30%). Majors only and staked ETH/SOL: 6 over T-bills in total, 2025-26 about cash.
- Stock and commodity perps, Hyperliquid against Binance: nothing (-4.4 against T-bills). OKX as fourth short venue: no gain. KuCoin spot: not used.
- Ridge and boosting models of future funding did not beat the 7 to 14 day mean.
- Borrowing the coin to be on the other side of negative funding: OKX lending rate is about a third of the funding paid, but the quota is $1k to $34k a coin.

## Second agent, results
- Correction: December 2026 of the main chain is -1.61% (the -2.24% belongs to the chain picked by Sharpe).
- `trials.csv` is written by `mktrials.py` from the result files. `eng.py` gained `halt` (extra loss when a leg stops trading).
- Harder stresses of the main chain (`stress2.py`): dead legs lose 10% more: 16.2%; Gate slippage 100 bps a side: 16.4%; chance of a year under T-bills 0.6% (2022-26 blocks).
  In 2025-26 80 to 88% of the coins sit on Gate and Bybit: that exchange risk is what is paid.
- Dated futures (`fut.py`, Binance quarterlies BTC, ETH, SOL, XRP): 0.4 under to 2.5 over T-bills a year, falls 2 to 22%. Dead. (A first run showed up to 8% on USDT-margined: made-up prices on
  513 days without a trade in the next-quarter bars. Now dropped.)
- **Reverse carry** (`rev.py`, `rev2.py`, `rev4.py`): borrow the coin on OKX, sell it, long the OKX perp, collect very negative funding. 80 coins OKX lends, July 2024 on. Rolling
  2025-26: 68% a year on one account, 57% when only opened while the loan market was open (rate above 6% and not at a ceiling), one day late 25%, borrow twice as dear 22%.
  Limits: OKX lends a basic account about $2k to $10k a coin.
- Final reverse book (`rev5.py`, `rev_final.py`): measured slippage 37 bps a side, loan limits, $20,000 account: 45.1% a year 2025-26 (27.8, 62.9), fall 1.4%. Replay on OKX hourly prices, one hour
  later (`rev_check.py`): 1.98% a trade against 1.89%. At entry the loan pool was open in 145 of 151 trades (`rev_cap.py`). MOONSHOT: nobody has checked that a loan is really granted.
- `report.md`, `returns_small_coin_carry.csv`, `returns_reverse_carry.csv` and `trials.csv` are final. The lab is finished.
- Left for later: Gate, KuCoin and MEXC perps as short venues; hourly decisions for the reverse book; Bybit and Binance borrow rates (need a key).
