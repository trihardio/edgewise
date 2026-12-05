---
type: concept
status: draft
family: Quant
aliases: ['Index effect', 'Index inclusion effect', 'Index addition effect', 'Index reconstitution', 'LQ45 additions', 'MSCI rebalance']
tags: [concept, quant, event-driven, index, idx, flows]
source: claude
updated: 2026-12-05
---
# Index Rebalancing Effect

## Definition
When a stock joins an index, funds that track the index must buy it. When it leaves, they must sell it. The
**index rebalancing effect** (or index effect) is the abnormal return around those changes: additions tend to rise
and deletions to fall. The trade is to buy an addition, or avoid a deletion, before the index funds trade.

Event-study measure. For stock i on day t, with market-model parameters (a, b) fitted on a window before the event:

AR(i, t) = R(i, t) − (a + b x R(market, t))

The cumulative abnormal return CAR(t1, t2) is the sum of AR over the window. Day 0 is the **announcement** day. The
**effective** day, when funds actually trade, comes later. The two must never be mixed.

## Objective detection rule
1. Event list with two dates per change: announcement A and effective date E, with the timestamp of the notice.
2. A tradable rule enters at the close of A (the first close after the news is public) and exits at a fixed day. A
   second rule enters at A and exits at the close before E (the run-up to the fund trades). Both use only bars that
   closed after the notice.
3. Measure AR against a benchmark fitted before A. Report the mean and the median, and count events by year.
4. Any window that starts before A measures what happened before the news. It cannot be traded.

## Parameters
Estimation window for the market model (for example 250 to 30 days before A), event window, benchmark, entry and exit
day, minimum liquidity, costs.

## Variants and where schools disagree
- **Price pressure** (Harris and Gurel, 1986): the rise is temporary, caused by funds' forced demand, and reverses
  after a few weeks (the reversal is from secondary summaries of the paper: unverified).
- **Downward-sloping demand curves** (Shleifer, 1986): the rise is permanent, because a stock has no perfect
  substitute and added demand moves the price for good.
- **Investor awareness** (Chen, Noronha and Singal, 2004): additions rise permanently, deletions show no permanent
  fall. They attribute the gap to a change in how many investors know the stock.
- **Disappearing effect** (Greenwood and Sammon, 2025): the S&P 500 addition effect fell from an average of 7.4% in
  the 1990s to under 1% over the past decade, and the deletion effect from large negative figures in the 1990s to 0.1%
  on average in 2010-2020, although the share of money tied to the index rose. They find a similar decline for other
  index families. (Their summary and working-paper versions give slightly different figures; the abstract of the
  published version is quoted here.) Arbitrage and earlier trading by other investors are the usual explanations.
- A later paper by Kumar, Lawrence, Prakash and Rodriguez (2023, *Journal of Banking and Finance*) says a different
  method finds a permanent response for both additions and deletions (from a search summary: unverified).

## Pitfalls
- **Run-up before the news.** Index rules choose stocks by recent size and liquidity, so candidates have often risen
  already. A study window that starts before A shows a gain that nobody could trade.
- **Announcement against effective day.** Most of the move can be before E. Buying on E may buy the top.
- **Index families differ.** S&P 500 changes are chosen by a committee. IDX LQ45 and MSCI changes follow published
  rules, so the list of candidates is partly predictable, which moves the gain earlier.
- **Few events.** An index with three to six additions a year gives one or two dozen events in a decade. Judge it
  with a confidence interval, not a mean.
- **Overlap** with other events (earnings, dividends, a second index changing on the same day).
- **Costs.** One-day gains are small beside 0.40% fees and slippage (see [[2026-11-27 Time-series tests on IDX]]).

## Data required
For each index: the list of constituents with the announcement date, the effective date and the reason (rule or
discretion). Daily bars for each stock and for a benchmark. For LQ45, IDX publishes the lists on `www.idx.id`
(GetStockUploader files). MSCI publishes its changes on its own site; no free full history was found for Lemma.

## In Lemma
Measured in the round 8 events scout, section 3 of [[2026-12-05 Strategies round 8, new sources and structure]]
(scout only, 2018 on, nothing built):
- **LQ45 additions:** dropped. The note records "gain is on the first day, 3-6 a year". It does not say whether "first
  day" means the announcement or the effective day (unverified reading: a gain that arrives on the first day leaves
  nothing to buy afterwards, and 3-6 events a year is too few to test).
- **MSCI additions:** dropped. "No free history; Indonesian additions frozen."
- Data check while writing this note (not a result): the scout file
  `data/results/research/round8/scout-idx-events/lq45_changes_2018plus.csv` has 35 change rows from 2019-07-25. Its
  announcements fall in January, April, July and October, in "Evaluasi Mayor" and "Evaluasi Minor" rounds. Its counts
  of additions by year are 3 (2019), 6 (2020), 6 (2022), 4 (2023), 6 (2024), 7 (2025), but 51 for 2021 and 135 for
  2026. Some 2026 lists in the companion file `lq45_evaluations_2018plus.csv` hold 31 to 117 names rather than 45, so
  the 2021 and 2026 counts look like parsing or format problems. Fix and recount before any test (unverified).
- IDX's own evaluation schedule changed around 2024: older sources say February and August, a 2024 news report says
  February, May, August and November (unverified; the official guide was not read).

## Sources (checked 2026-12-05, abstracts and bibliographic records only)
- Greenwood, R. and Sammon, M. (2025). The Disappearing Index Effect. *Journal of Finance* 80(2), 657-698.
  https://ideas.repec.org/a/bla/jfinan/v80y2025i2p657-698.html
- Harris, L. and Gurel, E. (1986). Price and Volume Effects Associated with Changes in the S&P 500 List. *Journal of
  Finance* 41(4), 815-829. https://econpapers.repec.org/RePEc:bla:jfinan:v:41:y:1986:i:4:p:815-29
- Shleifer, A. (1986). Do Demand Curves for Stocks Slope Down? *Journal of Finance* 41(3), 579-590.
  https://ideas.repec.org/a/bla/jfinan/v41y1986i3p579-90.html
- Chen, H., Noronha, G. and Singal, V. (2004). The Price Response to S&P 500 Index Additions and Deletions: Evidence
  of Asymmetry and a New Explanation. *Journal of Finance* 59(4), 1901-1930 (some indexes list the last page as 1929).
  https://econbiz.de/Record/the-price-response-to-s-p-500-index-additions-and-deletions-evidence-of-asymmetry-and-a-new-explanation/10005334684
- IDX Index guide for IDX80, LQ45 and IDX30 (selection criteria; seen in a search result, not read):
  https://idx.id/media/i2sd4vsk/appendix-index-guide-methodology-idx80-lq45-and-idx30.pdf

## Links
[[Merger Arbitrage]] · [[Statistical Arbitrage]] · [[Market Breadth]] · [[Short-Term Reversal]] ·
[[Time-Series Tests for Trading]] · [[Probability and Statistics for Trading]] · [[Quant]]
