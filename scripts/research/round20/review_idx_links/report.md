# Review of idx_links: Index Exit Auction (2026-12-23)

**Verdict: WEAKER.** The trade is real in the 2015-26 data. The rolling proof is not: it rests on a misread 2007-14 list. Repaired, the chain
makes **+1.0% a year, Sharpe 0.17, worst fall 30%**, against the claimed +3.0%, 0.62 and 6.5%. It loses 1.5% a year at double costs and 0.2% a
year without 2026.

## What I rebuilt
Own PDF reader (all 96 lists match MSCI's own add and delete counts), own prices from raw exchange closes (2020 on) and un-split Yahoo closes
(before), own fills. All of this ran before I opened the lab's code.

| | CAGR | Sharpe | Worst fall | 2x costs | Without 2026 |
|---|---|---|---|---|---|
| Lab's claim (rolling) | 2.96 | 0.62 | 6.5 | 0.6 | 1.9 |
| Lab's code, its own list (I reran it) | 2.96 | 0.62 | 6.5 | | |
| Lab's code, correct 2007-14 list | 0.89 | 0.17 | 26.9 | | |
| **My chain, correct list** | **0.98** | **0.17** | **30.3** | **-1.5** | **-0.2** |
| Fixed rule (all, Rp 20 bn, next close), chosen with hindsight | 3.93 | 0.84 | 2.4 | 1.8 | 2.9 |

My chain by year: 2015 -25.6, 2016 +0.6, 2017 -0.2, 2018 +7.5, 2019 +2.2, 2020 +8.4, 2021 -0.5, 2022 -3.0, 2023 +2.4, 2024 +2.2, 2025 +8.9, 2026 +14.8.

## The fault
Before 2010 the PDFs print two columns glued together. The lab's reader:
- turned a stray letter "A" into ANTM, twice. The May 2009 one is a false trade of +18.8%, most of its "+4% in 2009";
- kept 4 of the 13 deletions in May 2009 and dropped others in 2007, 2008 and 2010; KLBF in February 2008 became a buy.

With the full list the January 2015 choice is the 10-session hold (t 1.1 against 0.6 for the one-session hold, in the lab's own code), which lost about
26% in 2015. A 10-session version still wins without its luckiest trade (MNCN +84%, June 2009). Every t here is about 1 or less, so 2007-14 says
little either way and the whole gap is the 2015 choice. Starting the chain in 2016 from 2015 data alone gives +3.9% a year for 2016-26; other reasonable ways of choosing gave -0.3% to +1.8% for 2015-26.
The lab also charged today's tick sizes on split-adjusted prices before 2014. On the 14 trades we share from 2007-14 it earns 0.9 points a trade more than I do.

## What held
- Fixed rule, 2015-26: 71 trades, 30 dates, +3.1% a trade after costs, t 3.4; +1.6% without the best 3 dates; t 2.8 without 2026. It is the best of 30
  versions on these years (median version t 1.5). Trades in both rebuilds: 70 of 71, largest gap 0.9 points. The lab missed MNCN, 31 May 2024 (+5.4%).
- Not market exposure: 2020-26, deleted stocks +3.4% gross next session, 12 look-alikes +0.45%, liquid market +0.4%. Excess t 4.4 on 21 dates.
- Lists are dated about two weeks before the effective date. No missing price file matters at the Rp 20 bn floor.
- The upper-limit skip did not flatter: BREN, CUAN and DSSA all rose the next session.

## What else weakens it
- Fill: 1% worse than the official close cuts t to 1.9; 2% worse, to 0.5.
- FTSE exits: my net is -1.3% a trade (45 trades, Rp 1 bn floor), the lab says -1.8%. At the rule's own Rp 20 bn floor there are only 6 trades (+2.8%), so
  FTSE neither confirms nor kills it.
- Round 13 had already looked at these events, and this lab logged 1,177 versions over all its ideas. 2015-26 is not fresh data.
- Small slip: the 30 November 2026 review made +4.3% on the account in the lab's own file, not "about +3%".

## Not checked
2015-19 prices against a second source (Yahoo only; 9 of the 30 dates). Whether MSCI changed a list after publishing it. Real closing-auction fills.
CTRP, CTRS, INVS, TMPI, TRUB and IDKM have no price file; they can only matter at the lower floors.

## Use
The rule for February 2027 does not change. It is a small add-on for idle cash, worth following on paper, and not a book that pays more than Treasury bills.

Files: `msci_lists.py`, `rebuild.py`, `chain.py`, `chain2.py`, `corrected.py`, `labchain_fixed.py`, `stress.py`, `returns_index_exit_auction_corrected.csv`.
