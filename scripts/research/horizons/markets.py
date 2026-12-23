"""Markets: ranges and directions over six spans. `python markets.py design|test`. Rules: PREREG.md."""
import json
import sys
import time
from multiprocessing import Pool

import common as c
import numpy as np
import pandas as pd
from common import hz

OUT = c.ROOT / "data/results/research/horizons"
OUT.mkdir(parents=True, exist_ok=True)
FAM = {"equity": ["ES", "NQ", "RTY", "STOXX50", "DAX", "FTSE", "NIKKEI", "HSI", "SHANGHAI", "KOSPI", "NIFTY", "IHSG", "EEM"],
       "rates": ["US3M", "US5Y", "US10Y", "US30Y"], "fx": ["DXY", "EURUSD", "GBPUSD", "USDJPY", "AUDUSD", "USDCNY", "USDIDR"],
       "commodity": ["XAU", "XAG", "COPPER", "WTI", "BRENT", "NATGAS"], "crypto": ["BTC", "ETH", "SOL"]}
SIG = ["r1m", "r3m", "r12m", "d200", "r5y", "vol", "slope", "vix"]
CUT = {"crypto": ("2019-12-31", "2020-01-01")}  # Bitcoin starts in 2014: the 2012 cut would leave no design data


def load():
    from lemma.brief import week
    return hz.clean(week.finished(pd.read_parquet(week.PRICES), week._fetched()))


def family(px, fam, h, step):
    fr = []
    slope, vix = px["US10Y"] - px["US3M"], np.log(px["VIX"])
    for k in FAM[fam]:
        x = hz.level(px[k], "bp" if fam == "rates" else "pct")
        if fam == "rates":
            x = x[x.index >= "1962"]
        d = c.rows(x, h, step)
        s = hz.signals(x, hz.parts(x), fam == "crypto", slope, vix).reindex(d.index)
        fr.append(d.join(s).assign(key=k, date=d.index).reset_index(drop=True))
    return pd.concat(fr, ignore_index=True)


def one(job):
    mode, fam, name, h, choice = job
    t, px = time.time(), load()
    d_end, t_from = CUT.get(fam, ("2012-12-31", "2013-01-01"))
    step = (3 if mode == "design" else 1) if h == 1 else 5 if h <= 30 else 10
    d = family(px, fam, h, step)
    d["flat"], d["B1"] = 1.0, np.sqrt(h * d["fast"])
    done = d["end"].notna()
    mm = (done & (d["end"] <= d_end) if mode == "design" else done & (d["date"] >= t_from)).to_numpy()
    years = range(1975, int(d_end[:4]) + 1) if mode == "design" else range(int(t_from[:4]), 2027)
    y = d["y"].to_numpy()

    def loss(mix, k):
        d["s"] = hz.sigma(d, h, mix)
        q = c.walk(d, h, step, "s", k, years)
        ok = mm & np.isfinite(q[:, 0])
        return c.pinball(y[ok], q[ok]).mean() if ok.sum() >= 100 else np.inf
    if mode == "design":  # k is chosen after the mix, at the best mix only
        best = min((loss(mix, 10), mix, 10) for mix in c.MIXES)
        best = min([best] + [(loss(best[1], k), best[1], k) for k in (0, 40)] + [(loss((0, 0, "none"), k), (0, 0, "none"), k) for k in (0, 10, 40)])
        choice = {"mix": best[1], "k": best[2]} if np.isfinite(best[0]) else None
    if choice is None:
        return fam, name, None, None
    d["s"] = hz.sigma(d, h, tuple(choice["mix"]))
    q, q0, q1 = (c.walk(d, h, step, s, k, years) for s, k in (("s", choice["k"]), ("flat", 0), ("B1", 0)))
    ok = mm & np.isfinite(q[:, 0]) & np.isfinite(q0[:, 0]) & np.isfinite(q1[:, 0])
    if ok.sum() < 30:
        return fam, name, choice, None
    L = [c.pinball(y[ok], a[ok]) for a in (q, q0, q1)]

    def held(a):
        return 100 * float(((y[ok] >= a[ok, 0]) & (y[ok] <= a[ok, 4])).mean())
    base, mod = c.chance(d, SIG, h, step, years)
    up, okd = (y > 0).astype(float), ok & np.isfinite(mod)
    days = h * (1 if fam == "crypto" else 7 / 5)
    r0, r1 = (c.boot(d["date"][ok], L[i] - L[0], days) for i in (1, 2))
    row = {"family": fam, "span": name, "n": int(ok.sum()), "blocks": r0[2], "mix": choice["mix"], "k": choice["k"],
           "gain_B0": 100 * (1 - L[0].mean() / L[1].mean()), "B0_lo": r0[0] > 0,
           "gain_B1": 100 * (1 - L[0].mean() / L[2].mean()), "B1_lo": r1[0] > 0,
           "held": held(q), "held_B0": held(q0), "held_B1": held(q1)}
    if okd.sum() >= 100:
        gain = (base - up)[okd] ** 2 - (mod - up)[okd] ** 2
        row |= {"up": 100 * up[okd].mean(), "hit": 100 * ((mod > .5) == (up > 0))[okd].mean(),
                "hit_base": 100 * ((base > .5) == (up > 0))[okd].mean(),
                "brier_gain": 100 * gain.mean() / ((base - up)[okd] ** 2).mean(),
                "brier_lo": c.boot(d["date"][okd], gain, days)[0] > 0}
    pd.DataFrame({"key": d["key"], "date": d["date"], "y": y, "base": base, "mod": mod,
                  **{f"q{i}": q[:, i] for i in range(5)}})[ok].to_parquet(OUT / f"markets_{mode}_{fam}_{name}.parquet")
    return fam, name, choice, row | {"sec": round(time.time() - t, 1)}


def main(mode):
    store = OUT / "markets_choice.json"
    picks = json.loads(store.read_text(encoding="utf-8")) if mode == "test" else {}
    jobs = [(mode, fam, name, h, picks.get(f"{fam}:{name}")) for fam in FAM for name, h in hz.spans(fam == "crypto").items()]
    with Pool(4) as p:
        got = p.map(one, jobs, chunksize=1)
    if mode == "design":
        picks = {f"{f}:{n}": ch for f, n, ch, _ in got if ch}
        for f, n, ch, _ in got:  # too little design data to choose: the stock indexes' choice for that span
            picks.setdefault(f"{f}:{n}", picks[f"equity:{n}"] | {"borrowed": True})
        store.write_text(json.dumps(picks, indent=1), encoding="utf-8")
    t = pd.DataFrame([r for *_, r in got if r])
    t.to_csv(OUT / f"markets_{mode}.csv", index=False)
    pd.set_option("display.width", 250)
    print(t.round(1).to_string(index=False))


if __name__ == "__main__":
    main(sys.argv[1])
