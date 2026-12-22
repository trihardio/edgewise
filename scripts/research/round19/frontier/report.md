# Wild frontier lab, round 19 (2026-12-22)

**Verdict: no WIN. Two small MOONSHOTS, and a long list of places that only look like easy money.** About 1,500 versions tried.
Following winners does not pay, on Hyperliquid or on Polymarket. The one bias worth a paper account: Polymarket crowds pay too much for YES.

## 1. Polymarket "Buy NO" book: MOONSHOT
**Rule.** Every Thursday 00:00 UTC, look at Yes/No questions that are not sport and not five-minute up/down, listed 7+ days before their scheduled end.
Need: last trade puts YES at 20 to 50 cents (2026 choice: 35 to 50), $5,000+ traded so far, 3+ trades in the last 7 days, scheduled end 10 to 45 days away.
Buy NO, at most 3 markets an event, 2.5% of the account an event, hold to the answer, never borrow.

| Yearly choice from earlier years only, 1x | 2025 | 2026 | A year | Sharpe | Max drawdown |
|---|---|---|---|---|---|
| Costs of a real $50 order today | +23.9% | +21.9% | **+23.3%** | 1.20 | 13.5% |
| Each fill 1 cent worse | +17.5% | +17.0% | +17.5% | 0.97 | 14.0% |
| Each fill 2 cents worse | +11.4% | +12.3% | +12.0% | 0.73 | 14.4% |

- 619 bets on 430 events, +6.8% a bet, t 2.5. Only 26% of the money is in use on average.
- Luck: if the last prices had been fair, 0 of 500 simulated accounts did as well.
- **Expect less.** The runner-up settings (2nd to 10th best on 31 December) made -23% to +16% a year, middle about +4%.
- **A frozen, wider rule missed its own bar.** On a second sample it made +2.4% a bet (t 2.1), but 2026 was -0.0% (`FREEZE_polymarket_no.md`). The fee table by category came in after that read.
- The edge shrinks: 2024 +5.3% a bet, 2025 +4.7%, 2026 +2.2% at the last taker's price. Charged what thin books really cost, small markets lose 3.6% a bet.
- Drawdown is counted at payout only, so the real swings are larger. Books take about $150 to $500 an order.
- The scheduled end is today's copy. If Polymarket moved some dates later on, the 10 to 45 day filter knew a little too much. Not tested.
- Order-book costs were measured on one day, in December 2026, and applied to all years.

## 2. HLP, Hyperliquid's own house vault: MOONSHOT (a place for idle dollars, not a trade)
2023 +52%, 2024 +53%, 2025 +15.6%, 2026 +9.5%. Since 2025: +12.5% a year, drawdown 0.9% on two-week steps.
It earns when others are liquidated: one fortnight in February 2026 made 6.3%. Without the best three fortnights since 2025 it is +4.2%, the same as Treasury bills.
Money in it fell from $604M to $135M. The two-week steps hide falls inside them. The risk is the exchange itself, and I chose it knowing it survived.

## What died, with the number
- **Picking vaults:** 3,235 vaults, dead ones included. 0 of 66 ways to rank them made money. The yearly choice lost 24% a year; a random vault about 50 to 60%.
- **Betting against losing vaults:** they lose 13% a month in the worst fifth, but from leverage and fees, not direction. The opposite trade lost 13% a year.
- **Copying wallets:** 1,500 wallets, losers included. Losers keep losing (34% of months up). Calm winners made +29% a year on paper, five wallets carried it, and copying their positions daily made +0.4%.
- **Copying Polymarket winners:** skill is real and repeats (+1.5 to 5 cents an order against -1 to -4 for past losers), and costs take all of it.
- **Kalshi:** every price bucket loses at the ask. Resting orders earn 0 to 1.3% a bet: they fill when the long shot is coming in.
- **New DEX coins:** 2,020 followed live. Bought at 5 to 60 minutes old: -16% to -35% a trade.
- **Stock perps on Binance (260, never tested before):** the crypto Flow Book rule loses there. Reversal looked like +60% until share splits were repaired.
- **Funding gap on stock perps, Binance against Hyperliquid:** 26 pairs, already closed.
- **Coin revenue, fees, stablecoin inflow:** best Sharpe 0.93 of 56 tries, flat in 2026. Cheap on fees is not a buy signal.
- **Best-paying stablecoin pools:** +9.5% in 2025, +6.6% in 2026, with blown-up pools missing from the list.

## Two traps worth keeping
1. **Never filter prediction markets on final volume.** A long shot that comes in gets traded heavily. The filter turned "YES is overpriced by 2 to 10 cents" into "YES is underpriced by 4 to 7".
2. Polymarket's price history ends with the answer (`resolution_seconds` 0). Drop that row.

## Next
Paper account for the NO book, taking the real ask, only when it is within 1.5 cents of the last trade. Stop it if 100 events average below zero.
Before real money, Rassam should check that Polymarket and Hyperliquid may be used from where he lives.

## Run it
`dl_pm_all.py [4]`, `pm_cal2.py pm_all[4]`, `dl_pm_tr.py pm_all[4]`, `pm_no.py pm_all[4]`, `pm_depth.py`, `pm_final.py` (NO book); `hlp.py`; `vault_roll.py`, `wallets.py`, `follow.py`, `pm_wal.py`, `kal.py`, `tf1.py` for the rest. Raw data is in `data/`.
