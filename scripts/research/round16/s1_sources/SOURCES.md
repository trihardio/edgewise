# Round 16 sources scout (2026-12-22)

Web research only. No backtest was run and no code was changed. Every claim carries the URL it came from. "(unverified)"
means I could not confirm it in a page I opened this session. "(not re-read)" means the paper exists and is cited by a
source I read, but I did not open its full text. SSRN refused automated fetches (403), so SSRN abstracts were not read;
I used the Swiss Finance Institute, RePEc, arXiv, NY Fed and author pages instead.

## How to read the "verified" field

- **USIC** = U.S. Investing Championship. Real-money, time-weighted return, checked against brokerage statements by the
  organiser. It is stricter than a screenshot and looser than a GIPS audit. The organiser's founder settled an SEC
  cease-and-desist order in 1998 over soliciting investors with contest results. Denominators are small: 2022 ten months,
  26 of 316 reported a profit; 2026 first half, 115 of 688. (Source for all USIC facts, a compilation site that cites the
  organiser: https://completetradersedge.com/us-investing-championship/ . Its owner sells courses; I read it as a
  compilation, not a primary source.)
- **Verified** below says exactly who checked what. Fame, course sales and payout screenshots are not counted.

## Where the project already stands (read before using the `already tested here?` fields)

- IDX swing, daily bars, long only, 0.4% fees plus 1 tick slippage (D-182): every family run since round 5 fails or
  barely clears; the regime (breadth, IHSG above its averages) decides, not the entry pattern (`vault/30-Research/2026-11-26
  Why known setups fail on IDX.md`). Winners carry the book: 15% of trades run past +4R and make more than the whole book
  (`2026-12-10 IDX strategies round 12.md`). Cash is the bear book: 46 of 48 random-entry controls lose in IHSG bear
  (rounds 14 and 14.5 note).
