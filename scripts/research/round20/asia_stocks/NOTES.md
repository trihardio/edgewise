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
