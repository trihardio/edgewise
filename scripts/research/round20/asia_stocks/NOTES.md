# asia_stocks notes (update as you go)
Data (all free, all with dead companies):
- Korea: `dl_marcap.py` -> data/marcap/<year>.parquet, every KRX stock each day since 1995 with market cap (public mirror github.com/Horororong/quant-marcap-runner). 2024-2026 done by attempt 2; attempt 3 (15:15) fetches back to 2003.
- Japan + Taiwan: `dl_mix.py 2012 jp:4 tw:1 rev:1` -> data/jp/<month>.parquet (mujinzou.com), data/tw/pair_<month>.parquet (TWSE, two sessions a month), data/tw/rev_* (monthly sales, MOPS). Resumes.
- Vietnam: `dl_vn.py` (cafef.vn, one 49 MB file). Singapore: links.sgx.com/1.0.0/securities-historical/<id>/SESprice.dat, one small file a day since 2001 with bid and ask (id 1000 = 2009-04-01, 2000 = 2005-04, 3000 = 2001-04, 4000 = 2013-08, 7000 = 2025-07, 7300 = 2026-09).
- `dl_kr.py` (Naver, foreign ownership %) is slow, 270 KB a stock; only for a subset.
- No use: asxhistoricaldata.com (bot wall), HKEX day files (only about a year kept), NSE India files work but a retail account from Indonesia cannot trade there.
Access from Indonesia: IBKR has Japan, Hong Kong, Singapore, Australia, Korea (May 2026, 1,800+ names), Taiwan (2023, TPEx Nov 2025), Malaysia (Aug 2024).
Korea sell tax 0.20% from 2026 (0.15% in 2025).

Pipeline: build_<mkt>.py -> data/panel/<mkt> ; feat2.py -> weekly facts ; learn.py -> yearly refitted score ; books.py -> books, rolling choice, random picks.
No trials.csv existed when attempt 3 started. Attempt 2 had looked at ev1, ev2 (event studies on 2024-2026 Korea, about 14 event families); counted by hand as 14.

Attempt 2's early look (Korea 2024-26 only): limit-up closes lose 5% in 5 days and 16% in 60 (n 1507); ex-rights stocks lose; a 15%+ fall in a day bounces 2.3% in 5 days, but not better than the market.

## Attempt 4 (22:30, 23 Dec)
- All downloads of attempt 3 finished (Japan 2012-2026, Taiwan TWSE 2012-2026, Korea 2003-2026, Vietnam, monthly sales of both Taiwan boards).
- Vietnam score book: rolling 14.8% a year, Sharpe 0.89, fall 42%, list 6.7% (corr 0.83). Hard for a foreigner to open. Weak lead.
- Korean SPAC floor: see data/kr1.txt.
- **Taiwan monthly sales = best lead.** tw1.txt: rolling 31.8% a year, Sharpe 1.30, fall 27%, against 15.4% for the whole list (2019-2026), nearly every version ahead.
  Next: fresh years 2005-2011, the second board (TPEx) as a fresh venue, dividend tax 21%, lots, random picks, a hedge.
