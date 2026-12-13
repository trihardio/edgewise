# Deviations from PREREG.md (PREREG.md is left byte-identical so `PREREG.sha256` still verifies)

1. December 2026 point-in-time lists: computed with `crypto_pit_data.pit_members` unchanged on the shared symbol list
   (`spot_symbols.json`). A first run that added the 23 coin pairs missing from that list (JUPUSDT, WUSDT, GUSDT, TUSDT,
   ...) changed every list from 2024-03 on, so they were left out to stay comparable with rounds 10-14 (with the shared
   symbol set all 111 earlier months reproduce exactly). Reported as a data fault.
2. DNS live stretch: only notices after round 10's event window (which ends 2026-11-01) were added. The 2026-10-21
   "Binance Futures Will Delist PTBUSDT and MITOUSDT" notice lies inside round 10's window and is not in its list;
   left as round 10 decided. One notice after 2026-11-01: 2026-12-08 03:00 GLMR, GNS, HEI, MOVR (GLMR perp settling with
   no traded bar in the 24 h before; GNS has no USDT-M perp): 2 trades, HEI and MOVR.
3. Control (a) for N1/N2: the threshold was not stated in the prereg. Used: the rule's mean R per fill above the 95th
   percentile of the day-clustered bootstrap mean of the market arm over every plan of the rule (filled or not). A first
   pass compared against the market arm of the filled plans only; that control is biased low (a limit fills after the
   price moved against a market entry: -0.55R to -0.60R in every cell), so it was replaced before any verdict was read
   from it. Verdicts of N1/N2 do not change either way (both fail other items).
4. Two extra versions (sensitivity of the chosen label, not a new choice): L3 with cuts -10% and -20% under P1.
5. Descriptive cells added (not versions): LDS and DNS by the chosen label's state; the live-week swing plans.
6. Swing "fills" in the book are expectations (3 slots a day spread over the allowed pool), so they are fractional.

Version count: 8 labels + 7 book policies + 8 rules + 2 sensitivity = 25 of 40.
