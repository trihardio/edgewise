"""Controls (PREREG.md) for the best F1 design version (V5, design) and the best new-family number (V12, validation;
descriptive, it cannot pass). (a) random in-regime: same perp, same side, same UTC minute of day, same regime label,
5 draws; (b) the event shifted by k = 1..7 days, 3 draws. Same version logic, same stop method, same exits.
  .venv/bin/python -I scripts/research/round15/w3_events/controls.py
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import lib  # noqa: E402
import partB as B  # noqa: E402

H = pd.Timedelta(hours=1)
D = pd.Timedelta(days=1)
JOBS = {"V5": "design", "V12": "validation"}


def draws(ev: pd.DataFrame, reg: pd.DataFrame, fam: str, seed: int = 15) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    lab = reg.regime
    out = []
    taken = {(r.perp, r.t.floor("D")) for r in ev.itertuples()}
    for r in ev.itertuples():
        ev_lab = lib.label_at(reg, r.t)[0]
        lo, hi = (r.t + 8 * D, r.t + 90 * D) if fam == "F1" else (r.t - 60 * D, r.t + 60 * D)
        days = pd.date_range(lo.floor("D"), min(hi, lib.LAST_DAY - 2 * D).floor("D"), freq="D")
        near = [d for (p, d) in taken if p == r.perp]
        ok = [d for d in days if all(abs((d - n).days) > 7 for n in near)
              and lib.label_at(reg, d + (r.t - r.t.floor("D")))[0] == ev_lab]
        for d in (rng.choice(ok, size=min(5, len(ok)), replace=False) if ok else []):
            out.append((r.Index, "a", pd.Timestamp(d) + (r.t - r.t.floor("D"))))
        for k in rng.integers(1, 8, size=3):
            out.append((r.Index, "b", r.t + int(k) * D))
    return pd.DataFrame(out, columns=["ev", "ctl", "t"])


def main():
    ev_all = pd.read_csv(lib.DATA / "events.csv", parse_dates=["t"])
    reg = lib.regimes()
    res = {}
    for vid, split in JOBS.items():
        fam, kinds = B.V[vid][0], B.V[vid][1]
        ev = ev_all[(ev_all.fam == fam) & (ev_all.split == split)]
        if kinds:
            ev = ev[ev.kind.isin(kinds)]
        # event trades and the event's own minute (F1: the launch minute, from the 1m bars)
        evrows, ctl_rows = [], []
        prep = {}
        for i, e in ev.iterrows():
            p = B.prepare(e)
            if p is None:
                continue
            prep[i] = p
        evx = ev.loc[list(prep)].copy()
        evx["t"] = [prep[i]["t"] for i in evx.index]
        dr = draws(evx, reg, fam)
        pairs = []
        for _, c in dr.iterrows():
            perp = evx.loc[c.ev, "perp"]
            pairs += [(perp, d) for d in pd.date_range((c.t - 27 * H).floor("D"), (c.t + 26 * H).floor("D"), freq="D")]
        lib.fetch_many(pairs, workers=10)
        for k in (1.0, 2.0):
            for i, p in prep.items():
                r = B.trade(vid, p["b"], p["m"], p["S"], p["atr"], k)
                if r is not None:
                    evrows.append(dict(ev=i, k=k, R=0.0 if r.get("unfilled") else r["R"], day=p["t"].floor("D")))
            for _, c in dr.iterrows():
                e = evx.loc[c.ev]
                b = lib.Bars(e.perp, c.t - 27 * H, c.t + 26 * H)
                if len(b.t) == 0:
                    continue
                m = lib.to_min(c.t.floor("min"))
                if fam == "F1":
                    S = B.spot_atr_frac(e.coin, c.t)
                    r = B.trade(vid, b, m, S, None, k) if S else None
                else:
                    atr = lib.atr24(b, c.t)
                    r = B.trade(vid, b, m, None, atr, k) if atr else None
                if r is not None:
                    ctl_rows.append(dict(ev=c.ev, ctl=c.ctl, k=k, R=0.0 if r.get("unfilled") else r["R"]))
        E, C = pd.DataFrame(evrows), pd.DataFrame(ctl_rows)
        C.to_csv(HERE / "out" / f"controls_{vid}.csv", index=False)
        for k in (1.0, 2.0):
            e_k = E[E.k == k].set_index("ev")
            for ctl in ("a", "b"):
                cm = C[(C.k == k) & (C.ctl == ctl)].groupby("ev").R.mean()
                j = e_k.join(cm.rename("C"), how="inner")
                diff = pd.DataFrame({"entry_time": j.day, "R": j.R - j.C})
                bs = lib.boot(diff)
                res[f"{vid}|{k:g}x|{ctl}"] = {"events": len(j), "event_mean": round(float(j.R.mean()), 3),
                                              "control_mean": round(float(C[(C.k == k) & (C.ctl == ctl)].R.mean()), 3),
                                              "draws": int(((C.k == k) & (C.ctl == ctl)).sum()),
                                              "margin": round(float(diff.R.mean()), 3),
                                              "margin_boot5": round(float(np.percentile(bs, 5)), 3)}
    (HERE / "out" / "controls.json").write_text(json.dumps(res, indent=1))
    for k_, v in res.items():
        print(k_, v)


if __name__ == "__main__":
    main()
