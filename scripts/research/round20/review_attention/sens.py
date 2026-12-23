"""IDX attention against none for nine ways to smooth thin page counts (views added c, least views a day)."""
from joint import *
import i1
Vn, Vo = (views([AT / f"wiki_idx_{l}{o}.parquet" for l in ("id", "en")]).fillna(0) for o in ("", "_old"))
def M(v, c, lv):
    s3, m28 = v.rolling(3).sum(), v.rolling(28).mean(); live = m28 >= lv; X = {"a3": np.log((s3 + 3 * c) / (sum(s3.shift(7 * k) for k in range(1, 9)) / 8 + 3 * c)), "a28": np.log((m28 + c) / (v.rolling(84).mean().shift(28) + c)), "yoy28": np.log((m28 + c) / (m28.shift(364) + c))}
    return {k: x.where(live).reindex(i1.D).reindex(columns=i1.N) for k, x in X.items()}
def go(X, sl, nz=None):
    u = i1.liq & X["a3"].notna()
    if nz is not None: return i1.grid({"none": u.astype(float)}, rnd=nz)[sl]
    R = {k: x.where(u).rank(axis=1, pct=True) for k, x in X.items()}; R["mix"] = (R["a3"] + R["a28"] + R["yoy28"].fillna(.5)) / 3; return i1.grid(R)[sl]
S1, S0 = slice("2016-07", None), slice("2008-07", "2013-08"); f = lambda G: round(float(G.apply(lambda v: st(v)["sr"]).mean()), 2); L = {m: rd(f"luck_{m}_x").real for m in ("coin", "us")}; o = lambda x: (x.dropna(), {y: x.dropna() for y in range(2019, 2027)}); out = {}
for lv in (1, 3, 10):
    Z = [[go(M(Vn, 1, lv), S1, z), go(M(Vo, 1, lv), S0, z)] for z in (pd.DataFrame(np.random.default_rng(s).random(i1.c.shape), i1.D, i1.N) for s in range(4))]; q = np.mean([st(chain(a, 2019, pre=b)[0]["2019-04":], 261)["cagr"] for a, b in Z])
    print(f"least {lv} views a day: none chain {q:.1f}% family {np.mean([f(a) for a, b in Z]):.2f} / 2008-13 {np.mean([f(b) for a, b in Z]):.2f}", flush=True)
    for c in (1, 3, 8):
        G, Go = go(M(Vn, c, lv), S1), go(M(Vo, c, lv), S0); x = chain(G, 2019, pre=Go)[0]; out[f"c{c} lv{lv}"] = x; s = st(x["2019-04":], 261); j = join({"idx": o(x), "coin": o(L["coin"]["2022":]), "us": o(L["us"])}, vol_own=False)[0]; t = st(j, 261); print(f"   add {c}: chain {s['cagr']:.1f}% sr {s['sr']:.2f} family {f(G)} / {f(Go)} | joined {t['cagr']:.1f}% sr {t['sr']:.2f} dd {t['dd']:.1f}", flush=True)
pd.DataFrame(out).to_parquet(ME / "data/idx_sens.parquet")
