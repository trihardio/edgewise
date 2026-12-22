# Freeze, venue lab (2026-12-22, before any sealed bar of these pairs was read)

Code `d963611f178a4ae7` (sha256 of spread.py + rules.py + final.py, first 16). One rule, two books. Two is the limit in the task.

**Rule, every day at 00:00 UTC, right after the funding stamp:**
1. Spread = mean over the last 7 days of (funding paid that day on Binance minus on the other exchange). Closed stamps only.
2. The coin counts once its Binance volume rank was top 60 (book A) or top 40 (book B) in some earlier month, and both books traded a median of 2 million USD a day over 30 days.
3. Enter when the spread would pay the whole round trip back within 4 days (alts 15.25 bps a day against Bybit, 14.75 against Hyperliquid; BTC and ETH 7.25 and 6.75),
   the spread is at least one daily wobble (30-day standard deviation) of the price gap, and the dear-funding leg trades at or above the other leg by less than 5%.
   Short the dear-funding perp, long the same coin amount on the other exchange.
4. Leave when the last 3 days' spread is below -4 bps a day, after 60 days, or on the last day both books trade. Both legs go back to the first size when the coin has moved 1.5x or 0.6x.
5. Costs: taker both legs each way (Binance 5, Bybit 5.5, Hyperliquid 4.5 bps) and slippage a leg (2 bps BTC ETH, 10 bps the rest); the opening stamp is not earned.

| | Book A | Book B |
|---|---|---|
| Pair | Binance perp, Bybit perp | Binance perp, Hyperliquid perp |
| Size | 5 slots, all full = 0.8 of capital a leg (1.6x margin leverage a venue) | 8 slots, all full = 1.0 of capital a leg (2x a venue) |
| Design | 2021-01-01 to 2023-12-31 | 2023-06-01 to 2025-02-28 |
| Sealed | 2024-01-01 to 2026-11-30 | 2025-03-01 to 2026-11-30 |
| Design result, year on full capital | +5.9% (odd quarters 5.6, even 6.1) | +12.1% (odd 9.6, even 14.9) |
| Green days with a position / green weeks | 64% / 68% | 74% / 82% |
| Win rate beside break-even | 76% / 9% | 95% / 8% |
| Net a trade, trades | +3.3%, 33 | +4.1%, 41 |
| Drawdown, worst day | 0.4%, -0.2% | 0.3%, -0.2% |
| 2x cost | +4.7% | +10.4% |
| By year | 15.0 / 1.4 / 1.1 | 10.7 / 10.4 / 0.1 (two months) |

**Pass, each book by itself, all six:** net 5% a year or more on full capital; above zero at 2x cost; win rate 65% or more; green days 60% or more;
drawdown under 3%; 30 trades or more.
**Known before the read:** both designs earn in euphoric markets (2021, 2023Q4 to 2024Q1, 2024Q4) and almost nothing in quiet ones; book B's last design quarter was flat.
Mon Dec 21 23:59:07 UTC 2026
Book A read 2026-12-22 (SEALED_A.txt). Book B read started Tue Dec 22 02:43:33 UTC 2026, data complete to 2026-11-30 23:00, code unchanged.
