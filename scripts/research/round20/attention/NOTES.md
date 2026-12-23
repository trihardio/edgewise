# attention lab notes
- Morning agent (lost its line 09:31): maps US issuers -> Wikipedia articles (data/map_us.csv, red_us.csv), US panel slice data/us, coin map half done
  (CoinPaprika wait), scripts for Wikipedia/GDELT through the public ClickHouse playground. No test had run: trials = 0 so far.
- Second agent (from 11:00): see below.
## Sources checked
- datasets.wikistat: hourly views 2015-05..now, files out 2-3.5 h after the hour. gdelt_gkg live within an hour. cisco_umbrella daily DNS rank 2017-01..now, 2 days late.
  hackernews and github_events live.
- Playground became read-only for settings on 23 Dec: ch.py sends no settings, one query at a time, reads the answer at once (waiting for the shared lock made the server hang up).
- Holes: github_events stars fade out in the default copy from 2026-05, datasets copy has 2026-09 on. GKG copy is English only (no .id news). Archive.org has App Store finance charts only
  2022+ and about 100-170 days a year; no Google Trends without a login; Arctic Shift (Reddit) was down on 23 Dec.
## Results so far (all rolling numbers after costs)
- Coins, Wikipedia (about 40 perps with an article, 2020-07..2026-11): attention that jumps while price is quiet leads price by days (gross Sharpe about 1.1, 7 day hold) but nets 0.4 and
  loses in 2026. As a clock for BTC, ETH, alts ("views rising = hold"): rolling choice -0.07, -0.44, -0.19 Sharpe. Dead.
- US large caps, Wikipedia (about 720 names > $1bn, 2016-07..2026-12, us_ic.py): day-to-day attention jumps lead by 1-5 days with 2-3% a year, far under cost. Attention up on the year = worse
  (top fifth -2.7, -1.7% a year; bottom fifth +3.7, +0.7% in the two halves), long-short net Sharpe 0.36, second half 0.1. Peak attention does NOT end big winners (us_dbl.py). Price jumps
  nobody looked up reverse (-13 to -15% a year against the market over 5 days), jumps with attention do not; about 0.3% a trade, under cost for most.
- US DNS traffic (Umbrella, 1,900 firms): right sign, 1-3% a year, net Sharpe 0.2 or less. Dead. Results days (53,000 8-K 2.02 events): companies with fewer readers earn +21 bp, most read -16 bp.
- Country ETFs by GDELT news tone, conflict, attention: all windows negative after cost, rolling -0.42. Dead.
- SPY clock by views of crisis articles (fear1.py): strongest result had the season in it (students). Season out: lowest-attention fifth still best in fear/fin/all groups, placebo opposite,
  p 0.04-0.35. Fresh tests to come: 2007-12..2013-08 (old page counts) and 24 other languages against their own stock markets.
- IDX (idx1.py, first 200 articles): rising views +4 to +8% a year over the average stock at 5-21 days, both halves. Needs the other 800 articles.
- SPY clock, fresh test 2008-2013 with the rule fixed first (fear2.py): season-adjusted versions lose to holding (p 0.4-0.8). The unadjusted 7/56 version works, but so does the placebo group
  (wheat, coffee, copper articles): it is the school calendar, not fear. Dead.
