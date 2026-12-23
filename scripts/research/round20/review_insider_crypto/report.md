# Review of insider_crypto (24 December 2026)

Both rules were rebuilt from the claim text and raw data with own code before the lab's code was opened. The lab's folder was not changed.

| Claim | Verdict | Lab, rolling | Rebuilt, rolling |
|---|---|---|---|
| Big Money Lean | HOLDS | +51.8% a year, Sharpe 1.83, worst fall 23.6% | +52.7%, 1.84, 20.8% |
| Team & Fund Exit | WEAKER, and only with a stop | +26.0%, 1.47, 16.4% | as written: account wiped out in April 2026. With a 50% stop: +28.5%, 1.42, 18.1%, but 2026 -9.3% |

## Big Money Lean
- Rebuilt chain: 2024 H2 -3.9, 2025 +60.7, 2026 +84.9. Without 2026 +33.5% a year. 2x costs +39.2%. All 20 picks follow at every choice. October to 22 December 2026 -7.5%, December +2.5%.
- Average of all 243, one account: +48.2%, Sharpe 1.85, worst fall 17.1% (lab +45.1, 1.83, 17.1). 243 of 243 above zero. The lab cuts a day's gain at 300%, I do not:
  that explains the two largest single-day gaps I traced (AIA 6 November 2025, EVAA 29 November 2026; both moves are real on Binance, funding included). Daily correlation of the two chains 0.93.
- Clock: Gate's daily value stamped D equals its hourly value stamped 23:00 of D (LAB, two days). Binance's live value stamped 00:00 of D+1 equals the archive's last value of D (2 coins, 3 days).
  Fill at 00, 04, 08, 12 UTC: +48.6, +48.2, +44.9, +41.8. A day late +40.9, two days +33.0. The return fades smoothly, so no sign of future data.
- Members come from the month before. Raw 1-hour bars and the round 19 panel agree. Coins that died are in. Held coin-days without funding on file: 0.5%, carrying 0.3% of profit.
- Luck: the same weights given to other members of the month, 0 of 500 as good; only among coins of the same wildness, 0 of 500 (that null earns +7% a year before costs).
- Costs: charged on drifted weights +46.5%. If a side costs 3% of the coin's daily swing (0.27% on average) +39.7%; at 5% (0.43% on average) +31.1%.
- Where the money is: November 2023 to September 2025 +12.5% a year (weekly t 1.05); from October 2025 +127.6% (t 3.1). Coins under a year old +43.5%, older ones +2.1%.
  Without the 10 best coins +8.9%, without the 20 best -5.1%, without the 10 best and 10 worst +20.8%. The best 20 coin-days are 52% of the profit.
- Binance and Gate were picked as the final pair after three venues had been seen; the lab's three-venue chain gave +46.4%, Sharpe 1.79.
- Expect 10 to 30% a year in a normal market, more only when young coins pump.

## Team & Fund Exit
- The lab's numbers reproduce exactly from its events and simulator (+26.0, 1.47, 16.4; plain 7-day form +22.7).
- **Fault 1, a missed trade.** `zh.py` does not read `#Bitget` as an exchange because of the `#`. That hides the ai_9684xtpa post 3812 of 10 April 2026 02:38 UTC
  (project-linked wallets sent 18.58M RAVE to Bitget), which the written rule takes. RAVE went from 1.01 at the fill to 17.9 seven days later and 25.4 on day 8. The trade loses 2,207% (1,670% on the price, 541% in funding the short pays, the rest hedge and costs): 220% of the account at the 10% size.
- **Fault 2, the account.** The simulator holds the short at 10% of the account every 4 hours, free of charge. A real short grows as it loses. With only the `#` fix the lab's own simulator falls
  to +11.6% a year, Sharpe 0.62, worst fall 38%, 2026 -33.5%. An account that holds the coins it sold is wiped out.
- **Repair.** `#` fix, coins held as sold, short and hedge closed at the next 4-hour open after the coin is 50% above entry: 2024 +34.6, 2025 +72.7, 2026 -9.3. Without 2025 +10.6% a year. 2x costs +25.1%. Weekly t 2.6.
  The stop was chosen after seeing RAVE: a 30% stop gives +15.7%, a 100% stop +44.6%. December 2026 -4.7%.
- Simple form (team posts, BTC and ETH hedge, half 7 and half 14 days) with the 50% stop: +32.5%, Sharpe 1.49, worst fall 22.3%, 2026 -6.3%, 2x costs +27.9%, a day late +22.5%.
- The signal is real. My own word lists (745 team events, 442 shared with the lab's 556) give the simple form +32.5%, Sharpe 1.38, with the stop, but 2026 -14.7%.
  Luck, simple form with stop: moved dates 0 of 60 as good, look-alike coins 0 of 60, other sell posts 1 of 60.
- Coins that rise over 500% in a week: 5 in 2025 and 4 in 2026 out of about 21,000 coin-weeks each year (weeks sampled without overlap). The next one will come; never run this without a stop order resting on the exchange.

## For wiring
- Gate stamps a day with its start, Binance's live ratio with its end. Mixing them up is a day late or a day early; a day early shows a false +151% a year.
- Strip `#` before reading exchange names. Test it on post 3812.

## Not checked
OKX alone, the momentum and funding clean-up, whether Gate corrects old values, real fill prices in pumped coins, posts deleted from the channels, BlockBeats after November 2024.

Files: `r1_panel.py` to `r10_labsim.py`; corrected daily returns `returns_team_fund_exit_corrected.csv` (rolling) and `returns_team_fund_exit_simple_corrected.csv`; rebuilt `returns_big_money_lean_rebuilt.csv` and `returns_big_money_lean_average_rebuilt.csv` (each of the 243 pays its own costs, +44.8% a year; netted in one account it is +48.2%).
