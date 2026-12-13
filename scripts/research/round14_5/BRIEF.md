# Round 14.5: rules every workstream follows (written by the lead, 2026-12-13)

Repo: `.`. Python: `.venv/bin/python`. Owner: Rassam. Paper trading only.

## What Rassam asked (2026-12-13, his words)
"do round 14.5. i want you to explore urself different ways you can adjust the strategy. deploy subagents. i want to
improve everything from the last round of testing. i want results too, if no improvement then i am very disappointed"

He was "very disappointed" after rounds 10-13 because "absolutely nothing changed". A round that ends with no change to
the app is a failure to him. A faked pass is worse. So every workstream must end with (1) a MEASURED change the lead
can wire into the app (a regime gate, a sizing rule, an exit, a new paper-route rule), with its effect on the live book
in numbers, or (2) a number-backed reason that the change would hurt. Never loosen a gate to manufacture a pass.

## What round 14 left (read these first; they are the starting point, not something to redo)
- `scripts/research/round14/BRIEF_COMMON.md`: the regime label, episode splits, paper-route pass rule, hard limits.
  All of it applies unchanged here. The paper route itself is agreed and built (D-188, `config/risk.yaml →
  paper_route`, `spec.check_route`, `forwardtest/bot.py route()/route_record()`).
- W1 IDX bear (`round14/w1_idx_bear/report.md`, `out/`): 16 versions, none passes; cash is the bear book. Switch-off
  calls: OFF in bear Calm v5, Elliott v11, Near-High Squeeze, Foreign Accumulation and 6 hourly rules; REDUCED in bear
  v10, Alt v4, Turtle, hourly ORB and Squeeze Release (v10/Alt v4 lost −0.33/−0.34R in the 2026 bear). Hourly rules
  OFF in bull. None of it is wired yet.
- W2 crypto bear (`round14/w2_crypto_bear/report.md`, `out/`): 32 versions, none passes. Mechanism: the BTC SMA200
  label LAGS (BTC already down 10-47% in the 60 days before each bear label; rose while labelled bear in 3 of 6
  episodes). Existing rules by label: swing limit long ON in mixed (+0.163R validation), OFF in bear/bull; Listing
  Decay Short REDUCED in bear; Delisting Notice Short ON in bear (fragile). None of it is wired yet.
- W3 options (`round14/w3_options/report.md`, `PAPER_SPEC.md`): V36 (weekly 0.30/0.10 iron condor on BTC and ETH
  when DVOL ≥ its trailing 365-day median) PASSES the paper route: validation +0.060R (167 trades), prints-priced
  +0.118R. The paper broker cannot hold options yet.
- W4 closing auction (`round14/w4_closing/report.md`): nothing passes design; validation window unread.
- The live market: IHSG and BTC both in the shared "bear" label (2026-12-11).

## What "improvement" means here (fixed before any result)
- **The live book** = what the app trades today. IDX: v10 and Alt v4 (forward-testing) plus every IDX strategy the
  scan still runs (`strategies/idx-*.yaml` with status backtesting: Calm v5, Elliott v11, Near-High Squeeze, Turtle,
  Foreign Accumulation, the 8 hourly v3 kept by D-187). Crypto: the forward bot's swing limit plans (intraday limit
  plans stopped for the bot, D-175), Listing Decay Short, Delisting Notice Short (paper since D-173).
- **Measure every proposed change on the book**, not only per rule: demo account (IDX Rp 100 m, crypto 100,000; 1%
  risk unless the rule says otherwise; `config/risk.yaml` limits), total %, max drawdown, trades, mean R, at 1x and
  2x costs, over validation (IDX 2018-01-01..2026-12-11, crypto 2022-01-01..latest bar) and per validation episode,
  beside the unchanged book.
- **Say where a choice used validation data.** A gate chosen from round 14 cells that included validation is in-sample
  for those cells: report it as such, and show its effect in design too.
- A change that saves losses in bear but costs more in bull/mixed is not an improvement: report the whole period.

## Already failed (do not retry; a regime-filtered child counts as new only if you name its parent and result)
IDX: sector gate, ranking, sets (D-164); meta-labeling, 36 exit versions (D-182); jump/EWMA/GARCH concepts (D-168);
MSCI drift, lower entries, hourly v3 on 2020-23 bars (D-186); fundamentals flags as a filter (D-092); confirmed-trades
rule (D-162); Elliott/ABC/Harmonic (D-102). Crypto: `vault/30-Research/Crypto research ledger.md` Table C, plus
rounds 12-14 (D-184, D-186, round14/w2). Options: the 18 always-sell versions and F1 in round14/w3.

## Hard limits (as round 14, restated)
Write only in your own folder under `scripts/research/round14_5/`. Never edit `src/`, `strategies/`, `config/`,
`vault/`, `tests/`, `ui/`, `data/portfolio/` or live logs (exception: the build workstream D, whose brief says what it
may edit). No state-changing git. No `make agent`, no bot Play, no servers, no live scan CLI. Free public data only, no
logins, no keys. Do not spawn agents. Prereg before results (`PREREG.md`, hash it), at most 40 versions per
workstream, counted and listed, at most 3 finalists. Bar sanity before trusting a source (count flat bars and zero
opens by year). Prove a simulator against the engine on shared trades before using it (round 14 W1/W2 did; reuse their
`reconcile.py` results where the code is reused unchanged).

## Hand-back
`report.md` in your folder (verdict first; the book table before/after; every version; what could not be tested; data
faults) and `changes.md`: the exact edits the lead should make (YAML lines, config keys, bot rule), each with its
measured book effect and whether the evidence is in-sample. Final message under 400 words: verdict, the changes and
their numbers, faults. If you cannot write a file, put its full text in the final message.
