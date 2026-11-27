---
type: research
status: draft
market: idx
tags: [research, idx, scorecard, references]
source: claude
updated: 2026-11-26
---
# Scorecard of the reference reports' calls (2026-11-26)

Six third-party PDFs Rassam kept make explicit trade calls. This note scores them against what IDX prices did, to
decide how much weight their method gets. Method notes: [[Analyst Report Playbook]]. Market notes: [[IDX]].
Every number comes from `scripts/research/call_scorecard.py` (run 2026-11-26, data to 2026-11-25).

## Verdict
- **No call hit its first target inside its own stated horizon: 0 of 8** (5 swing picks from the May 2024 report, 1 WIFI call, 2 Fortis calls). Five were stopped out on a close inside the horizon. Three were still open and positive when the horizon ended (AGII +3.0%, MAPA +7.0%, GJTL +20.0% net, all marked to market, none closed).
- **Average net result inside the horizon: -3.8%** per call, against -2.1% for the composite index over the same windows (-1.7 points worse; 2 of 8 beat the index, MAPA and GJTL). To the end of data: -8.8% net vs -5.6% index with the close-stop rule, -9.6% with an intraday stop.
- **What worked:** the two "bounce / pre-dividend" picks with deep second buy zones (MAPA, GJTL) made money inside the horizon. **What did not:** the oil and gas story picks. Four of the five May 2024 targets were reached later (RAJA Oct 2024, MAPA Sep 2024, MEDC Oct 2025, AGII Feb 2026), but RAJA, MEDC and AGII only after their stops had fired. The Brent and gas date targets also missed. Both 2026 reports (WIFI, Fortis) were stopped quickly in a falling market.
- **Trust:** very little as a sample. n = 8, from three publication dates, and the WIFI window had the index down 21%. Read the levels as a map of where the analyst sees support and resistance. Do not read the stories as timing.
- **Open memos (D):** INOV is +14.6% from its reference of 137 while the index fell 15.4%. VIVA is -33.3% from 42 (stance was "watchlist", so no position). Its bear scenario (the 45% one) is what happened.

