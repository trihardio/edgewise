# Round 17 state (lead, 2026-12-22). Continue from here if the tab closes

1. Edge map: `edge_map.py`, `out/edge_map_*.csv` (design 2020-23). Taker flow and funding carry mean return; volatility and spikes only rank.
2. **Crypto flow book PASSED its one sealed read** (2024-01 to 2026-11): `FREEZE_flow_book.md`, `out/sealed_flow_book.txt`. Sharpe 1.67, +29.2%/yr, dd 11.3%, 2x cost +22.9%.
   Alpha after beta to alts +24%/yr t 2.9 (`beta_check.py`); flat in months alts rise. December 1-20: -2.29% (`december.py`). The sealed window is spent.
3. Paper module `src/edgewise/forwardtest/flow_book.py` + `tests/test_flow_book.py` (6 pass). NOT wired into `bot._loop` / `bot.status` until the blind review (`review/`) is back.
4. Labs running, each hands back `report.md`: `idx/`, `intraday/`, `listing/` (final read of Listing Decay Short p5d).
5. Then: Decision Log entry, vault strategy note, ledger rows, `make map`, `make check`, `make test`, `make api-reload`. Nothing committed.

## Update 06:35
- Blind review holds (`review/`): Sharpe 1.88 / 1.72. The lead's shuffle control was broken (5 names a book); do not quote it.
- `flow_book` wired into `bot._loop` and `bot.status`; 160 bot tests pass; reload asked, app was hanging on Binance timeouts (Mac on an iPhone hotspot that cannot reach Binance or Bybit). No ledger yet.
- Listing (`listing/`): v0 holds, tuning (p5d) does not. Live covers only the Binance half (241 trades, +0.178R). `listing_live_check.py` still to run (needs Binance).
- IDX (`idx/`): Leaders Book fails its freeze 6 of 7 (loses to v10 on the same dates). risk.yaml paper_route keeps rules that failed a held-back look out: Rassam's call.
- Vault note written: `Crypto Flow Book`. Still to write: round note, Decision Log D-208, ledger rows.

## Update 06:32: round written up
- App reloaded with the flow book; it waits for Binance (blocked on the hotspot) and retries every 15 minutes while Play is on.
- Written: round note, D-208, both ledgers, Home, two bots' `knowledge`. `make map` 0 errors, `make check` ok, 2,093 tests pass. Nothing committed.
- Left: confirm the first rebalance; run `listing_live_check.py` once Binance answers; Rassam's two calls in D-208.

## Update 07:05
- Flow Book OPEN on paper since 2026-12-21 22:43 UTC (80 positions). D-209 (limits off), D-211 (`proven_only` gate, 14 orders cancelled).
- Win-rate work: `hit/` carry fails its unseen read (window spent); `listing/hit_sealed.py` 0.5R exit 70.8% at half the profit. Rassam kept the 1R exit (D-212).
- `idx_hit/` done, recounted: A 69.2% wins but fails on drawdown, B 67.5% passes narrowly; neither wired. 2,097 tests pass (07:15).
- `gap/` done, recounted: crash-gap inventory passes (+5.6% a year, 66.2% green days), small. Wiring decided after `venue/`.
- `venue/` done, recounted: both books fail 5 of 6. Round 17 is closed (D-214); nothing more is wired.
