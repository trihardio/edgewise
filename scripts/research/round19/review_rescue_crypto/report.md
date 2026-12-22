# Review: failed-bounce short against BTC (lab rescue_crypto), 2026-12-22

**Verdict: WEAKER.** The arithmetic is right and the effect is real in the data, but the claim leaves out a cost and counts 18 months
that could not be traded as written. Corrected: **+14.4% a year, Sharpe 0.89, worst drawdown 28.4%** (claimed +16.9%, 1.02, 21.7%).
From July 2020, when every leg existed as a perp: **+13.2% a year, Sharpe 0.80**. Tier MOONSHOT stays right.

| | a year | Sharpe | drawdown | by year 2019 to 2026 |
|---|---|---|---|---|
| Lab, as claimed | +16.9% | 1.02 | 21.7% | +37 +36 -9 +18 +13 +17 +38 -6 |
| My rebuild, same assumptions | +17.8% | 1.04 | 24.2% | +34 +37 -12 +20 +14 +21 +42 -3 |
| Corrected (saved as csv) | +14.4% | 0.89 | 28.4% | +32 +32 -19 +18 +11 +17 +41 -5 |
| Corrected, without 2025 | +11.0% | 0.73 | 28.4% | |
| Settings chosen on perp history only, 2021 on | +8.9% | 0.70 | 22.2% | -10 +15 +12 +11 +38 -5 |
| Corrected at 2x | +27.2% | 0.89 | 49.6% | |

## Method
I wrote `build.py`, `eng.py`, `a1` to `a7` from the claim text and the round 16 raw bars (682 Binance coins, dead ones in) before opening
the lab's strategy code. One exception: I read `fetch_btcpairs.py`, a downloader, to learn how the spot files were made. The 2017-20 spot
bars and the December 4h bars are the lab's downloads of public Binance files. December opens agree with the panel on the overlap; the
spot bars were not checked against a second source.

## Does it rebuild? Yes
Daily correlation 0.99 with the lab's series. Small gaps come from: the lab lets BTC hold rank 1 and sometimes "shorts" BTC against
BTC (2.5% of its signals); it charges the five majors 2 bps, not the 10 bps in the text; it adds Bybit-only coins.
No use of future data found. A fill 1 or 4 hours late changes nothing (Sharpe 1.22 and 1.25 against 1.22, fixed settings).

## What is wrong
1. **BTC funding is missing.** The lab says so but calls it "somewhat flattered". BTC longs paid about 11% a year on an average 27% of the
   account: about 2.5 points a year, 0.12 to 0.15 of Sharpe. 2021 goes from -12% to -19% in my rebuild.
2. **2019 to June 2020 was not tradable as tested.** It shorts up to 40 spot pairs with no borrow fee. I charged 10% a year, an assumption;
   whether each coin could be borrowed is NOT_CHECKED. Read the result from July 2020 on.
3. **The trigger adds little.** Same bars, same slots, stop and costs, but a random top-40 coin under its EMA200: mean Sharpe 1.13 on perps
   (80 draws) against 1.22 for the rule; 24% of draws beat it. On 2018-20 spot the rule (1.16) is below the random mean (1.41).
   Random entries at any time under the EMA200 get 0.82, best 1.13. So the money comes from being short weak alts against BTC, mostly after a
   bounce, not from which coin fires.
4. **December.** Lab -6.5%; -4.9% with real hourly opens for the stop. The lab only had 4h opens, so two stops filled late.
   Either way a loss, and the 50% stop was added after seeing December.
5. **Hindsight.** The idea was the best of 3,264 accounts. The rolling choice only picks settings inside that idea, so it does not remove
   this. No correction for it is in the numbers above.

## What holds (fixed settings, perps, BTC funding charged, January 2020 to November 2026: +20.3%, Sharpe 1.22; hindsight settings)
- Costs doubled +16.7%, 1.03. Coin slippage 30 bps +17.0%, 1.04. Without 2025 +15.3%, 1.02. Without the stop +21.6%, 1.20.
- BTC beta 0.01. Beta to alts-minus-BTC -0.22. What is left after both: 15.6% a year, t 3.6.
- Not a few trades: 1,948 trades, 250 coins; the best 20 sum to 0.87 and the worst 20 to -1.04 of a total 2.65.
- Tail: single shorts lost up to 146% of their size even with the stop.
- Against the Flow Book v2 (2022 to Nov 2026): correlation 0.36; half and half is below the Flow Book alone (Sharpe 2.14 against 2.50).

## Not checked
Real borrow in 2019-20, order book depth, exchange auto-deleveraging, the lab's ruin odds, doubled costs on the corrected rolling series.
Files: `returns_failed_bounce_corrected.csv` (1x, 2019 to 22 Dec 2026), `a9_final.py`, `a12_dec1h.py`. Order: build, a1, a2, a3 (spot, spot borrow, perp), a4, a12, a9.
