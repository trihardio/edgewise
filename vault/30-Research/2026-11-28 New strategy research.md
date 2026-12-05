---
type: research
status: draft
tags: [research, idx, crypto]
source: claude
updated: 2026-11-28
---
# New strategy research, IDX and crypto (2026-11-28)

Question: which strategy ideas have published or well-documented evidence, can be coded from free data, and were not
already tried here? Nothing was backtested in this note. No code or strategy file was touched. Every idea below is a
candidate with one pre-declared test, not an edge.

**Honest summary.** The IDX evidence is thin: the Indonesian literature found is mostly master's theses and small event
studies, and the global papers are mostly US or developed-market. The IDX ideas are therefore filters on strategies that
already work (sector gate, continuity gate) rather than new stand-alone strategies. For crypto the evidence is better but
points at the bet Edgewise already has (long daily trend), so the new content is a slower ensemble, a cross-sectional
2-4 week momentum sleeve, and a funding filter. Each OOS look still adds to the trial count in
[[Deflated Sharpe Ratio and Backtest Overfitting]] (26 to 67 trials were already counted on 2026-11-27).

Already measured and not repeated here: [[2026-11-27 Quant anomalies on IDX]] (reversal, MAX, IVOL, Amihud, 52w-high
nearness, per-stock TSMOM, turn-of-month all failed; high-volume premium held as a relative effect; cross-sectional
12-1 momentum on IDX: top quintile +1.01% a month OOS vs +0.79% universe, inconclusive),
[[2026-11-27 Time-series tests on IDX]], [[2026-11-26 Four new IDX ideas, event study]],
[[2026-11-26 Why known setups fail on IDX]], [[2026-11-26 Foreign flow as a filter on IDX trend entries]],
[[2026-11-26 IDX earnings-quality sweep]], [[2026-11-28 Why the IDX strategies gave no picks]],
[[2026-11-28 IDX strategies round 5]], [[2026-11-28 Crypto strategy lab]], [[2026-11-28 Crypto pump and dump study]].

DSL fact that shapes every idea: the DSL (`docs/strategy-dsl.md`, 129 functions) reads one symbol, plus `btc(expr)` for
BTC and `breadth(n)` for IDX. It has no cross-sectional rank, no sector read, no funding or open-interest read, no
calendar-month function and no external-symbol read. Each idea says which new function it needs; each such function
needs a causality test like `tests/test_btc_context.py`.

## IDX ideas (ranked)

### I1. Sector momentum gate on the trend entries
- **Mechanism:** industry returns persist, and much of single-stock momentum is industry momentum. The other side is
  slow-moving institutions rebalancing sector weights gradually, and retail chasing single names inside a sector that is
  already leading.
- **Rule sketch (daily, long only):** keep the existing entry (for example `idx-52w-high-hold-v8`,
  `idx-calm-uptrend-v3`). Add one rule: the stock's sector is in the top 3 of the 11 IDX-IC sectors by equal-weight mean
  126-session return of its liquid members, read at the signal close. Stop, exit and hold stay as in the base strategy.
  New DSL function: `sector_rank(n)` (rank 1 = strongest), built from `src/edgewise/quant/sectors.py` and the liquid mask.
- **Data and source:** daily bars from Yahoo (`.JK`), the IDX-IC sector label already in `quant/sectors.py`. Limit: that
  label is today's sector applied to the whole history (stated in the file), so sector moves of stocks that changed sector
  are slightly wrong.
- **Evidence:**
  - Moskowitz and Grinblatt, "Do Industries Explain Momentum?", Journal of Finance 54(4), 1999. Industry momentum stays
    profitable after controlling for size, book-to-market and individual momentum; individual-stock momentum loses much of
    its profit once industry is controlled. US stocks; the sample years were not confirmed in this session.
    <https://ideas.repec.org/a/bla/jfinan/v54y1999i4p1249-1290.html>
  - Adrianus and Soekarno, "Determinants of momentum strategy and return in short time horizon: case in Indonesian stock
    market", Int. J. of Trade and Global Markets 11(1/2), 2018, pp. 50-56. Abstract: momentum profit falls with the
    holding period (60-day strategy beat buy-and-hold, 10-day did worse) and sector rotation is significant in explaining
    momentum returns in winner and loser portfolios at all horizons. Only the abstract was read; the sample years and
    sizes were not. <https://ideas.repec.org/a/ids/ijtrgm/v11y2018i1-2p50-56.html>
  - Both are in-sample academic results. Neither is a true out-of-sample test.
