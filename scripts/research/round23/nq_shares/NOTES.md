# nq_shares notes
- 07:25 LSE counts a 5-minute download at its 1-minute rows (QQQ 5m 2017-24 cost 1.66 million of yesterday's allowance). After 08:00: SPY 1m and QQQ 1m.
- yahoo.py / yahoo_etf.py / abroad.py: night half abroad, hourly bars 2024-26, 20 index funds on their home exchanges. DEAD: the nights after late selling beat the others in 10 of 20 markets, equal mix net Sharpe -0.15;
  DAX 0.26, Nikkei -0.07, Hong Kong -1.36 (there the nights after late BUYING pay, t 3.1). The same coarse form still gives QQQ 1.09, SPY 0.98. It is an American effect. (data/abroad.txt)
- cmp_nq.py: round 22's frozen pieces on QQQ shares match the future at a daily correlation of 0.96 to 0.99 (2017-24).
- book.py: whole shares, order by order. QQQ alone, no commission: 2,000 dollars works as well as a million. IBKR's 35 cents an order ruins it below about 50,000: 16 orders a day.
- The 25,000 dollar day-trader rule ended on 4 June 2026 (FINRA Regulatory Notice 26-10); brokers may take until 20 October 2027 to change. Then a margin account needs 2,000.
- Yahoo states a delay of 0 to 15 minutes for the funds ("Nasdaq Real Time Price") and 10 for NQ and ES futures.
- port.py (round 22's portfolio simulator, its six books reproduced: 13.2 / 18.0 / 19.8% planned): **the day half ON TOP of the US books adds 3.6 to 4.0 points of planned growth at 1x and 7 at 2x.** It is flat every night, so it needs only
  the unused day-time margin of the US account, no money of its own. First run with round 22's contract returns; the share version and its real costs come next. Weak spot: the day half made 0.3% in 2026.
- theta.py: skipping changes under 20% of the account cuts orders from 16 to 5 a day; IBKR at 10,000 dollars then works (QQQ alone, 2020-24: Sharpe 1.54 -> 1.91). Alpaca (no fee) seems not to open live accounts for Indonesia (forum post), so IBKR is the base case.
- Binance lists QQQUSDT and SPYUSDT perpetuals since 6 April 2026: free, no key, no delay, 1-minute bars. To test as the signal source.
- 08:25 QQQ and SPY 1-minute bars in (LSE). Pieces on the funds match the futures 0.91 to 0.99 a day. Chain on the funds 2020 to 24 Dec 2026, no lots: 30.1% a year, Sharpe 2.52, worst fall -8.7% (2023-26: 22.8%, 2.29); day half 14.8 / 2.03 / -4.2, night half 13.3 / 1.50 / -11.5.
- Better than the contracts because one cent on SPY is a quarter of a MES tick, and a cash position pays no carry (it gives up bill interest).
- late.py result: day half 15 minutes late Sharpe 2.06 against 2.12. The quarter of the Sharpe that round 22 lost to delay was the night half entering late: in shares it goes through the closing auction (decide 15:45) and the opening auction.
- Decision on Binance's QQQ perpetual: day positions correlate 0.986 with those from the fund, days 0.987, -0.6 bp a day (t -1.1), 168 days. The night votes at 16:00 sharp are fragile (81% equal), so the night is moved to a 15:45 decision.
- spread.py: Roll spread from printed trades, December 2026: QQQ 1.0 to 2.5 cents, SPY 0.7 to 1.5, so half a spread is 0.4 to 1.2 cents; I charge 1 cent a side.
- small.py (IBKR tiered fees, today's prices): everything netted into ONE fund, QQQ (SPY's signals at 0.8), and only changes of 25% of the account or more: 3 to 4 orders a day. Day half at 5,000 / 13,500 / 25,000 / 100,000 dollars:
  Sharpe 1.25-1.71 / 1.79 / 1.89 / 1.99. QQQM is worse than QQQ (more shares, more cents). The opening-range piece never reaches 25% and is dropped.
- signal_source.py had a bug (the perpetual trades on weekends, so Mondays were skipped); fixed.
- NEXT: claim.py (final rule, all tables), then port.py with these returns and the margin room.
- 08:41 claim.py (final rule: one fund QQQ, 25% steps, night decided 15:45, IBKR fees): 25,000 dollars 23.5% a year, Sharpe 2.07, worst fall -8.3% (2023-26 17.9%, 1.77); 2x costs 20.8 / 1.86; 5,000 dollars 18.3 / 1.60; 2,500 fails (0.69). Day half 12.3 / 1.82 / -4.0; night 9.9 / 1.19 / -11.9.
  Luck: day path 0 of 2,000 twins as good (also 2023-26); night 2 of 2,000 on all years but 226 of 2,000 in 2023-26, where always long at night made 1.26 against 1.39. The night half is mostly "be long at night".
- 08:46 port2.py: day half ON TOP of the US books at 1x (cut to the margin room at 30%): planned 13.2 -> 15.6, 18.0 -> 20.4, 19.8 -> 22.0% a year, bad-case fall 24.6 -> 23.0, 34.4 -> 32.1, 38.1 -> 36.0; +3.2 to 3.6 points at the same fall. The whole book with money of its own adds only 0.8 to 1.5.
- signal_source.py (fixed): decided on Binance's perpetual, 168 days: day positions correlate 0.986, days 0.98, night 0.996; it costs 1.4 bp a day (t -1.6, so perhaps nothing). Its quote is under a second old for QQQ, spread 0.15 bp.
- proof.py: 40 of 40 truncation checks clean for day and night.
- port2.py at 100,000 dollars of US money: +3.4 to 3.7 points at the same fall for 1x on top. At 13,500: +3.2 to 3.6.
- NOW: extra.py, frozen pieces on SMH and GLD 2020-26 (never read before). Then report.md.
- 08:55 extra.py: day band on SMH (fresh) net Sharpe 1.06, both halves; GLD -0.14. chips.py: SMH as a third market adds nothing (t 0.3).
- DONE 09:05: report.md, trials.csv (713), two returns files. Left: measure LSE's and Yahoo's live delay on Monday 28 December; ask IBKR about the 25,000 rule and house margin.
