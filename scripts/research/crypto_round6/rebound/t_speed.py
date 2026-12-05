import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np, versions as V, evalr
P = V.panel()
base = {"uni": "top100", "qv": 0.0, "trig": [("z20","<",-2.0),("cl",">",0.4),("roc7","<",-20.0)],
        "conf": [("rvol20",">",1.5),("b_roc7","<",-8.0),("rsi14","<",30.0),("b_up200",">",0.5),("wick",">",0.4)], "min": 3,
        "stop": ("low", 0.5), "xr": ("sma", 20), "ts": 20, "tgt": None,
        "man": {"partials": [{"at_r": 1.5, "pct": 30}], "lock": [{"at_r": 1.5, "to_r": 0.25}, {"at_r": 3, "to_r": 1.5}]}}
t0 = time.time()
for _ in range(50):
    tr = V.run(P, base, "train")
dt = (time.time() - t0) / 50
i = tr["i"]
print("ms per version", round(dt * 1000, 1), "n", len(i), evalr.basic(tr["r"], P.day[i]))
loose = dict(base, trig=[("z20","<",-1.0),("roc7","<",-10.0)], min=2)
t0 = time.time()
for _ in range(10):
    tr = V.run(P, loose, "train")
print("loose ms", round((time.time() - t0) / 10 * 1000, 1), len(tr["i"]))
