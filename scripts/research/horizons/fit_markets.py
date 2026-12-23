"""Write config/horizons/markets.json: the frozen design choices, quantiles on every finished outcome, and the test record."""
import json
from datetime import date

import markets as m
import numpy as np
import pandas as pd
from common import LV, boot, hz


def record(d, h, fam):
    g = d.dropna(subset=["mod"])  # hit and hit_base on the same rows
    gu = g["y"] > 0
    days = (d["date"].max() - d["date"].min()).days
    return {"held80": round(100 * float(((d["y"] >= d["q0"]) & (d["y"] <= d["q4"])).mean()), 1), "forecasts": len(d),
            "periods": int(days // (h * (1 if fam == "crypto" else 7 / 5))), "from": f"{d['date'].min():%Y-%m}",
            "to": f"{d['date'].max():%Y-%m}",
            "hit": round(100 * float(((g["mod"] > .5) == (g["y"] > 0)).mean()), 1) if len(g) else None,
            "hit_base": round(100 * float(max(gu.mean(), 1 - gu.mean())), 1) if len(g) else None}


px, picks = m.load(), json.loads((m.OUT / "markets_choice.json").read_text(encoding="utf-8"))
test = pd.read_csv(m.OUT / "markets_test.csv").set_index(["family", "span"])
design = pd.read_csv(m.OUT / "markets_design.csv").set_index(["family", "span"])["held"]
fam = {}
for f, keys in m.FAM.items():
    spans = {}
    for s, h in hz.spans(f == "crypto").items():
        ch, t = picks[f"{f}:{s}"], test.loc[(f, s)]
        d = m.family(px, f, h, 1 if h == 1 else 5)
        z = (d["y"] / hz.sigma(d, h, tuple(ch["mix"]))).dropna()
        o = pd.read_parquet(m.OUT / f"markets_test_{f}_{s}.parquet")
        before = round(float(design[(f, s)]), 1) if (f, s) in design.index else None
        rec = record(o, h, f) | {"held_before": before}
        g, days = o.dropna(subset=["mod"]), h * (1 if f == "crypto" else 7 / 5)
        up = g["y"] > 0
        right, simple = (g["mod"] > .5) == up, up == (up.mean() > .5)
        margin = boot(g["date"], (right * 1. - simple * 1.).to_numpy(), days)[0] > 0
        b = o.dropna(subset=["base"])
        base_ok = boot(b["date"], (.25 - (b["base"] - (b["y"] > 0)) ** 2).to_numpy(), days)[0] > 0
        spans[s] = {"h": h, "mix": ch["mix"], "k": ch["k"], "z": [round(float(v), 5) for v in np.quantile(z, LV)],
                    "up": round(float((d["y"].dropna() > 0).mean()), 4), "signals": [], "mu": [], "sd": [], "coef": [],
                    "range_ok": bool(t.gain_B0 > 0 and t.gain_B1 > 0 and 75 <= t.held <= 85),
                    "direction_ok": bool(str(t.brier_lo) == "True" and margin and rec["periods"] >= hz.FEW),
                    "base_ok": bool(base_ok),
                    "record": rec, "by": {k: record(g, h, f) | {"held_before": before} for k, g in o.groupby("key")}}
    fam[f] = {"keys": keys, "spans": spans}
# After the test was read (PREREG.md, amendments 3 and 5): one and three crypto years hold too few separate periods and one long
# bull run, so volatility alone, as the coin study chose before its own test.
q = np.array([-1.28155, -0.67449, 0, 0.67449, 1.28155])
for s, h in (("1y", 365), ("3y", 1095)):
    d = m.family(px, "crypto", h, 5)
    d = d[d["y"].notna()]
    d = d.assign(mod=np.nan, **{f"q{i}": q[i] * np.sqrt(h * d["all"]) for i in range(5)})
    fam["crypto"]["spans"][s] |= {"plain": True, "mix": [0, 0, "all"], "z": q.tolist(), "range_ok": False, "base_ok": False,
                                  "record": record(d, h, "crypto"), "by": {k: record(g, h, "crypto") for k, g in d.groupby("key")}}
assert not any(v["direction_ok"] for b in fam.values() for v in b["spans"].values()), "a call needs its coefficients written here"
hz.CONFIG.mkdir(parents=True, exist_ok=True)
(hz.CONFIG / "markets.json").write_text(json.dumps({"fitted": date.today().isoformat(), "families": fam}, indent=1), encoding="utf-8")
for f, b in fam.items():
    print(f, {s: ("ok" if v["range_ok"] else f"held {v['record']['held80']}") + (" base" if v["base_ok"] else "") for s, v in b["spans"].items()})