- build_jp.py rerun on 2012-2026 (done). Next: feat2 + learn + books for jp and kr.
- Sales pages (MOPS) are printed today: they leave out companies that have since died (dead names have sales for only 5% of their months). Value revisions are small: 21 of 864 for Dec 2021 against a 12 Jan 2022 web archive copy. The size of the flattering must be measured (dead names given random scores).
- tw1.txt rerun with sales from 2012: rolling 2015-2026 28.3% a year, Sharpe 1.19, fall 27%, list 11.1%. IBKR takes Taiwan odd lots; commission 0.03-0.08%.
- tw_rev.py now charges 21% on dividends and takes `otc`. dl_ext.py (running 22:35) gets TPEx 2012-2026 and TWSE 2004-2011: the fresh proof.
- Korea score book (2008-2026, dead in): rolling 5.4%, list -2.2%, fall 57%: rank correlation 0.13 every year, but it is the losers that are predictable, and they cannot be shorted. DEAD as long only.
- Japan score book (2015-2026): rolling 3.7% against list 5.8%. DEAD.
- Korean SPAC floor: 2.5-3.5% a year, fall 5-10%: about cash. DEAD.
- Korean preferred/common switch: adds -0.2 to -9% a year. DEAD (kr_pref.py). Big names only, Korea top 200 and Japan top 300: no fact above 1% a month (big.py). DEAD.
- Event battery (ev3.py): Korea, buying after an 8%+ jump, a limit-up, or a return from a halt loses 3-13% in 60 days in all three periods; new listings lose. Japan: nothing above 1% net after 2018.
- tw2.py = the fixed Taiwan books on arrays with random picks, 2x cost, dead names scored at random. Run on sii 2004-2011, sii 2012-2026, otc 2012-2026 when dl_ext is done.
- Asian index calendar (idxcal.py, 10 indices, 9 windows): rolling chain 2.2% a year. DEAD.
- tw2 sii 2012-2026 after 21% dividend tax: mix_20_4 29.1% (2x cost 22.3%), sue_40_2 21.9%; 100 random books with the same turnover: best 10.6%. Dead names scored at random: mix_20_4 falls to 26-28%, sue_40_2 to 20-21%.
- dl_flow.py: foreign and local fund net buying (monthly and weekly reports), 2012-2026, to add to the sales score.
- (22:57) Survivor bias (surv.py): buying last year's worst tenth on today's lists flatters Korea by 20 points a year, Vietnam 2, Japan 1; the plain list by 5.7 / 1.2 / 0.3.
- **Taiwan fresh years 2004-2011 passed** (never seen before the rule was fixed): mix_20_4 17.8% a year against 3.4% for the list, 0 of 100 random books beat it.
- tw4.py chain 2007-2026, dead names scored at random, 21% dividend tax, limit-up opens refused: 23-25% a year, Sharpe 0.94, fall 53% (2008), list 7.9%, t of the monthly gap 4.4, 17 of 20 years ahead, 2x costs 16%. Only above the 200-day line: 21.5%, Sharpe 1.0, fall 26%.
  Next: TPEx board (tw_rev.py otc, tw2.py otc 2012 2026, tw4.py otc 2012 2015), flows (tw3.py), daily marks from Yahoo, lots on a small account, report.
- TPEx board 2012-2026 (never used to choose anything): mix_20_4 35.1% (33% with dead names at random), list 10.8%, best of 100 random books 11.3%. Chain 2015-2026 26.8%, 2x costs 20.1%, 11 of 12 years ahead.
- Both boards pooled (tw4.py both): chain 2007-2026 26.2%, Sharpe 0.93, fall 53%, 2x costs 17.6%, without 2009 22.3%, t of the monthly gap 4.1; above the 200-day line only 23.3%, Sharpe 1.01, fall 28%.
- Flows (tw3.py): foreign and local-fund buying alone predict nothing (t under 2); added to the mix the chain does not improve. Not used.
- Vietnam random picks: -9% a year against 10-18% for the score, so the score is real, but a foreigner needs a local account.
- IBKR: 0.03-0.08% commission + 0.02% execution, 0.3% sell tax, TPEx open to Indonesians since Nov 2025, no margin, odd lots on TWSE; the per-order minimum is not found (their site refuses scripts).
- Now: tw_daily.py fetch (Yahoo path shapes), then mark, same.py, small-account test, report.
- tw_big.py: the 326 biggest position months of the main-board books agree with Yahoo's adjusted prices within 5% but for one. Data are sound.
- tw_daily.py rewritten: `fetch <board> <y0> <c0>` then `mark <board> <y0> <c0> <name>` writes returns_<name>.csv for the chain. dl_is.py fetches quarterly income statements (2013 on) to test earnings facts beside the sales facts.
- Vietnam checked (vn_check.py): chain 14.8% but 7.1% without 2021, 3.6% on stocks trading 20bn dong a day, no broker access. DEAD for him.
- returns_tw_sales_main.csv and _200d.csv written (chain 2007-2026, daily): 22.2%, Sharpe 0.92, daily fall 61% (2008); with the 200-day line 19.1%, fall 31%. same.py: closest round 19 book 0.17 daily, 0.33 weekly.
- Still to do when dl_is and Yahoo for TPEx finish: tw6.py sii / otc (earnings facts), tw_daily.py mark otc 2012 2015 tw_sales_tpex, tw_big.py again, same.py, report.md.
- Quarterly earnings facts (tw6.py, both boards): earnings surprise t 2.3 and 0.8, margins under 1; no version beats the plain mix in the yearly choice. Not used. The final rule stays: mix = average rank of sue, rec, acc1, yoy, ep, mom6.
- Korea, quiet stock at its first year high in 60 days (quiet.py): trades +1 to +7% in 60 days in all three periods, book chain 5.6% a year, fall 56%. DEAD.
- Korean day returns above 200% (55) are share consolidations read as gains (kr_jump.py); they flatter the Korean books, all dead anyway.
- **Lab finished.** report.md is the result: Taiwan main board WIN, TPEx MOONSHOT (same bet, 0.78). Trials logged 810.
