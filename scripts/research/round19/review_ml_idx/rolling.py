"""The yearly choice of shape on my own scores: 2 blends x 72 shapes a net set, marks from earlier years only (from 2010), then traded order by order."""
import sys, itertools
from sim import *
h = np.cumsum(trd, 0) >= 253
sty = {"week2": (2, 5, False), "week4": (4, 5, False), "month2.5": (2.5, 21, False), "trail": (0, 1, True)}; gt = {"always": (False, False), "br40": (True, False), "bearout": (False, True)}
SH = {f"{n}|{y}|{g}": (n, int(k * n), e, tr, *gg) for n, (y, (k, e, tr)), (g, gg) in itertools.product((3, 5, 8, 10, 15, 20), sty.items(), gt.items())}
def scores(tag):
    tags = {"all": "abcde", "fin": "pqrsu"}.get(tag, tag); o = {}
    for nm, w in (("sm", .75), ("net", 1)): o[nm] = np.where(h, np.nanmean([load(t, w)[0] for t in tags], 0), np.nan)
    return o, load("a")[1]
def kw(v): return dict(zip(("n", "keep", "every", "trail", "use_gate", "bearout"), v))
def pick(R, y, Y, how):
    q = R[y < Y]; m = q.mean() / q.std() * 242 ** .5 if how == "sharpe" else np.log1p(q).mean() * 242; K = pd.DataFrame([c.split("|") for c in R], index=R.columns); return sum(m.groupby(K[i]).transform("median") for i in range(4)).idxmax()
if __name__ == "__main__":
    tag = sys.argv[1]
    if tag == "lab": from cross import lab; g = load("a")[1]; S = {"sm": lab(), "net": lab(w=1)}
    else: S, g = scores(tag)
    R = pd.DataFrame({f"{b}|{c}": sim(S[b], g, start="2010-01-01", **kw(v)) for b in S for c, v in SH.items()}); R.astype("float32").to_parquet(ME / f"data/grid_{tag}.parquet"); y = R.index.year
    gg = R[y >= 2011]; c = 100 * ((1 + gg).prod() ** (242 / len(gg)) - 1); print(tag, "all books, a year, 5/50/95%", c.quantile([.05, .5, .95]).round(1).tolist())
    for how, lab in (("sharpe", "WIN"), ("growth", "MOON")):
        pk = {Y: pick(R, y, Y, how) for Y in range(2011, 2027)}; r = pd.concat([R.loc[y == Y, pk[Y]] for Y in pk]); sw = [Y for Y in list(pk)[1:] if pk[Y] != pk[Y - 1]]
        for Y in sw: r.loc[r.index[r.index.year == Y][0]] -= .015
        print(tag, lab, "slices ", stat(r)); r.rename("ret").rename_axis("date").to_csv(ME / f"data/roll_{lab}_{tag}.csv")
        b0 = pd.Series([v.split("|")[0] for v in pk.values()]).mode()[0]; plan = {Y: SH[pk[Y].split("|", 1)[1]] for Y in pk}; plan[2010] = plan[2011]
        SS = np.vstack([S[pk.get(Y, pk[2011]).split("|")[0]][days.year == Y] for Y in sorted(set(days.year))])
        for l, k in (("traded ", {}), ("2x cost", dict(cost=2.))):
            r = sim(SS, g, plan=plan, **k); print(tag, lab, l, stat(r))
            if not k: r.rename("ret").rename_axis("date").to_csv(ME / f"data/plan_{lab}_{tag}.csv")
        print("   picks", " ".join(f"{Y % 100}={v}" for Y, v in pk.items()), flush=True)
