# Round 15 lead notes (2026-12-13)

Rassam: "im going to sleep" (sleep trigger: recommended option everywhere, log in the Decision Log), and earlier "when
done obvault and release" (his own message, so release counts once round 15 is finished).

## Done
- W3 (events) back: no new family passes. Report saved from the hand-back to `w3_events/report.md`.
  Wired (lead, verified):
  - Bot `notice_due()` starts a crypto check at the first hourly open >= 5 min after a delisting notice. Tested
    entry +0.86R vs the bot's late entry +0.50R on validation; the -0.36R gap is not significant (5th pct -0.87).
  - The delisting short is now in `FLAT` at 0.25%, outside the picker. `RISK_CAP` stays as a safety cap.
  - `binance_notices.delistings()` keys a futures notice by the contract it names; `expr._notice_times` merges the
    contract key and the coin key (BOBUSDT vs 1000000BOBUSDT bug).
  - Tests: `test_forward_bot` (2 new tests; the fixture stubs notice_due) and `test_delisting_notice` (1 new, 1
    updated). 113 pass; ruff clean.
  - Verified: round 10 `event_shorts/design.py:109` enters at `t.floor("h")`, so the "+3.15R one bar earlier" claim
    is a lookahead leak.

- W2 (alts low timeframe) back: no rule passes. 34 versions across F1 lead-lag, F2 volume shock and F3 hourly
  dispersion. V33 (long alts that lagged a 4-sigma BTC 15m up-impulse, fast bear only, limit entry; its gates were
  fitted on design) scored validation +0.161R, but one day (2025-03-02) gave 66R of the 47R total; without the best
  10 days -0.448R; 2026 -0.175R. Verified in `out/all_versions.md` rows 35-36. No wiring. Ledger rows are ready in
  `w2_alts_ltf/changes.md`. F2 and F3 validation stays unread.

- W4 (existing crypto strategies) back: 36 versions, no version passes, 0 finalists, nothing to wire.
  - ICT Sweep v2: 122,052 trades; validation -0.142R; all 18 design cells negative.
  - Crash Rebound v2: validation +0.405R, but 10 crash days carry it all.
  - Donchian and Squeeze: the gates are no-ops.
  - Swing plans: turning shorts off is +30.8 pp in design and -43.4 pp in validation, so not wired.
  - Listing Decay Short and Delisting Notice Short: regime sizing cannot be chosen on design.
  - Lead applied A1: `scan.WATCH_EVIDENCE` texts now give round 15's measured numbers; 53 scan tests pass.
  - Fault 5 (44 paper trades point to the deleted `ict-sweep-cisd-poi.yaml`): already handled, since
    `brief.strategy_file()` returns `exists: False`. The ledger is Rassam's data and stays untouched.
  - A2/A3 status comments: add during the vault phase (they are documentation).

- W1 (BTC/ETH microstructure) back: no rule passes, 30 versions. The F3c open-interest + taker breakout beats random,
  but its gross edge (+0.091R) is below costs (0.098R); V30 validation -0.007R. Report saved from the hand-back.
- Lead own strategy = Crypto Forced-Flow Book (`lead_book/book.py`, `out/book.json`). Under the 5% open-risk cap,
  2024-07..2026-10 at 1x: +45.4%, max DD -8.7%, Monte Carlo 5th pct +7.3%, chance of a loss 2.1%; 2x: +26.2%.
  Uncapped it makes +105.2%, but open risk peaks at 20.5%. Vault note written:
  `vault/10-Strategies/Strategies/Crypto Forced-Flow Book.md`.
- Ledger round 15 section added (R15-1..R15-16), above round 13.
- Sleep-mode answers:
  1. Kill rule: keep as is (risk.yaml, D-188; loosening risk while Rassam sleeps is not done); revisit at the first
     paper-route rule's 30th trade.
  2. 8 hourly IDX rules: decided by W5's measured gates (D-187 is Rassam's choice; not relitigated).
  3. Options panel: no new UI (D-007); the bot status already returns the options block.

## Pending
- W5, then: research note, 40-Backtests report, Decision Log D-195 (crypto round 15) + D-196 (W5) + sleep answers,
  Dev Board, memory, make map/check/test, api-reload, obvault, release.
- Release hygiene: `w1_majors_micro/data` holds 1,877 files git does not ignore, and 44 MB of untracked round 15
  files includes `w5/out/*.pkl` (up to 10 MB each). Add `scripts/research/round15/.gitignore` with `*/data/` and
  `*.pkl` before committing; earlier rounds committed scripts and small outputs only.
- Vault: fix the "+3.15R" line in `vault/10-Strategies/Strategies/Crypto Delisting Notice Short.md:67` and in the
  ledger List F item 13.
- Wait for W1, W2, W4, W5; verify their numbers; wire passes (paper route 0.25%).
- Own strategy (lead), from the knowledge gained.
- Decision Log entries (re-read the top D-number first; D-194 was the top at 13:00), ledger rows, research note,
  `vault/40-Backtests` report, memory, `make map`, `make check`, `make test`, `make api-reload`, then obvault and release.
- Release: per-agent `data/` folders under round15 (W2 744 MB). `*.parquet` is ignored repo-wide; check that other
  file types there are ignored before committing.
- Sleep-mode answers to the 3 open round 14.5 questions (kill rule, 8 hourly IDX rules, options panel): log each.
