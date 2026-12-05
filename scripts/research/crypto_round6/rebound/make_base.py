"""Baseline references for the validation look: Crash Rebound v2's own rules and exits on the four universes."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib
v2 = {"fam": "v2", "qv": 0.0, "trig": [["z20", "<", -2.0], ["cl", ">", 0.4], ["roc7", "<", -20.0]],
      "conf": [["rvol20", ">", 1.5], ["b_roc7", "<", -8.0], ["rsi14", "<", 30.0], ["b_up200", ">", 0.5], ["wick", ">", 0.4]], "min": 3,
      "stop": ["low", 0.5], "xr": ["sma", 20], "ts": 20, "tgt": None, "man": None}
man = {"partials": [{"at_r": 1.5, "pct": 30}], "lock": [{"at_r": 1.5, "to_r": 0.25}, {"at_r": 3.0, "to_r": 1.5}]}
out = [{"id": 200 + k, "base": dict(v2, uni=u), "man": man} for k, u in enumerate(["top40", "top100", "top150", "top250", "perp"])]
(lib.OUT / "cands_base.json").write_text(json.dumps(out, indent=1))
