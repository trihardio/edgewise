# Round 18, IDX new edges: report (2026-12-22)

## Verdict
**Nothing passes. One book came close and is worth a paper test; it is not a pass.**
- **F2, a monthly book** (profit surprise + profit yield + closeness to the year high, 15 names) made 42.1% a year on 2025-01 to
  2026-12-11, which this lab had not read: Sharpe 1.49, drawdown 21.1%, 33.5% a year at double costs. It fails one of the six frozen
  items: only one of two years is positive (2025 +98.5%, 2026 -3.4%).
- **It loses far less in a bad market, but does not reliably earn there.** In 2026 the IHSG lost 39.9% and the average stock in its
  universe 36.2%. With the IHSG outside its bull label F2 made +9.8% a year in the sealed window but -5.3% in design.
- **The new information alone failed.** F1, on exchange profit data only, made 9.3% a year, Sharpe 0.60: fails.
- **Most of F2's sealed gain is not new.** Closeness to the year high alone made 18% to 31% a year there, depending on the starting
  day, and other labs already knew that fact paid in 2025. The profit data adds to it in both windows, but not beyond doubt (t 1.9 and 1.8).
- Every other route died on the map.

## New free data found (reusable)
| Source (www.idx.id, plain requests) | What is new |
|---|---|
| Daily summaries, `GetStockSummary` | Reach back to **2020-01-02** (ledger says 2020-06; the project holds 2021-11-23 on). 2019-01-02 is empty. Foreign buy and sell, trade count, negotiated value, closing queue; includes stocks since delisted |
| Monthly "financial data and ratio" table, `LINK_FINANCIAL_DATA_RATIO` | **First point-in-time fundamentals here**: about 720 to 960 stocks a month from 2021-01. Two tables are unusable: 2021-09 (made later) and 2025-12 (wrong date column) |
| LQ45, IDX30, IDX80 evaluation files | Members from 2019, with weights before and after from 2024 |

Foreign flow in 2021-11 to 2026-11 was already read by earlier rounds. The files hold no per-stock broker data.

## Routes (kill rules in `ROUTES.md`, written first; bar = 2.8% over the holding period in both halves)
| Route | Result on design | End |
|---|---|---|
| N1 Foreign flow, per stock | Best cells +2.4% / +2.4% (heavy buying) and +3.3% / +2.3% (heavy selling) over 60 sessions: both ends "win", so no direction | dead |
| N1b Foreign flow, whole market | 20-session flow above its own yearly median: IHSG +14% / +17% annualised when on, -27% / +6% when off. In even quarters the gated IHSG earns less than the held one | fails its rule; a lead (below) |
| N2 Trade count, ticket size, blocks | Best 20-session cell +1.0% / +0.7%; no cell reached the bar at 60 | dead |
| N3 Point-in-time profit data | Profit yield +3.6% / +3.3%; profit surprise +6.1% / +2.1%; F2's mix, top 15: +10.0% / +7.7%, t 3.9 | built |
| N4 LQ45 / IDX30 / IDX80 changes, 2020-24 | 94 adds, 92 drops. Announcement to effective date +1.4% for adds (n 72, t 1.5); after a drop, 20 sessions: -0.3% | dead |
| N5 Commodity or rupiah move of 2 sigma, 2005-19 | 9 baskets, 17 to 44 events each; none clears the bar in both halves | dead |
| N6 What holds in a bear label, 2005-19 | Low volatility: 60 sessions +2.1% / +7.9% before cost, under the 2.8% bar in odd quarters and negative in 2008. The best "bear" sort is the biggest losers, and 2009 makes it | dead: cash stays the bear book |
| N7 Rights issues and new shares, 2020-24 | After a rights ex-date -4.9% excess in 5 sessions (n 55, t -2.7); after new shares list -3.8% in 40 (n 213) | dead as a buy; useful as an avoid flag |

## The two frozen books (`FREEZE.md`, hash written before the read)
Decide at the close of the 10th session of each month, trade at the next close, buy the top 15, sell when a name leaves the top 30.
Stocks trading Rp 1 bn+ a day. No stop, no market gate. F1 uses profit surprise, profit yield and ROE at 60% exposure.

