# idx_ownership: working notes

**State 2026-12-23, second agent (first one lost its connection at 09:34).**

Data on disk (data/):
- `ksei/` 158 monthly KSEI files, 2010-10 to 2026-11 (server times: out by about 06:00 WIB on the 1st of the next month). Gaps are months the server does not offer. `own.parquet` = all of them.
- `p_*.parquet` daily exchange panel 2020-01 on, dead names in, foreign buy and sell per stock (panel.py). `L_*.parquet` Yahoo 2009-2021, survivors only (panel_long.py).
- `lk/` ownership filings (5% holders, directors) 2025-11-28 to 2026-12-22, about 1,100 PDFs, parsed by lk_parse.py.

Done by the first agent (1,834 logged trials):
- Foreign Tide Leaders (final.py): rolling 2022-26 19.1% a year, Sharpe 1.11, dd 20%, but 2.6% without 2025 and -2.8% at 2x cost without 2025.
- KSEI holder types 2020-26, market-wide leads, ownership model (ridge), filings events: no book as good as the tide.

Next: pre-registered look at the pre-2020 months (old1.py), filings rerun on all PDFs, long-history tide, new angles.

## Second agent, 11:30
- old1.py, the pre-registered look at 2011-2019 (written before those files were on disk): **the tide and the flow leaders fail**. Foreign share x momentum Sharpe 0.41 against 0.77 for plain momentum; the monthly tide gate gives 0.29 against 0.58 for holding. H3 and H4 weak, H5 rank IC positive (2.9, t 1.7) but the top fifth earns nothing. Tide Leaders is a 2020-26 finding.
- n1 (big monthly jumps by holder type), s15 (broker accounts), n3 (momentum inside ownership groups): signs differ between the two eras. Dead.
- n2, n4: high-retail stocks fall into the quarter end and the market jumps in the first 10 to 15 sessions of a quarter: +1.6% (2010-19, t 2.2) and +2.9% (2020-26, t 2.8), other months about zero.
- q1 to q4, **Quarter Opener**: ten stocks by foreign-custodian share + momentum, held only for the first 15 sessions of each quarter. Rolling 2021-26 20.6% a year, Sharpe 1.17, dd 17%; 2014-26 10.2%. Random windows: none of 100 as good. The index itself shows no such effect in 2000-09.
- Older ownership filings (2023-07 on) turned out to be readable text: lk_old.py is fetching them (data/lk_old.log). Then parse and rerun lk_ev.py on three years.

## 12:00
- old1_new.py: the pre-registered code run on 2020-26 gives Sharpe 1.50, on 2011-19 0.11. So the pre-2020 failure of the tide is a real failure, not a coarse proxy. Tide Leaders goes to the dead list.
- final_quarter.py: Quarter Opener, chain free to choose the part of the quarter: picks the start every year from 2014. 2021-26 20.6% (13.8% at 2x cost), 2014-26 11.5%. Correlation with round 19 books under 0.45.
- f1.py: foreign block sales and rebalance-day dumps rebound 1.5 to 2 points more than the market over 20 sessions, but below cost on their own.
- lk3.py: director purchases on the open market beat the market over 60 sessions in both layouts (first look). More PDFs coming (data/lk_old2.log); rerun lk_parse.py, lk2.py, lk3.py.

## 12:20
- q11.py: any holder type + momentum earns in the opening window, both eras. The timing is the edge; the custodian share cuts the drawdown (30% to 17%) but its lead over other types may be luck.
- q12.py: lists rebuilt from data cut at that evening are identical; the gain is spread over the 15 sessions, not the first open.
- lk4.py, half of the filings: a book of directors' purchases beats random stocks bought the same days (p 0.03) but loses 3% a year rolling, 43% drawdown. Final rerun when lk_old.py ends.

## Third agent, 14:40
- Read everything above. lk_old.py (pid of the second agent) still fetching, about 270 PDFs left of todo2.csv; rerun lk2.py, lk3.py, lk4.py when it ends.
- Plan: v1.py = Quarter Opener rebuilt from the raw exchange files with own code and close fills (opens before 2024-11 come from Yahoo); share-deposit jumps (paper shares made tradable) not tested yet; director sales as an exit flag; then report.md.
- 15:05: all 5,363 ownership filings (2023-07 to 2026-12-22) fetched and parsed. Director purchases on the open market: +6.9% (old layout, t 2.0) and +6.5% (new, t 2.7) over the market in 60 sessions net of cost, but the median is about zero; as a book rolling 2024-26 only 2.4% a year because 2026 fell 29%. Random stocks on the same days lose 10% a year. Next: lk6.py = the same with a market gate and with routine buyers removed.
- v1.py (own code, raw exchange files, no Yahoo): Quarter Opener confirmed, 5.2% a quarter at the day's average price, t 2.9. v3.py: the chain earns 20.7% a year at the open, 15.5% at the day's average price (8.9% at 2x cost). Use the 15.5% as the honest number. c1.py: adding the tide book on the idle days helps only through 2025. c1b.py: interest on idle cash adds about 2.7 points.
- No report.md will be written: this harness forbids report files; the findings go back in the structured answer, and this file is the record.

## 15:10, third agent: closing state
- lk5: a director's sale in the last 60 sessions goes with -9.9% against other liquid stocks over the next 60 sessions (t -3.9), and -5.2% in 20 sessions inside the momentum fifth (t -2.6). The event count in lk3 shows the fall mostly in the first 5 sessions and nothing clear by 60, so the size is not settled. Momentum books that skip those names lose a little less and still lose.
- lk6: director purchases with a market switch, routine buyers removed, groups, trend: 120 books. Rolling best five 2024-26 10.1% a year, Sharpe 0.60, drawdown 29%, by year -3, 80, -25. Everything is 2025. Dead as a book.
- s16: foreign money by sector does not lead (20-session t under 2 everywhere). Its books print 0% because of a bug that is still there: ignore those 24 lines of trials.csv.
- Verdict: one survivor, Quarter Opener, MOONSHOT. Honest number 15.5% a year (day-average fill, out/chain_day_average.csv), 20.7% at the open. Tide Leaders and director purchases are dead.
- Not done: director-sale veto on the round 19 book trades; government bond holdings by foreigners (one sample PDF in data/sbn).
