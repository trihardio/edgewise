# Round 16 W1: edits for the lead (each with its measured effect and whether the evidence is in-sample)

Nothing passed the paper route, so no rule goes to paper by the D-188 route. Edits 1-2 are the owner's choice, edits
3-6 are records.

1. **Owner's choice, as D-198 did for LIT NQ (which failed 2 of 13): put F-IM I1g3 on paper as an unpassed forward
   test at `paper_route` 0.25% risk.** It fails 1 of 13 items (without its best 10 days: -0.032R). Evidence:
   validation 2023-26 is out-of-sample for this rule (+0.075R, 1,639 trades, PF 1.17, +0.048R at 2x, every year > 0,
   beats both controls); demo at 0.25%: +32.4% over 2023-26, max DD 12.1%. Build: a module like `lit_nq.py` calling the
   rule in `scripts/research/round16/w1_nq/im_rule.py` unchanged (copy it, test it against `ref_I1g3_NQ.csv` /
   `ref_I1g3_ES.csv`); it needs 14 prior sessions of LSE 1m bars per instrument, the CME expiry-week calendar and the
   exchange session calendar; size from 1R = 09:30 open x sigma; kill and promotion by `paper_route` as for LIT NQ.
   Do not run it at 1%: the 1% demo hits the 15% drawdown halt after 69 trades.
2. If edit 1 is taken: NQ only is tempting (validation NQ +0.104R vs ES +0.048R; 1x-notional NQ +6 to +13% every
   validation year) but that split was seen on validation: **in-sample, do not choose it from this report**; run both
   and let the forward ledger decide.
3. **Vault `10-Strategies/Strategies/ICT Silver Bullet.md`:** add "2026-12-22, round 16 W1: on NQ 1m 2017-22 the
   literal Silver Bullet (S1-S4) and its refinements lose (-0.20 to +0.01R; gross -0.08 to +0.05R); fails on design".
   New note for **Powell Trades 10 AM key-open model** (rules and URLs in `SOURCE.md` §1): fails on design, P1 -0.077R
   (gross +0.002R), with his filters -0.130R, positive only in bear tape. Out-of-sample evidence: none needed, design
   already fails.
4. **New strategy note "Noise-Area Intraday Momentum (NQ/ES)"** status `backtesting` with the finalist table, and a
   backtest report in `vault/40-Backtests/` from `report.md` (every backtest writes a report, failures included); the
   ORB, Silver Bullet, Powell and MIM results go in the same report.
5. **`scripts/research/lit_amd/lib.py` docstring:** "NQ rolls ... with a 1.2-1.4% gap" holds for 2023-26; 2017-21 roll
   jumps were ~0.2% (measured from the break jumps in the expiry weeks). Text only.
6. **Crypto research ledger / IDX:** nothing to add from W1 (index futures only). Round-15 list F4 ("costs against small
   moves") gets one line: on NQ the median round trip is 2-4% of risk and the low-timeframe rules still fail or miss
   grade B, so for these families the binding problem is the size of the gross signal, not costs (measured, design and
   validation).
