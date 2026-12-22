# Routes, IDX new-edges lab (written 2026-12-22 before any return was computed)

Data found first: the exchange's daily summaries reach back to 2020-01-02 (the project holds them from 2021-11-23), so
2020-01 to 2021-11 is unread for foreign flow, trade count, negotiated blocks and the closing queue. The exchange's
monthly "financial data and ratio" table is free from 2021-01 and frozen month by month (late filers keep their old
statement date), so it is the first point-in-time fundamentals table this project has. Both include delisted stocks.

Splits. Exchange data: design to 2024-12-31, sealed 2025-01-01 on. Long price panel (routes N5, N6): design 2005-2019,
sealed 2020 on. Choose on odd calendar quarters, check on even. Entry one session after the fact is public (monthly
table: tenth session of the next month). Tier: traded value Rp 5 bn+ a day (liq), Rp 1-5 bn (mid).
Round trip about 1.4%, so a map cell must show 2.8% or more mean over its holding period in BOTH halves.

| # | Route | Who is on the losing side | Kill rule |
|---|---|---|---|
| N1 | Foreign net flow, per stock and market-wide | locals selling to slow institutional buyers | best cell under 2.8% excess in either half (stock); gated IHSG basket not above the held one in both halves (market) |
| N2 | Trade count against value, negotiated blocks, closing queue | retail crowds chasing small-ticket names | as N1 |
| N3 | Point-in-time value, profitability, profit growth | holders who read last year's story; lottery buyers of loss makers | as N1; bear use: absolute mean after cost not above 0 in both halves |
| N4 | LQ45 / IDX30 / IDX80 changes, announcement to effective date | index funds that must trade at the close of one day | under 20 events a side, or mean under 2.8% in either half |
| N5 | Commodity or rupiah move of 2 sigma and more over 5 sessions into matching stocks, next 1-20 sessions | holders who watch the stock and not the commodity | basket excess under 2.8% in either half |
| N6 | Which stocks hold in the bear label (beta, volatility, yield, sector, size) | forced sellers of everything | absolute 20/60-session mean after 1.4% not above 0 in both halves |
| N7 | Rights issue ex-date and new shares listed | holders who cannot pay for their rights and must sell | under 30 events a half, or mean under 2.8% in either half |

Already dead, so used only as a known fact: stock-level foreign flow 2021-11 on (I02, I18, I19), MSCI drift (I71),
slow commodity trend (R17-I3), rupiah exporters in a bear (I39), earnings-day drift (I76), dividend run-up (I69).