| | F1 design | F1 sealed | F2 design | F2 sealed | Universe sealed | IHSG sealed |
|---|---|---|---|---|---|---|
| Return a year | 16.5% | **9.3%** | 30.2% | **42.1%** | 0.7% | -15.4% |
| at 2x costs | 13.1% | 5.0% | 24.3% | 33.5% | | |
| Sharpe | 1.22 | 0.60 | 1.41 | 1.49 | 0.16 | -0.54 |
| Max drawdown | 23.3% | 19.5% | 23.6% | 21.1% | 43.9% | 46.3% |
| Without best 10 days, a year | +9.4% | -5.4% | +17.9% | +12.9% | | |
| Random books, 95th percentile | 6.7% | 13.9% | 13.2% | 22.6% | | |
| IHSG not in bull label, a year | -4.5% | +0.5% | -5.3% | +9.8% | -20.0% | -26.6% |
| Trades a year; mean; median | 51; +8.9%; -2.7% | 71; +3.7%; -1.3% | 53; +9.6%; -2.0% | 65; +9.3%; +0.2% | | |
| Win rate (break-even) | 40% | 42% | 43% (23%) | 52% (28%) | | |

By year, F2: 2021 +65.3 (from April), 2022 +32.7, 2023 +9.4, 2024 +9.5, 2025 +98.5, 2026 -3.4.
F1: +28.2, +8.4, +6.4, +18.4, +27.6, -7.5.

**Against the 1R target:** the book has no stop, so there is no true R. Mean trade over mean loser is 0.87 in design and 0.85 sealed.

## Attempts to break F2
- **Parts, sealed, same names:** profit surprise alone -11.2% a year, profit yield alone -6.4%, both +8.7%, year high alone +30.7%.
  F2 less year-high-only: +20.6% a year in design (t 1.9), +31.2% sealed (t 1.8) on books running since 2021.
- **Few names carry it:** without the best 5% of names the mean trade falls from 9.6% to 2.6% (design) and 9.2% to 4.4% (sealed).
- **Luck:** daily t is 2.7 in design against 2.2 expected from the best of 43 tries; deflated probability 0.68 (0.95 is the usual bar).
  Sealed t 2.0.
- **Starting day:** books started between 2021 and 2025 made 42% to 53% a year in the sealed window; the frozen read is the lowest.
  2026 is -3.4% from every start.
- **Timing (design):** profit data one month later gives 28.9% a year; trading one session later 28.2%; dropping filings with a late
  or amended date 28.1%; no dividends 21.6%; Rp 2 bn+ only 26.5%. Score 250 sessions old: -0.8%.
- **Public in time:** 97% of 35,332 statements checked were filed before first use. For 2025-26 it is 95.6% of
  19,250. The rest look like later amendments in the few I read; that is not proven.
- **Lookahead:** facts recomputed on data cut at 8 random decision days: 0 mismatches.

## Versions and contamination
45 versions (`versions.csv` has 46 rows: F2 appears once for design and once for the read), plus 31 facts mapped and the diagnostics.
Design is under four years, sealed under two, with one bull run and one crash: weak evidence. Prices of 2021-26 were read by many
earlier rounds; only the profit data was unread. The sealed window is now spent for this family.
One loader fix came after the freeze and before the read (the broken 2025-12 table); the hash was rewritten and design did not change.

## Not tested
MSCI small cap and FTSE lists; buybacks and dividend dates (the announcement archive starts 2023-07); UMA and suspension
reopenings; the closing queue beyond a first map on 2020-21; next-open fills; overlap with v10 and Alt v4; F2 with the flow gate on
sealed data. Profit data before 2021: the exchange's PDF list answered 503 three times and I left it.
A stock with no price for 60 sessions is written down by half, which is a guess.

## Suggestion to the lead
Run F2 on paper as an **unpassed** monthly book. D-188 asks for a pass on design and validation, and F2 missed one item, so this needs
Rassam's yes. It has no stop, and its worst trade lost 40%: at 0.25% risk a name, a slice is about 0.6% of the account, 9% in all.
Compare it each month with a year-high-only twin, because the live question is whether the profit data adds anything.
Second lead: whole-market foreign flow as a gate. On F2 in design it cut the drawdown from 23.6% to 14.7% at the same return, but it
hurt F1, so I did not freeze it. Its 2025-26 window is unread.

Files: `ROUTES.md`, `FREEZE.md`, `versions.csv`; `out/n123_map.csv`, `out/n4.log`, `out/n5_shock.csv`, `out/n6_bear_map.csv`,
`out/n6b.log`, `out/n7.log`, `out/n1b.log`; `out/b1_design.csv`, `out/b2_design.csv`, `out/c1.log`, `out/c2.log`, `out/c3.log`;
`out/final_design.json`, `out/final_sealed.json`, `out/d1.log`, `out/d2.log`, `out/d3_path*.csv`. Code: `xlib.py`, `book.py`, `final.py`.