## Rules used
- **Prices.** In the Brief data, open/high/low/close are split-adjusted to today's share count. `raw_close` is the unadjusted close. I rescaled every price to the share basis of the publication date (price / f, with f = close / raw_close), so levels match the PDFs. There is no dividend adjustment in the data, so all levels are raw for dividends. Splits: RAJA 5:1 on 2026-07-16 (inside the "to end" window, after RAJA's stop in Jun 2024, so no scored result changes). DSSA 2024-07-18 and 2026-04-09 and MAPA 2023-07-17 are before their calls. No split inside any other window.
- **Entry.** First session on or after the publication date whose low-high range touches any buy zone. Each zone is a tranche filled at the zone mid (a single level fills at that level). Equal tranches. A later zone fills only while the position is still open. Same-day rule: fills count before exits (optimistic).
- **Stop.** First close below the stop; exit at that close (it is a gap-prone rule, see WIFI). Stricter variant: first session whose low touches the stop, exit at the stop (or the open if lower). Where a PDF gives a stop range I used its upper end ("700-690" = 700, "890-860" = 890). If a stop and TP1 happen the same day, the stop wins.
- **Targets.** TP1 and TP2 = first session whose high reaches the level, exit at the level (or the open if it gapped above). TP2 ranges use the lower end (RAJA 1,800). Position closes at the first of stop or TP1.
- **Horizon.** The upper end of the stated range from the publication date: RAJA 30 days, MEDC 2 months, AGII 5 months, MAPA 3 months, GJTL 3 months. WIFI: 17 Aug 2026 (TP2 date; TP1 was due 11 Jun 2026). Fortis states none: I assumed 21 days (my assumption, from the project's intraday hold cap). If no event by then, the call is marked at the horizon close.
- **Costs.** 0.6% round trip (0.40% fees + 2 x 10 bps slippage) taken once off the trade result. Table shows net.
- **Benchmark.** Composite index close, from the close of the first fill day to the close of the exit day. Same-day exits show 0.0% (no holding time), so net-minus-index is meaningless for BUMI and DSSA.
- **MFE / MAE.** Best high and worst low from the first fill to the exit, against the final average fill price.
- **D.** Not a closed trade: marks and level checks only, 2026-10-08 to 2026-11-25.

## Table (net % after 0.6% cost unless stated)
| Call | Filled (avg) | In horizon: event, net | Index | To end of data: event, net | Intraday-stop net (end) | MFE / MAE |
|---|---|---|---|---|---|---|
| A1 RAJA | 1,391 (20 May + 6 Jun 24) | stop 12 Jun @1,280, -8.6 | -5.7 | same, -8.6 | -7.2 | +7.5 / -9.4 |
| A2 MEDC | 1,376 (20 May + 4 Jun 24) | stop 19 Jun @1,225, -11.6 | -7.4 | same, -11.6 | -9.8 | +8.6 / -11.0 |
| A3 AGII | 1,675 (21 May 24) | open, marked 18 Oct @1,735, +3.0 | +8.0 | added 29 Nov, 20 Dec (avg 1,573); stop 7 Jan 25 @1,395, -11.9 | -11.6 | +21.1 / -11.7 |
| A4 MAPA | 776 (20 May + 12 Jun 24) | open, marked 20 Aug @835, +7.0 | +3.7 | TP1 920 on 10 Sep 24, +17.9 | -10.4 | +21.7 / -12.4 |
| A5 GJTL | 1,045 (29 May + 19 Jun 24) | open, marked 20 Aug @1,260, +20.0 | +5.5 | stop 9 Apr 25 @885, -15.9 | -15.4 | +33.0 / -15.8 |
| B WIFI | 2,190 (11 Mar 26) | stop 4 Jun @1,700, -23.0 | -21.0 | same, -23.0 | -16.4 | +17.4 / -24.4 |
| C1 BUMI | 172.5 (12 Oct 26) | stop 12 Oct @165, -4.9 | 0.0 | same, -4.9 | -3.2 | +5.5 / -4.9 |
| C2 DSSA | 1,090 (12 Oct 26) | stop 12 Oct @965, -12.1 | 0.0 | same, -12.1 | -2.9 | +4.1 / -11.5 |
| **Mean (n=8)** | | **-3.8** | **-2.1** | **-8.8** (index -5.6) | **-9.6** (index -6.7) | |

Gross results are net + 0.6 points (for example RAJA gross -8.0%). Means above are the script's SUMMARY lines.

## Per-call notes
- **A1 RAJA (oil up).** Pub-day close 1,450. First zone filled on 20 May, 1,360 on 6 Jun. Close-stop 12 Jun at 1,280; touch-stop 11 Jun at 1,300 (-7.2% net). TP1 1,560 was touched on 4 Oct 2024 and TP2 on 7 Oct 2024: right on direction, four months late, after the stop. By 10 Jun (the PDF's own window) it was -5.4% net vs index -4.7%.
- **A2 MEDC (oil up).** Pub-day close 1,480. Stopped 19 Jun (touch 12 Jun). TP1 1,680 touched 7 Oct 2025 and TP2 2,000 on 3 Mar 2026. Same pattern as RAJA, much later. Brent was 77.5 on 4 Jun 2024.
- **A3 AGII (gas up).** First fill 21 May, not 20 May (zone was not touched on the 20th). 22 flat bars (high = low) in the window, so it trades thin. Inside the horizon the price never got below 1,670 by more than 3.0%, but it never neared 2,170 either (MFE +13.7% at that point). The later drop filled the lower zones and then stopped the whole position. TP1 touched 5 Feb 2026, TP2 19 Feb 2026.
- **A4 MAPA (oversold bounce).** The stop is the whole story. Intraday the stock touched 700 on 19 Jun 2024 (low around 680); it did not close below 700 until 19 Mar 2025. With a close-stop it reached TP1 on 10 Sep 2024 (+17.9%). With a touch-stop it exits on 19 Jun at -10.4%. With the lower end of the stop range (690) as a close-stop the result is the same as 700.
- **A5 GJTL (pre-dividend rise).** Best in the horizon (+20.0%, best high +33.0% vs the average fill). TP1 1,800 was never touched (the high was about 1,390). Then it faded and the close-stop hit on 9 Apr 2025 (-15.9%). With the lower stop (860) it is still open on 25 Nov 2026 at 1,155, +9.9% net, while the index was -27.2% over that span.
- **B WIFI.** The PDF says the 11 Mar close was 2,290. The data says 2,280. I could not reconcile the 10 IDR. The buy zone (2,140-2,240) was touched on publication day itself (range 2,090-2,350), which a reader of an after-close report could not have done. Next-session entry fills 12 Mar at the same average. The close-stop fired on 4 Jun at 1,700, far below 1,845, because the price gapped through (the touch-stop would have exited at 1,845 on 22 May, -16.4%). The alternate 1,905 stop gives the same close exit. TP1 3,430 never touched, so it also missed its 11 Jun date. Buying the "confirmation" (first close above 2,420, on 14 Apr 2026 at 2,470) is worse: -31.8% net, MFE only +4.0%.
- **C1 BUMI.** Zone 170-175 was touched on 12 Oct as the price fell from 182 to a 165 close, below the 168 stop. The zone sits under the 9 Oct close of 180, which suggests the PDF used the 9 Oct close, so a 12 Oct fill is plausible. Next-session entry fills 14 Oct and stops the same day at the same 165 close. Target 190 was never touched after the fill.
- **C2 DSSA.** On 12 Oct it fell from 1,130 to 965 (-14.6%). The zone 1,070-1,110 filled on the way down and the close-stop exited at 965 (-12.1%). The touch-stop would have been -2.9%, which assumes a fill at 1,065 on a day it hit 965. Next-session entry never fills (opened at 945). The 1,200 add-on and target 1,280 were never touched.
- **Macro calls.** Brent (yfinance `BZ=F`): 83.71 on 20 May 2024, 77.52 on 4 Jun, low 76.75 that day, high 85.01 in the window. The 91.29 target by 4 Jun failed. 91.29 was first touched on 6 Mar 2026. The "eventual 138" was not reached: the high to 25 Nov 2026 is 126.10 (30 Apr 2026). The 82.78 correction level was touched (low 76.75). Natural gas (`NG=F`): 2.751 on 20 May 2024. The dip came (low 1.856 on 29 Jul 2024), but the high in the window is 3.159 on 11 Jun and it closed Aug at 2.127. 3.8 was first touched on 20 Dec 2024, four months late. Continuous futures jump at each roll, so these highs and lows carry roll noise.
- **D INOV.** Reference 137, last close 157 on 25 Nov 2026 (+14.6%; index -15.4% over the same dates). Support 118: one close below it (117 on 19 Oct, low 116), then it recovered. Risk limit 100: never touched. Base target 175: touched on 20 Nov (high 191), but the best close was 167. Today 157 is above the 135-142 "watch and hold" band and below the 176-182 "take part profit" band, so neither action band is active. The 191 high on one day against a 167 best close is a spike worth a look before trusting it.
- **D VIVA.** Reference 42, last 28 (-33.3%). It closed below the 41-42 support on 9 Oct and below the 35 "thesis void" level on 16 Oct. It has closed under 35 on 28 of 35 sessions. The 63-64 bull trigger was never close (best high 52 on 12 Oct, best close 45). Stance was "watchlist", so nothing to score as a trade. I did not map the 45/40/15 scenario probabilities to prices because the scenario price ranges were not transcribed.

## What this does not show
- **Tiny sample.** 8 scored calls and 2 open memos, from 3 publication dates (plus the D memos' cut-off). Nothing here is an edge or the lack of one.
- **Survivorship.** These are the PDFs Rassam happened to keep. Reports that were never kept, or kept because they looked good, are unknown.
- **Optimistic fills.** Publication-day fills assume the PDF was out before the session. Zone mid fills and stop-vs-TP order inside a single day are assumptions. Close-stops exit at the close, not the next open, which would be worse in a gap.
- **Market regime.** The 2026 calls came into a falling market (index -21% over the WIFI window, -15.4% since 7 Oct). A call that is wrong on direction and a call that is right but met a falling market look the same here.
- **No position sizing,** no portfolio view, no dividends in the returns (GJTL's pre-dividend call is scored on price only).
- **Data.** The Brief closes match yfinance `.JK` closes for MEDC, MAPA, WIFI, BUMI and AGII (608 sessions each, all within 1 IDR), and the index matches `^JKSE` (607 sessions, 0.0% difference). That shows internal agreement, not an independent check against the IDX official files.
- **Not checked:** the PDF text itself (transcribed by the caller), the WIFI 2,290 close, the true publication time of each PDF, intraday order of events inside a day, and the D scenario price ranges.