- Live IDX strategies that already cover breakouts and pullbacks: `idx-52w-high-hold-v10` (first close above the
  250-session closing high after a 20-session base, 50d over 200d, 12-month gain over 26.9%, ATR not top third,
  `regime("idx") > 0`, buy stop one tick over the signal bar's high, 3 ATR stop, chandelier exit), `idx-calm-uptrend-v5`
  (pullback to the 20-day average in an uptrend), `idx-recovery-leaders`, `idx-foreign-accumulation`,
  `idx-turtle-breakout-sweep-v2`, `idx-near-high-squeeze-release-momentum`.
- Crypto: Table A of `vault/30-Research/Crypto research ledger.md`, IDs A01-A75 and R15-1 to R15-16, quoted below as A## or
  R15-##.
- Index futures: only LIT AMD on NQ (D-197, D-198) and `nasdaq-gap-drift` (NASDAQ-100 stocks). No opening-range, noise-band,
  last-half-hour, overnight or FOMC test exists on NQ/ES in the repo (grep of Decision Log, vault, scripts, strategies).
- NQ cost the labs charge (`scripts/research/lit_amd/lib.py`): one tick (0.25 pt) slippage plus $2.25 a side on a $20
  point, so 0.3625 pt a side, 0.725 pt a round trip (my arithmetic from those constants). One outside replication below
  charges 2.5 NQ points for a CFD spread plus slippage: that gap alone explains why papers and CFD replications disagree.

---

# 1. IDX swing candidates (long only, daily bars)

Common caution from the literature: momentum is weaker where individualism is low, and East Asian markets score low
(Chui, Titman, Wei, J. Finance 2010, https://ideas.repec.org/a/bla/jfinan/v65y2010i1p361-392.html , 41 countries,
1980-2003, from the HKUST summary https://bm.hkust.edu.hk/bizinsight/2010/05/roll-cross-cultural-differences-momentum-profits ;
Indonesia's own figure not seen). Indonesian academic momentum studies are mixed and low-grade (see 1.14). The project's own
tests agree: no cross-sectional anomaly survives costs on IDX (`2026-11-27 Quant anomalies on IDX.md`).

## 1.1 Mark Minervini: SEPA, trend template, volatility contraction pattern (VCP)
- **Who / verified:** Minervini won the USIC stock division in 1997 with +155% on $250,000 and again in 2021 with +334.8% in
  the $1M+ Stock Division. The 1997 result is "corroborated by the organiser's own later releases"; 2021 is on the
  organiser's final standings. Checked by the organiser against brokerage statements, not audited.
  https://completetradersedge.com/us-investing-championship/ . His own book claims beyond the two USIC results are
  (unverified).
- **Rule (trend template, as the common versions give it):** price above the 150-day and 200-day average; 150 above 200;
  200-day rising for at least a month (sources say 22 or 30 days); 50-day above 150 and 200; price above the 50-day; price
  at least 30% above its 52-week low (some say 25%); price within 25% of its 52-week high; relative-strength rank of 70 or
  more (the RS 70 figure is the book's, not confirmed in any page I opened; one source gave RS 94 as an example only).
  Sources differ on thresholds: https://www.tradingview.com/script/22JWROvE-Mark-Minervini-s-Trend-Template ,
  https://www.chartmill.com/documentation/stock-screener/technical-analysis-trading-strategies/496-Mark-Minervini-Trend-Template-A-Step-by-Step-Guide-for-Beginners .
- **Rule (VCP, from descriptions; book text not opened, thresholds (unverified)):** inside a stage-2 trend, two to six
  successive pullbacks each shallower than the last, volume drying up on the right side; pivot = high of the last tight
  contraction; buy the break of the pivot on volume well above average; stop 7-8% at most; sell into strength at 20-25%.
  https://chartink.com/screener/volatility-compression (screen), https://www.daytrading.com/mark-minervini-momentum-strategies .
- **Reported result:** no independent academic or SSRN test exists (my search). A vendor test (MarketInOut, TSX, 25 years,
  which sells screeners on the same template): entry on the 8-rule template, exit below the 200-day, no stop, 9.6% a year
  with 38% winners against 8.3% for buy-and-hold; the vendor says it did not test his full method.
  https://www.marketinout.com/blog/minervini-trend-template-backtest-tsx .
- **Weaknesses:** the template is a bull-market filter, so it does the regime job, not the entry job (MQL5 article
  https://www.mql5.com/en/articles/22790 says so). A forum post claims it took zero trades through the 2008 crash
  (unverified). USIC winners are survivors of a field where most lose.
- **Already tested here?** Partly. 52-Week High Hold v10 covers: 50d over 200d, first close over the 1-year closing high
  after a 20-session base, 12-month gain, regime gate, buy stop above the signal bar. NOT tested: entry inside 25% of the
  high BEFORE the new high, 30% above the 52-week low, 150d over 200d and rising, counting contractions, volume dry-up,
  the tight pivot entry, a 7-8% cap on the stop. The VCP and NR7 words appear only in `vault/10-Strategies/Other Frameworks.md`
  (a table row) and `ta/library.py` has no contraction detector.

## 1.2 Kristjan Kullamägi (Qullamaggie): breakout, episodic pivot, 10/20 moving-average trail
- **Who / verified:** Profiled in Market Wizards: The Next Generation (Schwager and Coyle, Harriman House, 2026), chapter 1.
  The compilation site reports that the authors "reviewed his statements" (not audited): equity $3.5M at the start of 2020,
  $36M at the end of 2020, peak $105M in November 2021, then about -$60M to the mid-2022 low. I did not open the book.
  https://completetradersedge.com/kristjan-kullamagi-qullamaggie/ . A "64% CAGR" figure circulating is a blogger's model,
  not his record (https://stonkscapital.substack.com/p/modeling-kullamagi-part-2-momentum) and must not be quoted as his.
- **Rule (the three setups as that source gives them):**
  - Breakout: a leading stock (large prior run) breaks out of a 1-3 week consolidation; held 3-5 days. Entry above the
    opening-range high; stop = low of the entry day; skip the trade if that stop is more than one average daily true range
    below price; risk 0.5% of equity a trade (1% max); sell a third to a half in the first 3-5 days, move the stop to
    breakeven, trail the rest with a close below the 10-day or 20-day average.
  - Market filter: long setups only while the 10-day average is above the 20-day and both rise; he says it keeps him out of
    bad markets about 80% of the time and in good ones about 80%. He broke it in 2022 and says obeying it would have avoided
    about 90% of the losses.
  - Episodic pivot: gap up on surging volume on news (earnings, guidance); entry above the first 5-minute bar high (or first
    hourly bar); stop = low of day. Thresholds disagree between sources (gap 7.5%, 10% or more). Parabolic short: skip (IDX
    is long only).
  - Win rate about 25-27%, average winner 4R or more to work.
  Source: same CTE profile; Stockbee (Pradeep Bonde) credited as origin.
- **Reported result:** the record above. No net-of-cost study exists for a Kullamägi rule.
- **Weaknesses:** one trader's discretion (what counts as a "leader"); the equity curve lost $60M from the peak; opening-range
  entry needs intraday bars (IDX daily bars can only use a buy stop over the prior high); IDX ARA lock days cannot be bought.
- **Already tested here?** Partly. 52-Week High Hold and Squeeze Release are base-break rules, but none uses a prior-run
  filter (30-100% in 1-3 months), a 1-3 week tight consolidation near the 10/20-day averages, the skip-if-stop-above-1-ATR
  rule, a partial sale then a 10/20-day close trail, or the 10-over-20 index filter (the project's regime label is 50/200,
  D-188). The episodic pivot is not tested as such; the nearest result is round 12's N2 earnings-return drift: real but
  small, +0.148R on 535 held-out trades against a control of -0.004R, fails the 0.15R gate narrowly
  (`2026-12-10 IDX strategies round 12.md`).

## 1.3 Oliver Kell: Cycle of Price Action (reversal extension, EMA crossback, wedge pop, base-n-break, exhaustion)
- **Who / verified:** USIC 2020 $20,000+ Stock Division winner, +941.1% (second Tomas Claro +497%, third Ryan Pierpont
  +448.4%), 124 entrants, organiser's standings
  https://www.businesswire.com/news/home/20210125005140/en/U.S.-Investing-Championship-2020-Final-Standings . Passed in
  2025 by Martin Luk (+969.8%).
- **Rule:** the named stages are public (accumulation, wedge pop, EMA crossback as the second entry, base-n-break,
  extension, exhaustion, distribution). Exact moving-average settings, entry, stop and exit thresholds were NOT in any page
  I opened (sources point to his course); codifying it means guessing. https://traderlion.com/technical-analysis/chart-patterns/cycle-price-action-oliver-kell/ .
- **Reported result:** 941.1% in one year (one year, one account, small capital).
- **Weaknesses:** one year; not codified in public; capacity not shown.
- **Already tested here?** Partly: the EMA crossback resembles Calm Uptrend (close back over the 20-day in an uptrend; D-045
  measured v1 at +0.07R on LQ45, "no edge"; v3-v5 came later); wedge pop and exhaustion are not tested. Not recommended as a lab target until the
  thresholds exist.

## 1.4 William O'Neil / David Ryan: CAN SLIM and the three-time USIC champion
- **Who / verified:** Ryan, O'Neil's protege: 1985 stock division +161% (Los Angeles Times, 29 June 1986), 1987 two-year
  stocks category 578% ($43,000 to $295,000, LA Times 1 March 1987); "three mid-1980s titles is safe, the exact year
  assignment is not"; the grades the compilation gives these years are B and C. Original-era contests ran 1983 to at least
  1994; no brokerage-statement audit trail is public. https://completetradersedge.com/us-investing-championship/ .
  CAN SLIM screen tracked by a third party: AAII reports an annualised price gain of 19.2% since 1998 against 5.7% for the
  S&P 500 (2023 article; variants 12.2% and 15.4%), price only, monthly screen, no costs stated.
  https://www.aaii.com/journal/article/68036-a-tribute-to-william-o-neil-revisiting-the-can-slim-strategy (the page that
  matched my search; I did not open it to confirm the exact line, so treat the 19.2% as (unverified at page level)).
- **Rule:** C and A are quarterly and annual EPS growth (need fundamentals: not free for IDX), N = new 52-week high or
  price near a base pivot, S = supply (small float, volume surge on the breakout), L = leader by relative strength, I =
  institutional sponsorship, M = market direction (follow-through day, see 1.5). Cup-with-handle bases: see
  `vault/10-Strategies/Concepts/Chart Patterns.md` (its own note says the 12-33% depth is unconfirmed).
- **Reported result:** the AAII numbers above; Ryan's contest numbers above.
- **Weaknesses:** the EPS legs cannot be coded from free IDX bars; price legs duplicate 52-week-high momentum.
- **Already tested here?** Partly: N, L and S are inside 52-Week High Hold (new high, 12-month gain, volume confluence);
  IDX fundamentals as a filter fail (D-092); M (follow-through day) not tested.

## 1.5 O'Neil follow-through day and distribution days as the IHSG regime label
- **Who / verified:** O'Neil's market-direction rule: a rally attempt starts after a low; a follow-through day is a strong
  index gain on higher volume from day 4 of the attempt (typically 1.25% or more, threshold drifted over the decades);
  distribution days (down on higher volume) cluster before tops. https://traderlion.com/trading-strategies/follow-through-day/ ,
  https://articles.stockcharts.com/article/a-proven-technique-that-identifies-every-market-bottom/ . No peer-reviewed test
  found. One secondary page claims half to two-thirds of follow-through days lead to sustained uptrends (unverified).
- **Rule:** codifiable on IHSG daily open/high/low/close/volume. Bull gate on: a follow-through day after a 10%+ decline
  and no close under the rally low; off after N distribution days in 25 sessions or a close under the 50-day. All thresholds
  would be fixed from the source before looking at data.
- **Reported result:** none independent.
- **Weaknesses:** failed follow-through days are common (O'Neil's own firm shows several); the fit depends on volume data
  quality for `^JKSE`.
- **Already tested here?** No. The project's regime is index close over SMA200 and SMA50 over SMA200 (D-188), which lags
  (round 14 found BTC had fallen 10-47% in the 60 days before each bear label; I did not check the IHSG case). This entry is a
  GATE candidate for the seven `idx-*` daily rules, not an entry rule (failure cause F1).

## 1.6 Andreas Clenow: Stocks on the Move (momentum ranking by exponential regression)
- **Who / verified:** Clenow is a fund manager and author; I found no audited fund record for the rule (unverified). The
  rule is published in the book (2015) and re-implemented by others.
- **Rule (as implemented by community code that follows the book):** momentum score = annualised slope of an exponential
  regression of log price over 90 sessions, times R-squared; skip stocks with a gap above 15% in the last 90 sessions;
  buy only if price is above its 100-day average; market filter (index above its 200-day) before new buys; rebalance weekly
  on one weekday; position size from 20-day ATR with a risk of about 10 basis points of equity per position; hold the top
  ranks and sell when the rank falls out of the top fifth, price falls under the 100-day, or a 15% gap occurs (the exit
  list is from memory of the book, (unverified)). https://www.quantconnect.com/forum/discussion/16578 ,
  https://quant-investing.com/blog/how-to-find-stocks-on-the-move-with-a-better-momentum-indicator-exponential-regression .
- **Reported result:** the book's own numbers (1994-2015 US) were not in any page I opened. A blog found no link between the
  score and 5-day forward returns: https://chrischow.github.io/dataandstuff/2018-11-10-how-not-to-invest-clenow-momentum .
- **Weaknesses:** weekly turnover against 0.4% round trip; the score ranks smooth trends, not breakouts.
- **Already tested here?** Partly. A weekly book ranked by a learned score failed (N1: Sharpe 0.80, drawdown 34.8%, round
  12); 12-month per-stock momentum and the cross-sectional sorts fail net of costs (Quant anomalies note); "Ranking
  same-day signals: 0 of 70 orderings" (D-164). The regression-slope-times-R-squared score itself was never run. Better use:
  the R-squared leg as a smoothness filter inside a breakout rule (see 1.17), not a standalone book.

## 1.7 Stan Weinstein: stage analysis (30-week moving average)
- **Who / verified:** book "Secrets for Profiting in Bull and Bear Markets" (1988). Performance record: (unverified), no
  contest or audit found. I found no academic or backtest work on the rule in my search (the one query for it returned only
  Darvas material).
- **Rule (from the book as commonly summarised, (unverified) at page level):** stage 2 begins when price breaks above
  resistance on volume at least about twice average while the 30-week average is flat or rising and price is above it; avoid
  stage 3 and 4; sell on a close under the 30-week average.
- **Already tested here?** Partly: the 150-day (about 30-week) average is a trend filter inside several strategies; no
  stage-1-base-to-stage-2 breakout with a volume multiple was tested as such. Low priority: it collapses onto 1.1.

## 1.8 Nicolas Darvas: boxes
- **Who / verified:** Darvas' own account (1960 book); no verification found. A trade-magazine test (Active Trader, April
  2007) concluded the system "has the potential to beat the market with proper money management"; Daryl Guppy wrote two
  articles in 2005 (via https://thepatternsite.com/Darvas.html). No academic test. A vendor crypto page reports breakouts
  rose less often than an ordinary day in 2025-26 (63 events), vendor blog, small sample.
- **Rule:** box = range between a recent high that holds for three sessions and the low of those sessions; buy above the
  box top; stop at the box bottom; the box ratchets up as price climbs.
- **Already tested here?** Partly: Turtle breakout and 52-week-high rules are the same family (new-high breakout, trailing
  stop). Not a separate target.

## 1.9 Larry Connors: RSI(2) and cumulative RSI mean reversion
- **Who / verified:** "Short Term Trading Strategies That Work" (Connors and Alvarez, 2008). No audited record found;
  StockCharts says it is not a standalone system (https://chartschool.stockcharts.com/table-of-contents/trading-strategies-and-models/trading-strategies/rsi-2).
- **Rule (full common version):** close above the 200-day, close below the 5-day, RSI(2) below 10; buy at the next open;
  exit when the close is back above the 5-day (original had no stop). https://backtest.substack.com/p/the-2-period-rsi-a-simple-system .
- **Reported result:** a blog on the Nasdaq-100 over 20 years, four slots ranked by lowest RSI(2): 64.3% winners, average
  winner 2.33%, average loser -3.02%, profit factor 1.45, 17.84% a year, max drawdown 29.15%, Sharpe 1.10; no out-of-sample
  split, costs not stated in the snippet.
- **Weaknesses:** in-sample, one blog; IDX losers keep losing (reversal sign flips).
- **Already tested here?** Yes. IDX hourly RSI-2 Snapback v3: -0.318R on 367 trades on 2020-23 bars (D-186); weekly and
  monthly reversal quintiles fail and reverse on IDX (Quant anomalies); NASDAQ-100 RSI2 Uptrend Dip +0.02R, "conclusive no
  edge" (D-045); crypto daily RSI-2 dip +0.03R (A11). IDX DAILY RSI(2) on long-only liquid names inside the bull regime was
  not run, but the weekly/monthly sorts say expect nothing.

## 1.10 George and Hwang: 52-week-high momentum (J. Finance 2004)
- **Verified:** peer-reviewed, JF 59(5) 2145-2176 (cited as verified in the project's own note).
- **Rule:** rank by close / 52-week high; buy the nearest-to-high quintile.
- **Already tested here?** Yes. Cross-sectional sort: IS +2.75% at 60 sessions (t 2.1), OOS +0.12% (Quant anomalies). As an
  entry rule it is 52-Week High Hold v8-v10, in forward test; the 2026 entries lost.

## 1.11 Short-term reversal (Jegadeesh 1990, Lehmann 1990), MAX (Bali et al.), IVOL (Ang et al.), Amihud, low beta
- **Verified:** peer-reviewed US papers (citations verified in the project's note).
- **Already tested here?** Yes, all fail or reverse on IDX net of 0.6% (older cost): "IDX losers keep losing" (weekly
  loser quintile -0.57% over 20 sessions IS, t -2.1); MAX and IVOL flip sign OOS (`2026-11-27 Quant anomalies on IDX.md`).
  Do not re-run.

## 1.12 Post-earnings-announcement drift (Ball and Brown 1968; Bernard and Thomas 1989)
- **Already tested here?** Yes, partly: round 12 N2, drift after the earnings-announcement return, first IDX test with idx.id
  filing dates: held-out 2024-26, 535 trades, +0.148R, profit factor 1.23 against gates of 0.15R and 1.3, control -0.004R,
  +0.081R with one more tick; "a real but small effect, not a strategy". New angle only if the signal is narrowed to the
  top tail of earnings reactions (see 1.2 episodic pivot).

## 1.13 Index inclusion, MSCI and LQ45 reviews; foreign flow; dividends; ARA/ARB
- **Already tested here?** Yes for all four, none passes:
  - MSCI review drift passed design and validation (+0.30R; +0.48R on 57 trades) and failed its held-back look (-0.141R on
    31) (D-186). LQ45 and IDX30 additions: no free history (D-164).
  - Foreign accumulation: out of sample +2.70% mean per trade on 345 trades, excess over control +1.33 pp with an interval
    that includes zero, one month (2025-08) carries it (`2026-11-26 Four new IDX ideas, event study.md`); strategy file
    `idx-foreign-accumulation`.
  - Dividend run-up: +1.6% in 10 sessions, about 27 events a year, "nothing to build" (D-164); W1 bear book also tried dividends.
  - ARA/ARB: only the bands were wired (D-185); the lower-limit lock rebound fails (D-186). Indonesian thesis work on
    auto-rejection is about volatility, not tradable continuation, and is mixed (UGM theses, e.g.
    https://etd.repository.ugm.ac.id/penelitian/detail/265062 ; asymmetric limits raised or lowered volatility depending on
    the study). The classic price-limit paper Kim and Rhee 1997 is cited by those theses; its findings I did not read.

## 1.14 Momentum in emerging markets and in Indonesia
- **Verified:** Rouwenhorst, "Local Return Factors and Turnover in Emerging Stock Markets", J. Finance 54(4) 1999: more than
  1,700 firms from 20 emerging markets (country list not seen), momentum, small beats large, value beats growth, factors
  tied to turnover. https://ideas.repec.org/a/bla/jfinan/v54y1999i4p1439-1464.html . Indonesian studies: Nugroho 2008, IDX
  2003-2007, short-term momentum profitable (https://ideas.repec.org/a/uii/jsbuii/v12y2008i3id3936.html); Najmudin 2018, LQ45
  2004-2007, six-month momentum profitable (Indonesian Capital Market Review, https://scholarhub.ui.ac.id/icmr/vol11/iss1/3);
  Mosii and Wibowo 2019, price momentum negative while a size/book-to-market style momentum was positive (via
  https://jos.unsoed.ac.id/index.php/performance/article/view/830 , page not opened). All three are small-journal studies,
  pre-2008 samples, no stated costs.
- **Already tested here?** Yes: per-stock 12-month TSMOM fails (IS/OOS), cross-sectional sorts fail, the one surviving use is
  the `roc(close,252) > 26.9` confluence (Quant anomalies).

## 1.15 Moving-average timing on volatility-sorted portfolios (Han, Yang, Zhou, JFQA 2013) and Faber trend timing
- **Verified:** JFQA 48(5) 1433-1461. Moving-average timing (lag 10 days in the main study) on ten volatility-decile
  portfolios beats buy-and-hold; abnormal returns largest for high-volatility deciles, "remain high after transaction
  costs", uncorrelated with momentum. https://ideas.repec.org/a/cup/jfinqa/v48y2013i05p1433-1461_00.html . Faber 2007 (not
  re-read).
- **Rule:** hold a portfolio of stocks (a volatility decile) when its price index is above its 10-day average, else cash.
- **Weaknesses:** works on portfolios, not single 100-share lots; decile portfolios on IDX would hold 30-80 names.
- **Already tested here?** No as a portfolio rule; the single-stock MA filter is in every strategy. Low priority.

## 1.16 Residual momentum (Blitz, Huij, Martens, J. Empirical Finance 2011)
- **Verified:** JEF 18(3) 506-521. Ranking on residual returns (after factor exposures) roughly doubles the risk-adjusted
  profit of total-return momentum. https://ideas.repec.org/a/eee/empfin/v18y2011i3p506-521.html . Costs, emerging markets
  and out-of-sample results were not in what I read.
- **Rule:** regress each stock's monthly return on market (and size, value) factors over 36 months; rank on the standardised
  residual return of months t-12 to t-2.
- **Already tested here?** Not on IDX. Crypto residual momentum (S3 mirror, A59) failed its design gate; crypto residual
  reversal fails (A58). IDX has only the IHSG as a factor here. Low priority: monthly turnover and weak IDX momentum.

## 1.17 Frog in the pan: smooth momentum beats jumpy momentum (Da, Gurun, Warachka, RFS 2014)
- **Verified:** my search failed to return the paper itself; a Stanford GSB listing of a follow-up confirms the idea
  (information that arrives in small steady increments is under-reacted to; discrete jumps are priced fast).
  https://www.gsb.stanford.edu/index.php/node/618632 . Everything else here is (unverified, not re-read).
- **Rule (from memory, check against the paper):** information discreteness ID = sign(past return) x (share of negative days
  minus share of positive days) over the formation window; among past winners, buy the lowest-ID (smoothest) ones.
- **Already tested here?** No. It pairs with Clenow's R-squared (1.6): both reward a continuous rise. Use as a quality
  filter on a breakout rule, which keeps the trade count and avoids a new ranked book.

## 1.18 Larry Williams' and others' failed-breakout reversals on stocks; Turtles
- **Already tested here?** Turtle/Donchian: yes (Turtle Breakout After Sweep v2; crypto Donchian v1-v7, A01, A20, A23).
  Sweep-reclaim: yes (IDX Intraday Sweep Reclaim v3, crypto A27, ICT Sweep 122,052 trades R15-12). Nothing new.

## 1.19 Not usable for this workstream
- IDX value investors (for example Lo Kheng Hong): fundamentals, results (unverified), not codifiable from free daily bars.
- IDX factor indices (Value30, Growth30, Quality30, Infovesta Multi-Factor 28): rules are published by the exchange
  (https://www.idx.id/media/8851/panduan-indeks-idxv30-idxg30.pdf) but use PER/PBV/earnings scores; only an unsourced
  statement that a five-year test beat the market. Fundamentals as filters failed here (D-092).
- Powell Trades: skipped by instruction.

---

# 2. Index futures, 1-minute to 30-minute bars

NQ cost reference for every entry below: 0.725 NQ points a round trip in the labs' model; outside replications on CFDs
charge several times that.

## 2.1 Zarattini, Aziz, Barbon: "Beat the Market", noise-area intraday momentum on SPY
- **Who / verified:** Swiss Finance Institute Research Paper 24-97 (May 2024, revised February 2025; 4th at the Quantpedia
  Awards 2025). Peer review: working paper. https://www.sfi.ch/de/publications/n-24-97-beat-the-market-an-effective-intraday-momentum-strategy-for-s-p500-etf-spy ,
  https://www.cxoadvisory.com/momentum-investing/complex-intraday-time-series-momentum-strategy-applied-to-spy/ (summary of the paper).
- **Rule (paper PDF not parsed; this is what two summaries and a coded replication give):** for each minute of the day, the
  noise boundary is the day's open (or prior close if that is on the other side) plus and minus the average absolute move
  from the open to that minute over the previous 14 sessions (replication default multiplier 1.0; gap-down adjustment per
  the summaries). Check the signal at HH:00 and HH:30; long above the upper boundary, short below the lower; intraday VWAP
  is the trailing stop reference; flat at the close; positions volatility-targeted. Exact leverage cap and commission
  per share: (unverified). https://www.tradingview.com/script/OR2EflPg (open-source replication, inputs: lookback 14,
  multiplier 1.0).
- **Reported result:** May 2007 to April 2024: 19.6% net annualised, Sharpe 1.33, max drawdown -25%, total return 1,985% net
  of "assumed trading frictions" (CXO flags it as in-sample and a data-snooping risk).
- **Weaknesses:** the authors built it iteratively on the same sample; no out-of-sample split; the max drawdown is -25%.
  Authors' cost model not confirmed. I found no independent cost-realistic replication on NQ or ES futures.
- **Already tested here?** No (no noise-band or opening-drive rule exists on NQ/ES in the repo). Near neighbours: LIT NQ stack
  (+0.164R validation, fails 2 of 13 items, D-197/D-198).

## 2.2 Zarattini and Aziz: 5-minute opening-range breakout on QQQ ("Can Day Trading Really Be Profitable?")
- **Who / verified:** SSRN 4416622 (April 2023), later SFI 24-98 with Barbon (not opened: SSRN returned 403).
  https://ideas.repec.org/p/chf/rpseri/rp2498.html , CXO summary https://www.cxoadvisory.com/technical-trading/day-trading-with-an-opening-range-breakout-strategy
- **Rule (exact, from CXO):** if QQQ rises (falls) during the first 5-minute bar, buy (sell) at the start of the second bar;
  no trade if open and close of that bar are about equal; stop at the low (high) of the first bar; profit target at 10 times
  the entry-to-stop distance; otherwise exit at the close.
- **Reported result:** QQQ, 2016 to February 2023, 1,795 trades, 33.2% against 14.9% CAGR for buy-and-hold (with 4x leverage
  per the replication below), about 24% hit rate, about +0.13R a trade, commission charged, no slippage, no out-of-sample.
- **Weaknesses / failed replication:** a third-party blog (author unverified, not peer reviewed) replicated it on five
  index CFDs: gross reproduces (NQ +0.147R, 2,638 trades), NET about zero (NQ +0.002R, SPX -0.081R, Dow -0.081R, DAX -0.038R,
  FTSE -0.079R) with spreads of NQ 2.5 pts; rule-minus-random-direction stays positive (NQ +0.124R, t 2.1), so the colour of
  the first candle carries a small real edge; 2015-2017 negative in every market; out-of-sample 2021-26 at best +0.06R on
  NQ. https://www.mql5.com/en/blogs/post/776235 . Any version needs a floor: risk at least about 2x the round-trip cost.
- **Already tested here?** No on NQ/ES. IDX hourly Opening Range Break v3 loses (-0.280R on 2020-23 hourly, D-186) but that
  is a different market and rule.

## 2.3 Zarattini, Barbon, Aziz: Stocks in Play opening-range breakout (SFI 24-98)
- **Who / verified:** SFI Research Paper 24-98, "A Profitable Day Trading Strategy For The U.S. Equity Market".
  https://abarbon.com/papers/a-profitable-day-trading-strategy-for-the-u-s-equity-market
- **Rule:** the 5-minute ORB applied only to "Stocks in Play" (unusual relative volume, usually on company news); the top 20
  by relative volume each day. Relative-volume threshold and the exact selection: (unverified, paper not opened).
- **Reported result (author page):** top-20 portfolio net performance over 1,600%, Sharpe 2.81, annualised alpha 36% against
  198% total for the S&P 500 over the same period; also tests 15, 30 and 60 minute opening ranges.
- **Weaknesses:** single US stocks, not index futures; capacity and the borrow of tens of small names.
- **Already tested here?** No. Not an index-futures rule; listed because the same relative-volume idea is what the
  episodic pivot (1.2) is on IDX daily bars.

## 2.4 Gao, Han, Li, Zhou: market intraday momentum (first half-hour predicts the last)
- **Who / verified:** J. Financial Economics 129(2) 394-414 (2018), peer-reviewed. https://econpapers.repec.org/RePEc:eee:jfinec:v:129:y:2018:i:2:p:394-414 .
  The R-squared figures and the trading rule come from a search summary of the working-paper text and an Alpha Architect
  write-up (https://alphaarchitect.com/2014/08/attention-prop-traders-the-first-half-hour-of-trading-predicts-the-last-half-hour/);
  I did not open the paper.
- **Rule:** the return from the prior close to the first half-hour's end (09:30 to 10:00 plus overnight) predicts the last
  half-hour (15:30 to 16:00); trade the last half-hour in the first half-hour's direction; a second signal uses the
  twelfth half-hour (15:00 to 15:30). Stronger on high-volatility and high-volume days.
- **Reported result:** S&P 500 ETF 1993-2013: in-sample R-squared 1.6%, out-of-sample about 1.2%. The paper's own trading
  result and costs: (not re-read).
- **Weaknesses:** a 30-minute hold earns a few basis points a day; it lives or dies on costs and on whether it faded after
  the sample.
- **Already tested here?** No.

## 2.5 Baltussen, Da, Lammers, Martens: hedging demand and market intraday momentum
- **Who / verified:** J. Financial Economics 142(1) 377-403 (2021): intraday returns on over 60 futures (equities, bonds,
  commodities, currencies) from 1974 to 2020 show strong intraday momentum everywhere; the authors tie the late-day effect
  to gamma hedging (short-gamma hedgers trade with the move) using S&P 500 options and leveraged ETFs.
  https://econpapers.repec.org/RePEc:eee:jfinec:v:142:y:2021:i:1:p:377-403 .
- **Rule / result:** the same first-half-hour or second-to-last-half-hour signal on futures; costs and the out-of-sample
  figures were not in what I read.
- **Already tested here?** No. Adds one useful structure for a lab: split by dealer gamma proxy (the vault has a
  `Gamma Exposure (GEX)` concept note, no data).

## 2.6 Larry Williams: volatility breakout, Oops, 1987 World Cup Championship of Futures Trading
- **Who / verified:** 1987 Robbins World Cup, $10,000 to about $1.1 million (11,376%), live real-money contest; sources
  differ on whether $1.1 million is the ending balance or the profit, and one reports an intra-year path of about $2.2M down
  to about $750,000 before the finish. No audit report found. https://completetradersedge.com/larry-williams-11376-percent-trading-record/ ,
  https://completetradersedge.com/why-larry-williams-11376-record-never-beaten/ . Michelle Williams' 1997 win: (unverified,
  not found).
- **Rule (community versions, book text not opened):** volatility breakout: buy stop at today's open plus k times the
  prior day's range (k about 0.5 in the popular script), mirror for shorts, exit at the close or the next open.
  https://www.tradingview.com/script/ZHInQrDP-Larry-Williams-Volatility-Breakout-Jayadev-Rana/ . Oops: price gaps above
  the prior high (below the prior low), then crosses back through that level; enter on the cross back.
- **Reported result:** a DAX test by Unger Academy found Oops worked historically then lost effectiveness
  (https://ungeracademy.com/?p=7737); a single blog tested a smash-day pattern on 15 markets with strong long-side S&P
  results (https://roguequant.substack.com/p/i-backtested-larry-williams-trading). No published S&P/NQ test of the exact
  volatility breakout found.
- **Weaknesses:** near-continuous index futures trading makes clean gaps rare, so Oops rarely fires.
- **Already tested here?** No on NQ/ES. The IDX Gap-Down Reversal family and crypto sweep-reclaim are the nearest cousins.

## 2.7 Toby Crabel: opening-range breakout with a "stretch", NR4 and NR7
- **Who / verified:** book "Day Trading with Short Term Price Patterns and Opening Range Breakout" (Traders Press, 1990).
  Crabel Capital Management's fund record: not found (unverified). Magazine articles by Crabel on the ORB in Technical
  Analysis of Stocks & Commodities (https://store.traders.com/-v06-c09-playing-pdf.html).
- **Rule:** stretch = average of the smaller of (open to high, open to low) over about 10 days (a third-party reading, not
  Crabel text); buy stop at the open plus the stretch, sell stop at the open minus the stretch; NR7 (narrowest range of the
  last 7 days) or NR4 plus an inside day as the day-before filter. https://oxfordstrat.com/trading-strategies/narrow-range/ .
- **Reported result:** none independent.
- **Already tested here?** No (NR4/NR7 appear only as a definition line in `Candlestick Patterns.md`).

## 2.8 Andrea Unger: four-time World Cup Trading Championship winner
- **Who / verified:** his academy states wins in 2008, 2009, 2010 and 2012; a podcast summary says four of the five
  contests from 2008 to 2012; first Italian futures winner with a 672% return in 2008. Contest = real-money, organiser's
  standings (not opened). https://ungeracademy.com/blog/my-journey-to-winning-the-trading-championships ,
  https://completetradersedge.com/world-cup-trading-championship-winners-list/ . Sources are mostly his own promotion.
- **Rule:** none published in what I read (systematic, automated; rules are in his courses and book). Not codifiable.
- **Already tested here?** Not applicable.

## 2.9 Kevin Davey: World Cup Championship of Futures Trading
- **Who / verified:** per the compilation's table of organiser standings: 2005 second (+148.0%), 2006 first (+106.7%), 2007
  second (+111.6%); the site itself warns some sites publish non-official numbers.
  https://completetradersedge.com/kevin-davey-world-cup-trading-champion/ . (My first guess, "first in 2005 with 148%", was
  wrong.)
- **Rule:** his systems are in "Building Winning Algorithmic Trading Systems"; one example is a Euro futures system; index
  rules not found. Not codifiable from public material.

## 2.10 Linda Raschke: Holy Grail, 80-20, Turtle Soup (Street Smarts, with Connors, 1995)
- **Who / verified:** registered CTA since 1992; her site says the Granat fund ranked 17th of about 4,500 hedge funds for
  five-year performance by BarclayHedge (self-reported on https://lindaraschke.net/bio-linda/, (unverified) at BarclayHedge).
  Market Wizards coverage: (unverified, not found).
- **Rule:** Turtle Soup: fade a failed breakout of the prior 20-day high or low. Holy Grail: pullback to the 20-EMA in a
  strong trend (ADX over 30). 80-20: (not found). I confirmed none of the thresholds in any page I opened.
- **Already tested here?** Partly: failed-breakout and sweep rules failed on IDX hourly, crypto (A08, A27, R15-12). Not a target.

## 2.11 Pre-FOMC announcement drift (Lucca and Moench, J. Finance 2015)
- **Who / verified:** JF 70(1) 329-371, S&P 500, September 1994 to March 2011; fading since: Kurov, Wolfe and Gilbert,
  Finance Research Letters 40 (2021), "The disappearing pre-FOMC announcement drift". The NY Fed's own 2018 update puts the
  press-conference-day drift at about 40 bp from the prior day's open to lunchtime on announcement day.
  https://libertystreeteconomics.newyorkfed.org/2018/11/the-pre-fomc-announcement-drift-more-recent-evidence.html ,
  https://ideas.repec.org/a/eee/finlet/v40y2021ics1544612320315956.html .
- **Rule:** long equity index futures from the close before to the announcement; about 8 events a year.
- **Weaknesses:** the drift has shrunk; 8 trades a year cannot reach 100 trades.
- **Already tested here?** No on NQ/ES; the crypto test of macro releases failed (D-186). Not recommended: fading edge (F5)
  and too few trades.

## 2.12 Overnight and European-open drift (Boyarchenko, Larsen, Whelan; Bondarenko and Muravyev)
- **Who / verified:** NY Fed Staff Report 917 (2:00 to 3:00 a.m. ET window; https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr917.pdf);
  Bondarenko and Muravyev, JFQA 58(3) 939-967 (2023), E-mini S&P 500 2004-2018: the four hours around the European open
  account for the whole average market return (11:30 p.m. to 3:30 a.m. ET about 7.6% a year, from a secondary summary)
  https://ideas.repec.org/a/cup/jfinqa/v58y2023i3p939-967_1.html . NY Fed update, July 2026: returns flat at the European
  open in 2021-25 (https://libertystreeteconomics.newyorkfed.org/2026/07/the-disappearing-overnight-drift/ ). Lou, Polk,
  Skouras, JFE 134(1) 2019: individual-stock momentum and reversal profits fall entirely overnight or entirely intraday
  (https://econpapers.repec.org/RePEc:eee:jfinec:v:134:y:2019:i:1:p:192-213).
- **Already tested here?** No on NQ/ES. Not recommended: the effect disappeared in the last five years (F5).

---

# 3. Crypto

Failure causes named in the ledger apply to every row (F1 regime, F4 costs, F5 edge fades after 2024, F6 best-of-search).

## 3.1 Zarattini, Pagani, Barbon: "Catching Crypto Trends" (SFI 25-80)
- **Who / verified:** SFI Research Paper 25-80 (April 2025, revised October 2025). https://abarbon.com/papers/catching-crypto-trends ,
  https://ideas.repec.org/p/chf/rpseri/rp2580.html . Peer review: working paper.
- **Rule:** ensemble of nine Donchian-channel trend models, lookbacks 5 to 360 days, equal weight; positions scaled to 25%
  annualised volatility using 90-day realised volatility, capped at 200% of capital; long only across up to 20 liquid coins;
  daily breakout signals, monthly rebalance; costs of 0.10%, 0.25% and 0.50% tested. https://concretumgroup.com/catching-crypto-trends-a-tactical-approach-for-bitcoin-and-altcoins/ .
- **Reported result (CXO summary):** 18% net CAGR and 11% annualised net alpha versus Bitcoin buy-and-hold, January 2015 to
  mid-March 2025 (net Sharpe not found). https://www.cxoadvisory.com/technical-trading/crypto-asset-trend-following-strategies/ .
- **Weaknesses:** volatility targeting cuts exposure in fast rallies (the authors name late 2020); sample ends March 2025,
  before the 2025-26 fade this project measured.
- **Already tested here?** Partly. The multi-lookback ensemble without vol targeting was run as C2 (A23): rejected, holdout
  fails drawdown, "Rejected (D)"; Donchian v1-v7 (A01, A20, A24, A41 round 6 trend search) fail 2025-26. NOT tested: the
  portfolio-level 25% volatility target with a 200% cap and monthly rebalance (the project sizes by risk per trade;
  `Volatility Targeting and Managed Portfolios` found no gain on IDX, crypto not run).

## 3.2 CTREND trend factor (Fieberg, Liedtke, Metko, Zaremba, JFQA 2025)
- **Verified:** per the ledger (A65): the factor's Sharpe of 1.94 fell to 0.01 in a 2026 audit; not re-fetched by me. The
  author names are from memory, not from a page I opened.
- **Already tested here?** Context only (A65). Do not re-run.

## 3.3 Crypto carry (Schmeling, Schrimpf, Todorov, BIS Working Paper 1087; Management Science)
- **Who / verified:** BIS WP 1087 (April 2023, revised October 2025), CEPR DP 20719, Management Science DOI
  10.1287/mnsc.2024.05069. https://bis.org/publ/work1087.htm .
- **Rule:** carry = futures-spot basis (cash-and-carry): long spot, short the future. Reported size: above 10% a year on
  average, peaks near 60%; high carry predicts crashes and rises with the price of crash insurance. Sharpe and net-of-cost
  tables (not read).
- **Weaknesses:** margin spikes and liquidations in drawdowns; the ledger says the basis was negative by 2026 (A65).
- **Already tested here?** Scouted only: "a low-return hedge, not a trade", the paper broker has no two-leg position (A56,
  List E #9). Funding tilt baskets fail (A33, A63).

## 3.4 He, Manela, Ross, von Wachter: "Fundamentals of Perpetual Futures"
- **Who / verified:** arXiv 2212.06888 (v6 August 2024). https://arxiv.org/abs/2212.06888 . No-arbitrage price and bounds with
  trading costs, empirical deviations from spot, and an implied arbitrage strategy. A later paper by Ackerer, Hugonnier and
  Jermann (https://arxiv.org/abs/2310.11771) says the first version assumed costless entry; the 2024 version corrects it, so
  use v6. The arbitrage returns and Sharpe figures were not in my search results.
- **Rule:** trade the gap between the perpetual and its no-arbitrage value, delta-neutral against spot.
- **Already tested here?** No (the spot-versus-perp leg was never run; A56 "not built"). Payoff does not need direction:
  that is the reason it appears in the top picks despite thin yield.

## 3.5 Bitcoin variance risk premium on Deribit
- **Who / verified:** Alexander and Imeraj (J. Alternative Investments 2020) built the Bitcoin implied-volatility index from
  Deribit prices and the variance risk premium (https://sro.sussex.ac.uk/id/eprint/91094/); arXiv 2410.15195 "Risk Premia in
  the Bitcoin Market": premium much larger than for the S&P 500, larger in the low-volatility regime and smaller in
  high-volatility states (https://arxiv.org/html/2410.15195v2). Market commentary: DVOL exceeded 30-day realised volatility
  on 73.6% of 1,602 days from April 2022 to September 2026, median 10.6 vol points
  (https://cryptoquant.com/insights/quicktake/6ad17a06a30b2764be042a93-Bitcoin-Options-Priced-More-Volatility-Than-Delivered-on-736-of-Days-Over-Four-Y).
  I found no peer-reviewed short-DVOL test that nets out Deribit execution, margin and hedging costs.
- **Already tested here?** Yes. V36 weekly BTC/ETH iron condor sold only when DVOL is at or above its trailing 365-day median:
  +0.060R on 167 trades, passes the paper route, on paper (D-190); selling every week loses (18 versions, -0.017 to -0.090R).
  Note the tension: the arXiv paper says the premium is larger in LOW volatility, while V36 works when DVOL is HIGH; the
  premium measured in vol points and the one measured per unit of payoff differ.

## 3.6 Intraday trend seasonality: "Monday Asia Open effect" (Concretum)
- **Who / verified:** practitioner research blog by Pagani (a coauthor of 3.1), no paper: an ensemble of high-frequency
  trend models on Bitcoin, long-short, volatility-scaled to 20%, gross-of-fee Sharpe about 1.6 over 2018-2025 against just
  under 0.8 for vol-targeted long-only BTC. The benchmark earns most from Sunday about 19:00 New York time for roughly 24
  hours into Monday (the Tokyo open); US Sunday morning is negative; the effect appears after mid-2020.
  https://concretumgroup.com/seasonality-in-bitcoin-intraday-trend-trading/ . The rule of the benchmark is not given.
- **Weaknesses:** gross of fees, undefined rule, a blog; one regime split; the crypto ledger measured hour-of-day moves at
  about 0.1% or less over the next 1-4 hours (A14).
- **Already tested here?** Partly. Hour-of-day and first hours of the UTC day on 1h bars (A14), funding stamps and US close
  on 1m bars (D-186), BTC/ETH minute rules with open interest (R15-1 to R15-5): none passes. Not tested: a time-of-week gate
  applied to a documented intraday trend rule (2.1 noise bands on BTC perps). This is a GATE idea.

## 3.7 Bitcoin intraday time-series momentum (Shen, Urquhart, Wang, The Financial Review 2022) and Wen et al.
- **Who / verified:** the first half-hour return positively predicts the last half-hour return in Bitcoin, using trading
  volume as the proxy for market time; driven by liquidity provision, not late-informed trading.
  https://research.birmingham.ac.uk/en/publications/bitcoin-intraday-time-series-momentum/ . Wen, Bouri, Xu, Zhao, North American
  J. Economics and Finance 2022 (article 101733), "Momentum, reversal, or both": bibliographic record only, findings not
  read: https://econbiz.de/Record/intraday-return-predictability-in-the-cryptocurrency-markets-momentum-reversal-or-both-wen-zhuzhu/10013534113 .
- **Rule:** as 2.4, with a volume-defined "first and last half-hour" because crypto has no close.
- **Already tested here?** No (A14 and R15 are descriptive hour effects, not this predictor).
- **Weaknesses:** costs 0.14% (majors) against a few basis points; 15-minute reversal is real on 90% of 183 pairs but 1.3 bp
  against a 5 bp round trip (A65). Expect it to sit below costs.

## 3.8 Volume-weighted time-series momentum (Huang, Sangiorgi, Urquhart)
- **Who / verified:** PhD thesis at Reading (full text restricted until May 2026) reports volume-weighted winner-minus-loser
  portfolios with 0.94% daily return and annualised Sharpe 2.17; a 2026 review cites it as consistently profitable on liquid
  coins. https://centaur.reading.ac.uk/122772 . Costs and out-of-sample: not found.
- **Weaknesses:** a Sharpe of 2.17 with no stated costs is the profile of the Sharpe 1.94 CTREND that fell to 0.01.
- **Already tested here?** No (volume-weighted version). Cross-sectional momentum (A22), ensembles (A23) and weekly baskets
  (A63) fail. Not recommended until costs are known.

## 3.9 Decade-of-trend-following evidence on Bitcoin and Rob Carver
- **Who / verified:** arXiv 2009.12155, moving-average, EMA and DEMA rules on BTCUSD; parameter heat-maps show small changes
  around the best setting swing the Sharpe ratio sharply (https://arxiv.org/abs/2009.12155). Carver (Systematic Trading,
  pysystemtrade, ex-Man AHL): I could not verify his AHL record or any crypto result of his; a podcast summary says he
  urges caution applying trend following to crypto (Top Traders Unplugged, episode listings returned by search, not opened).
- **Already tested here?** The trend side: yes (A01-A24, A41). Volatility targeting and forecast scaling the Carver way: not
  run on crypto.

## 3.10 Event rules: listings, delistings, token unlocks
- **Already tested here?** Yes, and these are the only crypto rules that pass: Listing Decay Short (D-152), Delisting Notice
  Short (entry latency fixed R15-9), unlock cliffs fail (A55), Bybit/OKX events fail (R15-11). Published event-study
  literature was not searched.

## 3.11 Cross-sectional crypto factors (Liu, Tsyvinski, Wu, J. Finance 2022; from memory, not opened) and funding/OI signals
- **Already tested here?** Yes: cross-sectional momentum (A22), weekly long-short baskets with funding tilt and momentum
  (A63), funding extremes (A33), open interest and taker flow on 1m bars (R15-1 to R15-5), BTC-to-alt lead-lag (R15-6).
  All fail on costs or one-period luck.

---

# Top picks

Criteria: documented, codifiable from free daily or intraday bars, NOT already tested here. "Avoids" names which failure
causes from the brief the rule avoids by construction. None is a promise of an edge; pick 4 has no published test at all.

## IDX (5)
1. **Kullamägi breakout with the skip rule and 10/20 trail (1.2).** Verified by Schwager and Coyle reading his statements
   (3.5M to 36M in 2020, 105M peak 2021). Avoids F1 by carrying its own market filter (10-day over 20-day, both rising) and a
   prior-run filter; avoids F4 because the stop is the entry day's low capped at 1 ATR and winners run to 4R or more under a
   10/20-day trail (a 25-27% win-rate rule, which fits IDX where 15% of trades make the book); F6: four to five fixed
   parameters taken from the source, nothing tuned.
2. **Minervini trend template + VCP pivot (1.1).** Verified USIC 1997 and 2021. Avoids F1 (template is a stage-2 bull filter
   and a different regime label than SMA200) and F6 (eight fixed rules plus a contraction count, no parameter search); the
   new content over 52-Week High Hold is entering inside 25% of the high on a tight pivot, before the headline new high.
3. **Episodic pivot on daily bars (1.2 and 1.12).** Same Kullamägi source; gap and volume thresholds disagree (7.5% vs 10%),
   so pre-register one. Avoids F4 by trading only the extreme tail of the earnings-return signal that round 12 already found
   real but small (+0.148R on 535 versus a -0.004R control), the part where the move can be several times the 0.4% cost.
   Skip ARA-locked days (cannot be bought).
4. **O'Neil follow-through day and distribution-day count as the IHSG gate (1.5).** Documented as practice, with NO
   independent statistical test found: it is a hypothesis to measure, and it is the only candidate aimed at F1 itself.
   Judge it as a replacement for the lagging SMA200 label across the seven daily rules, with a random-gate control.
5. **Smooth-trend quality filter, Clenow R-squared and frog-in-the-pan ID (1.6, 1.17).** Peer-reviewed idea (RFS 2014, not
   re-read) plus a published rule. Avoids F4 and F6 by being a filter on picks 1 and 2 (fewer trades, no new book, one added
   parameter pair fixed from the source).

## Index futures (4)
1. **Noise-area intraday momentum (2.1).** Documented in a Swiss Finance Institute paper with 19.6% net, Sharpe 1.33, -25%
   drawdown on SPY 2007-2024; NQ/ES futures have a cost of 0.725 pt a round trip in the labs' model against 2.5 pt on the CFD
   replication. Avoids F4 (decision at HH:00 and HH:30 with a daily hold, not 1-minute scalps). Risk: in-sample build and
   no out-of-sample split in the paper: use design before 2023 and validation from 2023 on, per year.
2. **Last-half-hour momentum (2.4, 2.5).** JFE 2018 and JFE 2021 (60+ futures, 1974-2020). Avoids F4 only if the signal is
   traded on high-volatility, high-volume days where the paper says it is stronger; edge size R-squared 1.2-1.6% is small,
   so measure costs first.
3. **5-minute ORB with a random-direction control and a risk floor (2.2).** Documented hit rate 24%, +0.13R; the outside
   replication shows gross +0.147R on NQ and rule-minus-random +0.124R (t 2.1). Avoids F4 by skipping days when the first
   candle's risk is under about 2x round-trip cost and by judging against the same bracket with random direction.
4. **Crabel stretch breakout with NR7/NR4 day-before filter, plus Williams volatility breakout (2.6, 2.7).** Weakest
   documentation of the four (a disputed 1987 contest, a 1990 book, community rules): include only as one pre-registered
   range-expansion family on NQ daily range with intraday entries. Avoids F6 by having two fixed parameters (k and stretch
   length) and a regime-independent trigger.

## Crypto (3; I could not find a fourth that is both documented and untested)
1. **Portfolio-level volatility targeting of the daily trend book (3.1).** SFI paper's 25% target, 90-day volatility, 200%
   cap, monthly rebalance, applied to the Donchian family that is the project's only crypto edge. Avoids F4 (monthly
   rebalance) and part of F1 (cuts exposure when volatility spikes in bears); F5 stays open because the project measured
   Donchian failing 2025-26: this is a sizing change, not a new entry, so expect a smaller drawdown, not a new source of return.
2. **Delta-neutral perpetual-vs-spot basis (3.3, 3.4).** Peer-reviewed or arXiv-documented; payoff does not depend on
   direction (route C), simulable with Binance public funding and spot history as one synthetic series without the broker
   changes that blocked it before. Avoids F1 and F5 by not needing a market direction. Honest expectation: yield at
   Treasury-bill level (A56, A65), so it will not reach "huge"; its value is a drawdown-free diversifier.
3. **Weekly time gate on documented intraday trend (3.6 plus 2.1 on BTC perps).** One practitioner blog (gross, no rule), so
   treat it as a hypothesis: apply the noise-band rule of 2.1 to BTC perps only in the Sunday-evening-to-Monday window and
   compare against all hours. Avoids F6 by fixing one window from the source before any test. Costs 0.14% on majors is the
   likely killer (F4); stop early if gross is under 2x costs.

## Not recommended (documented, but they fail the brief's causes)
- Pre-FOMC drift, overnight and European-open drift (2.11, 2.12): disappeared (F5), too few trades.
- Volume-weighted TSMOM (3.8) and CTREND (3.2): no costs or already collapsed.
- Connors RSI(2), short-term reversal, MAX, IVOL, low-vol, 52-week-high cross-sections, MSCI, foreign flow, PEAD as a
  stand-alone rule: already tested here (sections 1.9 to 1.13).
- Kell, Weinstein, Darvas, Raschke, Unger, Davey: rules not public at codifiable precision, or already covered.

# Counts and gaps

- Entries: section 1 has 19 (1.1 to 1.19; 1.19 is a "not usable" list), section 2 has 12 (2.1 to 2.12), section 3 has 11
  (3.1 to 3.11). Top picks: 5 IDX, 4 index futures, 3 crypto.
- Could not verify: Minervini's RS 70 and VCP thresholds (book not opened); Kell's thresholds; Clenow's exit rules and the
  book's own results; the Zarattini papers' cost model and exact leverage (PDF unreadable here, SSRN 403); Gao et al.'s own
  trading result; Frog in the Pan (search failed); Wen et al. results; Carver's records; Raschke's records; Michelle
  Williams 1997; AAII's 19.2% at page level; Han-Yang-Zhou, Blitz and Rouwenhorst cost and out-of-sample detail.
- No Indonesian-specific paper meeting the "documented" bar was found: the three momentum studies are small-journal, pre-2008
  samples, and the auto-rejection work is theses on volatility.
