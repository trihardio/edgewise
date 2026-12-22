# Round 18 web lab (2026-12-22). No backtests run.

## Verdict
No ready-made edge found. Most strong published claims are already tested here, or fail on re-check.
Three worth testing: (1) stock/bond rebalancing front-run, (2) order-book depth collapse as a guard,
(3) Treasury auction cycle. All three are unproven here; priors are modest.

Recall = `python -m edgewise recall` plus both ledgers' Table A / List E. "New" means no hit found, not proof.
"Opened" pages were fetched as text (mostly abstracts). No full PDF was read.

## Ideas, best first
Format: claim | loser on other side | survives retail cost? | data | new? | kill test.

1. Rebalancing front-run (ETF). When stocks are overweight, funds sell stocks, buy bonds: next-day equity return
   -17 bp (NBER w33554, abstract opened: https://ideas.repec.org/p/nbr/nberwo/33554.html). Loser: pensions on
   public rules. Cost: SPY/TLT about 10 bp round trip a leg, so margin is thin; the number is a conditional mean.
   Data: SPY, TLT daily. Yahoo gave 429 at test time; use cache or retry. FRED fredgraph.csv 200.
   New: yes (recall only finds index rebalancing). Kill: rebuild the drift-from-60/40 signal on 2003-17; next-day
   spread under 20 bp or |t|<2 ends it. Paper's sample overlaps the sealed years: state it.
2. Order-book depth collapse as a GUARD (crypto): block entries or cut size when +/-1% depth drops hard.
   Evidence: pre-event L2 state is the first-order predictor of liquidity-state transition around macro events,
   BTC/ETH 2023-26 (https://arxiv.org/abs/2607.09230, abstract). It predicts liquidity, not direction.
   Loser: nobody; this is loss avoidance. Data: data.binance.vision daily bookDepth (200 for 2023-01-01 and
   2026-12-20; columns timestamp,percentage,depth,notional; about 0.5 MB/day). New: never used (ledger D2).
   Kill: on 2023 only, do Flow Book / listing-short trades entered in bottom-decile depth do worse by >0.1R?
   Limit: one design year. Only majors are practical on this Mac.
3. Treasury auction cycle. Prices fall before auctions and recover after; issuance cost 9-18 bp of size
   (Lou, Yan, Zhang: https://researchonline.lse.ac.uk/id/eprint/43120, abstract). Loser: Treasury, via dealers
   with limited balance sheet. Cost: about 10 bp round trip on IEF/TLT, close to the effect; old sample.
   Data: api.fiscaldata.treasury.gov auctions_query 200 (from 1979); FRED yields 200. New: yes.
   Kill: 2003-17, buy auction close, sell +5 days, minus same-weekday non-auction windows; net under 10 bp ends it.
4. Leverage/flow early warning as a GUARD. 7 BTC cascades 2022-25: only regularity is compressed taker-flow
   variance (placebo p~5e-6), "population-level precursor, not a per-event alarm"
   (https://arxiv.org/abs/2607.27070). Data: Binance daily metrics, 5-min OI, long/short, taker ratio
   (200 for 2021-12-01 and 2026-12-20). New: as protection yes; as entry tested (rounds 11, 15, 17).
   Kill: false-alarm rate; if the guard blocks more than 10% of days for no drawdown cut of a fifth, drop.
5. COT positioning / spreading pressure on commodities and FX. Claims seen in search only, not opened: treat
   as unverified. Data: publicreporting.cftc.gov JSON 200; cftc.gov yearly TFF zip 200. New: no COT backtest
   found. Loser: trend-chasing speculators. Weekly, ETF/futures cost small. Kill: Tuesday data, trade Monday
   after release, 2007-17 rank IC by market; |t|<2 pooled ends it.
6. Cash-and-carry with a crash warning. Crypto carry reaches 60% a year and high carry precedes crashes
   (BIS WP1087: https://www.bis.org/publ/work1087.htm, abstract). Loser: leveraged trend chasers.
   Cost: spot 0.10% + perp a side, so only long holds. Data: fundingRate archive 200. Ledger List E9 "not built";
   round16 SOURCES 3.3 covers it. Kill: funding minus costs, 2023 design alone, versus T-bill. Returns are
   reported as much lower since 2024 (not verified). Alternative use: high funding as a size cut for longs.
7. FOMC / CPI blackout as a GUARD. No paper opened; prior is weak. Data: federalreserve.gov calendar 200;
   bls.gov ics 403. New use only (round 13 tested releases as entries). Kill: passed strategies' R inside vs
   outside +/-12h on design.
8. USDT net inflow to exchanges predicts BTC/ETH up over 1-6h; ETH net inflow predicts ETH down, 2017-23
   (https://arxiv.org/abs/2411.06327, abstract; no cost stated). Loser: slow flow watchers.
   Data: coinmetrics community FlowInExNtv 200, daily only; hourly flows not confirmed free. D-167 feed is
   context only. Kill: daily lag-1 rank IC 2019-23; under 0.03 ends it. Daily likely too slow.
9. Coinbase premium and Upbit KRW premium. No study found. Round 13 lists "Coinbase/Upbit premium: not tested".
   Data: api.exchange.coinbase.com candles 200, api.upbit.com candles 200. Loser: unclear (weak reason).
   Kill: premium z-score against next-day BTC, 2019-23; t<2 ends it.
10. 6h trend with monthly rolling-Sharpe coin selection, 70/30 long/short: claimed Sharpe 2.41, maxDD -12.7%,
    150+ pairs, 2022-24 (https://arxiv.org/abs/2602.11708, abstract). Survivorship and selection not checked.
    Near-tested (Donchian A01-A24 fail 2025-26). Kill: design 2020-23 on point-in-time list; alt cost 10 bps.
11. DVOL level/term as a book size dial. Deribit get_volatility_index_data 200 (2021 on). Option selling was
    tested (round 14 W3); DVOL is a forecast challenger. As an overlay on Flow Book: not found. Sealed years read
    for the book: design only, then paper.
12. VIX/VIX3M inversion as a risk-off overlay for ETF/IDX books. cdn.cboe.com VIX and VIX3M csv 200. Partly
    measured (D-168 gauges gave no direction), so judge only as drawdown cut. Kill: drawdown not down a fifth.
13. News-peer reversal: after a large idiosyncratic shock, news-linked peers move the OPPOSITE way for weeks
    (Schwenkler & Zheng, J. Corp. Fin. 2025, abstract:
    https://ideas.repec.org/a/eee/corfin/v93y2025ics0929119925000409.html). Loser: overreacting retail.
    Blocker: needs historical co-mention news; GDELT gave 429. Correlation peers would repeat A57-A59. Low.
14. IDX foreign net buy predicts higher excess return (Economic Modelling 2024, abstract:
    https://ideas.repec.org/a/eee/ecmode/v135y2024ics0264999324000865.html). Loser: domestic retail.
    Blocker: round16 SOURCES 1.13 says foreign flow tested, none passed; idx.co.id answered 403 to curl. Drop
    unless the project's existing summary store has years the old test never saw.

## Dropped (already tested or broken)
- CTREND factor: re-audit takes Sharpe 2.08 to 0.01, net -0.87%/week (https://arxiv.org/abs/2611.01951). Do not build.
- Cross-sectional momentum, weekly baskets, residual reversal, funding tilt: A22, A57-A63.
- Stop hunts / liquidity sweeps: A75, LIT-1, R15-12. Osler's FX stop-cluster work is older FX evidence, not new data.
- BTC dominance rotation: searches gave trade press only, no tested study. No evidence to build on.
- Token unlocks, listings, delistings: rounds 7-13. Variance premium: round 14 W3.
- IDX MSCI/LQ45 flows, ex-dividend, ARA/ARB: I71, round16 SOURCES 1.13. Rights issues: no free dated source.
- Intraday momentum, ORB, pre-FOMC, overnight drift on NQ/ES: round16 SOURCES section 2.
- ETF/FX trend and carry: the world lab owns it this round (its PREREG). Nothing new added here.
- Volatility-managed overlay, portfolio combination: vault note exists; sleeves/portfolio labs own it.
- Liquidation history: USDT-M liquidationSnapshot 404 (issue binance-public-data #337: none after 2024-03-31).

## Free sources probed today (plain curl, no key, no spoofing)
| Source | Span / grain | Status |
|---|---|---|
| data.binance.vision/data/futures/um/daily/metrics | 2021-12 tested, to 2026-12-20; 5 min | 200 |
| .../futures/um/daily/bookDepth | 2023-01 tested, to 2026-12; ~30 s, % bands | 200 |
| .../futures/um/monthly/premiumIndexKlines, fundingRate, aggTrades | 1h; 8h; tick (BTC month 677 MB) | 200 |
| .../futures/cm/daily/liquidationSnapshot | coin-margined only; 2024-09-01 tested | 200 |
| .../option/daily/EOHSummary | 2023-06-01 tested; short span | 200 |
| deribit.com/api/v2/public/get_volatility_index_data | 2021 on; daily tested | 200 |
| api.exchange.coinbase.com/products/BTC-USD/candles | daily, paged | 200 |
| api.upbit.com/v1/candles/days | daily, paged | 200 |
| api.bybit.com/v5/market/open-interest | paged | 200 (his hotspot blocks it) |
| community-api.coinmetrics.io/v4 asset-metrics | daily | 200 |
| stablecoins.llama.fi/stablecoincharts/all | 2017-11 on, daily | 200 |
| api.alternative.me/fng/?limit=0 | daily | 200 |
| wikimedia pageviews API | 2015 on, daily | 200 |
| publicreporting.cftc.gov, cftc.gov/files/dea/history | weekly | 200 |
| fred.stlouisfed.org/graph/fredgraph.csv | DGS10 from 1962 | 200 |
| api.fiscaldata.treasury.gov auctions_query | 1979 on | 200 |
| data-api.ecb.europa.eu EXR | daily FX | 200 |
| cdn.cboe.com VIX_History / VIX3M_History | daily | 200 |
| federalreserve.gov FOMC calendar | html | 200 |
Refused or failed: idx.co.id 403, farside.co.uk 403, bls.gov 403, dukascopy 429, Yahoo 429 (likely load from
this machine), GDELT 429 (1 request / 5 s), KSEI holding page 404 / no connection.
Spans marked "tested" were not checked for first available date.