- **Different from what was tried:** the 2026-11-27 note tested per-stock 12-month momentum and market breadth. Sector-level
  strength was only described ([[Sector Contribution]], breadth per sector), never used as a trade gate.
- **Main way it fails:** with 11 sectors and a few large ones (banks, coal) the gate may just re-select the same names the
  breadth gate and the 12-month filter already select, so the extra trades removed are few. It also cuts trade count, and
  the 52-week family already has few trades per sample.
- **Pre-declared test:** one variant, top 3 of 11 by 126-session equal-weight return, on `idx-52w-high-hold-v8` and
  `idx-calm-uptrend-v3`, existing IS/OOS split (first 70% of sessions in sample). Pass rule as in the earlier notes: both
  samples, at least 30 trades per group per sample, OOS interval midpoint on the right side of zero versus the unfiltered
  strategy, and demo return (1% risk path) not lower OOS. Count it as one trial.

### I2. Continuity ("frog in the pan") confluence on breakout entries
- **Mechanism:** investors under-react to information that arrives as many small moves and notice a few big jumps. A
  stock that rose through a year of mostly small up days keeps drifting; one that rose on a few jumps does not. The other
  side is inattentive holders selling too early.
- **Rule sketch:** on the existing 52-week-high and turtle-breakout entries add `up_share = sma((close > prev(close,1))*1,
  252)` and `down_share` likewise, with continuity = `up_share - down_share >= 0` (more up days than down days over the
  year; the paper's information-discreteness number is `sign(return) x (share of down days - share of up days)`, lower
  means smoother). Ties (unchanged closes, common on low-priced IDX stocks because of tick size) count as neither. Whether
  the DSL averages booleans like that must be checked; if not, one small function `up_day_share(n)` is needed.
- **Data:** daily bars only (Yahoo).
- **Evidence:** Da, Gurun and Warachka, "Frog in the Pan: Continuous Information and Momentum", Review of Financial
  Studies 27(7), 2014, pp. 2171-2218. Continuous information gives strong persistent continuation that does not reverse;
  discrete information gives weak or negative momentum. US stocks. The working-paper versions report different spreads
  (8.86% vs 2.91%, and 5.94% vs -2.07%), and the published figures were not checked, so no magnitude is claimed here.
  <https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1745247>,
  <https://econpapers.repec.org/article/ouprfinst/v_3a27_3ay_3a2014_3ai_3a7_3ap_3a2171-2218..htm>. No IDX test was found.
- **Different from what was tried:** MAX and IVOL (jumpiness measured by the largest day and by residual volatility) failed
  here and reversed against the US papers. This measures the shape of the path, not its size, but it is the same family,
  so expect a similar risk of failing on IDX.
- **Main way it fails:** IDX is dominated by retail and by large jumps (auto-rejection limits turn news into streaks), so
  the "smooth path" signal may be noise, or reversed as MAX and IVOL were.
- **Pre-declared test:** one variant, 252-session window, rule `up_share - down_share >= 0`, as an added rule on
  `idx-52w-high-hold-v8` and `idx-near-high-squeeze-release-momentum`. Same pass rule as I1.

### I3. Commodity-trend gate for resource stocks (gold first)
- **Mechanism:** earnings of gold, coal and nickel miners follow the commodity price; a rising commodity trend is the
  fundamental reason for a stock breakout. The other side is retail buying the stock late, after the commodity already moved.
- **Rule sketch:** for gold-linked names (candidates `ANTM`, `MDKA`, `BRMS`; check each is in the liquid mask) run the
  existing breakout entry only while gold futures `GC=F` close above their 200-day SMA. Coal names (`ADRO`, `PTBA`, `ITMG`,
  `BUMI`) the same with a coal series. New DSL function: `ext(symbol, expr)`, the general form of `btc()`.
- **Data:** `GC=F` from Yahoo. A coal series on Yahoo (Rotterdam/Newcastle futures) was not verified to exist; check before
  planning coal. LME nickel has no free long daily series that was verified.
