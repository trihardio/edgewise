# Review of the frontier lab, round 19 (2026-12-22)

| Claim | Verdict | Claimed | Rebuilt |
|---|---|---|---|
| Polymarket Buy-NO book | **BROKEN** | +23.3% a year, Sharpe 1.20, drawdown 13.5% | **-12.2% a year, Sharpe -0.98, drawdown 27.1%** |
| HLP house vault | **HOLDS** as arithmetic, not as a proof | +12.5%, Sharpe 1.16, drawdown 0.9% | +13.6%, Sharpe 1.16, drawdown 0.9% |

## Polymarket Buy-NO
The lab's script reproduces its own file exactly. The number does not survive real data for the large markets.

**The fault.** For markets that ended above $300,000 the lab had no trades. It gave them "$1,000,000 traded, 99 trades" on every Thursday.
The final total was not known then. These were 273 of the 619 bets. I downloaded the trades for 1,791 of the 2,009 such markets, including all
449 that touch the chosen price band and horizon. On the chosen kind of row, 15.5% had under $5,000 traded and 3.4% had fewer than 3 trades.

| Version, 1.5% stake, lab's cost method | 2025 | 2026 | A year | Sharpe | t |
|---|---|---|---|---|---|
| Lab as claimed | +23.9 | +21.9 | +23.3% | 1.20 | 2.5 |
| **Large markets repaired, yearly choice redone** | -17.5 | -6.2 | **-12.2%** | -0.98 | -2.0 |
| Repaired, the lab's two cells kept by hand | +19.1 | +12.9 | +16.2% | 0.88 | 1.9 |
| The same cells in my own code | +23.2 | -3.0 | +9.4% | 0.55 | 1.6 |
| Large markets left out, choice redone | +0.2 | -8.2 | -4.1% | -1.28 | -1.9 |
| Repaired, filled at the next real NO taker price, choice redone | +7.0 | +16.6 | +11.9% | 0.70 | 1.8 |

- **The yearly choice is a coin toss.** Repairing only the dollars, only the trade count, or only the last price each moves the 2025 pick to another
  cell, and each gives -1% to -3% a year. After the full repair the ten best cells made -15.9% to +15.4% a year, middle -4%.
- Keeping the lab's cells is not a rolling proof: with clean data the procedure would not have picked them.
- **The stake is misreported.** The code stakes 1.5% of equity an event, not 2.5%. At 2.5% the lab's own bets give +38% with a 21.7% drawdown.
- **Edges matter too much.** My code first took YES at exactly 50 cents and bets the lab's table drops because the market closed before the next
  stored price. The first group is 14 bets losing 35% each, the second 11 bets losing 27% each. The second filter uses later information.
- The most favourable honest reading is the last row: +11.9%, falling to +4.7% at 1 cent worse and -1.4% at 2 cents worse.

**Checked and fine:** stored prices are stamped at the time they refer to, so no peeking. Scheduled end dates were not moved to the closing date
(1.4% of early-closed markets). The fee table matches live markets today. Losing markets are in the sample.
**Not checked:** order books before 2026-12-22, legal access, value of open bets before payout, 218 markets above $5M outside the chosen cells
(leaving out markets above $5M that have no trades gives -7.9%).

## HLP vault
- Rebuilt from the raw account and profit history with money flows placed mid-step. The lab's file matches the raw data and its method is the stricter one.
- It is not market exposure: correlation with Bitcoin is -0.25.
- **Two fortnights carry it:** October 2025 (+8.0%, not named in the lab's summary) and February 2026 (+6.3%). Without them it earned 5.1% a year;
  without three, 4.2%. The middle fortnight is worth 4.4% a year. The last six months made +2.9%.
- The 0.9% drawdown is a two-week figure. The last month alone fell 0.66% at 15-hour steps, so real falls are larger. How much larger is not checked.
- One vault, picked after it survived, with no choice to test. Treat it as a cash-like holding with exchange risk, expecting about 4 to 6% plus rare jumps.

## Files
`rv_build.py`, `rv_sim.py` (my rebuild, written first), `rv_dl_big.py` (large-market trades), `rv_fix.py`, `rv_which.py`, `rv_recon.py`, `rv_gap.py`, `rv_dup.py` (HLP file).
`rv_fix.py`, `rv_which.py` and `rv_gap.py` take the path of a copy of the lab's scripts with its `data` folder linked in.
`returns_polymarket_no_fixed.csv` is the corrected claim (-12.2%). `returns_polymarket_no_fixedcells.csv` is my code on the lab's cells (+9.4%).
