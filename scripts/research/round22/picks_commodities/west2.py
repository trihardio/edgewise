"""West, other angles: gold on real yields and the dollar, producer currencies, linked pairs, front funds against 12-month funds."""
from combo import *
from funds import funds
XR = RS / "round20/macro_new/data/bis_xru.parquet"; FD = RS.parents[1] / "data/cache/learn/fundamentals"
def z(x, n=750): return (x / x.abs().rolling(n, min_periods=min(200, n * 3 // 5)).mean().shift(1)).clip(-2, 2)
def one(P, fam, nm, f, r, cost):
    """A forecast table to weights, log and line."""
    f = f.reindex(columns=[c for c in f if c in r]); W = size(f, r[f.columns])["1986":].reindex(columns=C).fillna(0); y, y2 = run(W, r, cost, 1), run(W, r, cost, 2); line(nm, y, y2, W); y = live(y); log(fam, nm, y, y2[y.index[0]:]); P[f"{fam}|{nm}"] = (W.astype("float32"), run(W, r, cost, 1), y2)
if __name__ == "__main__":
    m, px, r, k, s = panel(); cost = costs(m, px.index, C); ix = px.index; P = {}; fr, _ = funds(); g = r["GOLD"]
    rd = lambda n: pd.read_csv(FD / f"fred-{n}.csv", index_col=0, parse_dates=True, na_values=".").iloc[:, 0].dropna()
    ry = onto(rd("DFII10"), ix, 5).shift(1); us = fr["UUP"].reindex(ix); dy = ry.diff()
    print("== gold")
    for n in (5, 21, 63): one(P, "gold", f"real yield falls {n}", z(-(ry - ry.shift(n))).to_frame("GOLD"), r, cost); one(P, "gold", f"dollar falls {n}", z(-us.rolling(n).sum()).to_frame("GOLD"), r, cost)
    X = pd.concat([dy, us], axis=1).set_axis(["y", "d"], axis=1); w = 250; b = {}
    c = X.rolling(w, min_periods=150).cov(); gy, gd = g.rolling(w, min_periods=150).cov(X.y), g.rolling(w, min_periods=150).cov(X.d); vy, vd = X.y.rolling(w, min_periods=150).var(), X.d.rolling(w, min_periods=150).var(); cyd = X.y.rolling(w, min_periods=150).cov(X.d); det = vy * vd - cyd ** 2
    by, bd = (gy * vd - gd * cyd) / det, (gd * vy - gy * cyd) / det; res = g - (by.shift(1) * X.y + bd.shift(1) * X.d)
    for n in (5, 21, 63, 126, 252): f = z(res.rolling(n, min_periods=max(4, n * 4 // 5)).sum()); one(P, "gold", f"own part keeps going {n}", f.to_frame("GOLD"), r, cost); one(P, "gold", f"own part comes back {n}", (-f).to_frame("GOLD"), r, cost)
    print("== producer currencies"); x = pd.read_parquet(XR); print("currencies", list(x.columns)[:40], x.index[-1]); lx = np.log(x.reindex(ix.union(x.index)).ffill(limit=5).reindex(ix)); avg = lx.diff().mean(axis=1)
    MP = {"COPPER": ["CL", "AU", "PE"], "PLAT": ["ZA"], "PALLAD": ["ZA"], "GOLD": ["ZA", "AU"], "CRUDE_W": ["CA", "NO", "CO", "RU"], "HEATOIL": ["CA", "NO", "CO", "RU"], "GASOILINE": ["CA", "NO", "CO", "RU"], "COFFEE": ["BR", "CO"], "SUGAR11": ["BR"], "SOYBEAN": ["BR"], "SOYMEAL": ["BR"], "SOYOIL": ["BR", "MY"], "CORN": ["BR"]}
    for n in (5, 21, 63, 126):
        f = {}
        for a, cc in MP.items():
            q = [e for e in cc if e in x]
            if q: f[a] = z(-(lx[q].diff().sub(avg, axis=0)).mean(axis=1).rolling(n, min_periods=n * 3 // 4).sum())
        one(P, "currencies", f"producer currency up {n}", pd.DataFrame(f), r, cost); one(P, "currencies", f"ranked {n}", rank(pd.DataFrame(f), 5), r, cost)
    print("== linked pairs"); V = vol(r); L = [("GASOILINE", "CRUDE_W"), ("HEATOIL", "CRUDE_W"), ("SOYMEAL", "SOYBEAN"), ("SOYOIL", "SOYBEAN"), ("WHEAT", "REDWHEAT"), ("WHEAT", "CORN"), ("GOLD", "SILVER"), ("PLAT", "GOLD"), ("PALLAD", "PLAT"), ("LEANHOG", "LIVECOW"), ("FEEDCOW", "LIVECOW"), ("SOYBEAN", "CORN"), ("COPPER", "GOLD"), ("COFFEE", "COCOA")]
    cs = r.fillna(0).cumsum().where(px.notna()); k21 = k.rolling(21, min_periods=5).mean()
    for nm in ("keeps going 63", "keeps going 252", "comes back 21", "comes back 63", "comes back 252", "comes back 750", "carry gap", "carry gap less own year"):
        W = pd.DataFrame(0., ix, C)
        for a, b_ in L:
            q = cs[a] / V[a].rolling(250).mean() - cs[b_] / V[b_].rolling(250).mean(); n = int(nm.split()[-1]) if nm[-1].isdigit() else 0; gap = k21[a] - k21[b_]
            f = z(q - q.shift(n)) * (1 if "keeps" in nm else -1) if n else z(gap if nm == "carry gap" else gap - gap.rolling(252, min_periods=150).mean())
            W[a] += (f / V[a]).fillna(0); W[b_] -= (f / V[b_]).fillna(0)
        W = (W * .03).rolling(10, min_periods=1).mean()["1986":]; y, y2 = run(W, r, cost, 1), run(W, r, cost, 2); line(nm, y, y2, W); P[f"pairs|{nm}"] = (W.astype("float32"), y, y2); y = live(y); log("pairs", nm, y, y2[y.index[0]:])
    pd.to_pickle(P, D / "pool2.pkl")
    print("== front fund against 12-month fund, 0.05% a side a leg, borrow 1% (gas 3%)")
    for a, b_, kk, bor in (("USO", "USL", "CRUDE_W", .01), ("UNG", "UNL", "GAS_US", .03)):
        A, B = fr[a], fr[b_].reindex(fr.index); d = pd.concat([A, B], axis=1).dropna(); beta = (d[a].rolling(120).cov(d[b_]) / d[a].rolling(120).var()).shift(1); sp = d[b_] - beta * d[a]; kc = k21[kk].reindex(d.index).ffill(limit=5)
        for nm, sg in (("always short the front", pd.Series(1., d.index)), ("short front in contango, long in backwardation", -np.sign(kc)), ("short front in contango only", (kc < 0).astype(float)), ("trend of the pair 63", np.sign(sp.rolling(63).sum())), ("trend of the pair 252", np.sign(sp.rolling(252).sum()))):
            h = sg.rolling(10, min_periods=1).mean().shift(2).fillna(0); c1 = h.diff().abs() * .0005 * (1 + beta) + h.abs() * bor / 252; y = (h * sp - c1).dropna(); y2 = (h * sp - 2 * c1).dropna(); line(f"{a}/{b_} {nm}", y, y2); y = live(y); log("fund pairs", f"{a}/{b_} {nm}", y, y2[y.index[0]:]); print("    ", stat(y), yearly(y))
