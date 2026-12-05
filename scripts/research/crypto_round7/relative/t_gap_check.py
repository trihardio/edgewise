"""Why the real engine's t by entry day for relative-2 (validation, 508 trades) is 4.40 and the search's number was 4.34.
Runs relative-2 through the holdout_look.py engine path on 2022-08-01..2024-06-30 (cut loader) and compares its trades with the
search simulator's (stage4_all.jsonl id 1013658): same 508 trades, 506 with the same entry day, 2 on a different day. Prints the
two trades, the t with their days moved, and the float64 / float32 value of the close-in-range feature on their signal bars.
  .venv/bin/python -I scripts/research/crypto_round7/relative/t_gap_check.py
"""
import sys
sys.path.insert(0, "scripts/research/crypto_round7/relative")
sys.argv = ["x"]
import importlib.util
spec = importlib.util.spec_from_file_location("hl", "scripts/research/crypto_round7/relative/holdout_look.py")
hl = importlib.util.module_from_spec(spec); sys.modules["hl"] = hl; spec.loader.exec_module(hl)
import pandas as pd, numpy as np
pit, r2 = hl.pit, hl.r2
hl.CUT = pd.Timestamp("2024-07-01", tz="UTC")
w0 = pd.Timestamp("2022-08-01", tz="UTC")
members = {m: v for m, v in pit.pit_members(top_n=250).items() if pd.Timestamp(m + "-01", tz="UTC") < hl.CUT}
coins = sorted({s for v in members.values() for s in v})
t = hl.trades(hl.ROOT/"scripts/research/crypto_round7/relative/finalists/relative-2.yaml", coins, 3)
t = t[r2.member_mask(t, members)]
h = t[(t.entry_time >= w0) & (t.entry_time < hl.CUT) & ~t["x2"]].reset_index(drop=True)
print(len(h), h.columns.tolist())
gaps = []
for s, g in h.groupby("symbol"):
    d = pit.load(s, "1d")
    idx = d.index
    for et in g["entry_time"]:
        p = idx.searchsorted(et)
        prev = idx[p-1] if p > 0 else None
        if prev is None or (et - prev) != pd.Timedelta("1D"):
            gaps.append((s, str(et), str(prev)))
print("gaps", gaps[:10], len(gaps))
r = h["r"].to_numpy()
day = (h["entry_time"] - pd.Timestamp("1970-01-01", tz="UTC")).dt.days.to_numpy()
print("t entry", hl.t_cluster(r, day), "days", len(np.unique(day)))
print(h["entry_time"].dt.hour.value_counts().to_dict())

# --- compare with the search simulator's trade list
import json
sys.path.insert(0, "scripts/research/crypto_round7/relative")
import lib, checks, versions as V
P = V.panel()
v = next(json.loads(ln)["v"] for ln in open(lib.OUT / "stage4_all.jsonl") if json.loads(ln)["id"] == 1013658)
tr, m = checks.trades_in(P, v, "val")
i = tr["i"][m]
sim = pd.DataFrame({"sym": P.sym[i], "day": P.day[i], "r": tr["r"][m]})
eng = pd.DataFrame({"sym": h["symbol"].to_numpy(), "eday": day, "r": r})
print(len(sim), len(eng), "sim days", sim.day.nunique())
off = (sim.day.min() - eng.eday.min())
print("day offset (sim - eng) min", off)
a = sim.assign(day=sim.day - off).groupby(["sym", "day"]).r.agg(["count", "sum"]).reset_index()
b = eng.groupby(["sym", "eday"]).r.agg(["count", "sum"]).reset_index().rename(columns={"eday": "day"})
mm = a.merge(b, on=["sym", "day"], how="outer", suffixes=("_sim", "_eng"), indicator=True)
bad = mm[(mm._merge != "both") | (abs(mm.sum_sim - mm.sum_eng) > 1e-6)]
print(bad.to_string()[:1500])

# t with sim day labels on engine R (sort both by (sym, day) so rows pair up)
e2 = eng.sort_values(["sym", "eday"]).reset_index(drop=True)
s2 = sim.sort_values(["sym", "day"]).reset_index(drop=True)
print("t engine R + engine days", hl.t_cluster(e2.r.to_numpy(), e2.eday.to_numpy()))
shift = e2.eday.to_numpy().copy()
for sy, dd in (("AMPUSDT", 19433), ("COTIUSDT", 19363)):
    shift[(e2.sym == sy).to_numpy() & (e2.eday.to_numpy() == dd)] = dd + 1
print("t engine R + the two days moved one day later", hl.t_cluster(e2.r.to_numpy(), shift), "days", len(np.unique(shift)))
print("t sim R + sim days", hl.t_cluster(s2.r.to_numpy(), s2.day.to_numpy()))
for sy in ("AMPUSDT", "COTIUSDT"):
    g = h[h.symbol == sy][["entry_time", "exit_time", "r", "reason"]]
    print(sy); print(g[(g.entry_time > "2022-12-01") & (g.entry_time < "2023-04-10")].to_string())
    ss = sim[sim.sym == sy].sort_values("day"); print(ss[(ss.day > 19300) & (ss.day < 19470)].to_string())

# the signal bars: close in range = (close - low) / (high - low) > 0.6 is a tie on both; the simulator's panel keeps features in float32
for sy, dd in (("AMPUSDT", "2023-03-16"), ("COTIUSDT", "2023-01-05")):
    b = pit.load(sy, "1d").loc[dd]
    x = (b["close"] - b["low"]) / (b["high"] - b["low"])
    di = (pd.Timestamp(dd, tz="UTC") - pd.Timestamp("1970-01-01", tz="UTC")).days
    k = np.flatnonzero((P.sym == sy) & (P.day == di))
    print(sy, dd, "float64 ratio", repr(float(x)), "> 0.6:", bool(x > 0.6), "| float32 ratio", repr(float(np.float32(x))), "> 0.6:", bool(np.float32(x) > 0.6),
          "| panel cl", P.X["cl"][k].tolist(), "panel cl > 0.6:", (P.X["cl"][k] > 0.6).tolist())
