# More exchanges, round 21 (24 December 2026)

Three questions, about 14,800 versions (`trials.csv`; each average of 243 lean versions is one row there). Two books come out. Both are relatives of books already on paper.

| | Lean on OKX's coins (MOONSHOT) | Small-Coin Carry, a third per exchange (WIN, same bet as the paper book) |
|---|---|---|
| Rolling chain, 1x, after costs | **+68.8% a year**, January 2025 to 21 December 2026 | **+16.0% a year**, 2021 to 20 December 2026 |
| By year, % | 2025 51.5, 2026 85.4 | 2021 47.4, 2022 1.7, 2023 10.2, 2024 21.1, 2025 12.0, 2026 8.5 |
| Sharpe, worst fall | 2.65, 11.1% | 4.5 over T-bills, 6.0% |
| Twice the costs | +60.8% | +13.1%, but 5.4 in 2025-26 against 4.1 for T-bills |
| Without the best year | +51.5% | +10.6% |
| A day late | +66.5% | +16.1% |
| Luck | weights moved to other coins of the day: 0 of 200 as good (Gate + OKX chain) | funding signals shuffled between coins: -1.7 a year under T-bills, best of 40 +0.9; own +12.4 |
| Closest book | Big Money Lean, 0.61 daily, 0.60 weekly | Small-Coin Carry corrected, 0.76 daily, 0.93 weekly |

## 1. Small-Coin Carry with more short venues
- **Gate, KuCoin and MEXC add nothing.** A coin with spot and a liquid perp ($5m a day) there, but none on Binance, Bybit or Hyperliquid, turns up on 0.0 to 0.7 coins a day. Chain: old venues 15.5% a year,
  with Gate 15.8, with MEXC 15.7, with both 15.7. MEXC's funding history starts in early 2025, so its test covers two years only. KuCoin was not run as a book: a $5,000 order costs 40 bps a side on its busier coins and
  300 on the thin ones (MEXC 5 to 10, Gate 16 and 60), and it has the same lack of new coins.
- **The cap per exchange is worth having.** Gate, Bybit and Hyperliquid each hold at most a third of the account, Binance is free. Return 16.0 against 15.5 without it (difference t 0.6, so: no cost, not a gain).

| If this exchange fails, share of the account lost, average / worst day of 2025-26 | Gate | Bybit | Binance |
|---|---|---|---|
| No cap | 42 / 80 | 24 / 49 | 39 / 65 |
| A third each, Binance free | 31 / 43 | 30 / 44 | 38 / 63 |
| A third each, Binance too (13.0% a year) | 23 / 43 | 21 / 43 | 23 / 44 |

  The loss is all money there plus a 15% move on the legs left bare elsewhere. With a 3% chance a year of failure for each exchange (1% for Binance; my guess, not data) the capped book averages 14.0% a year, the uncapped 13.4.
- Gap exit (leave when the perp is 5% over the spot) on top of the cap: 16.8%, worst fall 1.7%. It was thought of after EVAA, so it is not counted.
- Perp against perp on five venues, no spot: **-3.6% a year**. Dead.

## 2. The same coin on Binance and Bybit in a cascade
130 market-wide cascades since 2021, 60 coins each, minute bars; then single trades for 36 coin-days.
- **How far:** in a falling cascade the largest minute gap is 0.30% in the median coin, over 1.2% in one of ten, over 9% in one of a hundred. October 2025 was the worst (FIL 142% on the lows).
- **How long:** half of the gaps over 1% are under a quarter of that size within 2 minutes, nine of ten within 9 minutes. On single trades the median hold is 10 to 18 seconds.
- **Who gets filled:** of bids 3% under the price of 15 minutes ago, 6,354 filled on both, 274 on Binance alone, 158 on Bybit alone. The lonely fills are 3 to 5% higher an hour later, the common ones unchanged.
  Splitting Crash Net over both venues gives the same average fill, so nothing to gain there.
- **Can we trade it: no.** At 2 to 5 seconds delay, paying the real bid and ask, a 1% gap loses 15 to 25 bps. A 2% gap makes 41 to 43 bps, on 11 days. Resting orders hedged on the other venue lose 40 to 228 bps.
- **Trap:** Bybit's minute bar opens at the close of the bar before, every time. "Filled at the next open" is the stale price and shows +452 bps on 2% gaps; one minute later it is +267, on trades about 42.

## 3. Big Money Lean on all OKX coins and on Gate
- **OKX's clock changes.** Rows up to about 13 August 2026 carry the end of their day as stamp, later rows the start. Round 20 read all as start: its OKX values were a day old, not from the future. Corrected here (`p3lib.okx`).
- **A cap per coin does not help the paper book.** It cuts 1 to 6 points a year (loss caps) or halves the return (sizing by volatility: 24.5 against 54.6). The best cap, chosen from the past, lost 8 points.
- **More coins.** Ranks 101 to 300: Gate +18.9% a year at 0.25% a side, OKX +4.9. On Gate's own prices, a day late, 0.275% a side: +46.4%. Coins Binance never had: 127 days, all from ten coins, too thin.
- **The new book.** Lean, Size and Both as in Big Money Lean, all 243 versions averaged, 100 most traded Binance perps, but only coins OKX also trades that day (delisted ones included). Every half year the best Sharpe so
  far picks one of nine sets of venues. It took "Gate + OKX" and "Gate" in turn, always on OKX's coins. Choosing in other months: 65.3 to 71.0. For January 2027 it picks Gate on OKX's coins (Sharpe 2.67).
- **Not proven better than the paper book.** The plain average of the paper book made 76.9% a year on the same days, with larger swings (Sharpe 2.36; worst fall 17.1 since April 2024). Gate + OKX against it at equal risk: t 0.9.
  The strongest argument is the time before October 2025: 38 to 42% a year (from April 2024) where the paper book made 11.8.
- **What could be luck.** I built the OKX filter after seeing results. It helps Gate (0 of 30 random filters as good) but not Binance + Gate (18 of 60 as good), so do not add it to the paper book.
- **The old warning stands.** Ten coins make 86 of 117 points (LAB, PIPPIN, BEAT). The fourth quarter of 2026 made 0.0%.
- Leverage, not an edge: 2x +173% with a worst fall of 21%, 3x +323% and 31%; a chance of losing half in a year of 0.1 and 0.2%, from past days only.

## What feeds them
Lean: Gate `contract_stats`, OKX `rubik` ratios and instrument list, Binance prices and funding. Carry: the feeds of the paper book, no new one. All free, no key.
Watch: OKX answers only for coins it lists today, so values must be stored daily.

## Not checked
Real fills in pumped coins; whether Gate or OKX correct old values; the lean traded in one account with the paper book; KuCoin as a book; coin-only gaps between venues (round 17 found them dead at 5 seconds).

Rebuild: `lists, fetch_px, fetch2` then `jobs1.sh` (part 1), `ev_pick, p2_map, p2_trade, p2_ticks` (part 2), `p3_caps, p3_luck, p3_wide, p3_gate, p3_clock2, p3_final, p3_check, p3_listed, p3_off, p3_last` (part 3), `finish`.
