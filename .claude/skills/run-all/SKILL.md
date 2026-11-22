---
name: run-all
description: Run every pending Edgewise setup step. Use whenever Rassam says "run all" (keyword), "run everything", or asks to finish setup.
---

Rassam's keyword **run all** means: execute everything in `RUN_ALL.md` that a machine can do.

1. Run `bash scripts/run_all.sh` and read its output.
2. For each failed step, read the log it names (`/tmp/edgewise-*.log`), fix the cause if it's in this repo
   (code, config, dependency pins), and re-run just that step. Don't edit tests to make them pass.
3. Tick completed boxes in `RUN_ALL.md` (Automated section). Leave "Only you can do these" for Rassam.
4. Reply with: what ran ✓, what you fixed, and a short **Needs you** list (exact commands to paste).

If you find new steps that can't run in this session (missing app, needs his login, needs hardware),
add them to `RUN_ALL.md` and `scripts/run_all.sh` so the next "run all" covers them.
