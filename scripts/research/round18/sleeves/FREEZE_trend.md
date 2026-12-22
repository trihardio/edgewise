# Freeze: trend on major coins, for paper (written 2026-12-22, before its first paper trade)

Rassam said yes on 2026-12-22 (D-217) to running this beside the Crypto Flow Book, marked **unpassed**.

**Rule.** `trend.py`, side "long/flat": the average of all six cells (BTC+ETH, top 10, top 30; lookbacks 7/14/28 and 28/60/120
days). None was picked. Daily at 00:00 UTC, on closed days only. 20% yearly volatility target, at most 1x gross, 3 daily tranches.
On paper: `src/edgewise/forwardtest/trend_book.py`, own 100,000 USDT account, the Flow Book's costs and funding.

**What is known.** Design 2020-09 to 2023-12: Sharpe 1.27 (1.21 at 2x costs), +13.6% a year, drawdown 13.4%, 2022 -9%. Correlation
with the Flow Book -0.21; the two at equal trailing risk: Sharpe 2.20 against 1.66 alone, drawdown 6.4% against 10.0%.
**What is not.** No sealed look exists: the daily-trend family has read every year to 2026-11, and its later record is poor
(Donchian v1: -0.192R a trade on 2025-01 to 2026-10). My expectation: well under the design figure.

**Stops for good when either is true:**
1. Equity is 15% or more below its peak (`config/risk.yaml`, `drawdown_halt_pct`). The design drawdown was 13.4%, so normal bad
   luck can trigger this. That is accepted.
2. From its 180th paper day on, equity is at or below its 100,000 start.

**What counts as good, read once at 180 paper days:** return above zero after costs, and the 50/50 mix with the Flow Book at equal
trailing risk has a higher Sharpe than the Flow Book alone over the same days. Then Rassam decides; nothing is promoted by code.
**No changes** to lookbacks, universe, sizing or stops while it runs. A change is a new rule with a new account.