- **Evidence:** weak. Indonesian studies (theses and regional journals, snippets only) report that coal and gold prices
  affect the composite index and that coal affects the mining index; CPO and oil links are weak or inconsistent; none tests
  lead-lag or a tradable rule. Example: <https://jurnal.polines.ac.id/index.php/keunis/article/view/5627> (volatility, not
  returns). Treat this as a mechanism-based idea with no tested edge.
- **Different from what was tried:** no cross-asset gate exists in the strategy set; `[[Dollar and Emerging Markets]]`
  covers USD, not commodities.
- **Main way it fails:** too few names. Four gold stocks give well under 30 trades per sample, so the test may be
  unreadable, and the two series (gold 200-day trend and stock 52-week high) are correlated, so the gate may add nothing.
- **Pre-declared test:** gold names only, `GC=F > sma(GC=F, 200)`, on the existing 250-session-high entry; report trade
  counts first and stop if either sample has fewer than 30 trades (then it is untestable, not failed).

### I4. Residual momentum rank (low priority)
- **Mechanism:** rank stocks by return left after removing the market (IHSG) beta over 36 months, skipping the last month.
  This removes market-timing noise from raw 12-month return. Other side: investors who extrapolate total return.
- **Rule sketch:** replace `roc(close,252) > 26.9` with `resid_roc(252,21) > threshold` (threshold fixed in-sample,
  declared before OOS). New DSL function needs the IHSG series (another symbol read) and a rolling regression.
- **Evidence:** Blitz, Huij and Martens, "Residual Momentum", Journal of Empirical Finance 18(3), 2011: residual momentum
  earns risk-adjusted profit about twice that of total-return momentum and is more consistent (US, abstract only read);
  Ehsani and Linnainmaa (2022) argue part of it is other effects. <https://econpapers.repec.org/RePEc:eee:empfin:v:18:y:2011:i:3:p:506-521>
- **Different from tried:** the 12-month filter that held OOS is raw return.
- **Fails if:** on IDX, where most stocks move with IHSG, residual and raw rank are nearly the same list. Cheap check
  first: correlation of the two ranks on the liquid set; if above about 0.9, drop it.
- **Pre-declared test:** the rank-correlation check only. Build the function only if correlation is below 0.9.

### I5. Dividend-month premium (event study first)
- **Mechanism:** stocks earn extra return in the months they are expected to pay a dividend, from demand by dividend-seeking
  investors (price pressure), not from the dividend itself. Other side: investors who sell before the ex-date or ignore it.
- **Rule sketch:** predicted month = the month of the stock's ex-date last year (known at the signal date, no lookahead);
  require ex-dates in that month in each of the last 2 years. Buy at the close before that month starts, with close above
  the 50-day SMA; sell at the last close before the actual ex-date once announced, else the month end. Hold up to about 1
  month. New function: `div_month_due()` from Yahoo dividend history.
- **Data:** Yahoo dividend history for `.JK` tickers. Coverage and ex-date accuracy for IDX were not checked; verify first.
- **Evidence:** Hartzmark and Salomon, "The dividend month premium", Journal of Financial Economics 109(3), 2013, pp.
  640-660. Companies earn positive abnormal returns in months they are predicted to pay. A secondary summary (Alpha
  Architect, early working-paper numbers, not the final article) gives 53 bp a month versus all other stocks and 37 bp
  versus payers in other months, US. <https://econpapers.repec.org/RePEc:eee:jfinec:v:109:y:2013:i:3:p:640-660>.
  Indonesian dividend studies found are announcement-window event studies (for example Frensidy, Josephine and Setyawan,
  2019, 15 firms, 2007-2012) and say nothing about the predicted-month premium.
- **Fit problem:** 37 to 53 bp a month is below the 0.6% round trip and far below the 3-5% target per trade. Only a much
  larger IDX effect (many IDX payers go ex in a narrow May-June window) would pass.
- **Pre-declared test:** event study only, no strategy: mean return from the close before the predicted month to the last
  close before the month's end, for stocks with the same ex-month in the 2 prior years, minus the same window for all liquid
  stocks, by year, 2012 to 2026. Proceed only if the mean excess is above 1.2% (twice costs) in both halves.

