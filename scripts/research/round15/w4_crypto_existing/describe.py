"""Full per-version block (markdown): design/validation, per year, per regime, controls, pass items, demo, Monte Carlo."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np, pandas as pd
import an, h

def mc(t1: pd.DataFrame, n: int = 5000, seed: int = 11) -> dict:
    """Day-clustered bootstrap (5,000 draws) of the 1x trade list: 5/50/95th pct of mean R, total R, max drawdown (in R) and
    the chance of -5R before +5R in a random day order; max DD in % of the demo at 0.25% and 1% risk (R x risk)."""
    g = t1.groupby("day")["R"].agg(["sum", "count"]).sort_index()
    s, c = g["sum"].to_numpy(), g["count"].to_numpy()
    k = len(s)
    rng = np.random.default_rng(seed)
    ix = rng.integers(0, k, (n, k))
    tot, cnt = s[ix].sum(1), c[ix].sum(1)
    mean = tot / cnt
    dd = np.empty(n)
    for i in range(n):
        cum = np.cumsum(s[ix[i]])
        dd[i] = (np.maximum.accumulate(np.maximum(cum, 0)) - cum).max()
    # -5R before +5R: random day order, stop at the first barrier
    hit = 0
    for i in range(min(n, 2000)):
        cum = np.cumsum(s[rng.permutation(k)])
        up, dn = np.argmax(cum >= 5) if (cum >= 5).any() else 10**9, np.argmax(cum <= -5) if (cum <= -5).any() else 10**9
        hit += dn < up
    q = lambda a: [round(float(x), 3) for x in np.percentile(a, [5, 50, 95])]  # noqa: E731
    return {"mean_R": q(mean), "total_R": q(tot), "maxdd_R": q(dd), "maxdd_pct_0.25": q(dd * 0.25), "maxdd_pct_1": q(dd), "p_minus5R_first": round(hit / min(n, 2000), 3)}

def block(fam, tag, ver, intraday, label, with_mc=False):
    d = an.load(fam, tag, ver)
    t, ctr = an.r_cols(d, intraday)
    res = an.passrule(t, ctr, intraday=intraday)
    t1 = t[~t.x2]
    L = [f"### {label}  ({fam} {tag} {ver})", "",
         f"- design: {an.fmt(res['design'])}", f"- validation: {an.fmt(res['validation'])}; ex best 3 coins + 10 days {res['validation'].get('ex3c10d')}",
         f"- controls design: rand {res['ctl_d']['rand']}, shift {res['ctl_d']['shift']}",
         f"- controls validation: rand {res['ctl_v']['rand']}, shift {res['ctl_v']['shift']}"]
    yy = t1.groupby("year")["R"].agg(["count", "mean"]).round(3)
    L.append("- per year (trades, mean R): " + "; ".join(f"{int(y)}: {int(r['count'])}, {r['mean']:+.3f}" for y, r in yy.iterrows()))
    for key, nm in (("lab", "shared label"), ("fast", "fast-bear")):
        cs = []
        for k, g in t.groupby(key):
            cd, cv = an.cell(g[g.split == "design"], boot=False), an.cell(g[g.split == "validation"], boot=False)
            cs.append(f"{k}: D {an.fmt(cd)} / V {an.fmt(cv)}")
        L.append(f"- by {nm}: " + " || ".join(cs))
    L.append("- pass items: " + ", ".join(("ok " if v else "NO ") + k for k, v in res["items"].items()) + f" => {'PASS' if res['pass'] else 'no pass'}")
    dm = an.demo_row(t, seeds=3 if len(t) > 50000 else 9)
    L.append("- demo 100,000 (final %, max DD %, taken/skipped): " + "; ".join(f"{k}: {v['final_pct']:+.1f}% [{v['rng'][0]:+.0f},{v['rng'][1]:+.0f}] dd {v['max_dd_pct']:.1f} ({v['taken']}/{v['skipped']})" for k, v in dm.items()))
    out = {"label": label, "pass": res["pass"], "items": res["items"], "design": res["design"], "validation": res["validation"], "demo": dm,
           "years": {int(y): [int(r["count"]), float(r["mean"])] for y, r in yy.iterrows()}}
    if with_mc:
        m = mc(t1)
        out["mc"] = m
        L.append(f"- Monte Carlo (5,000 day-clustered draws): {m}")
    return "\n".join(L), out

if __name__ == "__main__":
    fam, tag, ver, intr, label = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4] == "1", sys.argv[5]
    md, js = block(fam, tag, ver, intr, label, with_mc="--mc" in sys.argv)
    (h.OUT / f"block-{fam}-{tag}-{ver}.md").write_text(md)
    (h.OUT / f"block-{fam}-{tag}-{ver}.json").write_text(json.dumps(js, default=str))
    print(md[:3600])
