---
type: concept
status: draft
family: Quant
aliases: ['Turn of the month', 'TOM effect', 'Monthly effect', 'Payday effect', 'Day-of-week effect', 'Calendar effect']
detector: not built (the DSL has weekday(tz) and hour(tz) but no day-of-month function)
tags: [concept, quant, anomaly, calendar, seasonality, idx]
source: claude
updated: 2026-11-27
---
# Turn-of-the-Month Effect

## Definition
Stock returns are higher around the end of one month and the start of the next, and lower in the rest of the month. A common window is the
last trading day of the month plus the first three to four of the next. A rule: hold only on the window days.

$$\bar r_{TOM} - \bar r_{other} > 0 \qquad \text{TOM} = \{-1, +1, +2, +3\}\ \text{trading days around month end}$$

The related **day-of-week effect** says some weekdays (often Monday) have lower returns. It is a separate calendar effect and is weaker.

## Why it should work
- **Flows (the main explanation).** Salaries, pension and fund contributions arrive at month end and start, and funds buy when cash arrives.
  A McConnell and Xu (2006) line in the search results links it to return reversals around month-end liquidity needs.
  A University of Indonesia study says investment managers buy more at the turn to improve portfolio performance.
- **Window dressing / reporting dates** push the same way (a standard idea; not tested here).
- **Behavioural?** Mild. It is mostly a cash-flow timing story.
- It can vanish once people trade on it, or once the flow pattern changes (more automated investing, different pay dates).

## Evidence in the literature
- Ariel (1987), "A Monthly Effect in Stock Returns", *Journal of Financial Economics* 18(1), 161-174. CRSP value- and equal-weighted indexes
  1963-1981: returns in the first half of the month higher than in the second half.
- Lakonishok and Smidt (1988), "Are Seasonal Anomalies Real? A Ninety-Year Perspective" (*Review of Financial Studies*; title and venue from memory,
  the search returned only a description). DJIA 1897-1986: returns from the last trading day of the month through three days later are
  significantly higher than on other days.
- McConnell and Xu (2006, as cited): the effect persists over 1987-2005 and is not confined to small or low-priced stocks.
- A study of the CRSP indexes reports the older "first-half" monthly anomaly weakened while a turn-of-month effect appeared (search summary).
- **Size of the effect:** I did not verify a percentage in this session. Do not quote one.
- **Decay.** McLean and Pontiff (2016, *Journal of Finance* 71(1), 5-32): about 32% lower bound across 97 predictors (excerpt only). Calendar effects
  are widely known; expect less than the 1897-1986 numbers.

## Emerging markets / Indonesia evidence
Several Indonesian studies, small, abstract-level, GARCH or dummy-variable regressions; results lean positive for the turn but are not uniform.
- Universitas Indonesia study (ICMR vol 4 iss 1): effect found in IHSG, sector indexes and LQ45 stocks, around the last two and first four
  trading days of the month; date not shown.
- Bagana and Himmawan (2018, *Jurnal Bisnis dan Ekonomi*): IHSG daily returns 2000-2017, GARCH, positive and significant effect on turn-of-month days.
- Dewi and Setiawan (UGM thesis, 2015): 2005-2014, no monthly seasonality in IHSG, LQ45 or JII but an **early**-turn-of-month effect in all three.
- Day of week on IDX: mixed. A Monday effect in 1999-2005 data faded by 2005; later studies (2003-2007, 2016, 2017-2022) mostly find none.
- No net-of-cost trading test found.

## How it backs a confluence in Edgewise
Hypothesis, and a weak one. A calendar window is at best a **timing tilt** on a strategy that already has an edge:
- Entry filter: take a daily signal only when the day-of-month is within the window. Needs a new DSL function (`dom()` or the trading day of
  the month). Not available now. The DSL has `weekday(tz)`, e.g. `weekday('Asia/Jakarta') != 0` (skip Mondays), which is the day-of-week version.
- Costs decide. An IDX round trip costs about 0.4% in fees plus slippage and ticks, about 1.3% measured by the vault. A five-day hold earning a
  fraction of a percent loses to that. The effect can only help as a **tilt** on trades Edgewise takes anyway (fewer trades, similar gain),
  not as a stand-alone strategy. Holding periods of swing (up to 6 months) make the window a rounding error.
- Breadth gate first: a calendar tilt in a falling market is not an edge ([[Market Breadth]]).

## In Edgewise
- Function: not built (no day-of-month function; `weekday(tz)` exists).
- Who reads it: strategy-lab designer and edge-critic (any calendar filter is a trial: count it), backtest validator (test the filter out of
  sample, with costs, on the market the effect was claimed for), screener (not needed), research technicals (context for flows around month end).
- Measured on IDX: see [[2026-11-27 Quant anomalies on IDX]]

## Sources
- Ariel 1987 and Lakonishok and Smidt 1988 (via secondary descriptions): https://dspace.mit.edu/handle/1721.1/48463 ; https://core.ac.uk/download/215534909.pdf ; https://summit.sfu.ca/_flysystem/fedora/sfu_migrate/655/GAWM%202008%2C%20Ramsundhar%2C%20S..pdf (checked 2026-11-27; originals not retrieved)
- McConnell and Xu context: https://docs.lib.purdue.edu/ciberwp/43 (named in results; not read)
- Indonesia: https://scholarhub.ui.ac.id/icmr/vol4/iss1/5 ; https://garuda.kemdiktisaintek.go.id/documents/detail/1308402 ; https://etd.repository.ugm.ac.id/penelitian/detail/86769 ; Monday effect: https://journal.ugm.ac.id/jieb/article/download/54377/29153 ; https://ejournal2.undip.ac.id/index.php/ijb/article/download/18182/11513 (checked 2026-11-27)
- McLean and Pontiff 2016: https://econpapers.repec.org/RePEc:bla:jfinan:v:71:y:2016:i:1:p:5-32 (checked 2026-11-27)
