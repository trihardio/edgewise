# IDX:RAJA research, 2026-11-27

Sources: `data/cache/packs/IDX-RAJA.json`; `data/cache/stock/IDX-RAJA.json` (stock analysis, built 14:04 UTC; the live re-run was blocked by permissions);
`data/cache/stock/fin-RAJA.json` (Yahoo, USD); `edgewise fundamentals IDX:RATU`. Related: [[Analyst Report Playbook]], [[IDX Stock Analysis Metrics]], [[Position Cost Distribution]].

## Verdict (chief analyst)
AVOID new money, keep on watchlist. Low conviction, 2-3 years, score 4.35/10. Fair value 280 / 391 / 520 vs 436.
Scenarios to end-2028: bear 233 (25%), base 399 (50%), bull 729 (25%); expected 440. Probabilities are judgement.

## Numbers
- Owners' profit USD m: FY22 8.8, FY23 25.6, FY24 25.6, FY25 27.2; 9M26 31.1 (9M25 17.8). TTM 40.6, P/E about 12.4x (FY25 18.5x), P/B 2.22x.
- 9M26 pre-tax 58.8 vs operating 47.4 after net finance -13.1: about +21.7 not itemised by Yahoo.
- Equity investments 56.0 (Q1) to 199.0 (Q3). Debt 153.6 (FY25) to 322.8. Q3 FCF -17.1.
- Press "9M profit USD 43.8m, +82%" includes minority holders; owners' share is 31.1.
- RATU (68.68% held): market value Rp5,512B, so the stake is about Rp3,786B (41% of RAJA's Rp9,215B). RATU 9M26 net USD 25.1m, RAJA share about 17.2m (about 55% of RAJA owners' profit; assumes no consolidation adjustments). Rest of RAJA is priced at about 14.2x TTM vs RATU 11.2x: no sum-of-parts discount.

## Watch plan (not backed by a graded strategy)
Buy 410/388/372 (average 390), stop on touch 358, TP 466 / 525 / 585. Only after the triggers below.
Upgrade: Q4 owners' core profit at least USD 10m with FCF at least 0, associates itemised, bonds confirmed as refinancing, weekly close above 527.
Downgrade: close below 360, net debt/EBITDA above 3.0x (now 2.58x), interest cover below 3.0x.

## Data quirks
- 1:5 split effective 2026-07-16: foreign rows before it carry unadjusted prices, so the 6M/YTD/1Y foreign price change and average price are wrong.
- Cost distribution: a flat 636-754 block holds about half the weight and looks like the turnover model's seed bar (inference). Do not rely on average cost 698.
- Strategy check: 4 swing strategies could not be evaluated (`breadth()` tz-naive timestamp error).
- Stock analysis "actions" history stops at 30 Oct although `ann-RAJA.json` has November filings.

## Not checked
Associates by company, acquisition prices, three 10 Nov affiliate filings, ownership-change filings, covenants, use of bond proceeds, segments, CFO record, MSCI deletion.
