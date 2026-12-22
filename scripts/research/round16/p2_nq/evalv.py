"""The three backtests for every distinct version (PHASE2.md), on design or (once, after FREEZE.md) on validation.

    .venv/bin/python evalv.py design      before the freeze: (1) simulator on design, (2) both instruments + demo,
                                          (3) stress: 2x costs, both controls, 5,000-draw day-clustered Monte Carlo,
                                          without the best instrument / best 10 days
    .venv/bin/python evalv.py valid       the ONE validation read (refuses without FREEZE.md matching state.json, and
                                          refuses a second run); adds the 13 paper-route items and the grade-B gates
Versions: from FREEZE.md's JSON block (S1 v0..v5, S2 v0..v5); identical parameter dicts are simulated once.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import sys
import warnings

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
import base as B  # noqa: E402
import orb2  # noqa: E402
import s1  # noqa: E402

C = B.C
import controls as K  # noqa: E402  (W1)
import val as W1VAL  # noqa: E402  (W1: without_best)
import versions as V  # noqa: E402  (W1)
from common import stats  # noqa: E402

round3 = B.round3
RUN = {"S1": s1.run, "S2": orb2.run}
MARK = B.OUT / "VALID_READ_DONE"


def frozen() -> dict:
    txt = (B.HERE / "FREEZE.md").read_text()
    blob = txt.split("```json")[1].split("```")[0]
    want = txt.split("sha256 of the JSON block: ")[1].split()[0].strip("`")
    assert hashlib.sha256(blob.encode()).hexdigest() == want, "FREEZE.md JSON block does not match its sha256"
    return json.loads(blob)


def sim(strat, params, split, mult=1.0):
    kw = dict(end=B.DESIGN_END) if split == "design" else dict(start=B.DESIGN_END, end=None)
    tr = RUN[strat](params, cost_mult=mult, **kw)
    tr = tr.copy()
    tr["entry_t"] = pd.to_datetime(tr.entry_t, utc=True)
    tr["exit_t"] = pd.to_datetime(tr.exit_t, utc=True)
    if "sig_t" in tr:
        tr["sig_t"] = pd.to_datetime(tr.sig_t, utc=True)
    tr["filled"] = True
    return tr


def ctl_s1(params, split, tr, mode, draws, seed):
    """W1 controls.control_mean, F-IM branch, with this version's exits (im2 forced entries)."""
    rng = np.random.default_rng(seed)
    rs = []
    for _ in range(draws):
        forced = {}
        for inst in B.INSTS:
            g = C.grid(inst)
            sub = tr[tr.inst == inst]
            pools, fd = {}, {}
            for x in sub.itertuples():
                sny = pd.Timestamp(x.sig_t).tz_convert(C.NY)
                if mode == "random":
                    if x.regime not in pools:
                        pools[x.regime] = K._pool(inst, split, x.regime)
                    if not pools[x.regime]:
                        continue
                    d = int(rng.choice(pools[x.regime]))
                    minute = sny.hour * 60 + int(rng.integers(0, 60))
                else:
                    day = pd.Timestamp(sny.date()) + pd.Timedelta(days=int(rng.integers(1, 8)))
                    d = g["days"].get_indexer([day.date()])[0]
                    if d < 0 or not g["tradable"][d] or not V.split_filter(split)(inst, d):
                        continue
                    minute = sny.hour * 60 + sny.minute
                m = minute - 570 + 1
                m = int(np.clip(30 + round((m - 30) / 30) * 30, 30, 360))
                fd.setdefault(g["days"][d], []).append((m, int(x.side)))
            forced[inst] = fd
        ct = s1.run(params, forced=forced, **(dict(end=B.DESIGN_END) if split == "design"
                                               else dict(start=B.DESIGN_END, end=None)))
        if len(ct):
            rs.append(ct.r.to_numpy(float))
    a = np.concatenate(rs) if rs else np.array([])
    return (round(float(a.mean()), 4) if len(a) else None), int(len(a))


def controls(strat, params, split, tr):
    if strat == "S1":
        r, nr = ctl_s1(params, split, tr, "random", 20, 11)
        s, ns = ctl_s1(params, split, tr, "shift", 5, 12)
    else:
        name = "P2_S2_" + hashlib.md5(json.dumps(params, sort_keys=True).encode()).hexdigest()[:8]
        p = dict(orb2.DEFAULT, **params)
        V.VERSIONS[name] = ("ORB", list(B.INSTS), lambda inst, f, _p=p: orb2.build(inst, f, _p),
                            {"be_at_r": p["be_at_r"]} if p["be_at_r"] is not None else None)
        r, nr = K.control_mean(name, split, tr, "random", 20)
        s, ns = K.control_mean(name, split, tr, "shift", 5, seed=12)
    return {"random": r, "random_n": nr, "shift": s, "shift_n": ns}


