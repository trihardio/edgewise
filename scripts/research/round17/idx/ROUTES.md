# Route tree, IDX lab (written 2026-12-22 after the edge map, before any route was run)

Map facts used (design 2005-2019, bought one session after the signal, liquid tier Rp 5 bn): a round trip costs about 1.4%
(0.40% fees, two ticks of 0.49%). At 1 and 5 sessions no fact clears 0.5%. At 60 sessions the top ten by a mix of 12-month
gain per unit of risk, nearness to the year high and volume pickup beat the tier by +2.3% to +4.7% in both halves, all of
it while IHSG is in its bull label (about +4% to +6.6%, against -0.6% to -2.5% outside it).

| # | Route | Who loses | Kill rule (1x costs) |
|---|---|---|---|
| A | Leaders book: hold the top N by that mix, slow turnover, cash when the market gate is shut | holders who sell winners early; capital that arrives slowly after volume picks up | odd quarters: CAGR not 5 points above the same-gate equal-weight tier, or below the 95th percentile of 200 random books; or even quarters not above the tier |
| B | Low volatility tilt or volatility sizing inside A | lottery buyers of high-volatility names | does not lift Sharpe by 0.10 on odd AND on even |
| C | Closes at the upper limit (ARA) or lower limit (ARB) | buyers locked out at ARA; forced sellers at ARB | no horizon 1-20 with mean net above 0 in odd and even, with locked fills skipped |
| D | Slow commodity trend (coal, palm oil, nickel, gold, oil; 1-3 months) into the IDX stocks that sell it | holders who watch the stock and not the commodity | 20/60-session excess under 2.8% in odd, or wrong sign in even |
| E | Breadth and index gate as timing for the whole tier | holders who sit through weak markets | gated tier has a lower Sharpe than the held tier on odd or even |
| F | Calendar (turn of month, Dec/Jan, Lebaran) | year-end and salary flows | effect under one round trip: overlay on entry timing only, never a rule |
| G | v10 inside a better portfolio (slots, volatility sizing) | as v10 | does not beat v10's own demo account on odd and even |

Order: A first (largest mean edge), then E and B as parts of A, then G as the comparison, then C and D as separate
sources that could be combined with A. Dead routes get one line in the table of the report, no polish.

## What happened (added after the runs)

| Route | Result | Why |
|---|---|---|
| A Leaders book | frozen and read once | design 22.9% a year, Sharpe 1.74; sealed 14.7%, 1.29; misses pass item 6 (v10 on the 1bn+ tier) |
| B Low volatility | dead | inverse-volatility weights: odd Sharpe 1.63 against 1.68; as a score part it cut return and odd Sharpe |
| C ARA / ARB closes | stopped | kill rule did not strictly fire: 3 of 20 cells positive in both halves (first ARA close, 3 sessions, t 0.8 / 0.4; ARB close and first ARB close, 5 sessions, both negative in 2015-19); neither clears twice the cost in both |
| D Commodity trend | dead | pooled 60-session excess +2.6% odd, +3.1% even, t 0.42; coal alone rests on a few episodes |
| E Index and breadth timing of the whole tier | dead alone | gated tier Sharpe 0.54 / 0.31 against 0.68 / 0.52 held; kept only as a half-size switch inside A |
| F Calendar | dead | best four turn-of-month days sum to about 1.0%, under one round trip; Lebaran not measured |
| G v10 with other sizing | dead | 2% risk: Sharpe 0.58 against 0.58 (5bn), 0.74 against 0.80 (1bn+) |
