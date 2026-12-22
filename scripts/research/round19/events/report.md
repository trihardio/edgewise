# Round 19, lab "events" (2026-12-22)

## Verdict
| Sleeve | Tier | Rolling chain, 1x, after costs | Sharpe | Max drawdown |
|---|---|---|---|---|
| **New-venue listing fade** (short a perp after its coin's first day on Upbit, Bithumb or Coinbase, hedged) | **WIN**, modest | **+15.5% a year, 2022 to Nov 2026** | 0.94 | 21.7% |
| **IDX event book** (buys what companies announce weeks ahead) | **MOONSHOT** | **+31.2% a year, 2024 to 21 Dec 2026** (+15.0% over 2021-26, when 2021-23 had one small sleeve) | 1.71 | 30.6% |
| **Cascade rebound** (buy 60 to 100 perps for 24 h after a market-wide liquidation) | **MOONSHOT**, thin | **+12.9% a year, 2022 to Nov 2026**, invested about 1% of the time | 0.68 | 27.2% |

Only the first stays clearly positive without its best year (+8.3% a year). The event book loses 3.5% a year without 2025. The cascade rule makes 2.4% without 2024.

| Year | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|
| New-venue listing fade | | +1.2 | +5.0 | +0.5 | +48.4 | +28.2 (to Nov) |
| IDX event book | -1.9 | +3.3 | +2.4 | +13.0 | +135.4 | -17.4 |
| IHSG | | | | -2.7 | +22.1 | -40.0 |
| Cascade rebound | | +3.6 | +5.1 | +61.0 | +3.4 | 0.0 (no signal to Nov) |

## 1. IDX event book
**The new fact.** The exchange's disclosure feed (`idx.id`, every title with its publication time, 2023-07 on) had not been used here. A company that
says it *will* file audited or limited-review interim accounts usually needs them for a rights issue, merger or takeover. The title is
"Rencana Penyampaian Laporan Keuangan Kuartal ... Diaudit / Ditelaah Secara Terbatas". Buying the next open and holding 60 sessions paid
+11.8% a trade after costs (292 events; the median trade lost 2.1%). The ten most similar stocks on the same day paid +1.0%. It beat them in all four years.

**Rule (2026 pick).** One cash account, 20 equal slots, whole lots, at most 5% of a stock's 20-day median value.
- **P, accounts plan:** the title above, first in 90 days. The close is over 5% above its own 100-day mean. 20-day median value Rp 1 bn or more.
  Buy the next open. Sell at the open after a close 25% under the highest close since entry, or after 90 sessions.
- **S, split plan:** first title in 120 days that names a stock split. Value Rp 0.5 bn or more. Buy the next open, sell at the last cum-date close, or after 60 sessions.
- **H, dividend anniversary:** a stock that paid at least 8% of today's price about a year ago. Buy 60 calendar days before the anniversary of its ex-date,
  sell at the last cum-date close, or after 60 sessions.

**The pick for 2027** adds a gate to P (equal-weight index of liquid stocks above its 100-day mean) and moves H to 10%.
**Rolling choice.** Each year takes the best Sharpe of earlier years: 36 versions of P, 6 of H, 3 slot counts. The 2024 pick rests on five months of P.

| Check | Result |
|---|---|
| All 36 P versions with S and H, 2024-26 | +18.0% to +42.7% a year, median +28.8%; the average of all of them +30.2%, Sharpe 1.73, drawdown 21.7% |
| Matched twins (same day, value, volatility, trend), 150 books, P alone | real +34.8%, twins median +1.5%, 95th percentile +10.4%, best +17.3% |
| The same rule on 58 other disclosure classes (search luck) | accounts plan +35.9% is first; second +16.4%; 95th percentile +9.9% |
| IHSG at the book's volatility | -8.3% a year |
| 2x costs | +27.0% |
| Bought 1 / 3 sessions late | +36.9% / +28.3% |
| Rp 1 bn account | +28.0% |
| Without its best 3 / 5 / 10 trades (the 2025 pick held for all three years: +38.9%) | +25.2% / +19.0% / +12.5% |
| Data cut at 2025-09-30 and rebuilt | returns identical (`test_causal.py`) |
| One-year block bootstrap | median +33%, 5th percentile -7%, losing year 10%, down half 0.0% |

Correlation with the other IDX books of this round is 0.28 to 0.35, so it adds something they lack.

**What could break it.** (a) 3.5 years of titles hold one boom (2025) and one crash (2026); 2025 makes the return. (b) A few very large winners carry P:
mean +41%, median +2.8% a trade. (c) The trend filter and the 60 to 90 day hold were found on the same years; only the choice among versions is rolling.
(d) The dividend sleeve beat the market in 2020-26 (+6.7% a trade) but not in 2006-19 (-0.6%). (e) An audit flag that is public two months later does not work,
so the title must be read the day it appears. (f) Before Nov 2024 the exchange file has no open for about 85% of stock-days. Where Yahoo has none either, the fill is that day's close.

## 2. New-venue listing fade
**The fact.** A coin that already trades as a Binance perp jumps when a new venue lists it (Upbit: +29% in the three days before the entry), then falls
behind other altcoins: 13.5% behind after 30 days for Upbit, 9.2% for Bithumb, 6.7% for Coinbase.
**Rule (2026 pick).** The perp is at least 21 days old and traded $3m or more in the last 3 days. Short at 00:00 UTC after the coin's first daily candle on Upbit (KRW),
Bithumb (KRW, one day later because its day starts at 15:00 UTC) or Coinbase. Long the same dollars of Binance ranks 41-100. Close after 14 days,
or at a stop 30% above entry. 10% of equity a coin, gross short at most 100%, no second trade in a coin that is open.
**The pick for 2027:** Upbit and Bithumb only, 3 days, same stop and hedge.
**Rolling choice.** 128 versions (venues, 3 to 30 days, hedge, stop, prior jump); 126 made money.

| Check | Result |
|---|---|
| The same coins on random other days, 60 books | median -15.2% a year, best -2.3% |
| BTC at the same volatility | +4.7% a year |
| Trades | 202, mean +4.0%, median +5.8%, 61% wins, worst -59%, best +87%, t 2.5 by month |
| 2x / 4x costs | +13.1% / +8.6% a year |
| Without the 10 best trades | mean falls to +1.5% a trade |
| Entered 6 h / 24 h / 72 h late | +7.2% / +5.7% / +4.1% a year: speed matters |
| Average of the 20 best earlier versions | +12.4% a year, Sharpe 1.34, drawdown 8.0% |
| 20% a coin | +16.6% a year, drawdown 33.7%: more size adds almost nothing |
| Correlation with the shorts lab and the Flow Book v2 | -0.07 to -0.06 |
| **December 2026, unread before** | 11 entries: 2026 pick +0.5% net a trade (book +0.5%); 2027 pick +4.3% a trade (book +4.7%). Several were still open on 22 Dec |

**What could break it.** (a) 2022 to 2024 made 0.5% to 5% a year, about cash; the money came in 2025-26. (b) Funding can eat a trade: IOTX cost 31% in 12 days
in December. (c) Round 11 shorted at the Upbit notice and failed its holdout; this enters after the first trading day, but some of the same events were read then.
(d) Upbit and Bithumb serve live markets only. Delisted coins are missing, which should hurt a short's record, not flatter it. (e) The hedge fell 13% to 20% in the December crash and cost two trades.

## 3. Cascade rebound
**Rule (2024-26 pick).** When the average hourly return of the 100 most traded Binance perps compounds to -9% or worse over 4 hours, buy ranks 41 to 100
in equal dollars at the next hour's open and sell 24 hours later. One basket at a time. Real funding, 0.30% round trip.
**Rolling choice.** 216 versions, best earlier Sharpe each year. The average of all 216 made +12.7% a year.
- 24 trades, mean +3.0%, median +2.3%, 62% wins, worst -22.8% (10 May 2022), t only 1.5.
- Random 24-hour holds average -0.40%; the 99.9th percentile of 24 such trades is +2.07%.
- BTC at the same volatility made +5.9% a year. Entering 1 h or 3 h late gives +2.8% or +1.7% a trade.
- Costs of 0.6% / 1% / 2% a round trip: +11.3% / +9.1% / +5.9% a year.
- 2x size: +19.4% a year with a 53.5% drawdown. Leverage does not pay here.
- **December 2026, unread before:** it fired on 4 Dec 23:00 UTC. 24 hours later ranks 41-100 stood at -0.1% and ranks 1-40 at +2.7%, before costs, on 45 of the 100 coins (the cached ones).

Risk: exchange outages and order rejects happen in exactly these hours and are not modelled.

## 4. Avoid list (useful to every IDX strategy)
Net return of buying the next open; "excess" is against liquid stocks.
| Event | Result |
|---|---|
| Unusual-market-activity notice | -3.5% on the next session (513 events, t -9.3) |
| Trading resumes after a suspension | -4.9% in 3 sessions (276, t -5.8) |
| Ex-date of a dividend above 10%, bought at that open | -6.3% in 5 sessions, after the dividend has left the price (72, t -7.4) |
| The session after a split takes effect | -4.8% in 10 sessions in 2006-21 (87, t -4.0); same sign since 2020 |
| New listing, 121 sessions old | -7.8% in 20 sessions (194) |

New listings closed their first day 18% above the offer price on average (345 since 2020, 79% up). That needs an allotment, so it is a tip, not a rule.

## 5. Dead
| Idea | Why |
|---|---|
| Short through a negative funding stamp | The price falls by the rate within one minute. Below -1.5% a stamp the rest is +0.36% after costs, zero at 2x cost |
| Stablecoin and staked-coin depegs | 153 fills at 5% under fair, +1.8% each, UST -74%: about 3% a year on the cash tied up |
| Long Asian holidays, ETFs | +0.8% in 3 days, +0.3% over SPY, about 5 a year |
| Holiday effect on 20 indexes; Lebaran | Mostly gone since 2015; Lebaran +0.1% since 2010 |
| Year-end window dressing, IHSG | +1.2% in 5 sessions, up in 94% of years since 2010: real, but one trade a year |
| Takeover, tender, rights, merger, buyback titles | None beats cost reliably from 5 to 60 sessions |
| Late audit flag; IPO ages | -2.0% and worse |

Not run: Binance Alpha to futures (the shorts lab owns new perps), FTSE reviews (no free dated list found by earlier rounds), LQ45 (dead in round 18).

## Files
`idx_book.py` (rule and simulator), `idx_chain.py`, `idx_final.py`, `ix.py` (event kit), `idx_ann.py` (feed download), `cx_casc3.py`, `cx_casc4.py`,
`cx_casc_final.py`, `cx_venues.py` (first candles), `cx_krw.py`, `cx_krw_final.py`, `cx_krw_dec.py`, three `returns_*.csv` files,
`trials.csv` (25 families, 1,312 versions).
The event book needs `../idx52w/data/panel.pkl` and a daily read of the disclosure feed, which no app module does today.
