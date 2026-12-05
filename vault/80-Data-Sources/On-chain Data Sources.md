---
type: system
tags: [data, crypto, onchain, insider]
status: active
source: claude
updated: 2026-12-05
---
# On-chain Data Sources

What feeds the **Insider** screen and the insider bot's crypto tools ([[Decision Log]] D-167). Rassam, 2026-12-05:
"make these for crypto insider, get more data aswell not just only from the pictures", then "find alternatives, check
for security risks/threats, get free ones ... create a workaround". Code: `src/edgewise/data/onchain/`, settings:
`config/onchain.yaml`. Everything below is free and needs no key; each source was called live on 2026-12-05.

## Sources in use

| Need | Source | How | Checked 2026-12-05 |
|---|---|---|---|
| Every new Bitcoin transaction | blockchain.com socket `wss://ws.blockchain.info/inv`, op `unconfirmed_sub` | each `utx` carries every input's previous output (address, value) | 59 transactions in 12 s; 1,248 in 150 s |
| New Bitcoin blocks | mempool.space socket `wss://mempool.space/api/v1/ws`, `want: blocks`; REST `/api/block/{hash}/txids` | marks observed rows confirmed | block 978,883 (AntPool) |
| ETH, USDT, USDC moves | public Ethereum nodes: `ethereum-rpc.publicnode.com`, then `eth.drpc.org` | `eth_getLogs` (Transfer) + full blocks, once a minute | llamarpc (HTTP 525), Cloudflare (-32046) and Ankr (key required) refused |
| Smart money | Hyperliquid leaderboard `stats-data.hyperliquid.xyz/Mainnet/leaderboard` (undocumented) + info API `clearinghouseState` | top 40 by month PnL, account over $1M, lifetime PnL above zero | 47,160 rows, 38.6 MB; 2,147 accounts over $1M |
| Crowd positioning | Binance `futures/data/topLongShortPositionRatio`, `globalLongShortAccountRatio`, `takerlongshortRatio` | 1 h, now and 24 h ago, through the shared Binance budget | BTC top traders 68.5% long, accounts 76.0% |
| Stablecoin supply | DefiLlama `stablecoins.llama.fi/stablecoins` | supply now, a day and a week ago | USDT 171.84B, -1.00B in a day |
| Prices for USD values | Binance spot `ticker/price` | once a minute | |

Rows: Bitcoin moving at least 100 BTC, not counting change back to one of the transaction's own input addresses;
ETH, USDT and USDC moving at least $5M. Checked against an independent source: three captured Bitcoin rows matched
mempool.space's own copy of the transaction to the satoshi (2,856.5210557, 717.68220142 and 350.924513 BTC).

## The label workaround (no free live labels exist)
CryptoQuant (exchange flows), Whale Alert (labelled big transfers) and Arkham (entity labels) all need a key or a plan.
Lemma stands in for them with three layers (`labels.py`):
1. **GraphSense TagPacks** (github.com/graphsense/graphsense-tagpacks, MIT; pinned to commit `8cdb2f1`, fetched by
   `make onchain-labels`): exchange reserve wallets the exchanges disclosed (Binance, OKX, Bitfinex, KuCoin, Bybit,
   Huobi, Deribit, Crypto.com, Swissborg), WalletExplorer and Etherscan exchange tags, mining pools, one ETF (Bitwise),
   and risk lists (OFAC, Lazarus, ransomware, hacks, the USDT blacklist). 48,305 wallets on 2026-12-05, but only 1,099
   of them exchanges (mostly old Bitfinex, Zaif and Mt. Gox addresses; 10 Binance BTC wallets). Most packs date from
   2021-2023 and exchanges rotate wallets.