### I6. Same-calendar-month seasonality (event study first)
- **Mechanism:** a stock's return in a calendar month predicts its return in the same month in later years (dividends,
  harvest and commodity cycles, fiscal calendars). IDX has strong calendar structure (annual meetings, annual dividends).
- **Rule sketch:** each month-end, rank liquid stocks by their average return in the coming calendar month over the last 5
  years (years -1 to -5, so only closed months); buy the top decile for the month. New function: `seasonal_rank()`.
- **Evidence:** Heston and Sadka, "Seasonality in the Cross Section of Stock Returns: The International Evidence", JFQA
  45(5), 2010, pp. 1133-1160: seasonal global strategies beat non-seasonal ones by over 1% a month, shown for Canada, Japan
  and 12 European countries (not emerging markets, not Indonesia). Linnainmaa and coauthors argue the pattern may reflect
  shared characteristics rather than a calendar effect (as summarised in search results; not read).
  <https://ideas.repec.org/a/cup/jfinqa/v45y2010i05p1133-1160_00.html>
- **Fit problem:** the spread is long-short and the long leg is smaller; one month hold, 0.6% cost. Unlikely to reach
  3-5% net per trade.
- **Pre-declared test:** monthly top-decile mean return minus universe mean, IS/OOS, with the 5-year lookback. Proceed only
  if the long-only excess clears 1.2% a month in both samples. Prior: more likely null.

### I7. Price-limit hit events (event study only)
- **Mechanism:** price limits delay price discovery. Kim and Rhee (Tokyo, 1989-1992) found volatility spillover, delayed
  price discovery and trading interference; the spillover test has been criticised (follow-up work, via search snippet).
  <https://ideas.repec.org/a/bla/jfinan/v52y1997i2p885-99.html>. A UGM master's thesis (2014-2016 IDX data; thesis number
  not identified in the search results, domain `etd.repository.ugm.ac.id`) reports next-day reversal after lower-limit
  hits under the tight 10% regime only.
- **Why only an event study:** a stock locked at the upper limit cannot be bought at the close, the open after it gaps,
  and the limit rules changed several times since 2020 (asymmetric lower limit, later adjustments; see the
  <https://aei.or.id/en/article/understanding-auto-rejection-in-the-indonesia-stock-exchange-mechanisms-and-post-pandemic-adjustments>
  summary, not read in full). The limit in force on each date must be checked from the exchange rules before coding.
- **Pre-declared test:** for liquid stocks that closed at the upper or lower limit, the mean return from the next open to
  the 5th and 20th close, minus the same for all liquid stocks, per rule regime, net of 0.6%. No strategy unless the net
  mean is positive and the lower 95% bound (month-clustered bootstrap) is above zero in both samples. Prior: the weekly-loser
  result in 2026-11-27 (IDX losers keep losing) points against reversal.

## Crypto ideas (ranked)

### C1. Cross-sectional 2-4 week momentum sleeve (long only, BTC filter)
- **Mechanism:** among liquid coins, last 2-4 week winners keep outperforming for about 2-4 weeks, then reverse. Cause
  given in the papers: attention-driven retail flow and slow information spread. Other side: late sellers and contrarians.
- **Rule sketch (daily bars, weekly rebalance Monday 00:00 UTC):** universe `binance_top` (40 coins, add delisted ones);
  rank by 14-day return; buy the top 5 that also close above their 100-day EMA while `btc('close > sma(close,200)')`; exit
  at the next rebalance when a coin leaves the top 10, or on a 3 ATR stop; hold cap 4 weeks. New DSL function:
  `xrank(expr)` (rank of `expr` among the universe at the same close).
