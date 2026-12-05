"""Diagnostic on TRAINING only: DEFAULT version (= v3 rules) must equal the v3 file; random checks on its training trades."""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent))
import json, time
import common as C, search as S, controls as K
v = {}
t = S.window(S.trades_of(v), "train", v)
print("DEFAULT train", C.r_stats(t.r.to_numpy()), "baseline v3: n 495 avg 1.1504")
t0 = time.time()
res = K.checks(v, t, "train", draws=200)
res["sec"] = round(time.time() - t0)
print(json.dumps(res))
C.log({"what": "v3 rules, training trades, random checks", **res}, "diagnostics.jsonl")
