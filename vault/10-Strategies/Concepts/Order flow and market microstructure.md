---
type: concept
status: draft
family: Orderflow
aliases: ['Market microstructure', 'Order book dynamics', 'Level 3 order flow', 'Depth heat map', 'Book over time', 'Order flow imbalance']
detector: ui/src/quant/lab/orderbook.ts (imbalance, diffBooks, heatGrid); page ui/src/quant/lab/OrderFlow.tsx
tags: [concept, orderflow, microstructure, crypto, data]
source: claude
updated: 2026-12-05
---
# Order flow and market microstructure

## Definition
**Market microstructure** is how prices form from the orders that meet in a book. A **limit order** rests at a price and
waits. A **market order** (the *aggressor*) takes what rests: a buy lifts the best ask, a sell hits the best bid. The
book is the list of resting sizes by price. **Order flow** is the signed stream of aggressor volume (buys minus sells),
and **book changes** are the adds, cancels and fills at each price.

What a trader can read from it:
- **Spread** (best ask minus best bid), in basis points of the mid: the price of trading right now.
- **Depth** at each price, and how fast it is replaced after a fill.
- **Imbalance**: more size resting on one side than the other.
- **Tape**: the last trades, with the aggressor's side.
- **Book over time**: a depth heat map (price on the vertical axis, time across, brightness = resting size) with the
  price path drawn through it. A bright band that the path bounces off is a wall; a band that vanishes as price
  approaches was pulled, not hit.

Level 1, 2 and 3 (best quote and last trade; size at every price; every order with its id) are in
[[Market Data Levels (L1 L2 L3)]]. Related orderflow notes: [[Imbalance (Orderflow)]] (the footprint imbalance, a
different thing from the book imbalance here), [[Delta Flow Profile]].

## Objective detection rule
As built in `ui/src/quant/lab/orderbook.ts` and shown on Quant > Models > Order flow. All of it uses only snapshots and
trades already received (no lookahead).
1. **Snapshot.** Binance `<symbol>@depth20@100ms`: the top 20 bid and ask levels as a whole snapshot, about every
   100 ms (measured 2026-12-05: 9 to 10 a second on BTCUSDT spot and ETHUSDT futures). Not a delta.
2. **Trade.** `<symbol>@aggTrade`: price, size, time and `m` (true when the buyer was the resting order). The aggressor
   sold when `m` is true.
3. **Spread in bps** = (best ask − best bid) / mid × 10,000.
4. **Top-n imbalance** = (bid size − ask size) / (bid size + ask size) over the best n levels (n = 10), by size not value;
   +1 is all bids, −1 is all asks, 0 is empty or balanced.
5. **Book changes between two snapshots**, per price level that both snapshots can see (the deepest price shown by both is
   the edge; a level that slid into or out of the top 20 is not a change):
   - fill = min(size traded at that price on the matching side since the last snapshot, size that was resting);
   - the rest of the size change, after adding the fill back, is an **add** if positive and a **cancel** if negative.
   A sell at a bid price is a fill of that bid; a buy at an ask price is a fill of that ask. Labelled on screen as
   "inferred from level sizes": the free feed has no order ids.
6. **Heat map.** One column per 250 ms (or four of them, 1 s, for the 4-minute view): the last snapshot in that slice,
   carried over quiet slices (the feed sends nothing while the book is still). Rows are price bins across the path of
   the price plus half the typical depth span. Brightness = square root of resting size over the 97th percentile of
   non-empty cells, so one wall does not wash out the rest. A dropped connection starts a fresh picture.

## Parameters
| Name | Default | Notes |
|---|---|---|
| Levels per side | 20 | all Binance's partial book stream gives |
| Snapshot | 100 ms | the faster stream |
| Imbalance depth | 10 levels | common choice; no tuning |
| Heat column | 250 ms (1 s in the 4-minute view) | 240 columns across |
| Ladder rows | 8 each side | display only |
| Memory | 2,000 trades, 400 book changes, 960 columns | ring buffers; nothing is stored |
| Redraw | at most 4 per second | live data never animates for effect |

## Variants and where schools disagree
- **Imbalance** by size, by notional, or distance-weighted; **microprice** = (bid × ask size + ask × bid size) / (bid size
  + ask size). Cont, Kukanov and Stoikov (2014, "The price impact of order book events") describe *order flow
  imbalance* (changes in best-quote sizes, not just their levels) as the main driver of short-horizon price changes,
  with a slope that falls as depth rises. Cited from memory, not re-read for this note.
- **Aggressor side** from the exchange flag (Binance `m`) where there is one; **Lee-Ready** (compare to the mid) or the
  **tick rule** where there is not. Not needed on Binance.
- **True Level 3** follows each order by id (add, modify, cancel, execute) and so also knows queue position. Only paid
  feeds have it (Nasdaq TotalView-ITCH for US stocks, CME market-by-order for futures). Not used here.

## Pitfalls
- Snapshots sample the book. Orders added and pulled between two snapshots, and the order inside a queue, are invisible.
- A cancel is not always a cancel: an order that moves to another price shows as a cancel and an add. Pulling size when
  price approaches (spoofing or just risk management) looks the same as any cancel.
- Hidden and iceberg orders do not show. Depth beyond the 20th level is unknown.
- `aggTrade` merges fills of one taker order at one price and moment, so counts of trades are not counts of orders.
- The spot snapshot has no exchange time; the page stamps it on receipt. Trade time is the exchange's. The two clocks
  differ by network delay (tens to hundreds of ms), so a trade can be matched to the neighbouring snapshot.
- A heat map's colour scale is relative to what is on screen. Read it as shape, not as a size.
- **No edge is claimed.** The page shows the book; whether imbalance or flow predicts the next move beyond costs is a
  separate measurement that has not been made here.

## Data required
Free, public, read-only: Binance spot `wss://stream.binance.com:9443/stream?streams=<sym>@depth20@100ms/<sym>@aggTrade`;
USDT-M futures split across `wss://fstream.binance.com/public/stream?streams=<sym>@depth20@100ms` (depth) and
`wss://fstream.binance.com/market/stream?streams=<sym>@aggTrade` (trades), both measured 2026-12-05. The browser connects
directly and closes the sockets when the page does. Bybit's public feed was not added. Stocks need a paid feed (see
[[Market Data Levels (L1 L2 L3)]]); the LSE Data package installed here has Level 2 and 3 only on those paid feeds.

### Measured on 2026-12-05 (20 s reads, the page's own code run in Node)
| Feed | Snapshots | Trades | Inferred changes kept (last 400) |
|---|---|---|---|
| BTCUSDT spot | 196 | 623 | 197 adds, 186 cancels, 17 fills |
| ETHUSDT futures (12 s) | 114 | 2,340 | 183 adds, 112 cancels, 105 fills |
Most book activity is quotes being added and pulled; fills are the minority on spot. This says the inference runs on live
data, not that the classification is right: no feed with order ids was available to check it against.

## Used by
- [[Market Data Levels (L1 L2 L3)]]
- [[Imbalance (Orderflow)]]
- [[Delta Flow Profile]]
- Quant > Models > Order flow (`ui/src/quant/lab/OrderFlow.tsx`, tests in `ui/tests/orderbook.test.ts`)