2. **Drop-in files**: every BTC or EVM address in a `.csv`, `.tsv` or `.txt` under `data/onchain/labels/` belongs to
   the exchange the file is named after. Binance's proof-of-reserves address list needs Rassam's login (RUN_ALL.md):
   Binance's own help text says to log in and open the proof-of-reserves verification page, which has the downloadable
   list of current addresses (binance.com/proof-of-reserves). Press reports (unverified) say Binance refreshed the list
   after a hot-wallet breach on 2026-10-29/30, snapshot 2026-10-31. Only `.csv`, `.tsv` and `.txt` files up to 32 MB are
   read, and only Bitcoin and EVM addresses (Ethereum, BSC); TRON and other formats are skipped. The labels load when the
   API starts, so run `make api-reload` after adding a file.
3. **Learned labels**: a transaction that spends from a labelled exchange wallet labels its other inputs with the same
   exchange (common-input ownership). Skipped for CoinJoin-shaped transactions (three or more equal outputs). Marked
   with "?" on screen.
Two label-free reads help with the rest: the **shape** (10+ inputs into 1-2 outputs = a consolidation sweep, 10+
outputs = a batch payout, both exchange housekeeping) and **×N**: how often a wallet moved size in the last 24 hours.

## Alternatives checked
| Need | Free option used | Paid or keyed alternative | Why not |
|---|---|---|---|
| Exchange netflow | labelled big moves (partial) | CryptoQuant, Glassnode | key and plan |
| Labelled big transfers | own labels + mempool stream | Whale Alert (free tier unclear, key) | key; terms differ between sources |
| Entity labels | GraphSense, drop-ins, learning | Arkham, Nansen, Moralis (free key), CryptoLabel (1,000 lookups a day keyless, unverified) | keys, or unverified |
| Ethereum data | public nodes | Etherscan (free key), Alchemy, Infura | keys |
| Smart wallets | Hyperliquid public accounts | Nansen smart-money lists | paid |
| ETF flows | none yet | Farside tables (scrape) | a site that refuses scripts gets an open source instead (rule) |

## Security review (2026-12-05)
- **Untrusted data.** Every feed is third-party. Socket messages are capped (8-16 MB), RPC replies 32 MB, the
  leaderboard 128 MB, packs 8 MB. Transaction ids and addresses must match their formats before a row is kept, and a
  link is built only from a well-formed id (`mempool.space/tx/`, `etherscan.io/tx/`). The screen shows everything as
  text (React escapes it).
- **Label packs are data, never code**: YAML is parsed with the safe loader only, the download is pinned to one commit,
  and each file's sha256 is saved in `data/onchain/tagpacks/manifest.json`.
- **Label poisoning**: learned labels come only from disclosed or tagged exchange wallets, never from CoinJoins and
  never from another learned label; they are capped at 200,000 and marked "learned". A wrong label shows a wrong owner,
  never a trade.
- **No keys, no identity sent**: no secrets exist for these sources; requests carry `User-Agent: Edgewise`.
- **The API** adds one read-only GET (`/api/onchain`) with no user-supplied URL, so no server-side request forgery.
- **Resource use**: the Bitcoin stream is about 1 GB a day, so the feeds run only while the screen is open and stop
  10 minutes after; each reconnect waits longer (5 s up to 2 min).
- **Packages**: nothing new installed. `websockets` (17.4, already present through uvicorn) is now declared.
- **Provider risk**: the Hyperliquid leaderboard is undocumented and can change; public nodes can refuse or throttle.
  Each source shows Live, Down (with the error) or Idle on its own tile.

## Limits
- The feeds record only while the Insider screen is open: hours nobody watched have no rows, and the bot's
  `onchain.transfers` sees only those hours.
- "Observed" means coins moved, not that anyone bought or sold. Most big moves are custody housekeeping.
- USDT minted on Ethereum is not read (Tether's contract logs an Issue event, not a Transfer from zero); DefiLlama's
  supply change covers all chains.
- No on-chain signal here has been tested for an edge. Before any feeds a strategy, it needs the usual backtest with
  in-sample and out-of-sample parts ([[Strategy Grades]]).

Related: [[Data Sources]], [[Crypto]], [[Market Data Levels (L1 L2 L3)]].
