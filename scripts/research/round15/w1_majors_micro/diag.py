"""Design-only diagnostic after round 1: signal-level gross forward returns (no stop, no target, no cost) from the
entry open (D+1) at 15, 60, 240 minutes, side-signed, in % and in units of the planned stop S; plus the maximum
adverse excursion before 240 minutes in S units. Unconditional baseline = every 5-minute decision in the same split.
Writes out/diag_round1.json."""
import json

import numpy as np

import fam
import lib
import versions

fam.use("design")
out = {}
for s in lib.SYMS:
    b = fam.B(s)
    A = fam.arrays(fam.F(s))
    Dall = A["D"][(A["D"] < int(lib.tmin(lib.ts_index([0]).__class__([lib.DESIGN_END]))[0])) & np.isfinite(A["atr"].astype(float))]
    b.c_open = b.o
    out[s] = {}
    for v in [x for x in versions.ROUND1 if x["entry"] == "E1"] + [{"id": "ALL", "side": 1, "fam": "-"}]:
        D = fam.signals(s, v, "design") if v["id"] != "ALL" else Dall[::7]
        i0 = np.searchsorted(b.t, D + lib.LAT)
        ok = i0 + 241 < len(b.t)
        i0, D = i0[ok], D[ok]
        e = b.o[i0]
        S = np.maximum(0.75 * fam.arrays(fam.F(s))["atr"][fam.pos(fam.F(s), D)[0]].astype(float), 0.003)
        r = {}
        for h in (15, 60, 240):
            fr = v["side"] * (b.o[i0 + h] / e - 1)
            r[f"fwd{h}_pct_mean"] = round(float(fr.mean() * 100), 3)
            r[f"fwd{h}_pct_median"] = round(float(np.median(fr) * 100), 3)
            r[f"fwd{h}_S_mean"] = round(float((fr / S).mean()), 3)
            r[f"fwd{h}_up_share"] = round(float((fr > 0).mean()), 3)
        lo = np.array([b.l[a:a + 240].min() for a in i0]) if v["side"] == 1 else np.array([b.h[a:a + 240].max() for a in i0])
        mae = v["side"] * (lo / e - 1) / S
        r["mae240_S_median"] = round(float(np.median(mae)), 3)
        r["share_mae_beyond_1S"] = round(float((mae <= -1).mean()), 3)
        r["n"] = int(len(D))
        out[s][v["id"]] = r
(lib.OUT / "diag_round1.json").write_text(json.dumps(out, indent=1))
for s in out:
    for k, r in out[s].items():
        print(s[:3], k, "n", r["n"], "fwd15/60/240 %", r["fwd15_pct_mean"], r["fwd60_pct_mean"], r["fwd240_pct_mean"],
              "S-units 240", r["fwd240_S_mean"], "up240", r["fwd240_up_share"], "MAE>1S", r["share_mae_beyond_1S"])
