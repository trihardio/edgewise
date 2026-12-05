"""Stage 3: validation-window look at the stage-2 candidates (chosen on training only): engine-equivalent validation stats
for the plain version and, for each, 2x costs, MC drawdown, by-year, BTC-regime split. Writes validation.jsonl.
Random checks and neighbours are run in stage 4 only for the validation survivors."""
from __future__ import annotations
import json, multiprocessing as mp, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib, checks, evalr, versions as V

def work(v):
    P = V.panel()
    out = {"id": v["id"], "v": v}
    try:
        out["train_equiv"] = checks.train_stats_equiv(P, v)
        tr, m = checks.trades_in(P, v, "val")
        out["val"] = checks.val_stats(P, v)
        out["regime"] = checks.regime_split(P, tr, m) if m.any() else None
    except Exception as e:  # noqa: BLE001
        out["error"] = repr(e)
    return json.dumps(out, default=lambda x: x.item() if hasattr(x, "item") else list(x))

if __name__ == "__main__":
    cin = sys.argv[1] if len(sys.argv) > 1 else "cands.json"
    cout = sys.argv[2] if len(sys.argv) > 2 else "validation.jsonl"
    workers = int(sys.argv[3]) if len(sys.argv) > 3 else 3
    cands = json.loads((lib.OUT / cin).read_text())
    V.panel()
    t0 = time.time()
    with mp.get_context("fork").Pool(workers) as pool, (lib.OUT / cout).open("w") as f:
        for k, line in enumerate(pool.imap_unordered(work, cands, chunksize=4)):
            f.write(line + "\n"); f.flush()
            if k % 50 == 0:
                print(k, len(cands), f"{time.time() - t0:.0f}s", flush=True)
    print("done", len(cands))
