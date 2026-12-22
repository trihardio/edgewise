# Round 18 state (lead, 2026-12-22). Continue from here if the tab closes

- 10:10 started on Rassam's ask. `BRIEF.md` frozen (sha256 starts 0637e5c3bb810ec9). His extra asks: `ASKS.md`.
- 1R a trade is a target; `config/risk.yaml` is unchanged (he has not answered).
- The tab "Model identity question" owns `forwardtest/bot.py`, `flow_book.py` and their tests, and will run his release.
  Tell it before touching `src/` or `config/`. Its `round17/venue/` sealed window must not be read here.
- Labs launched, each hands back `<lab>/report.md`: portfolio, idx_core, idx_new, shock, sleeves, world, models, audit, web.
- Next: read reports, blind review of every survivor, wire what the rules allow (paper only), round note, Decision Log
  (re-read the top number), ledger rows, Handoff, `make map`, `make check`, `make test`, `make api-reload`.
- web: done, no ready-made edge; ideas passed to labs. CTREND ruled out.
- world: done, NULL. F1 trend tilt sealed Sharpe 0.13, F2 with FOMC 0.08; both looks spent. The 30-year auction trade
  (design Sharpe 0.61, near best-of-55 luck) stays unread: the frozen brief allows two looks a lab. Open idea for later.
- models: done, no promotion, no new model. Bands hold 79.7% live. Logging faults to fix in src (made_at, late rows,
  World week rebuilt after the fact, missed IHSG 08:45 calls).
- 2026-12-22: `src/edgewise/brief/crypto_hourly.py` + `tests/test_crypto_hourly.py`: forecasts carry `made_at`, late ones are
  logged but not scored. Tests pass; needs `make api-reload` at the end. World week left as is (causal, promotes nothing).
- portfolio: done, frozen test NOT passed (56% of paths beat the best sleeve, 90% asked). Same return at about half the
  drawdown of today's setup, and that gain is all Gap A. Rassam's call: should `crypto_alts` 15% count hedged pairs in full?
- Blind review of Gap A launched (`review_gap/`). Wire nothing until it is back.
- sleeves: done, spot-flow blend FAILED its sealed read (Sharpe 1.52 design, -0.12 sealed; window spent). Trend sleeve on
  majors helps the Flow Book in design only (mix 1.66 to 2.20), 2024-26 already read by the trend family. D-211 allows only
  passed strategies, so paper needs Rassam's yes.
- idx_core: done, no layer passes; v10, Alt v4, Calm v5 unchanged. Lead: 5% open-risk cap counted to the trailing line
  gave v10 35.6% a year against 19.0% (dd 23.4 against 17.8). Follow-up at 2x costs, exchange data and gap stress running.
- idx_core follow-up: the cap lead is WITHDRAWN. At equal exposure the first-stop count earns 32.3% against 35.6% (v10, 2020-26).
  It is leverage. Worst day at two lower-limit opens in a row: 42-51% of equity lost against 29-48%. Keep the limit as is.
- Hold: no edits to src/, config/, tests/, agents/ or vault/ until "Model identity question" sends its commit hash.
  Round 17 is closed as D-214; the next free number is D-215. venue/: both books FAILED 5 of 6. Gap A is ours to propose
  if `review_gap/` holds. Vault notes for round 18 (obvault) are written after the hash.
- Release done at ea19905 (2,098 tests pass, includes the hourly log fix). Hold lifted; bot.py and flow_book.py are free.
  "Lemma app UI redesign" is editing ui/ and agents/. App reload asked for the hourly fix.
- App reloaded 10:50 on ea19905. shock: done, nothing passes. Liquidity guard fails (1.67 to 1.62). Listing short with a stop on the
  4-hour close: +0.206R to +0.260R, Sharpe +0.14 against a 0.15 bar, dd 4.2 to 4.8: near miss. Idea: log it as a shadow exit.
- audit: done. Engine sound, saved IDX grades stale (17 of 26 drop at today's costs) and lock-day fills inflate v10 by ~0.10R.
  Three diffs in `audit/`: patches.diff (bugs, stricter), drawdown.diff (lifts 4 letters) and mc_gate.diff are Rassam's call.
- idx_new: done, nothing passes. F2 (monthly, 15 names: profit surprise, profit yield, year high) misses one item: sealed 42.1% a year,
  Sharpe 1.49, 2025 +98.5%, 2026 -3.4%. Blind review running (`review_f2/`). New data: idx.id monthly profit table.
- `audit/patches.diff` APPLIED to src/edgewise/backtest, tests in tests/test_grading_audit.py. drawdown.diff and mc_gate.diff
  not applied (Rassam's call). Next: rerun the 26 saved IDX batches, full tests, reload.
- Rerunning the 26 IDX batches: `rerun_grades.py`, log `rerun_grades.log`. v10 done: 0.613R to 0.507R, stays A.
- Full suite with the grading patch: 2,107 pass.
- review_gap: Gap A HOLDS WITH CHANGES. Real (+6.07% a year rebuilt) but T-bills made 4.48%; in 2025-26 it made 7.0% against
  8.0% for bills, and 2x costs give +1.85%. Lead's decision: do not wire; not worth a two-leg paper broker now. The portfolio
  lab's lower drawdown was mostly this cash-like sleeve, so its plan is not proposed either.
- review_f2: F2 HOLDS WITH CHANGES (rebuilt 39.9% a year sealed), not proven: 4.0% a year from May 2022 without 2025; profit data's
  extra over the year high is -0.8 to +32.7 points. It failed a sealed read, so D-188 keeps it off paper unless Rassam says yes.
- Reruns done: 16 of 26 IDX grades fell, none rose. Notes and D-215 written. Left: checks, reload, tell the redesign tab.
- CLOSED. Rassam's three decisions are done in D-217: bots run with the lid shut while the Mac is awake, `sleeves` trend on paper
  (`FREEZE_trend.md`, `src/edgewise/forwardtest/trend_book.py`), 1R as a target.
