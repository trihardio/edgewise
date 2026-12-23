"""Commodity rotation as an account: hold linked Indonesian names only while their commodity complex rises. Control: the same names, chosen on their own trend alone."""
from ln import *
p = load("2005-01-01"); idx, pos, U = p["idx"], p["pos"], p["U"]; T, N = U.shape; W = pd.read_parquet(D / "complex.parquet"); lev = W.cumsum()
import re; src = (ME / "b3_slow.py").read_text(); K = eval("dict(" + src.split("K = dict(")[1].split("\nW = {}")[0].rsplit(")", 1)[0] + ")")
C = pd.DataFrame(p["Cf"]); vol = C.pct_change().clip(-.35, .35).rolling(60, min_periods=40).std().to_numpy(); own = lambda w: ((C / C.shift(w) - 1).to_numpy() / vol / w ** .5).astype("float32")
def zc(w): s = (lev - lev.shift(w)) / w ** .5; return (s / s.rolling(750, min_periods=250).std()).to_numpy()
def link(z): A = np.full((T, N), -np.inf); [A.__setitem__((slice(None), pos[c]), np.fmax(A[:, pos[c]], np.nan_to_num(z[:, i], nan=-np.inf))) for i, k in enumerate(W) for c in K[k][1].split() if c in pos]; return np.where(np.isfinite(A), A, np.nan)
a = int(idx.searchsorted(pd.Timestamp("2007-01-02"))); ex = trails(p, 3., 100); g = p["br"] > .4; res = {}; dayrets = {}
def go(nm, S, exit_=None, gate=None, **k):
    e = ex if exit_ is None else (ex | exit_); r = sim(p, S.astype("float32"), a, T - 1, N=k.pop("N", 8), exit=e, gate=gate, **k); dayrets[nm] = r; print(f"{nm:<34}", *[f"{v:.2f}" for v in met(r)], " ".join(f"{y}:{v}" for y, v in years(r).items()), flush=True)
for w in (20, 60, 120):
    L_ = link(zc(w)); names = np.isfinite(link(np.ones((T, len(W.columns)))))
    for ow in (20, 60):
        o = own(ow); go(f"link{w} own{ow}", np.where(U & (L_ > .5) & (o > 0), o, np.nan)); go(f"link{w} own{ow} gate, out if link<-.5", np.where(U & (L_ > .5) & (o > 0), o, np.nan), exit_=(L_ < -.5), gate=g)
for ow in (20, 60): o = own(ow); go(f"own{ow} only", np.where(U & names & (o > 0), o, np.nan)); go(f"own{ow} only gate", np.where(U & names & (o > 0), o, np.nan), gate=g)
pd.DataFrame(dayrets).to_parquet(D / "b4_rets.parquet"); log("b4_rot", 16, "commodity rotation accounts and own-trend control")
