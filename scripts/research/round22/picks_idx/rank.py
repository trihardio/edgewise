"""Does a better ranking pick better stocks? 2,000+ ways to choose three stocks a day, chosen each January on all earlier years, against the app's own first three.
   rank.py grid  -> data/grid.npz: mean net result of the three picks of every session, for every version and 5, 10, 20 sessions (NaN = no pick that day)."""
import itertools, time
from base import *
days = pd.DatetimeIndex(np.load(D / "days.npy")); T0 = days.searchsorted(pd.Timestamp("2010-01-01")); T = len(days); N = len(np.load(D / "names.npy")); HS = (5, 10, 20)
def dense(q, col, fill=np.nan, dt="float32"): a = np.full((T - T0, N), fill, dt); k = q.i.to_numpy() >= T0; a[q.i.to_numpy()[k] - T0, q.j.to_numpy()[k]] = q[col].to_numpy()[k]; return a
def pr(a): return pd.DataFrame(a).rank(axis=1, pct=True).to_numpy("float32")
def load():
    u = pd.read_parquet(D / "uni.parquet"); p = pd.read_parquet(D / "picks.parquet"); M = {k: dense(u, k) for k in ("neural", "vote", "calmstr", "r20", "high", "tick", "v20", "atr", "stretch", "f5", "f10", "f20", "f5_2x", "f10_2x", "f20_2x", "rep")}
    M["liq"] = dense(u.assign(o=True), "o", False, bool); u["bad"] = u.ban | u.badrep; M["bad"] = dense(u, "bad", False, bool); M["ban"] = dense(u, "ban", False, bool); M["badrep"] = dense(u, "badrep", False, bool)
    M["pos"] = dense(p, "pos"); M["fired"] = dense(p, "fired", False, bool); M["sc"] = dense(p, "score"); M["grade"] = dense(p, "grade"); M["listed"] = np.isfinite(M["pos"])
    for h in HS: M[f"o{h}"] = dense(p, f"f{h}"); M[f"o{h}_2x"] = dense(p, f"f{h}_2x")                                     # the list also holds stocks under Rp 1 bn a day
    d = p.drop_duplicates("i").set_index("i"); g = u.drop_duplicates("i").set_index("i"); 
    for k in ("breadth", "b5", "regime", "x20"): M[k] = g[k].reindex(range(T0, T)).to_numpy("float32")
    M["n"], M["v"], M["c"], M["m"], M["hi"], M["s"] = pr(np.where(M["liq"], M["neural"], np.nan)), np.nan_to_num(pr(np.where(M["vote"] > 0, M["vote"], np.nan))), M["calmstr"], M["r20"], pr(M["high"]), np.nan_to_num(pr(M["sc"])); return M
SCORE = {"n": dict(n=1), "v": dict(v=1, n=.01), "c": dict(c=1), "s": dict(s=1, n=.01), "n+c": dict(n=.75, c=.25), "n+v": dict(n=1, v=.5), "n+v+c": dict(n=1, v=.5, c=.5), "n+s": dict(n=1, s=.5), "n+v+s": dict(n=1, v=.5, s=.5), "n+v+c+s": dict(n=1, v=.5, c=.5, s=.5),
         "n+m": dict(n=1, m=.5), "n+v+m": dict(n=1, v=.5, m=.5), "n+f": dict(n=1, f=.3), "n+v+f": dict(n=1, v=.5, f=.3), "n+hi": dict(n=1, hi=.5), "n-m": dict(n=1, m=-.3), "all": dict(n=1, v=.5, c=.3, m=.3, hi=.3, s=.3, f=.2)}
POOL = ("list", "fired", "all"); TICK = (1., .02, .01); VETO = (0, 1); VAL = (1e9, 5e9); GATE = ("none", "b30", "b40", "b50", "bull")
VERS = list(itertools.product(SCORE, POOL, TICK, VETO, VAL, GATE))
def score(M, w): s = 0.; [s := s + k * (np.nan_to_num(M[q]) if q != "f" else M["fired"]) for q, k in w.items()]; return np.where(np.isfinite(M["n"]) | (list(w) == ["c"]), s, np.nan)
def gate(M, g): return {"none": np.ones(T - T0, bool), "b30": M["breadth"] >= .3, "b40": M["breadth"] >= .4, "b50": M["breadth"] >= .5, "bull": M["regime"] > 0}[g]
def mask(M, v): _, pool, tk, veto, val, g = v; m = M["liq"] & (np.nan_to_num(M["tick"], nan=9) <= tk) & (np.nan_to_num(M["v20"]) >= val); m &= {"list": M["listed"], "fired": M["fired"], "all": True}[pool]; m &= ~M["bad"] if veto else True; return m & gate(M, g)[:, None]
def top(s, m, k=3):
    x = np.where(m & np.isfinite(s), s, -np.inf); o = np.argpartition(-x, k, axis=1)[:, :k]; v = np.take_along_axis(x, o, 1); a = np.argsort(-v, axis=1, kind="stable"); o = np.take_along_axis(o, a, 1); return np.where(np.isfinite(np.take_along_axis(v, a, 1)), o, -1)
def res(o, f):
    x = np.where(o >= 0, np.take_along_axis(f, np.maximum(o, 0), 1), np.nan); n = np.isfinite(x).sum(1); return np.where(n > 0, np.nansum(x, 1) / np.maximum(n, 1), np.nan).astype("float32")
def oldtop(M, k=3): return top(-M["pos"], M["listed"], k)
if __name__ == "__main__":
    t = time.time(); M = load(); out = np.full((len(VERS), 3, T - T0), np.nan, "float32"); S = {n: score(M, w) for n, w in SCORE.items()}; print("versions", len(VERS), "load", round(time.time() - t), "s", flush=True)
    for n, v in enumerate(VERS):
        o = top(S[v[0]], mask(M, v))
        for a, h in enumerate(HS): out[n, a] = res(o, M[f"f{h}"])
        if n % 500 == 0: print(n, round(time.time() - t), "s", flush=True)
    old = oldtop(M); np.savez(D / "grid.npz", out=out, old=np.stack([res(old, M[f"o{h}"]) for h in HS]), old2=np.stack([res(old, M[f"o{h}_2x"]) for h in HS]), rnd=np.stack([np.nanmean(np.where(M["liq"], M[f"f{h}"], np.nan), 1) for h in HS])); print("done", round(time.time() - t), "s")
