# idx_reports notes
- 2026-12-24 07:15: `get_list.py` made `data/list.parquet` (23,484 reports, 2019-2026, every attachment with upload time; idx.id has no robots.txt, answers plain requests).
- `get_xbrl.py <seconds>` downloads `instance.zip` (first numbers as filed: income, balance, cash flow, plus the prior-year column) for stocks trading Rp 0.5 bn+ a day
  into `data/facts/*.parquet`. 15,806 files, resumable, newest year first. Refusal (403/429) stops it.
- Already known: round 12 announcement-return drift (+0.148R, below gates), round 18 F2 (monthly table profit surprise + year high: 27% / 40% a year, much of it from the year high).
- Upload time against the first announcement (2023-07 on): 73-79% within a day; the rest are later re-uploads. I date each number by the upload of the file I read.
- 07:55: `fetch_facts.py` (replaces get_xbrl.py) runs in chunks, now oldest year first. **Plan written before any result was read:** map facts on reports filed 2019-04 to 2022-12
  only, fix the family of rules there, then run the rolling chain 2022-2026. Only the 2026 tag names and row counts were looked at so far, no returns.
- `build.py` -> `data/events.parquet` (one row a report); `facts_map.py` -> fact by fact returns.
- 08:52, reports of 2019-2022 only (3,218 liquid): **bad reports keep falling** (lowest fifth by profit surprise -2.0 to -2.3% in 5 sessions, -6 to -8% in 60, t -4 to -6, against the
  liquid pool); good reports barely beat the pool except quarter earnings yield (+4.5% in 60, t 2.8). Books: "quality" (surprise + cash) 23% a year and "cheap" (surprise + earnings yield)
  22% against 5% for random reports, 2019-07 to 2022-12.
- **Frozen before any later year was read:** the family in `design.py` (7 scores x 3 trend filters x 3 holds x 2 sizes x 2 gates) and `design2.py` (4 scores), rolling choice by Sharpe, test years 2023-2026.
- Round 20's `R.npy` holds returns, not prices (one file with `r.npy` on this disk). `build.py quoted()` restores the price for lots, the Rp 60 floor and market value.
- 09:12: liquidity floor raised to Rp 1.5 bn a day at filing: below that, files were fetched first only when the NEXT report's value was higher (future knowledge). The 08:52 numbers had that flaw.
- 09:50: families 1+2 (event books, frozen on 2019-22): rolling 2023-26 top 10 rules 20.6% a year, Sharpe 1.07. Families 3+4 (yearly refit ridge, sell when the next report is not good), designed AFTER seeing
  1+2 to 2026: 24.8%, Sharpe 1.36; scores dealt to other companies of the same filing week: 40 draws, mean 9.0, best 18.3. As one account (`final.py`, Report Vote Book): 20.0%, 1.28, fall 15.9.
- Family 5 (`state.py`, weekly rank of all liquid stocks on the latest report at today's price + 5 price facts): rolling 2023-26 one account 23.3%, Sharpe 1.42, fall 18.0 (`final2.py`), positive each year.
- Vetoes on Neural and Leaders (`overlay.py`, 50 variants): no better than wrong-company vetoes. Dividend notices: under cost.
- TODO: rerun build, state, final2 once `fetch_facts.py` says big 0 (files missing for stocks illiquid at filing but liquid later); then report.md, trials.csv.
- 12:35-12:55 (last agent): all files in. Rebuilt everything (job11.sh, job12.sh, check, overlay, div_events). **Report Vote Book 19.3%, Sharpe 1.18, fall 21.3, 4.5% without 2025: MOONSHOT. Weekly Report Rank
  13.1%, Sharpe 0.79 on all five start days, price facts alone 15.1%: DEAD** (the 23.3% above used incomplete files and one start day). Lab finished: report.md, trials.csv.
