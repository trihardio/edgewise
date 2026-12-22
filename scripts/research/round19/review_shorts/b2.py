"""Rolling choice among the 80 unlock versions on the own engine, with stresses and time-shifted schedules."""
import itertools
from unl import *
Gd = list(itertools.product((14, 21, 30, 45, 60), (.1, .15, .2, .3), (30, 60), ("alt", "btc")))
def roll(res):
    out, pk = [], []
    for Y in range(2022, 2027):
        b = max(res, key=lambda k: (lambda v: v.mean() / v.std() if v.std() > 0 else -9)(res[k]["2020-10-01":f"{Y-1}-12-31"])); pk.append(b); out.append(res[b][str(Y)])
    return pd.concat(out), pk
def ch(pk, **kw):
    m = {g: run(*g[:3], hedge_=g[3], **kw) for g in set(pk)}; return pd.concat([m[g][str(2022 + i)] for i, g in enumerate(pk)])
def p(n, r):
    s = stats(r); print(f"{n:24s} {float(s['cagr']):6.1f} sr {float(s['sharpe']):.2f} dd {float(s['dd']):.1f}", " ".join(str(int(v)) for v in s["years"].values()), flush=True); return float(s["sharpe"])
if __name__ == "__main__":
    for st in (True, False):
        res = {g: run(*g[:3], hedge_=g[3], strict=st) for g in Gd}; r, pk = roll(res); print("STRICT" if st else "ALL", pk); p("rolling", r)
        if st: x = r.copy(); x.index.name = "date"; x.rename("ret").round(8).to_csv(H / "returns_unlock_short_review.csv")
        lab = pd.read_csv(H.parent / f"shorts/returns_unlock_short{'' if st else '_all'}.csv", index_col=0, parse_dates=True).ret; lab.index = lab.index.tz_localize(None); print("corr with lab", round(r.corr(lab), 3)); p("lab csv", lab)
        p("mean of 80", sum(v["2022":] for v in res.values()) / 80); p("2x costs", ch(pk, strict=st, slip=2.)); p("1 day late", ch(pk, strict=st, delay=1)); p("volume over 10m", ch(pk, strict=st, minq=1e7))
        p("without best year", r[r.index.year != (y := r.groupby(r.index.year).sum()).idxmax()])
        parts = [run(*g[:3], hedge_=g[3], strict=st, detail=True) for g in pk]; pc = pd.concat([q[2].loc[str(2022 + i)] for i, q in enumerate(parts)]).sum(); pc = pc[pc != 0].sort_values(ascending=False)
        print("coins", len(pc), "won", (pc > 0).sum(), pc.head(5).round(3).to_dict(), "t by coin", round(pc.mean() / pc.std() * len(pc) ** .5, 2)); p("without best 5 coins", ch(pk, strict=st, keep=[k for k in S if k not in pc.index[:5]]))
        rng = np.random.default_rng(7); z = []
        for i in range(100):
            sh = int(rng.integers(60, 400)) * (1 if rng.random() < .5 else -1); s2 = S.copy(); s2.index = s2.index + sh
            z.append(stats(ch(pk, strict=st, S=s2))["sharpe"])
        z = np.array(z, float); print("shifted: mean", z.mean().round(2), "95th", np.percentile(z, 95).round(2), "share at or above real", (z >= stats(r)["sharpe"]).mean())
