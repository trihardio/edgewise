"""Today's real targets without a ledger, timed: python wiring_ml/dry_run.py. Fills data/cache/ml_crypto as the live job would."""
import sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]; sys.path.insert(0, str(ROOT / "src"))
import pandas as pd
from edgewise.data import binance_budget as bb
from edgewise.forwardtest import ml_crypto as m

calls, real = {}, bb.urllib.request.urlopen
def count(req, *a, **k):
    u = req.full_url if hasattr(req, "full_url") else req; key = u.split("?")[0].split("/")[2] + " " + u.split("?")[0].split("/")[-1]; calls[key] = calls.get(key, 0) + 1
    return real(req, *a, **k)
bb.urllib.request.urlopen = count
for n in range(15):
    calls.clear(); t = time.time()
    try:
        got = m.targets(pd.Timestamp.now(tz="UTC").floor("D")); break
    except RuntimeError as e:
        print(f"try {n}: {time.time() - t:.0f}s {e} {calls}", flush=True)
print(f"{time.time() - t:.1f}s calls {calls}")
for k, w in got.items():
    print(k, "coins", len(w), "longs", (w > 0).sum(), "shorts", (w < 0).sum(), f"gross {w.abs().sum():.3f} net {w.sum():+.3f}", "| top longs", w.nlargest(6).round(4).to_dict(), "| top shorts", w.nsmallest(6).round(4).to_dict())
pd.to_pickle(got, Path(__file__).parent / "data/dry_run.pkl")