- **Data:** Binance klines (free, in repo). Delisted coins: Binance's public archive `data.binance.vision`
  (<https://github.com/binance/binance-public-data/>). Whether delisted symbols stay in the archive was not confirmed;
  list the bucket first.
- **Evidence:**
  - Liu, Tsyvinski and Wu, "Common Risk Factors in Cryptocurrency", Journal of Finance 77(2), 2022: one-, two-, three- and
    four-week momentum earn returns; the factor model is market, size and momentum. Coins above $1m market cap, 2014-2018.
    In-sample factor study. <https://www.nber.org/papers/w25882>, <https://econpapers.repec.org/RePEc:bla:jfinan:v:77:y:2022:i:2:p:1133-1177>
  - Dobrynskaya, "Cryptocurrency Momentum and Reversal", Journal of Alternative Investments 26(1), 2023: about 2,000 coins,
    2014-2020; momentum up to 2-4 weeks, reversal beyond about a month, mostly from past losers.
    <https://publications.hse.ru/en/articles/811744977>
  - Fieberg, Liedtke, Poddig, Walker and Zaremba, "A Trend Factor for the Cross Section of Cryptocurrency Returns", JFQA
    2025: a multi-horizon trend factor (CTREND) over 3,000+ coins; the abstract says it survives transaction costs and
    persists in large, liquid coins. <https://www.cambridge.org/core/journals/journal-of-financial-and-quantitative-analysis/article/trend-factor-for-the-cross-section-of-cryptocurrency-returns/4C1509ACBA33D5DCAF0AC24379148178>
  - Against: Grobys and Sapkota, Economics Letters 180 (2019), 143 coins, 2014-2018, monthly: no significant momentum
    payoff. <https://econpapers.repec.org/RePEc:eee:ecolet:v:180:y:2019:i:c:p:6-10>. A 2023 working paper (Fičura) finds weekly
    reversal only in small, illiquid coins and weekly momentum in large liquid ones
    (<https://wp.ffu.vse.cz/artkey/wps-202301-0003_impact-of-size-and-volume-on-cryptocurrency-momentum-and-reversal.php>,
    snippet only). No peer consensus.
- **Different from tried:** the lab's strategies are per-coin time-series trend. This is relative strength: it holds the
  leaders in a market that is up, not a coin that broke out on its own chart. The screener already shows relative strength
  vs BTC but there is no backtested rule.
- **Main way it fails:** (1) it is the same long-trend bet as Donchian and will correlate with it; (2) turnover: weekly
  rebalance at 0.4% a round trip means a top-5 swap costs a visible share of a 3-5% gain; (3) survivorship: today's top 40
  leans optimistic, which the note [[2026-11-28 Crypto strategy lab]] already flags; (4) the papers' samples end in
  2018-2020.
- **Pre-declared test:** one variant: 14-day rank, top 5 of 40, weekly, hold cap 4 weeks, 100-day EMA and BTC filter,
  survivor and delisted-inclusive universe if the archive allows; IS/OOS by the batch split; report correlation of its
  trade P&L with `crypto-trend-donchian-v2` and grade by `edgewise grades`. Needs 3 confluences to enter (house rule):
  rank, 100-day EMA, BTC filter, plus volume (`rvol(20) > 1.2`) or ADX.

### C2. Slow-lookback Donchian ensemble (weekly-scale trend)
- **Mechanism:** long trends in crypto stay statistically robust; short ones weakened in recent years. Slower entries
  trade less, so costs shrink relative to the gain per trade. Other side: late trend followers selling into strength.
- **Rule sketch:** long when the close is above the prior N-day high for at least 3 of N in {20, 50, 100, 150, 250}, with
  `btc('close > sma(close,200)')`; exit when the close is below the prior 50-day low or on a 3 ATR stop. Daily bars.
  Existing functions only (`donchian_upper`, `prev`, `btc`); the count of lookbacks passing can be written as the sum of
  five boolean indicators.
- **Data:** Binance daily klines, in repo.
- **Evidence:** Zarattini, Pagani and Barbon, "Catching Crypto Trends: A Tactical Approach for Bitcoin and Altcoins", Swiss
  Finance Institute Research Paper 25-80 (SSRN, May 2025, revised Oct 2025): ensemble of Donchian models over many
  lookbacks, up to 20 liquid coins, volatility targeting, costs tested at 0.10%, 0.25% and 0.50%; a secondary summary
  reports 18% net CAGR and 11% alpha over BTC, 2015 to March 2025. Figures are from summaries, not the PDF; the abstract
  says long trends hold up and short ones weakened.
  <https://econpapers.repec.org/RePEc:chf:rpseri:rp2580>, <https://abarbon.com/papers/catching-crypto-trends>.
  Evidence is in-sample design on public data, not a live record.
- **Different from tried:** `crypto-trend-donchian*` use a 20-day entry and 10-day exit. This is a slower, multi-lookback
  version, so it tests whether less turnover raises the per-trade gain without losing the edge.
- **Fails if:** slower entries give worse prices (the lab's own stats: average win about +57%, so entries are already late
  in big trends) and the DD of the larger holds grows. 4 swing strategies already hold one bet; this adds no new bet.
- **Pre-declared test:** the rule above, one variant, same batch and universe as the lab; compare OOS expectancy (R),
  trades per year and demo return against Donchian v2 at 1x and 2x costs.

### C3. Funding and carry filter on the trend longs
- **Mechanism:** when futures trade far above spot (high funding, high carry), leveraged longs are crowded. The BIS paper
  finds high carry predicts price crashes. Other side: leveraged retail longs.
- **Rule sketch:** on `crypto-trend-donchian-v2` and `crypto-squeeze-breakout` add: skip the entry when the 7-day mean
  8h funding of the coin's perpetual is in its top decile of the past 180 days (or annualized above a fixed level declared
  in advance); optionally exit an open long when it reaches the top 2%. New DSL function: `funding(n)` from Binance
  funding history.
