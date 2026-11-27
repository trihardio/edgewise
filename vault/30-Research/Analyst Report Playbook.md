---
type: research
status: draft
market: idx
tags: [research, idx, references, report-format, playbook]
source: claude
updated: 2026-11-26
---
# Analyst Report Playbook: what six paid reports teach, and what they get wrong

Rassam sent six PDFs on 2026-11-26 and asked Claude to learn from them, copy what is worth copying and improve the
stock summaries, the bots and the screener. This note is the read of all six: the method each one uses, the errors
found when the numbers were checked, and the report form Edgewise now follows. The outcome of the calls they made is
measured separately in [[2026-11-26 Scorecard of the reference reports' calls]].

## Verdict
- **Copy the two "Road to Bagger" memos (INOV, VIVA).** They separate fact from judgement, test the quality of the
  profit before using a P/E, give scenarios with conditions, and say what would change the view. Their arithmetic
  checked out (below).
- **Copy Fortis's plan form** (buy area, scale in, target, stop on a close, trade state) and Blockworks' honesty
  ("what can be said from the data provided").
- **Do not copy the WIFI report or the 2024 swing newsletter as analysis.** The WIFI report has a stale macro page
  and levels that contradict each other between pages. The newsletter gives a chart and a story per pick and no
  evidence. Both are useful only as examples of form and as a checklist of what to audit.
- **The lesson that matters most:** a cheap-looking ratio is the start of the work. INOV's profit was 84.5% from an
  associate, VIVA's was a one-off debt cancellation. Edgewise now runs that test on every IDX stock
  ([[Earnings Quality]], `edgewise.research.quality`).

## The six sources
| # | Source | Date | What it is |
|---|---|---|---|
| 1 | Creepy Stocks, "Speed Swing Forecast, Monthly Swing" | 20 May 2024 | 7 pages, five swing picks (RAJA, MEDC, AGII, MAPA, GJTL), each under a commodity or index story |
| 2 | "WIFI 2026 Research Client", MFA Research Desk for Creepy Stocks | March 2026 | 7 slides: macro, sector rotation, company, Elliott plan, analyst targets, a perpetuity valuation |
| 3 | Fortis "IHSF Trading", BUMI and DSSA | 12 Oct 2026 | one page per stock: structure, broker flow, plan |
| 4 | Blockworks "TRON (TRX) Deep Research" | 18 Oct 2026 | 10 pages, fundamentals, price history, risks, scenarios, 28 footnoted sources |
| 5 | Creepy Stocks "Road to Bagger Analyst Step 1", INOV | data to 7 Oct 2026 | 31 pages: 15 sections and 15 chart appendices |
| 6 | Creepy Stocks "Road to Bagger Analyst Step 1", VIVA | data to 7 Oct 2026 | 23 pages: a debt-restructuring special situation |

Sources 3 and 4 were first read on 2026-11-25 (memory note `stock-analysis-pdf-references`).

## What each one does well
**INOV memo.** A header table (reference price, 12-month target, upside, rating out of 10). A component table that
grades growth, margin, earnings quality, balance sheet, governance, valuation and technicals, each with its one piece
of evidence. An earnings-quality test: H1 2026 net profit Rp43.92B contained Rp37.10B from associates, so pre-tax
profit without it was Rp8.92B. Three balance-sheet risks named with the number behind each (refinancing, currency,
working capital). Related-party balances as a share of assets. EPS as three scenarios per period. Price targets as
scenarios, each with the condition that must hold. A bull-against-bear table where every positive has its rebuttal
beside it. "What changes the view" as upgrade and downgrade triggers with numbers. An action plan by price band. A
ten-line monitoring list with a wanted threshold and an alarm for each metric. A method, limits and source list.

**VIVA memo.** Everything above, plus the tools for a company in court-supervised restructuring: a "tempting market
story against fact test" table (P/E 0.6x is "misleading" because the EPS is a debt-cancellation gain), parent equity
against total equity, obligation-adjusted enterprise value, a table on how to read the auditor's opinion, scenario
probabilities stated as judgement, the order in which evidence must arrive, and a readiness score (13 of 35).
See [[Special Situations (PKPU)]] and [[Balance Sheet Stress]].

**Fortis.** Structure, then flow by broker with size and average price, then the plan. The stop is a close below a
level, not a touch. Three trade states: Watchlist, Active, Running.

**Blockworks.** Verdict first as five bold-led insights. Scenarios without a point forecast. A dashboard of indicators
to monitor that maps to the scenarios. It says twice what the data cannot show.

**WIFI report.** The top-down order is right: world, sector, company, chart, valuation. The Elliott plan states a
confirmation level and an invalidation level.

**2024 newsletter.** Buy zones in two or three steps, a stop named as a breakdown level, two targets, a holding
period and a risk label on every pick.

## What the audit found
Every figure below was recomputed from the numbers printed in the PDFs.

| Source | Check | Result |
|---|---|---|
| INOV | market cap 137 x 1.808B shares | Rp247.7B, matches |
| INOV | P/E 2026E 137 / 32.8; 2027E 137 / 27.5; P/B 137 / (365.52B / 1.808B) | 4.2x, 5.0x, 0.68x, all match |
| INOV | associates' share of H1 profit 37.10 / 43.92; pre-tax without it 29.38 - 20.46 | 84.5% and Rp8.92B, match |
| INOV | final rating 6.2 against the eight dimension scores | the plain average is 5.7; the weights are not disclosed |
| INOV | target Rp175 against base EPS 2027 Rp27.5 | implies a P/E of 6.4x; the memo never states the multiple |
| VIVA | score 1.5+1+1+3+2+2+2.5; EV/EBITDA 4.66T / 132.12B; PKPU 3.42T / CFO 91B | 13 of 35, 35.3x, 37.6x, all match |
| VIVA | Rp500B haircut per share, 500B / 16.464B shares | Rp30.4, matches "about Rp30" |
| WIFI | "Fed Funds Rate 5.25-5.50%, Hold" in a March 2026 report | wrong: the target range after the 18 March 2026 meeting was 3.50-3.75% ([Federal Reserve](https://www.federalreserve.gov/newsevents/pressreleases/monetary20260318a.htm)). The macro page is a stale template. |
| WIFI | wave D target | 2,230 on page 4, "1945 (already filled)" on page 6 |
| WIFI | target E | 3,430 and 4,690 on page 4, "2.450 (109.2%)" on page 6 |
| WIFI | stop | close below 1,905 on page 4, below 1,845 on page 6 |
| WIFI | company name on page 6 | "Solusi Sinergi Digimon Tbk" |
| WIFI | valuation 1.234T / (12% - 5%) | Rp17.63T, arithmetic right; the method is weak, see [[Gordon Growth Valuation]] |
| WIFI | "far above the current market cap" | the market cap is never stated, so the claim cannot be checked from the report |
| WIFI | "consensus" of analysts | four brokers, one with no target |
| WIFI | sector rotation by cycle stage | the published evidence is against it, see [[Sector Contribution]] |
| Newsletter | oil page | the same text and chart are reused for RAJA and MEDC |
| Newsletter | AGII under "natural gas" | AGII (Samator Indo Gas) sells industrial gases such as oxygen and nitrogen; a higher natural-gas price is a cost for it, not revenue (from general knowledge, check the company profile before relying on it) |
| Newsletter | "will certainly... reach its all-time high at 138" | certainty language, no probability, no invalidation for the macro call |
| Newsletter | disclosure | the publisher buys its own picks and refers readers to a broker: an incentive to keep readers trading |

## The report form Edgewise follows
For an IDX stock summary (the Brief's Stock analysis tab, the Research Analyst bot, `agents/_desk/report.md`):

1. **Verdict box.** Stance in one word (buy zone reached, watchlist, avoid), reference price and date, what is wrong,
   what to do. No target without the scenario it belongs to.
2. **Component table.** Growth, margin, earnings quality, balance sheet, valuation, technicals, flow: one grade and one
   number each.
3. **Earnings-quality test before any P/E.** Operating profit against pre-tax profit, the share that came from
   associates or one-off items, profit against cash from operations. If the test fails, the P/E is shown as
   "not usable" with the reason.
4. **Balance-sheet stress.** Liabilities against market value, short-term debt against cash, owners' equity against
   total equity, obligation-adjusted EV/EBITDA.
5. **Story against fact.** Each tempting claim (cheap P/E, equity turned positive, cash flow up 500%, a political
   connection) with the number that tests it.
6. **Scenarios with conditions**, never a single target. Probabilities only when labelled as judgement.
7. **Technical map.** Levels in a table with what each one means; forward arrows are projections, not fair value.
8. **Plan in Fortis's form** and an **action table by price band**.
9. **What changes the view.** Upgrade and downgrade triggers with numbers.
10. **Monitoring list.** Metric, wanted threshold, alarm, and where the number comes from.
11. **Method, limits and sources.** What was read, what could not be checked.

Rules that travel with the form:
- **A political or group connection gets no value** until it shows in a signed contract, revenue, margin or cash
  (both memos apply this rule).
- **An auditor's clean opinion is not a clean balance sheet.** Read the going-concern paragraph and the key audit
  matters.
- **Recompute every ratio from the statements.** Do not accept a printed ratio.
- **A report that contradicts itself between pages loses its levels.** Use the chart, not the text.

## How the reports draw their charts
All six use the same small kit: a daily chart, two moving averages (20 and 50, sometimes 100 and 200), trend lines
and parallel channels, Fibonacci retracements of the last big swing (38.2%, 50%, 61.8%, 78.6%) with extensions
(127.2%, 141.4%) for targets, wave labels (1-2-3 or A-B-C-D-E), horizontal zones drawn as boxes, and a forward arrow
with the percentage and the number of days. Pattern by pattern:

| Chart | What was drawn | Entry logic | Stop logic |
|---|---|---|---|
| RAJA (May 2024) | converging trend lines (a triangle), moving averages bunched, Fib 61.8% and 78.6% above, 127.2% extension | buy the retest of the breakout box | below the rising line |
| MEDC (May 2024) | rising channel, pullback to the moving averages and a horizontal level, two arrows (up 39%, down 11%) | buy at the level inside the channel | below the lower horizontal |
| AGII (May 2024) | break of a falling line after a long base, pullback to the 78.6% retracement of the breakout leg | buy the pullback in three steps | below the base (the 100% line) |
| MAPA (May 2024) | long rising channel, steep down line from the top, downside extensions | buy the lower channel area in a falling stock | below the channel |
| GJTL (May 2024) | A-B-C-D-E labels along a rising support line and the 200-day average | buy D at the line | below the line |
| WIFI (Mar 2026) | A-B-C-D-E, a grey rising band, Bollinger(10), 50-day average, Fib of the rally | buy D at the band and the 38.2% level | close below the band |
| BUMI (Oct 2026) | horizontal zones, a dip below the zone that closed back inside with a hammer | buy the reclaimed zone | close below the dip's low |
| DSSA (Oct 2026) | higher lows, inverse head and shoulders, neckline 1,130 | buy the pullback, add on the breakout | close below the right shoulder |
| INOV, VIVA (Oct 2026) | 20- and 50-day averages, wave numbers, Fib levels, channel, three forward arrows | none: levels are a risk map | the memo's "thesis void" level |

What Edgewise has measured about these tools is in [[Chart Patterns]], [[Trend Line]], [[Fibonacci Retracement]],
[[Elliott Wave]], [[Candlestick Patterns]] and [[Support and Resistance]]. In short: none of them showed an edge
alone on IDX daily bars, and [[Market Breadth]] decides whether a long entry pays. So the charts are used here the
way the two memos use them, as a map of where the thesis is wrong, not as the reason to buy.

## Related
[[Earnings Quality]] · [[Balance Sheet Stress]] · [[Gordon Growth Valuation]] · [[Special Situations (PKPU)]] ·
[[Bagger Readiness Score]] · [[Scale-In and Stop on Close]] · [[Sector Contribution]] · [[IDX Stock Analysis Metrics]]
· [[Valuation Ratios]] · [[Quality and Profitability]]
