"""IDX: the lab's smoothing (adds 6 views to 3-day sums, 2 to 28-day means; article read 3 times a day or more) in my simulator, against mine; family means with and without attention; trades and names behind the money."""
from joint import *
import i1
fs = lambda old: [AT / f"wiki_idx_{l}{'_old' if old else ''}.parquet" for l in ("id", "en")]
def lab(old):
    v = views(fs(old)).fillna(0); s3, m28 = v.rolling(3).sum(), v.rolling(28).mean(); live = m28 >= 3; M = {"a3": np.log((s3 + 6) / (sum(s3.shift(7 * k) for k in range(1, 9)) / 8 + 6)), "a28": np.log((m28 + 2) / (v.rolling(84).mean().shift(28) + 2)), "yoy28": np.log((m28 + 2) / (m28.shift(364) + 2))}
    return {k: x.where(live).reindex(i1.D).reindex(columns=i1.N) for k, x in M.items()}
def go(X, sl, nz=None):
    ok = X["a3"].notna(); u = i1.liq & ok
    if nz is not None: return i1.grid({"none": u.astype(float)}, rnd=nz)[sl]
    R = {k: x.where(u).rank(axis=1, pct=True) for k, x in X.items()}; R["mix"] = (R["a3"] + R["a28"] + R["yoy28"].fillna(.5)) / 3; return i1.grid(R)[sl]
A, B = lab(False), lab(True); S1, S0 = slice("2016-07", None), slice("2008-07", "2013-08"); G, Go = go(A, S1), go(B, S0); x = chain(G, 2019, pre=Go)[0]; line("IDX, lab smoothing, my simulator", x["2019-04":], 261)
q = []; 
for s in range(6): nz = pd.DataFrame(np.random.default_rng(s).random(i1.c.shape), i1.D, i1.N); g, go_ = go(A, S1, nz), go(B, S0, nz); q.append((st(chain(g, 2019, pre=go_)[0]["2019-04":], 261)["cagr"], float(g.apply(lambda v: st(v)["sr"]).mean()), float(go_.apply(lambda v: st(v)["sr"]).mean())))
q = np.array(q); f = lambda G: round(float(G.apply(lambda v: st(v)["sr"]).mean()), 2); print("same without attention: chain cagr", q[:, 0].round(1), "| family Sharpe attention", f(G), f(Go), "(2016-26, 2008-13) none", q[:, 1].mean().round(2), q[:, 2].mean().round(2)); x.to_frame("ret").to_parquet(ME / "data/idx_labsmooth.parquet")
C = dict(idx=(x, {y: x for y in range(2019, 2027)}), coin=(rd("luck_coin_x").real["2022":].dropna(), {y: rd("luck_coin_x").real.dropna() for y in range(2019, 2027)}), us=(rd("luck_us_x").real.dropna(), {y: rd("luck_us_x").real.dropna() for y in range(2019, 2027)})); line("joined with it", join(C, vol_own=False)[0], 261)
# one plain version, trade list
G0 = i1.att(); ok = G0["a3"].notna() & G0["yoy28"].notna() & G0["a28"].notna(); R = i1.ranked(G0, i1.liq & ok); Go2 = rd("idx_grid_old"); GG = rd("idx_grid"); _, pk = chain(GG, 2019, pre=Go2[GG.columns]); T = []
for y, vs in pk.items():
    for v in vs:
        t, a, th, b, ex, s = v.split(); S = R[a].where(i1.trig[t] & (R[a] > float(th))).fillna(0); S = S.mul(i1.br.astype(float), axis=0) if b == "b1" else S; _, tr, tc = i1.run(S, ex, int(s[1:]), trades=True)
        for r, (j, e, o) in zip(tr, tc):
            if i1.D[e].year == y: T.append((y, i1.N[j], i1.D[e], r / int(s[1:]) / 5))
T = pd.DataFrame(T, columns="y n d r".split()); n = T.groupby("n").r.sum().sort_values(ascending=False); print("trades", len(T), "names", len(n), "entry days", T.d.nunique(), "win", round((T.r > 0).mean(), 2), "sum of contributions %", round(T.r.sum() * 100), "top 10 names %", (n.head(10) * 100).round(0).to_dict()); src = np.load(RS / "round19/review_idx52w/data/panel.npz")["src"][i1.a:][:, i1.J]; print("entries by source of the open (0 Yahoo before 2020, 1 exchange, 2 Yahoo ratio, 3 none: average price)", pd.Series([src[i1.D.get_loc(d), i1.N.get_loc(k)] for d, k in zip(T.d, T.n)]).value_counts().to_dict())