- **Data:** Binance USD-M funding rate history via the public API and monthly `fundingRate` files in the public archive
  (<https://github.com/binance/binance-public-data/>; the `fundingRate` path for the `um` market was listed by a community
  tool, not checked file by file). Coins' perps start 2019-09 onward, later for newer coins.
- **Evidence:** Schmeling, Schrimpf and Todorov, "Crypto carry", BIS Working Paper 1087 (April 2023, revised Oct 2025):
  carry averages above 10% a year, varies up to 60%, and high carry predicts crashes; the abstract speaks of price crash
  risk, not average returns. <https://www.bis.org/publ/work1087.pdf>. Blog evidence on funding as a contrarian signal is
  contradictory (one 197-observation Dec 2025 to Feb 2026 test found the contrarian reading backwards,
  <https://askrubyai.github.io/blog/posts/2026-02-14-funding-rate-contrarian>); no peer-reviewed out-of-sample test of a funding
  trading rule was found. Rate this moderate-low.
- **Different from tried:** funding is only a cost in the engine today (0.01% per 8h), never a signal.
- **Fails if:** in a trend, funding is high in every strong run (it is the same information as the breakout), so the filter
  removes the best trades; crash protection may cost more upside than it saves.
- **Pre-declared test:** skip entry when 7-day mean funding is in the top decile of its own past 180 days, on Donchian v2
  only, IS then OOS; report the removed trades' mean R and the max drawdown change. Keep only if OOS expectancy does not fall
  and max drawdown improves.

## Existing strategies that could be improved

| Strategy file | Change | Source and strength |
|---|---|---|
| `strategies/idx-52w-high-hold-v8.yaml`, `idx-52w-high-hold-alt-v3.yaml`, `idx-calm-uptrend-v3.yaml` | Add the sector gate I1 (top 3 of 11 sectors by 126-session return) as a rule, not a confluence. | Moskowitz and Grinblatt 1999; Adrianus and Soekarno 2018. In-sample academic evidence; one trial. |
| `idx-52w-high-hold-v8.yaml`, `idx-near-high-squeeze-release-momentum.yaml` | Add the continuity rule I2 (more up days than down days over 252 sessions). | Da, Gurun and Warachka 2014. US only; same family as MAX/IVOL that failed here. |
| `strategies/crypto-trend-donchian-v2.yaml` | (a) test the multi-lookback ensemble C2; (b) funding filter C3; (c) run on a delisted-inclusive universe to measure survivorship. | Zarattini et al. 2025; BIS 1087; survivorship is flagged in the lab note. |
| `strategies/crypto-trend-donchian-v2.yaml` sizing | No volatility-targeting change. Sizing is already risk-per-trade with a 3 ATR stop at 1% risk, which scales position inversely to volatility, and [[Volatility Targeting and Managed Portfolios]] found no gain here on IDX. The paper's volatility targeting sits at portfolio level (25% target, monthly rebalance of up to 20 coins); the only portfolio-level piece Edgewise lacks is a cap on correlated open crypto trades. | Zarattini et al. 2025 (summary only). |
| `strategies/crypto-trend-donchian-v2.yaml` exit | One candidate to test, not a recommendation: a slower exit (20-day low instead of 10). A secondary summary of the Zarattini and Antonacci industry paper reports a 20-day entry with 40-day exit bands (US industry portfolios, 1926-2024), not crypto. | <https://concretumgroup.com/a-century-of-profitable-industry-trends/>. Weak: different market. Costs a trial; do only if C2 passes. |

Caveat on all rows: [[2026-11-27 Quant anomalies on IDX]] says the OOS period is "spent" for the trend family and that no
strategy reaches DSR 0.95 once the trials counted are included. Any further OOS look on the same strategies raises the
trial count; prefer testing on a new, untouched period (the data after 2026-11-28) or on new instruments.

## What to skip
- **LQ45 / MSCI index inclusion:** Indonesian studies (snippets, 24 to 25 events) show the abnormal return on the first day
  after the announcement and no later drift. A bought-after-announcement trade has nothing left, and the list of events needs
  the exchange's announcements.
- **Ramadan / Lebaran seasonality:** results are mixed (for example Ahmad and Utami 2019 found no anomaly for LQ45,
  <https://maksi-feb.mercubuana.ac.id/wp-content/uploads/2022/06/15_Ahmad-_-Utami.pdf>) and there are only about 15 Ramadans
  in the daily history.
- **IDX IPO long-run underperformance:** a 2025 study of 190 IPOs found the median 1-year return -22.5% but a positive mean
  (<https://ideas.repec.org/a/sae/globus/v26y2025i1p101-119.html>); trading it needs a short, and first-day limit-up streaks
  cannot be bought.
- **IDX overnight momentum, IDX short-term reversal:** a 2026 study found mixed overnight dynamics; reversal already failed
  here; a daily in-and-out trade pays 0.6%.
- **IDX broker summary, buyback or rights-issue event lists:** broker summary is paid; corporate-action lists need
  exchange disclosure pages that were not verified as free and scriptable.
- **Crypto day-of-week and weekend effect:** mixed. A Monday effect found for BTC in some studies and not for other coins,
  and later studies find differences in volatility, not returns (<https://ideas.repec.org/a/eee/finlet/v31y2019ics1544612317307894.html>).
- **Crypto funding rate as a stand-alone contrarian signal:** blog-level evidence only, contradictory (see C3).
- **Crypto open-interest signals:** Binance's open-interest history API is short, the daily archive's open-interest path was
  reported by a user as odd (<https://github.com/binance/binance-public-data/issues/211>), and no peer evidence was found.
- **Crypto cash-and-carry (spot long, perp short):** hedged, so not a directional trade; BIS reports average carry above
  10% a year but returns are a slow income stream, not 3-5% or 10-15% per trade, and it ties up margin.
- **Crypto new-listing drift, BTC dominance rotation, stablecoin-supply regimes:** the useful versions need shorts or no
  peer evidence was found in this session; not verified either way.
- **Crypto 15m to 4h intraday anything:** lost after costs in [[2026-11-28 Crypto strategy lab]].
- **Style momentum or contrarian momentum on IDX:** Indonesian studies conflict (snippet-level: style momentum positive,
  price momentum weak or negative in 2000-2015; contrarian beyond 24 months in Kompas100, 2009-2014); not usable without
  reading the papers.

## What was not done
No backtest was run. Papers were checked through search results and abstracts (RePEc, SSRN, NBER, publisher pages), not
read in full; specific magnitudes are quoted only where a source gave them, and the dividend-month 53 bp and 37 bp numbers
come from a blog summary of an early version. The Indonesian studies cited are thin (theses, regional journals) and none was
read in full. Data sources not confirmed: Yahoo dividend history for `.JK`, a coal futures series on Yahoo, delisted symbols
in `data.binance.vision`, and Binance `fundingRate` archive files per symbol.

## Related
[[Cross-Sectional Momentum]] · [[Time-Series Momentum]] · [[High-Volume Return Premium]] · [[52-Week High Anchoring]] ·
[[Market Breadth]] · [[Sector Contribution]] · [[Volatility Targeting and Managed Portfolios]] ·
[[Deflated Sharpe Ratio and Backtest Overfitting]] · [[Earnings Surprise and Drift]]
