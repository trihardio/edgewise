---
type: concept
status: draft
family: Orderflow
aliases: ['Level 1', 'Level 2', 'Level 3', 'L1', 'L2', 'L3', 'Market depth', 'Order book data', 'Order-by-order data', 'Market by order', 'Market by price']
detector: not built for strategies (crypto depth and aggTrades are readable free, nothing stores them yet); bar-based estimate in ui/src/chart/deltaflow.ts
tags: [concept, orderflow, data, microstructure]
source: claude
updated: 2026-11-27
---
# Market Data Levels (L1 L2 L3)

## Definition
"Level" names how much of the order book a feed shows.

| Level | Also called | Contains | Size |
|---|---|---|---|
| **L1** | Top of book, TOPS | Best bid and best ask (price and size), last trade (price, size, time) | Small |
| **L2** | Market depth, market by price (MBP) | Total size resting at each price, several levels deep, on both sides. Orders at one price are added together. | Medium |
| **L3** | Market by order (MBO), full order book | Every individual order with an **order ID**: adds, cancels, modifies, executions, in sequence | Large |

Plus the **trade tape** (time and sales): each execution, ideally with the side that was aggressive.

## What each level lets you measure
**From L1**
- Quoted spread $= P_{ask} - P_{bid}$, and relative spread $= (P_{ask}-P_{bid})/\text{mid}$. A cost measure.
- Mid price $=(P_{bid}+P_{ask})/2$.
- Top-of-book imbalance and the **simple microprice** (below).

**From L2**
- Depth: how many shares or coins can trade within 0.5% of the mid.
- **Order-book imbalance** over the top $n$ levels:

$$OBI_n = \frac{\sum_{i=1}^{n} V^{bid}_i - \sum_{i=1}^{n} V^{ask}_i}{\sum_{i=1}^{n} V^{bid}_i + \sum_{i=1}^{n} V^{ask}_i}\in[-1,1]$$

  Positive = more resting size on the bid. Short-term, it tends to lean with the next price move. It is also easy to
  fake (spoofing), so it is a short-horizon feature, not a swing signal.
- **Simple microprice** (size-weighted mid): $P_{micro} = \dfrac{P_{ask}\,V^{bid} + P_{bid}\,V^{ask}}{V^{bid}+V^{ask}}$.
  A thin ask pulls it toward the ask. Stoikov (2018) gives a better version that also uses the spread and is built to be
  a martingale. Not built here.
- Liquidity walls and where the book is thin.

**From L3**
- **Queue position:** how many orders are ahead of yours at a price. Matters for passive fills.
- **Add, cancel, modify rates** per order: how long orders live.
- **Spoofing and layering:** large orders placed and cancelled before execution.
- **Iceberg detection:** a price that keeps refilling after trades. Here the tape matters more than the book.
- Exact order-flow imbalance from events rather than snapshots.

**From the tape: who was aggressive**
Delta ([[Delta]], [[Cumulative Volume Delta]], [[Footprint]], [[Imbalance (Orderflow)]], [[Absorption]]) all need the
side of each trade. Three ways to get it:

| Method | Rule | Needs | Weakness |
|---|---|---|---|
| **Exchange flag** | The feed says which side was the taker | Crypto only, e.g. Binance `m` field | None, if present |
| **Tick rule** | Price above the last different price = buy, below = sell, equal = same side as before | Trades only | Misclassifies when many trades print at one price |
| **Lee-Ready (1991)** | Compare the trade with the quote midpoint: above = buy, below = sell. At the midpoint, use the tick rule. | Trades and quotes (L1) | Quote and trade timestamps must line up. The original lagged quotes by a few seconds. |
| **Bulk volume classification** (Easley, López de Prado, O'Hara 2012) | For a bar, $V_{buy}=V\cdot\Phi\!\left(\Delta P/\sigma_{\Delta P}\right)$, $V_{sell}=V-V_{buy}$ | Bars only | An estimate. Andersen and Bondarenko (2013) found it less accurate than the tick rule on individual trades. |

## Measured by Edgewise
A bar-based estimate of buying and selling is not the real split. The [[Delta Flow Profile]] note records that on one
Binance BTCUSDT day (2026-11-20) a candle-colour estimate matched the sign of real delta in only 64% of bars, and the
[[Cumulative Volume Delta]] note records a per-bar correlation of 0.425 between estimated and real delta, with the two
cumulative lines even correlating negatively (sample and dates are in those notes, not re-measured here). The
Delta Flow Profile note's rule uses the real Binance taker-buy split for crypto. Treat any bar-based estimate as a rough
picture, never as a precise count.

## What is free for Edgewise's markets (checked 2026-11-27)
Rule from Rassam: **free data only. A figure that is paid-only gets a free substitute, never a faked number.**

| Market | Level | Source | Status | Checked |
|---|---|---|---|---|
| Crypto | L2 snapshot | Binance Spot REST `GET /api/v3/depth`, security type NONE (no key), limit up to 7,500 | Free | 2026-11-27 |
| Crypto | L2 stream | Binance Spot websocket `<symbol>@depth<5/10/20>[@100ms]` and diff stream `<symbol>@depth[@100ms]`, base `wss://stream.binance.com` or market-data-only `wss://data-stream.binance.vision` | Free, no key | 2026-11-27 |
| Crypto | Tape with side | Binance `<symbol>@aggTrade`, real time; field `m` = buyer is the maker (so `m=true` is a taker sell). REST `GET /api/v3/aggTrades`. | Free | 2026-11-27 |
| Crypto | L1 stream, in use | Binance Spot `<symbol>@kline_<tf>` (chart candle, about every 2 s) and combined `/stream?streams=<a>@miniTicker/<b>@miniTicker` (watchlist last price, about 1 s), base `wss://stream.binance.com:9443`. Edgewise UI reads both (D-099). | Free, no key | 2026-11-28 |
| Crypto | Perp streams | Binance USDT-M futures market streams answer only under `wss://fstream.binance.com/market/ws/...` and `/market/stream?streams=...`. Measured: the old `/ws` path opens and sends nothing; `/stream` closes with code 1005. Kline about every 250 ms. | Free, no key | 2026-11-28 |
| Crypto | L2, batched | Coinbase Exchange websocket `level2_batch` (every 50 ms) | Free, no authentication | 2026-11-27 |
| Crypto | L3 / full | Coinbase Exchange `full` and `level3` channels, and plain `level2` | **Authentication required** (not anonymous). API key needed. Whether a read-only key is enough: not checked (unverified). | 2026-11-27 |
| US stocks | L1, delayed | yfinance (Yahoo), already used by Edgewise | Free; the project says Yahoo's API is personal use only. Unofficial, can break. | 2026-11-27 |
| US stocks | L1, IEX only, real time | Alpaca Basic plan: real-time coverage "IEX", 30 websocket symbols. All-exchange (SIP) data is the paid plan. | Free with an account, IEX venue only | 2026-11-27 |
| US stocks | L1 and L2, delayed | IEX TOPS, DEEP, DEEP+ delayed feeds: "FREE" on the IEX fee schedule. Real-time: DEEP $2,500, TOPS $500 to $1,000 (two tables on the page differ), DEEP+ $3,500, per month. | Delayed: free. Real time: paid. Delay length not stated on the page (a 2022 filing defines real time as under 15 minutes). Redistribution needs a data agreement. | 2026-11-27 |
| US stocks | IEX historical (HIST) pcap | iextrading.com market-data page | **Not available**: "Historical PCAP data is not currently available for direct download" | 2026-11-27 |
| IDX | L1 end of day: best bid and offer at the close, foreign buy and sell, daily summary | `www.idx.id` daily stock summary (undocumented endpoints; the vault entry says terms were not reviewed) | Free, one level, no intraday. See [[Data Sources]] entry of 2026-11-24 and 2026-11-25. | Vault, 2026-11-25 |
| IDX | Broker summary | `GetBrokerSummary` on `www.idx.id`: market-wide per broker (volume, value, trade count) | Free, **no per-stock split, no buy/sell side** | Vault, 2026-11-25 |
| IDX | 5-level depth, order data | IDX data catalogue: "IDX-i Equity Real Time 5 Level Market Depth", delayed depth, ITCH Total View; sold to vendors, brokers, institutions | **Licensed, not free** | 2026-11-27 |
| IDX | Depth on screen | Broker apps such as IPOT show depth behind a login | Free to the account holder inside the app, no public API found | Vault (IPOT screens, 24 Nov 2026) |
| Forex | Quotes | No central book: each dealer shows its own prices. Free feeds are L1 and tick quotes at best. | No true L2/L3 exists | not searched |
| Commodities (futures) | L2 | CME depth of market: about $12.10 per device per month non-professional, $36.50 all-exchange bundle (June 2026 fee list, via search result; PDF could not be fetched directly) | **Paid** | 2026-11-27 |

Notes on the table:
- **Crypto is the only market with free L2 and real taker side.** Depth is a snapshot stream. To study history you must
  record it yourself from now on: Binance does not serve past order books. Edgewise stores nothing yet (not built).
- **Coinbase L3 is not anonymous.** Any L3 study there needs an API key. Keep the key read-only per the project rule.
- **IEX is one venue.** Its book is a small part of all US trading, so IEX depth does not show the whole US market. It is
  free only when delayed.
- **IDX has no free L2 or L3.** The exchange sells it by licence. The free substitutes, all end of day, are foreign
  buy and sell, the closing best bid and offer, and market-wide broker totals. They are not intraday and have no
  per-stock broker side. Do not present them as order-flow. For an intraday IDX picture, use bars and the
  [[Delta Flow Profile]] bar estimate, labelled as an estimate.
- **Forex:** no central order book exists (general knowledge, not searched on 2026-11-27). Volume in forex or spot-gold
  bars from a retail source is usually a tick count at one provider, not market volume (unverified).
- The IDX web site `www.idx.co.id` answers scripts with HTTP 403, while `www.idx.id` serves the same site (vault note
  2026-11-24). I did not re-test this on 2026-11-27 beyond loading the `www.idx.id` data-services page (HTTP 200).

## Objective detection rule
Not built for a strategy. A first rule that could be coded on crypto data once depth is recorded:
`OBI_5` over the top 5 levels from the 100 ms depth stream, with the aggTrade-signed delta over the same seconds.
Treat each as a feature to test with a causality check, not as a signal.

## Parameters
Number of levels $n$ for OBI, snapshot rate (1 s or 100 ms), the window for delta.

## Variants and where schools disagree
- Whether book imbalance has predictive power after costs is contested. Quoted depth can be spoofed and can be pulled
  when price approaches. The tape (real trades) is harder to fake than the book.
- Some use L2 only for execution (where to place orders). Others use it for prediction. Edgewise's trade horizon is
  swing and intraday (days), where book features are weak. Orderflow from the tape ([[Delta]], [[Footprint]]) is the
  nearer fit.

## Pitfalls
- **Spoofing and layering** make resting size unreliable.
- **Snapshots versus events.** A 1-second depth snapshot misses cancels in between. Only L3 or the diff stream sees them.
- **Clock alignment.** Depth and trades from different feeds need matching timestamps. Lee-Ready breaks if quotes lag.
- **Lookahead.** Use the book as it was at the decision time. Do not label a bar with a trade count that closed later.
- **Survivorship in a recorded feed.** A recorder that ran only during busy periods biases results.
- **Paid-only data faked.** Never fill an IDX depth field with a bar estimate and label it L2.

## Data required
Binance depth and aggTrades (free, no key) for crypto. Nothing free for IDX depth, forex or futures depth. US free is
IEX delayed or IEX-only.

## In Edgewise
- Not built: no depth recorder, no L2 or L3 storage, no OBI or microprice function, no Lee-Ready or tick rule.
- Built: a Delta Flow Profile chart indicator (`ui/src/chart/deltaflow.ts`, per the [[Delta Flow Profile]] note). How it
  splits volume for each market was not re-read for this note.
- None of the time-series test functions in [[Time-Series Tests for Trading]] need depth data.
- Built 2026-12-05: Quant > Models > Order flow reads Binance's free depth20@100ms and aggTrade sockets in the browser (spot and USDT-M futures): trade tape, price ladder, top-10 imbalance, book changes inferred by diffing snapshots against the trades between them, and a depth heat map. Nothing is stored. Rules, parameters and a 20 s measurement are in [[Order flow and market microstructure]]. Still no order ids, so still not Level 3.
- Bots: this note is context for the screener, research and strategy-lab bots (what data a feature may use). Wiring to
  be done by the other session.

Related: [[Delta]], [[Cumulative Volume Delta]], [[Footprint]], [[Imbalance (Orderflow)]], [[Delta Flow Profile]],
[[Absorption]], [[Orderflow]].

## Sources (checked 2026-11-27)
- Binance Spot API docs, WebSocket Streams (partial book depth, diff depth, aggregate trades, `m` field, data-stream
  base): https://raw.githubusercontent.com/binance/binance-spot-api-docs/master/web-socket-streams.md
- Binance Spot API docs, REST (`/api/v3/depth`, `/api/v3/aggTrades`, security type NONE by default):
  https://raw.githubusercontent.com/binance/binance-spot-api-docs/master/rest-api.md
- Coinbase Exchange WebSocket channels (`full`, `level2`, `level3` marked "Authentication Required"; `level2_batch`
  "does not require authentication"): https://docs.cdp.coinbase.com/exchange/websocket-feed/channels
- IEX Exchange fee schedule (real-time and delayed TOPS, DEEP, DEEP+): https://www.iex.io/resources/trading/fee-schedule
- IEX market data page, feeds table ("Fee-liable"): https://www.iex.io/products/equities/market-data-connectivity
- IEX HIST page ("not currently available for direct download"): https://iextrading.com/trading/market-data/
- IEX filing defining Real-Time as under 15 minutes (SEC file 34-93557, as reported in a search result, not re-opened):
  https://www.sec.gov/file/34-93557
- Alpaca market data plans (Basic: IEX, 30 symbols; Algo Trader Plus for all exchanges):
  https://docs.alpaca.markets/docs/about-market-data-api
- IDX Data Services (products, license categories, 5-level market depth): https://www.idx.id/en/products/idx-data-services
- CME Group market data fee list, June 2026 (figures from a search result, PDF not fetched):
  https://www.cmegroup.com/market-data/files/june-2026-market-data-fee-list.pdf
- yfinance README legal notice ("intended for personal use only"):
  https://raw.githubusercontent.com/ranaroussi/yfinance/main/README.md
- Lee, C. M. C. and Ready, M. J. (1991). Inferring Trade Direction from Intraday Data. *Journal of Finance* 46(2),
  733-746. https://econpapers.repec.org/RePEc:bla:jfinan:v:46:y:1991:i:2:p:733-46
- Easley, D., López de Prado, M., O'Hara, M. (2012). Flow Toxicity and Liquidity in a High-frequency World. *Review of
  Financial Studies* 25(5), 1457-1493. https://ideas.repec.org/a/oup/rfinst/v25y2012i5p1457-1493.html
- Andersen, T. and Bondarenko, O. (2013) on the accuracy of bulk volume classification: seen only as a search-result
  summary, not read (unverified).
- Stoikov, S. (2018). The micro-price: a high-frequency estimator of future prices. *Quantitative Finance* 18(12),
  1959-1966. https://ideas.repec.org/a/taf/quantf/v18y2018i12p1959-1966.html
- Tick rule definition and the formulas for spread, imbalance and simple microprice: standard microstructure, from
  memory (unverified).
- Edgewise vault: [[Data Sources]] (IDX entries of 2026-11-24 and 2026-11-25), [[Delta Flow Profile]],
  [[Cumulative Volume Delta]].
