# Round 16 W1: where every rule element comes from

"(unverified)" = inferred by W1, not stated in the source. Transcripts: YouTube auto-captions pulled with yt-dlp
(`--write-auto-subs`, en-orig), read in full for video 1 and searched for the others; the files were kept in the session
scratchpad, not in the repo.

## 1. Powell Trades: the "10 AM" key-open model on NQ (F-SB-P)
**What "his silver bullet on NASDAQ" is.** No Powell Trades source names a "silver bullet". His own channel
(youtube.com/@powelltrades, ~26k subscribers by his own words) and the many third-party breakdowns ("Powell 10AM Model",
"10am Key Open Model (Powell)") call his NQ setup the **10 AM model / 10 AM key open**. It lives inside the same
10:00-11:00 New York hour as ICT's Silver Bullet, which is most likely why Rassam called it that (unverified). W1 tested
both: his 10 AM model (§1) and the literal ICT Silver Bullet (§2).

Sources: (A) "The OFFICIAL 10am Trading Guide", Powell trades, https://www.youtube.com/watch?v=ZUXMPV_4bVY (31 min, read
in full); (B) "How to find tick precision entries everyday", https://www.youtube.com/watch?v=Y-oqSZmNo4U ; (C) "How to
identify high probability trading conditions (stop getting manipulated)", https://www.youtube.com/watch?v=3KgvdWAmyaE ;
(D) "How to structure a Rejection block entry", https://www.youtube.com/watch?v=AGmRZ9Te9NY ; (E) "Powell strategy live
trade execution (1:7RR)", https://www.youtube.com/watch?v=4COROwkO3DI . A Scribd "Powell Trades Complete Guide"
(https://www.scribd.com/document/1066079468) is a third party's summary of ~30 of his transcripts; its text was not
readable without a login and was not used.

| Element | His words (source) | Coded as |
|---|---|---|
| Instrument, chart | NQ ("ENQ"), ES beside it; 1m entries, watches 1m/3m/5m closes (A) | NQ 1m, ES as partner |
| Time | "when the 4hour candle opens at 10:00 a.m. ... 10 a.m. becomes the opening" (A, B) | K = open of the 10:00 bar |
| Idea | 4h candles have wicks both sides; "open, high, low, close / open, low, high, close"; the first move after 10:00 is the manipulation, "look for the opposite" (A, B) | first move from K = manipulation |
| Manipulation size | "two points of bottom wick ... equal to no bottom wick ... a two-point manipulation, that's not a manipulation" (A) | H - K >= 0.05 x ADR14 (unverified threshold) |
| Confirmation | "some candle closures below 10:00 a.m. ... one candle close, two candle close"; "the 10:05 five-minute candle closes below the 10:00 opening price ... change in state of delivery" (A) | two 1m closes below K and a 5m close below K |
| Entry | "We place our limit at 10:00 a.m." (A) | E1 sell limit at K, fill through by a tick |
| Alt entry | "entry trigger ... a lower time frame rejection block that taps the level and then rejects"; rejection block = a candle that wicks into the level and closes bearish (A, D) | E3 |
| Window | trades the "New York AM session" (A, C) | triggers 10:00-10:59, orders to 11:00 (unverified) |
| Stop | "your stop-loss size is always going to be subjective to volatility"; above the high ("a high that you can go off of"), else above the 0.5 fib; or sized from the target for 1:5 ("I can afford to put a 20 point stop") (A) | stop = manipulation high + 1 tick (P1-P4, P6); 1:5-sized (P5) |
| Target | "the closest target, the strongest closest draw on liquidity" e.g. equal lows near the open (A) | nearest untaken of 09:30-10:00 extreme, overnight extreme, prior RTH extreme (unverified list) |
| R:R | "I like to go for at least one to fives"; 1:7, 1:17 shown (A, E) | RR >= 1 to trade; P5 sizes 1:5 |
| Management | moves to break-even (A) | P6 BE at +1R (unverified trigger) |
| Trades a day | "If I take two losses in a row in a day, I'll get off" (A) | at most one trigger per side a day |
| Filters | "previous session expanded a lot ... like 600 points" no NY trade; "no correlation" with ES; "before red folder news such as CPI, PPI and NFP" wait until released; "FOMC in PM session, AM session usually is really ass"; "no news Mondays I don't trade"; "day before NFP sometimes don't trade" (A, C) | Monday skip; overnight range > 2x 20-day median (unverified mapping of "600 points"); FOMC day and day before NFP skip; ES must also break its 10:00 open the same way. PPI dates not on disk. 08:30 news is before 10:00, so no skip on CPI/NFP days |
| Hold | not stated | flat by 14:00, the close of the 10:00 4-hour candle (unverified) |
| His caveat | "I just keep seeing people kind of trade 10 a.m. too mechanically, which it shouldn't be. You should have a bias" (A) | not codable: no bias input; this is the honest limit of any mechanical test of his model |

## 2. ICT Silver Bullet, literal (F-SB-S)
Windows 03:00-04:00, 10:00-11:00, 14:00-15:00 New York; a sweep of liquidity inside the window, displacement leaving a
fair value gap, entry on the retrace into the gap, stop beyond the sweep, target the opposing liquidity. Sources: ICT's
public description as summarised in vault `10-Strategies/Strategies/ICT Silver Bullet.md` and `10-Strategies/ICT.md`;
three windows confirmed at https://www.fluxcharts.com/articles/ict-silver-bullet-strategy-explained-how-to-identify-and-trade-it ;
the "previous hour high/low" as the swept liquidity follows the variant listed at
https://traderssecondbrain.com/strategies/ict-silver-bullet-previous-hour-sweep (unverified as ICT's own wording).
Limit at the gap's near edge (first touch), target = the prior hour's opposite extreme, flat one hour after the window
(unverified).

## 3. Zarattini, Aziz, Barbon (2024/2025): "Beat the Market: An Effective Intraday Momentum Strategy for S&P500 ETF (SPY)" (F-IM)
Open copy read: University of St. Gallen repository PDF,
https://alexandria.unisg.ch/server/api/core/bitstreams/a99aba00-f967-49b3-aceb-f544dc386e0b/content (SFI working paper
24-97, dated 2025-02-03). Verified in the text:
- move(t-i, HH:MM) = |Close(t-i, HH:MM) / Open(t-i, 9:30) - 1|, i = 1..14; sigma = mean over the 14 days.
- UpperBound = max(Open(t, 9:30), Close(t-1, 16:00)) x (1 + sigma); LowerBound = min(...) x (1 - sigma).
- Trading only at HH:00 and HH:30; first position at 10:00; long above the band, short below; close at 16:00; a crossover
  of the opposite band reverses; "Stop losses can also be triggered only on semi-hourly intervals".
