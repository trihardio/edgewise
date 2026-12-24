# reachable_asia notes (swarm run)
- 24 Dec: sources checked.
  - Singapore: links.sgx.com/1.0.0/securities-historical/<id>/SESprice.dat, all listed names each day, closing bid and ask, 2001-2026. robots: none (404). `dl_sg.py`.
  - Australia: asxhistoricaldata.asx20list.com/data/*.zip (robots only bars ia_archiver), as-traded daily bars 1997 to 17 July 2020, dead names in. `dl_au.py`. ASIC short positions from June 2010 give shares on issue and percent sold short.
  - Hong Kong: the full Webb-site database (dead names, dealings, buybacks, CC-BY) is on Google Drive, but Google's robots.txt closes the folder listing and the download host to scripts.
    I made one listing request before reading that part; no file fetched. **Rassam can download it by hand**: drive.google.com/drive/folders/13mzAvvufXC3QmH8OvMVx2juUi7qdnVLL
  - Malaysia: bursamalaysia.com has a bot wall. Not used.
- 07:35 AU panel built: 1997-01 to 2020-07, 5,346 codes, 3,279 gone (608 quietly = likely cash bids). `build_au.py`, `panel.py` (splits = big gap at normal money traded), `feat.py` (facts by era), `book.py` (simulator).
  First look, 20-day steps, A$200k a day+: momentum/near-high/up-day share good, volatility and big-day losers bad, dilution (issue) and short interest bad.
- 08:05 SG panel built: 2000-10 to 2026-12, 1,700 ordinary names, 1,226 gone, median spread of liquid names 0.8% (from the file's own bid and ask). Buy at the next closing ask, sell at the closing bid.
- AU score book (learn.py au 20 2003, before the split fix): chain -0.8% a year price only, best fixed version 5.6% against 2.5% for the list. Weak: 0.9% round trip eats it.
- 08:10 **SG lead** (learn.py sg 20 2005): ridge score on ranked facts, 20-40 names, every 20 days, buy at next closing ask, sell at closing bid + 0.12%: 10-12% a year, Sharpe 1.3-1.5, fall 18-24% when gated by the
  list's own 200-day line; ungated 9.5%, Sharpe 0.9, fall 57%; list about 0%. Yearly choice 2008-2026: 4.9%, Sharpe 0.66 (it had no reason to pick the gate before 2008). Being attacked in sg_deep.py.
- 08:35 SG with 1998-2000 added (code reuse fixed): 36 versions, yearly choice from 2003: **12.9% a year, Sharpe 1.65, fall 19%**, list 3.7%. The choice takes the gate every year. Base version 9.3%; double costs 7.8%; price only 6.6%;
  40 random books with the same gate 2.3% (best 4.4%); every ended name to zero 5.2%. Next: date offsets in tranches, dividend proxy against Yahoo, weekly/monthly Sharpe (stale prices), AU the same way, HK buybacks (59k reports parsed by xls.py).
- 08:52 SG as tranches (pool2.py sg, 24 versions, every start day averaged): chain 2003-2026 names over S$100k a day **9.3%, Sharpe 1.19 (monthly 1.10), fall 28%, 7.8% at double cost**; all names 8.4%, fall 49% (chose no gate in 2008);
  busiest names 8.0%. So 12.9% above was partly the luck of the rebalance day. Use the tranche numbers.
- 09:05 HK buybacks (hk_ev.py, 46,391 reports with prices, 1,048 companies, 101 without a Yahoo price): DEAD. First buyback in 90 days +0.7% in 20 days, -0.4% in 60. Heavy buyers (over 25% of a day's trading) LAG by 1.2% in 20 days (t -4.1). Possible veto.
  Next: panel hk = companies that had already reported a buyback by that day (a list known at the time), same score method as SG = fresh market. Then sg_checks.py, AU pool.
- 09:08 sg_checks.py on "40 days, S$100k a day, ret, gate", 4 tranches, 20 names, 2003-2026: 10.7%, Sharpe 1.31, fall 27%; one or three more days of delay the same; ended names to zero 7.2%; price only 7.8%; only names alive today 10.3% (so
  missing dead names would NOT have flattered this kind of book); 10 names 10.7%, 40 names 9.1%. Orders 0.3% of a day's trading. STI fund with dividends 2009+: 8.5%, Sharpe 0.66 against the book's 8.9%, Sharpe 1.16: same money, less risk.
  OPEN: ex-day-gap dividend proxy 3.0% a year against Yahoo 5.0%, correlation -0.03 over 64 names: must be explained.
- 09:15 Dividend proxy checked (divchk.py): 1,655 ex-days, true dividend 1.86% of price, proxy books 1.49%, correlation 0.66. It understates; fine.
- AU score book as tranches (pool2.py au, dead names in, 2000-2020): chain about 0% a year, double cost -1.2%. DEAD.
- 09:35 **HK fresh market** (pool2.py hk; universe = companies that had already reported a buyback; 0.40% a side): chain 2012-2026 all names 13.5%, Sharpe 0.89, fall 38%, double cost 10.8%, list 1.4%; names over HK$5m a day 7.7%, Sharpe 0.59.
  The same facts pay as in SG (near year high, dividend payers, quiet stocks). Next: tick-size costs, random books, Malaysia (today's names only), mix of SG + HK, report.
- 09:23 HK with tick-size costs: chain all names (HK$1m a day+) 12.7%, Sharpe 0.85, fall 38%, double cost 9.2%; 30 random books mean 1.5%, best 6.6%. SG rule: random mean 3.0%, best 4.8%; 9.6% without 2025. Held-name jumps checked (jumps.py): no bad splits found.
  Malaysia prices in (1,086 today's names). Running: pool2.py my, flatter.py (how much missing dead names flatter; Sydney tax-loss dates with dead names in).
- 09:26 flatter.py: buying only today's names flatters the plain list by 3.1 (SG) and 5.2 (AU) points a year, last year's losers by 6.8 and **17.0**, near-the-high names by only 1.6 and 2.5.
- **MY (today's names only!)** pool2.py my: chain 2007-2026 all 14.5% Sharpe 1.76, over RM300k a day 19.2% Sharpe 1.60, over RM1m 13.3% Sharpe 1.25; double cost 12-16%. Dead names missing: being checked (jumps.py, luck2.py, names a year).
- 09:30 MY: 40-day rule 14.7%, Sharpe 1.65, random books mean 2.4% best 4.4%; jumps clean except 5878 (small). But only 659 names trade in 2007 and 840 in 2019: dead ones are missing. Measuring the flattery by running the same rule in SG with and without dead names (alive.py).
- AU: XAM 2012 is a 100-fold unit error that was still in; panel.py now treats any 15-fold gap as a unit change. AU pool and Sydney dates rerun.
- 09:34 alive.py: the Malaysian rule in SG, all names against today's names only: 6.8 / 7.3%, 8.3 / 8.5%, 5.5 / 6.0% a year. Missing dead names flatter this kind of rule by 0.2-0.5 points even where 71% of names died. So MY 14.7% is not made by the gap, but the gap stays a weakness.
- Sydney tax-loss (flatter.py, 22 years, dead in, XAM fixed): losers from the last June session for 20 days +2.5% net, t 1.1, 15 of 22 years up; the whole list +1.2%, t 1.3. DEAD as a trade. Round 20's t 4.2 needed today's names.
- AU chain after the fix: -0.7%. Now linking renamed codes (they were charged a 50% loss as if dead), last try for AU.
- 09:42 final.py: chains SG (S$100k a day+) 9.3% Sharpe 1.19; HK (HK$1m+) 12.7% Sharpe 0.85; MY (RM300k+) 19.2% Sharpe 1.60; equal mix from 2012 12.7%, Sharpe 1.45, fall 28%. One and five days of delay cost under 1.4 points. returns_*.csv written.
- AU with 772 renamed codes linked: chain -0.7%, best fixed version 2.0%. DEAD for good.
  Left: same.py, events.py (new listings, dividend run-up), picks_now.py, report.md, trials.csv.
- 12:50 pool2.py my had a bug: name 5166 has zero adjusted prices, so the gate never opened (all gate versions 0%), and its 19.2% chain used only two start days. chain_days.py redoes SG, HK, MY with ten start days a version; use ITS numbers. transfer.py: Singapore-only weights give HK 9.7% (Sharpe 0.84) and MY 13.3% (1.53).
- 12:52 chain_days.py (ten start days a version, gate repaired): SG 9.4%, Sharpe 1.24, fall 24%, double cost 7.6%; HK 9.4%, 0.69, 40%, 7.1%; MY 14.7%, 1.41, 32%, 12.7%. These replace every earlier chain. Capping held gains at 50% a day changes nothing. Left: wrap.py, report.md, trials.csv.
- 12:58 DONE: report.md, trials.csv, returns_*.csv final.
