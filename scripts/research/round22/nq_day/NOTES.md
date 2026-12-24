# nq_day notes
- Data: LSE 1m NQ/ES to 11 Dec 2026 on disk; fresh 14-22 Dec in data/sealed (7 sessions, open last). RTY, DOW 5m 2017-2026 fetched: markets no round read, kept shut until the rules are frozen.
- Design years 2017-2022. 2023-26 was read by round 16 for the plain rule only; open it once for the frozen ensemble.
- lib.py grid + costs (one tick + $0.62 a side, micro contract), nb.py vectorised noise band: correlation 0.976 with round 16's trades.
- x1: the 10:00/10:30 clock was the best of six offsets: NQ net Sharpe 0.99 against 0.70 on average. VWAP exit beats band+VWAP. ES earns about nothing after micro costs.
- x2: weak after a big fall (NQ -3, ES -9 bp a day), weak on quiet days, FOMC days lose (48).
- x4: overnight long after a selling last hour: NQ +4.1 bp net a night, Sharpe 1.05; after late buying -1.8. ORB with body filter NQ 0.90.
- ml.py: one ridge on 25 intraday facts, trained on earlier years: NQ net 0.44, ES -0.27, information coefficient 0.017. Worse than the plain band rule: dropped.
- x5/x6: skipping the day after a fall of more than 1 noise unit lifts NQ 1.00 -> 1.56 and ES 0.24 -> 0.99 (0 of 2,000 random drops of the same size did as well). After a fall > 2 units the rule loses 14 bp a day on both, 25 bp when the next open gaps down again.
- x7: overnight long, votes of 4 windows of late selling: NQ 1.00, ES 0.84. Fade of the band rule after z<-1.5 and gap down: NQ 0.94, ES 1.39 on ~90 days.
- x8: any take profit (1.5 to 3 noise units) destroys the band rule (1.56 -> 0.40..0.85): it must earn from big days. Noise window 5 to 60 days and first check do not matter. NQ/ES ratio: gross 0.8, net negative (two legs of cost).

## FROZEN 2026-12-24 before 2023-26 or RTY/DOW were opened (system.py)
Pieces per market, nothing picked inside a piece, all versions averaged:
1. band: 24 versions (6 start minutes x widths .5 .75 1 1.25), exit at the session VWAP, checks every 30 minutes, entries to 15:30, flat 16:00.
   z = yesterday's 16:00-to-16:00 move / 14-day mean |close/open-1|. Size 1 if z > -1, half if -1.5 < z <= -1, none below.
2. fade: the opposite of the band path when z < -1.5 and today opened below yesterday's close.
3. night: long 16:00 to 09:30, size = share of the last 15, 30, 60, 120 minutes that closed down.
4. orb: first 5-minute bar with body >= 25% of its range, stop at its other end, out 16:00.
Procedure each January from 2020: weight of a piece = max(0, past mean) / past variance over all earlier years, day pieces scaled to 1x together, night pieces to 1x.
Expected if the design is honest: 2023-26 Sharpe about half of 2017-22 (band NQ 1.56 there, night NQ 1.00).
## OPENED once, 2023-26 and fresh markets (net Sharpe)
- NQ plain band .74, with the calm-yesterday size 1.48; ES .11 -> .78; RTY -.61 -> -.19; DOW -.20 -> .04. The day filter helps in all four, but the band itself earns nothing on RTY and DOW.
- Fade after a fall: NQ .69, ES .39, RTY .36, DOW .43 (hit 67-74%, few days). Night after late selling: NQ 1.33, ES .92 (2023-26), RTY 1.08, DOW .65 (all years).
- ORB: NQ .56, ES -1.05, RTY and DOW negative: weak.
- Repair after opening: contract-change weeks no longer lose their real weekend gaps (roll.py takes out only the carry), nights across a half session dropped. NQ+ES chain 2020-26 moved from 25.8% a year, Sharpe 2.21 to 25.6%, 2.20; 2023-26 1.81 -> 1.87.
- luck.py, frozen pieces on 2023-26: skip rule 0 of 1,000 random skips as good (NQ .70 -> 1.43, ES .12 -> .86); band against other days' paths 0.000 NQ, .009 ES; night against random nights .014 NQ, .045 ES, always-long nights .80 and .57. Orders five minutes later change nothing.
- book.py: whole MNQ and MES contracts on $100,000 at 1x: 24.6% a year, Sharpe 2.14, worst fall -10.5% (2020-26); truncation proof 60 of 60. fresh.py: 14-22 Dec +4.6% in 7 sessions (one position-heavy week, proves little); contract change checked against RTY and DOW.
- Sameness: highest correlation with 216 book files 0.35 (discount snapback). Returns: returns_nasdaq_day_book.csv.
- Left: sens.py (settings around the frozen ones, sizing by the procedure, pieces left out), report.md.
- DONE 24 Dec: report.md written. late.py: 15 minutes late Sharpe 1.64. sens.py: no setting stands alone; "only z<-2" loses on both markets in both periods.