- Trailing stop: long max(UB, VWAP), short min(LB, VWAP); VWAP from market-hours data only.
- Sizing: AUM / Open x min(4, 2% / sigma_SPY daily, 14 days). Costs: $0.0035 a share commission, $0.001 a share slippage.
- Reported 2007-2024: 1,985% total, 19.6% a year, Sharpe 1.33, hit ratio 43% (current band + VWAP, dynamic sizing).
W1 departures: NQ and ES futures instead of SPY (the paper is on SPY); R unit = O x sigma (the band half-width) so that
the account and the gates work in R; sizing in the demo by that R instead of the paper's 2% vol target (stated in
PREREG); the 15/10/1-minute check steps are the owner's ask, not the paper's.

## 4. Opening range break (F-ORB)
- Form A: Zarattini and Aziz (2023), "Can Day Trading Really Be Profitable?", SSRN 4416622 (not opened here). Rule as
  summarised by CXO Advisory (https://www.cxoadvisory.com/technical-trading/day-trading-with-an-opening-range-breakout-strategy)
  and the scout (`s1_sources/SOURCES.md` §2.2): first 5-minute bar up → buy at the second bar's start, stop at the first
  bar's low, target 10R, else out at the close; down mirror; doji none. Also confirmed in the 2024 paper's text: "If the
  first 5-minute candlestick was bearish ... our system would only take a short position" (reference [23] there).
- Form B: Zarattini, Barbon, Aziz (2024), "A Profitable Day Trading Strategy For The U.S. Equity Market", read at
  https://www.alexandria.unisg.ch/server/api/core/bitstreams/3c2989c4-688d-4d78-8a71-f02690990d51/content : "we placed a
  stop order ... at a level equal to the high/low of the 5-minute range, in the direction of the opening range"; "a stop
  loss order at a 10% ATR distance from the executed entry price"; "closed the position at the end of the trading
  session (i.e., 4:00 pm ET)"; 1% risk, 4x leverage cap. W1 uses ADR14 (RTH high - low) for ATR (no prior close, so the
  roll jump cannot enter it) and the stop at 10% ADR14 from the order level (sim.py prices R from the order level).
- 1, 10, 15, 30-minute ranges: the owner's ask; not in the papers.
- Outside replication (scout §2.2, https://www.mql5.com/en/blogs/post/776235, author unverified): NQ gross +0.147R, net
  +0.002R at a 2.5-point spread. Cost arithmetic for this round: DEVIATIONS D3.

## 5. Own family: market intraday momentum (F-MIM)
- Gao, Han, Li, Zhou (2018), "Market intraday momentum", J. Financial Economics 129(2) 394-414: the first half-hour
  return (prior close to 10:00) and the 12th half-hour predict the last half-hour (econpapers link in the scout §2.4).
- Baltussen, Da, Lammers, Martens (2021), "Hedging demand and market intraday momentum", J. Financial Economics 142(1)
  377-403: the same on 60+ futures, the return up to the last half-hour predicts it, tied to dealer gamma hedging.
- Not opened here (journal paywall); rule forms from the scout's summary and the abstracts (unverified in detail):
  M1 = Baltussen's "rest of day" sign, M2 = Gao's two-signal agreement. The stop (A30) and the 10-minute M4 are W1's.
