# Review of the ml_crypto lab, round 19 (2026-12-22)

Both rules were rebuilt from their descriptions with my own facts, models and simulator before I opened the lab's code. Prices, flow and funding
come from the raw hourly archive (682 Binance coins, 165 of them dead). Gross 1, after costs and funding, January 2022 to November 2026.

| | Claimed | Rebuilt | Match (daily correlation) | December 1-21 | Verdict |
|---|---|---|---|---|---|
| ML book | 17.0%, Sharpe 1.61, DD 14.0% | 21.5%, 1.93, 13.6% | 0.75 | -1.6% mine, **-1.2% the lab's own choice** | **WEAKER**: plan on 6 to 12% a year. MOONSHOT, not WIN |
| Winner picker | 24.6%, 1.73, 12.9% | 26.4%, 1.71, 14.9% | 0.91 | **-8.6%** mine, -6.9% lab | **HOLDS as MOONSHOT**: 23.8%, Sharpe 1.53 with December |

## What I found no fault in
- **Clock:** my ML book weights to 30 November are identical with and without December data. The lab's saved ML targets match to 1e-9 when rebuilt with December attached.
- **Fills:** trading at 01:00 instead of 00:00 changes little (ML 20.7%, picker 25.8%). One day late: 19.9% and 25.3%.
- **Dead coins, costs, funding:** included. The lab's saved ML weights in my simulator give 17.0%, Sharpe 1.60. Market beta is about zero in both books.
- **Missing data as a leak:** premium covers 97 to 98% of coin-days in every size band. Missing spot data means no Binance spot market.
- **Bad bars:** the picker's biggest coin-days are heavily traded pumps, not single bad prints. ALPACA (30 April 2025, +520%) ended in delisting that day.

## ML book
- The gap to the lab comes from my 60 facts not being its 58. Weight overlap is 0.66. Mine earns 56% in 2026 and 9% in 2025, the lab 20% and 20%. Funding is 1 point a year of mine
  and 8.5 of the lab's.
- **Main fault: the menu was chosen after seeing 2022-26.** With the lab's 69 other models back in the yearly choice, its book makes **5.9% a year, Sharpe 0.67, DD 12.5%** at 9% volatility
  (4.9 to 7.5% for best 10 to 40). That is close to Bitcoin at 15% volatility (5.6%, lab's figure). Without its best year: 3.4%.
  My cells plus those 69 models: 13.3 to 19.7%.
- The signal is not only selection. The plainest mix (average of all facts, nothing picked) makes 12.2% at Sharpe 1.64. 60 random mixes average Sharpe -0.36, best 1.00.
- Costs: 13.6% at 2x, 6.1% at 3x, with 2024 and 2025 negative at 3x.
- Profit is on the short side (1.27 of 1.32). Without the best 30 coins (picked with hindsight): 1.7% a year.

## Winner picker
- Rebuilt years: +5, +6, +14, +29, +93. Without 2026: 13.1%. 2x costs: 21.5%. Alts at 0.5% a side: 15.2%, with 2022 and 2023 negative.
- **The trees add little.** Buying the 20 most volatile coins of ranks 101-300 with the same hedge makes 33.6% at Sharpe 1.63, and lost only 3.4% in December. Random small coins: Sharpe 0.71, best 1.00.
- It lives on pumps: daily gains capped at +50% leave 16.4%, and without the 20 best longs 7.5%.
- December is a real failure of the one fresh test: only 0.2% of earlier 21-day windows were worse.
- Dropping top-100 pickers from the menu does not flatter it: with them back in the choice, 25.1%.
- About 107 longs and 93 shorts. Longs have a median day of $9m, so size is limited.

## Files
`corrected_ml_book_choice_from_all_models.csv` is the ML book with the hindsight taken out (each pick at equal past volatility). `rebuilt_*.csv` are my own versions; the picker files include December.
Run order: `build.py`, `facts.py`, `book.py lo hi` for the eight slices, `combine.py`, `stress.py`, `labcheck.py`, `hind.py`, `luck.py`; then `ext.py` and the same with `EXT=1`, `picker.py`, `picksim.py`,
`picker.py big`, `pickextra.py`, `labdec.py`.

## Not checked
- Market impact, order-size limits, margin and forced deleveraging.
- The December bars are the lab's own download from Binance. I checked their coverage and their join to November, not a second source.
- The daily price panel was rebuilt from raw bars by the flow book reviewer, not by me. I added premium and spot coverage checks.
- I took the lab's 69 other models from its saved results and did not rebuild them.
