# Round 16: state at hand-over (lead, 2026-12-22)

Rassam closed the lead's tab after "save everything" and "obv". A new tab continues from this file.
Briefs: `BRIEF.md` (round), `PHASE2.md` + `PHASE2.sha256` (every coin, three backtests, five passes, 5% bar).
Each workstream folder has `HANDBACK.md` (the worker's final report, saved by the lead) and `report.md`.

## Finished, and recounted by the lead from the raw trade files
| Folder | What | Result |
|---|---|---|
| `s1_sources/` | documented traders and papers, 42 entries | picks fed the labs |
| `vault/30-Research/IDX research ledger.md` | every IDX idea tested, 82 rows + round 16 rows | wired into edge-critic and forward-tester |
| `w1_nq/` | NQ/ES 1m to 30m, 36 versions | noise-band momentum I1g3: validation +0.075R, 1,639 trades, 12 of 13 paper items; Powell's 10 AM model and the Silver Bullet fail |
| `w2_crypto/` | crypto route C, 27 versions | no rule passes; book sizing V32 +58.0% vs +45.4% (in-sample, conditional) |
| `w3_idx/` | IDX near-miss replay, turn labels, new swing rules | near-misses lose on 2002-26; no new rule passes; C2-5 nearest |
| `p2_nq/` | five passes on I1g3 and the opening-range rule | 0 of 5 and 1 of 5 counted; neither reaches grade B |
| `p2_data/` | every coin: Binance 682, Bybit-only 174, 1h + 15m + funding | built, checksums matched; load through `panel.load` |

## Wired into the app
- `config/screener.yaml` -> `forward_bot.idx.near_miss: false` (D-206). Test updated; 143 bot and scan tests pass.
- IDX ledger and the round note added to `knowledge: evidence` of `agents/backtest/subagents/forward-tester.md` and
  `agents/strategy-lab/subagents/edge-critic.md`; `make map` 0 errors.
- Nothing else. No strategy YAML changed. No commit.

## NOT finished
1. **`p2_crypto/` stopped mid-run** (the 5-hour usage limit, 2026-12-22, resets 05:10 Asia/Kuala_Lumpur). All five
   passes ran for both strategies (`PASSES.md`, `versions.csv`, `state.json`), but the work is UNREVIEWED and there is
   no `FREEZE.md`, no final read, no `report.md`. State as saved:
   - X2, Listing Decay Short on every coin: passes 1, 4 and 5 counted. Current version X2-p5d: choose +0.332R on 126
     trades (win 60.3%, break-even 45.1%, PF 1.85), check +0.373R on 161 trades (PF 2.00). Final window (2024-07-01 on)
     unread for v1..v5.
   - X1, noise-band on every coin (a candidate, not a finalist): pass 1 counted, 2-5 did not. It still loses: choose
     -0.132R on 141,926 trades, check -0.178R; the demo account halts. Validation (2023 on) unread.
   - To finish: check `PASSES.md` and `versions.csv` against PHASE2.md (candidates written before they ran, the 20%
     trade rule, at most 30 versions), write `FREEZE.md` with hashes, do the ONE final read (`validate.py` is the
     worker's own, unreviewed), then the report. The worker agent belonged to the closed tab and cannot be resumed
     from another; a new worker needs the prompt summary in PHASE2.md plus this folder.
2. **Reviewer** (PHASE2.md "Checking") not run on `p2_nq/` or `p2_crypto/`.
3. **Vault notes not written:** strategy or concept notes for noise-band intraday momentum, Powell's 10 AM key open
   model and the opening-range rule (`w1_nq/changes.md`, `w1_nq/SOURCE.md`); `config/evidence.yaml` rows; phase 2
   crypto rows in the crypto ledger after its final read.
4. **Checks not run:** `make check` and the full `make test`.
5. **Before any release:** the round's bars are parquet (4.5 GB, already ignored by `.gitignore` `*.parquet`). What git
   would add is 417 files, 131 MB, none over 20 MB (checked 2026-12-22). Nothing is committed.

## Rassam's calls left open
- NQ noise-band momentum (I1g3) on paper at 0.25% as an unpassed test (fails 1 of 13: -0.032R without its best 10 days).
- IDX: a Rp 1 bn a day floor for the bot; the 8 hourly rules (fired entries lose, third read); C2-5 (Minervini
  template + tight-pivot buy stop) on paper as an unpassed test.
- Screener and Brief: unfired rows as "setting up, not a trade"; no Paper button on crypto watch-only rows.
- Forced-Flow Book sizing V32, once the V36 condor's paper record reaches 30 trades at +0.15R.
