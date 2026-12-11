---
type: concept
status: draft
family: Orderflow
aliases: ['VP', 'Volume at Price', 'POC', 'Value Area', 'VAH', 'VAL']
detector: edgewise.ta.library:poc, vah, val (rolling POC and value area; HVN/LVN pending)
tags: [concept, orderflow, volume-profile]
source: claude
updated: 2026-12-10
---
# Volume Profile

## Definition
A histogram of traded volume by price over a range: a session, a fixed range, the visible chart, or many sessions
(composite). It shows where the market *accepted* price (lots of trade) and where it *rejected* it (little trade).
- **POC** (point of control): the row with the most volume.
- **Value area (VA):** the rows around the POC that hold ~70% of the volume. **VAH / VAL** are its top and bottom.
  70% is a convention: about one standard deviation of a bell curve (68.3%) (CQG help; Dalton, *Mind Over Markets*).
- **HVN / LVN:** high- and low-volume nodes, see [[HVN and LVN]]. The folklore: HVNs act as magnets and balance areas, and price travels fast through LVNs. Tested there: no "fast lane" through LVNs on BTC 1h.

## Objective detection rule
1. Rows of fixed size over the range. Each bar's volume is spread evenly over the rows its high–low touched (bar data), or
   each trade is binned by its price (trade data).
2. POC = argmax(row volume).
3. Value area: start at the POC and repeatedly add the heavier neighbouring side until ≥ 70% of total volume is inside.
   - *1-row step:* compare the next row above vs the next row below (common platform rule).
   - *2-row step:* compare the next two rows above vs the next two below. This is attributed to the original CBOT /
     Steidlmayer method in secondary sources; the primary CBOT text was not found.
4. HVN / LVN (draft): local maxima / minima of the profile smoothed over 3 rows, with prominence ≥ 20% of POC volume.

Edgewise has `poc(n, bins)` today: a rolling POC over the last n bars, binning typical price × volume, causal.
HVN/LVN are pending (`config/tools.yaml → ta.volume_profile: stub`).

Added 2026-12-10: `vah(n, bins, pct=70)` and `val(...)` (`ta/library.py`, DSL functions) give the rolling value area over
the same histogram as `poc`, grown by the *1-row step* (the heavier neighbour bin, a tie goes up) until pct % of the volume
is inside. VAL is the lower edge of the lowest bin, VAH the upper edge of the highest. NaN with no volume (FX bars carry
0). No edge is claimed: they are levels, not a measured signal.

## Parameters
| Name | Default | Notes |
|---|---|---|
| range | session | composite = many sessions |
| row size | ~60 rows over the range | results move with row size |
| value share | 0.70 | |
| step | 1 row | 2 rows = CBOT variant |

## Variants and where schools disagree
- Volume profile vs TPO profile ([[Market Profile]]). Measured below: they can disagree by thousands of dollars on a trend day.
- 1-row vs 2-row value-area step: on 2026-11-20 they gave VAH 61,600 vs 61,700 (same VAL). Different platforms will
  differ by a row.
- Session vs composite vs anchored (from a swing or event).

## Pitfalls
- **Lookahead:** a session's final POC/VA is only known at the close. Intraday signals must use the *developing*
  profile, or the previous session's.
- Bar-based profiles are approximations: a 1m bar's volume did not trade evenly across its range.
- Crypto has no official session; the UTC day is a convention. US: use RTH 09:30–16:00 New York. IDX: the exchange
  session in Asia/Jakarta.

## Measured (2026-11-20, BINANCE:BTCUSDT, $100 rows)
| | Volume profile | TPO profile |
|---|---|---|
| POC | 59,050 | 61,750 |
| VAH | 61,600 (2-row: 61,700) | 62,700 |
| VAL | 57,800 (2-row: 57,800) | 59,200 |

Open 61,986.73 · close 58,951.51 · high 62,639.52 · low 57,778.35. The day traded *time* up high (TPO POC 61,750) and
*volume* low (POC 59,050), where the selloff happened. Which "value" you use changes the levels by $2,700.

![[assets/concepts/session-profile-btc.png]]

## Data required
OHLCV (approximate) or trades. All markets.

## Used by
- Not used by a strategy yet. `research.technicals` maps volume profile levels in its reports.

Related: [[Delta Flow Profile]] · [[Auction Market Theory]] · [[VWAP]]

## In the app (2026-11-27)
The Chart has TradingView's **Volume Profile / Fixed Range**: rows from the left of the range, up and down volume side by side, value area brighter, POC line. Colours and width are TradingView's own defaults read from TradingView Desktop; inputs are Rassam's (150 bars, 24 rows, 70%). Volume is spread over each candle's high-low range, while TradingView uses lower-timeframe bars, so rows can differ slightly. Uses the same picked candle range as [[Delta Flow Profile]]. D-089.

## Settings (2026-11-29)
The chart's version now has TradingView's Inputs / Style / Visibility tabs with Rassam's settings (150 bars, 24 rows, 70%,
POC width 2) and colours that can be changed. The colours are blue for up, orange for down and a red POC line, matched to
the screenshots by eye. They replace the defaults described above. The POC line runs to the right edge, and a blue label
shows its price. [[Decision Log]] D-116.