def demo_block(tr, tr2, yrs):
    out = {}
    for rp in (0.25, 1.0):
        for m, x in ((1, tr), (2, tr2)):
            acct = x.assign(r=x.r * x.w)
            d = round3.demo(acct, rp)
            d["ret_yr"] = round(((d["end_equity"] / 1e5) ** (1 / yrs) - 1) * 100, 3) if d["end_equity"] > 0 else -100
            out[f"{rp}%_{m}x"] = d
    return out


def evaluate(strat, params, split):
    tr, tr2 = sim(strat, params, split), sim(strat, params, split, 2.0)
    yrs = B.years("design" if split == "design" else "valid")
    s, s2 = stats.summary(tr), stats.summary(tr2)
    res = dict(s=s, s2x=s2, gross=round(float(tr.r_gross.mean()), 4),
               mc=stats.monte_carlo(tr), controls=controls(strat, params, split, tr),
               wo=W1VAL.without_best(tr), years=stats.by_year(tr).reset_index().to_dict("records"),
               regime=V.regime_table(tr), by_inst={i: stats.summary(g) for i, g in tr.groupby("inst")},
               demo=demo_block(tr, tr2, yrs), n_yr=round(len(tr) / yrs, 1), days=V.days_count(tr),
               years_2x=stats.by_year(tr2).reset_index().to_dict("records"), regime_2x=V.regime_table(tr2))
    if split == "design":
        res["choose"] = B.score(tr, "choose")
        res["check"] = B.score(tr, "check")
    return res, tr


def main(split):
    fz = frozen()
    if split == "valid":
        assert not MARK.exists(), "the validation read already happened"
        st = json.loads((B.HERE / "state.json").read_text())
        for k in ("S1", "S2"):
            assert fz[k]["v5"] == st[k]["params"], "FREEZE.md v5 differs from state.json"
        MARK.write_text(dt.datetime.now(dt.timezone.utc).isoformat())
    out, done = {}, {}
    for strat in ("S1", "S2"):
        for ver, params in fz[strat].items():
            key = (strat, json.dumps(params, sort_keys=True))
            if key not in done:
                done[key], tr = evaluate(strat, params, split)
                tr.to_parquet(B.OUT / f"{strat}_{ver}_{split}_trades.parquet")
            out[f"{strat}_{ver}"] = dict(params=params, same_as=None, **done[key])
    if split == "valid":
        des = json.loads((B.OUT / "eval_design.json").read_text())
        for k, v in out.items():
            d = des[k]
            yrs = pd.DataFrame(v["years"]).set_index("entry_t") if v["years"] else pd.DataFrame()
            v["paper_route"] = round3.verdict(d["s"], d["s2x"], d["mc"], d["controls"], v["s"], v["s2x"],
                                              v["controls"], v["wo"], yrs)
            g = stats.gate(d["s"], v["s"])
            g["2x>0"] = v["s2x"].get("mean_r", -1) > 0
            g["mc_dd95<=35"] = bool(v["mc"]) and v["mc"]["dd_1"][2] <= 35
            g["all"] = all(x for kk, x in g.items() if kk not in ("pass", "all"))
            v["grade_b"] = g
    (B.OUT / f"eval_{split}.json").write_text(json.dumps(out, indent=1, default=str))
    for k, v in out.items():
        s = v["s"]
        print(k, s["n"], s["mean_r"], s["pf"], s["win"], s["be_win"], "2x", v["s2x"]["mean_r"],
              "ctl", v["controls"]["random"], v["controls"]["shift"], "wo", v["wo"],
              "mc5", v["mc"]["mean_r"][0], "dd95_1", v["mc"]["dd_1"][2],
              "demo.25", v["demo"]["0.25%_1x"]["ret_yr"], v["demo"]["0.25%_1x"]["max_dd_pct"],
              ("PR " + str(sum(v["paper_route"][x] for x in v["paper_route"] if x != "paper_route_pass")) + "/13")
              if "paper_route" in v else "")


if __name__ == "__main__":
    np.seterr(all="ignore")
    main(sys.argv[1])