- MAIN FINDING (three markets, same sign): a price move that people look up goes on; one nobody looks up stops or turns. "Peak attention marks the end" is false in this data.
  - US winners (us_book.py, 360 versions): rising attention adds 2.8% a year to the same winners, positive or flat every year 2019-2026; rolling 23-28% a year at 34% vol, but per unit of risk no better than SPY. Filter, not a book.
  - IDX breakouts (idx2-idx7): high-attention 250-day highs +2.2% in 5 days over market (t 4.2) against +0.8%. Account sim 480 versions: rolling best 5 14.6% a year, Sharpe 0.80, dd 26, against 5.6%
    without attention, IHSG -2.2%. Luck check (another stock's attention, 150 draws): family mean Sharpe 1.12 against 0.47 +- 0.19, best draw 0.88. A 126-day momentum filter does as well on the mean.
  - Coins (coin5, coin6): long only breakouts of coins with an article, rolling best 5 28.7% a year, Sharpe 0.99, dd 31, 2x cost 21.9%, BTC -1.4%. Same bet as the rotation book (0.72 weekly). "Has an
    article" does much of it: checking for deleted articles (coin_titles.py) before believing it.
- Coins: DNS traffic and GitHub (coin3, coin4): stars per traded dollar looked like 0.94 Sharpe, the family of 288 has a median of -0.05 and rolls to -0.2. Dead.
- BUG FIXED 23 Dec 14:50 (attempt 3): idx3.sim rounded lots with 100/ratio instead of 100*ratio (small effect); idx3 and idx8 rerun after the fix.
- US price jumps without news or attention (us_jump.py): 10-50 bp after, under cost. Dead.
## Third agent (from 14:27, 23 Dec)
- IDX final (idx8, old lots): rolling best five 14.6% a year, Sharpe 0.80, dd 26; 2x cost 4.6% (same picks 8.4%); without 2025 9.1%; all 480 averaged 10.3%, Sharpe 0.75. Luck, 81 draws of the whole
  procedure on another stock's attention: rolling Sharpe mean 0.46, best 0.87; family mean 0.21 +- 0.19, best 0.59. same.py: "different", top weekly correlation 0.55. Big winners checked by hand: MSIN, MLPL, MPPA 2021 are real.
- Korea replication: wiki_kr views done (479 articles + 6 dead). Prices: dl_kr.py pulls KRX years from the public marcap mirror (dead companies in) to data/marcap; kr1.py reads those (check | run | luck SEED N).
- Coins: coin_titles found about 20 coins whose article my map missed (some deleted): data/map_coin_extra.csv -> wiki_coin_extra; coin6 is rerun with them. coin7 = short side, exits, event study. idx9 = attention as an exit on IDX.
- Lot fix: rolling five is now 15.6% a year, Sharpe 0.83, dd 31, 2x cost 4.8% (same picks 9.3%), without 2025 9.5% (out/idx8.log). Attention vs other filters in the same 36 books (idx7.log): momentum 1.11, volume jump 0.87,
  attention 1.08 mean Sharpe: attention is not better than momentum, but its drawdown is smaller (37 vs 52-56 rolling).
- Exits (idx9, coin7): selling a winner at peak attention HURTS: IDX better in 8 of 32, mean Sharpe -0.25; coins 0 of 9. Selling when attention fades hurts more. Keep the runner. Dead as an exit.
- Coin shorts with or without readers (coin7, 120 versions): median Sharpe about -0.2; the one idea with a pulse is shorting jumps nobody looked up in a bear market; rolling best five 4.8% a year at 9% vol. Dead.
- Coins with the 21 missed articles added: rolling five 29.3% a year, Sharpe 0.96, dd 34, 2x cost 25.5%; luck (another coin's attention, 40 draws) 0.74 +- 0.17: about 1 in 8. Not proven.
- KOREA (kr1, 579 stocks with an article, dead ones in, 2016-2026): the rule FAILS. Breakouts reverse there with or without readers; rolling 1.9% a year against 3.8% for random picks. So the main finding is not universal.
- Next: IDX 2008-01..2013-08 with the old page counts (idx11.py) as the last fresh test; idx10 (attention breadth as the switch); combo.py; report.
## Fourth agent (from 21:02, 23 Dec)
- IDX 2008-2013 (idx11, fresh, 480 versions fixed first): book on attention Sharpe 0.56, another stock's attention 0.56 +- 0.22 (beats 52%), random pick 0.39. NO support for attention on its own in those years (18-56 stocks a day, thin).
- IDX final chain from 2017 (idx12): rolling five 13.1% a year, Sharpe 0.76, dd 28, 2x cost 9.1%, without 2025 8.2%, attention one session late 14.2%; luck 0.40 +- 0.20 (60 draws, 1 beats it); from 2019 0.51 against 0.37 +- 0.18 (beats 42 of 60).
- Attention breadth as the IHSG switch (idx10): worse than price breadth. Dead. Coins with an article against coins without (coin8, 72 versions): rolling 4.1% a year, luck beats it 7 times in 10. Dead.
- JOINT LUCK (joint.py sum, out/joint_sum.log): same procedure, real attention against another name's. IDX+coins+US by inverse volatility: Sharpe 1.35, 20.7% a year, dd 15 against 0.92 +- 0.17 and 11.6%; real beats 99.8%. With Korea in:
  1.19, 15.5%, dd 20 against 0.81 +- 0.20, 8.3%; beats 97.8%. This is the best thing in the lab: "watched winners", one book over four markets.
- Next: news counts per company from GDELT (gkg.py, never run) as a second, separate measure of attention; hedged version; 2x cost of the joint book; same.py; report.
- watch.py (final joint numbers, out/watch.log): four markets 14.8% a year, Sharpe 1.18, dd 19, 2x cost 11.6%, without 2024 11.2%, alpha over buy and hold of the same markets 11.9% a year (t 2.7); without Korea 17.8%, 1.27, dd 15,
  2x cost 15.2%, without 2024 12.8%, alpha 14.5% (t 3.0). Same without attention 11.0% / 13.4%. Buy and hold of the same markets 9-10%, Sharpe 0.7, dd 37-40. Hedging makes it worse. SPY trend switch on US winners: worse.
- gkg.py works after cutting the names to 8,179 (query size limit): 9 s a month. Downloading 2015-06..2026-12 newest first -> data/gkg; then hn.py (Hacker News mentions) -> data/hn. Next: us_news.py = the US winner test on news counts.
- News counts per US company (GDELT, us_news.py, 144 versions): winners with rising news +0.8% a year over all winners, falling news -2.2%; same sign as page views (+2.9%) but weaker; tone up HURTS (-2.1%), tone down 0. Hacker News mentions: +0.4%, nothing.
- US corners (us_corner.py): winners with rising page views beat winners with falling views by 6-10% a year before the short leg's costs (t 2.2-3.4, both halves). Losers with rising attention fall LESS (short filter works the other way round: short what nobody reads).
  CAREFUL: that spread line adds back the short leg's cost. us_ls.py does it properly (both legs pay, 1% borrow).
- us_ls.py (72 versions, both legs pay): long read winners, short unread winners: rolling 2.7% a year, Sharpe 0.28. Dead. News luck (40 draws): beats 75%. Page views read a day late (late.py): coins 0.58, US 0.87, joint book 15.1%, 1.12.
- gate.py: "trade a market only while the average of all its versions earned money so far" keeps Korea out every January from 2019 (its average stood at -0.72 by then). The IDX and Korea grids hold 640 versions; "480" in older notes and labels is wrong.
- chk2.py: November 2024 made 31%; without the best 6 of 93 months 6.7% a year. Trials: 7,358 different versions, 9,827 lines.
- DONE 23 Dec: report.md, returns_watched_winners_3m.csv (the claim), _4m.csv (Korea forced in), returns_idx_watched_breakouts.csv (IDX part). Open: Reddit counts (Arctic Shift was down), coins for December 2026.
