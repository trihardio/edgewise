"""Luck, late fills, what carries it, the two markets together, and the returns files."""
from cn_chain import *
from west3 import mix
from chain import fam
import sys
def fast(P, r, cost):
    """Arrays for quick repeats of the whole yearly choice."""
    ks = list(P); ix, cols = P[ks[0]][0].index, list(P[ks[0]][0].columns); W = np.stack([P[k][0][cols].to_numpy(np.float32) for k in ks]); return ks, W, ix, r.reindex(ix)[cols].fillna(0).to_numpy(np.float32), cost[0].reindex(ix)[cols].to_numpy(np.float32), cost[1].reindex(ix)[cols].to_numpy(np.float32)
def pnl(h, R, c, hc, k): d = np.abs(np.diff(h, axis=0, prepend=h[:1])); return (h * R - k * d * c - k * np.abs(h) * hc).sum(axis=1)
def late(a, n): o = np.zeros_like(a); o[n:] = a[:-n]; return o
def srs(y): return float(y.mean() / y.std() * ANN) if len(y) > 60 and y.std() > 0 else np.nan
def proc(ks, W, ix, R, c, hc, delay=0, perm=None, first=1995):
    """The whole procedure on delayed or re-dealt weights: scores, yearly choice in each family, family books, mix."""
    yr = ix.year.to_numpy(); G = {}; B = []
    for i, k in enumerate(ks): G.setdefault(fam(k), []).append(i)
    H = [late(W[i][:, perm] if perm is not None else W[i], 2 + delay) for i in range(len(ks))]; Y2 = [pnl(h, R, c, hc, 2.) for h in H]; st = {y: np.searchsorted(yr, y) for y in range(first, 2028)}; cut = {y: ix.searchsorted(pd.Timestamp(y - 1, 12, 28), side="right") for y in range(first, 2028)}
    def sc(h):
        y = pnl(h, R, c, hc, 0.); v = np.maximum(pd.Series(y).rolling(60, min_periods=30).std().to_numpy() * ANN, .01); q = h * np.nan_to_num(np.minimum(.10 / late(v[:, None], 2)[:, 0].clip(.01), 6))[:, None].astype(np.float32); g = np.abs(q).sum(axis=1, keepdims=True); return q * np.minimum(1, 1 / np.maximum(g, 1e-9))
    for g, ii in G.items():
        O = np.zeros_like(R)
        for y in range(first, 2027):
            s = {}
            for i in ii:
                a = Y2[i][:cut[y]]; nz = np.flatnonzero(a)
                if len(nz) > 252 * 4 * .85: s[i] = srs(a[nz[0]:])
            if not s: continue
            for i in [i for i in sorted(s, key=s.get, reverse=True) if s[i] > 0][:max(1, int(np.ceil(len(s) / 3)))]: O[st[y]:st[y + 1]] += H[i][st[y]:st[y + 1]] / max(1, min(sum(v > 0 for v in s.values()), int(np.ceil(len(s) / 3))))
        if np.abs(O).sum() > 0: B.append(sc(O))
    on = sum((pd.Series(np.abs(b).sum(axis=1)).rolling(20, min_periods=1).max().to_numpy() > 0).astype(np.float32) for b in B); M = sum(B) / np.maximum(on, 1)[:, None]; return pd.Series(pnl(sc(M), R, c, hc, 1.), ix)
def show(nm, y): y = live(y); b = y.groupby(y.index.year).sum().idxmax(); print(f"{nm:40s}", {k: float(v) for k, v in stat(y).items()}, "no best year", round(sr(y[y.index.year != b]), 2), "| 10-17", round(sr(y["2010":"2017"]), 2), "18-24", round(sr(y["2018":"2024-03"]), 2), "Apr24+", round(sr(y["2024-04":]), 2), flush=True)
def without(B, g, r, cost):
    b = {a: x for a, x in B.items() if a != g}; on = sum((x.abs().sum(axis=1).rolling(20, min_periods=1).max() > 0).astype(float) for x in b.values()); return scale(sum(b.values()).div(on.replace(0, np.nan), axis=0).fillna(0), r, cost)
def green(y): y = live(y); g = lambda f: 100 * ((1 + y).resample(f).prod() - 1).pipe(lambda q: q[q != 0] > 0).mean(); return f"green days {100 * (y[y != 0] > 0).mean():.0f}%, weeks {g('W'):.0f}%, months {g('ME'):.0f}%, worst day {100 * y.min():.1f}%"
if __name__ == "__main__":
    what = sys.argv[1]; w, B, r, cost = pd.read_pickle(D / "west3.pkl")
    if what == "luck":
        P = pd.read_pickle(D / "pool3.pkl"); P = {k: v for k, v in P.items() if len(sys.argv) < 5 or not any(q in fam(k) for q in ("carry", "front against next", "own both"))}; A = fast(P, r, cost); y = proc(*A); print("fast copy of the procedure", round(sr(y["1995":]), 2), "from 2000", round(sr(y["2000":]), 2)); rng = np.random.default_rng(int(sys.argv[2])); n = int(sys.argv[3])
        for d in (1, 5, 21): print("filled", d, "days later still", round(sr(proc(*A, delay=d)["1995":]), 2), flush=True)
        a = [sr(proc(*A, delay=int(rng.integers(300, 2500)))["2000":]) for _ in range(n)]; print("signals 1 to 10 years late, from 2000:", np.round(np.nanpercentile(a, [5, 50, 95, 100]), 2), flush=True)
        a = [sr(proc(*A, perm=rng.permutation(A[1].shape[2]))["2000":]) for _ in range(n)]; print("signals of the wrong commodity, from 2000:", np.round(np.nanpercentile(a, [5, 50, 95, 100]), 2), flush=True)
    if what == "west":
        y = live(run(w, r, cost, 1)); y2 = run(w, r, cost, 2)[y.index[0]:]; show("West family mix", y); show("  at 2x costs", y2); print("  ", green(y))
        H = (r.notna() / vol(r)).fillna(0) * .01; h = live(run(scale(H.reindex(w.index), r, cost), r, cost, 1))["1995":]; show("  just hold everything", h); print("   correlation with holding", round(float(y.corr(h)), 2))
        c = (w.shift(2) * r.reindex(w.index)[w.columns]).sum(); print("   share of the gross gain by market, %", (100 * c / c.sum()).round(0).sort_values(ascending=False).astype(int).to_dict()); top = c.sort_values().index[::-1][:3]; o = w.copy(); o[top] = 0; show(f"  without the best three {list(top)}", run(o, r, cost, 1))
        for s in ("grain", "energy", "precious", "soft", "meat"): o = w.copy(); o[[q for q in o if SEC[q] != s]] = 0; show("  only " + s, run(o, r, cost, 1))
        lo, sh = w.clip(lower=0), w.clip(upper=0); show("  buys only", run(lo, r, cost, 1)); show("  sells only", run(sh, r, cost, 1))
        for g in B: show("  without family " + g, run(without(B, g, r, cost), r, cost, 1))
    if what == "world":
        z = Z.cn_panel(); out = pd.read_pickle(D / "cn_chain.pkl"); q = out["all", "best third"][0]; c = live(Z.cn_run(q, z, 1)); c2 = Z.cn_run(q, z, 2)[c.index[0]:]; y = live(run(w, r, cost, 1)); show("West", y["2019-06":]); show("China", c); print("  ", green(c)); H = q.copy(); rng = np.random.default_rng(3); a = []
        for i in range(200): n = int(rng.integers(120, 900)); W2 = H.shift(n).fillna(0).where(z["ok"].reindex(q.index)[q.columns], 0); t = Z.cn_run(W2, z, 1).iloc[n + 20:]; a.append(sr(t))
        print("   China signals 120 to 900 days late:", np.round(np.nanpercentile(a, [5, 50, 95, 100]), 2))
        for d in (1, 5, 20): show(f"  China filled {d} days later still", Z.cn_run(q.shift(d).fillna(0), z, 1))
        g = (q.shift(2) * z["r"].reindex(q.index)[q.columns]).sum(); print("   best products", (100 * g / g.sum()).round(0).sort_values(ascending=False).head(6).astype(int).to_dict()); o = q.copy(); o[g.sort_values().index[::-1][:5]] = 0; show("  China without its best five products", Z.cn_run(o, z, 1)); show("  China buys only", Z.cn_run(q.clip(lower=0), z, 1)); show("  China sells only", Z.cn_run(q.clip(upper=0), z, 1))
        j = pd.concat([y, c], axis=1, keys=["w", "c"]); both = j["2019-06":].fillna(0); print("   correlation West and China, daily, weekly", round(float(both.corr().iloc[0, 1]), 2), round(float(both.resample("W").sum().corr().iloc[0, 1]), 2)); wd = pd.concat([y[:"2019-05"], .5 * both.sum(axis=1)]); show("World: half West, half China from June 2019", wd); show("  June 2019 on", both.sum(axis=1) * .5); show("  both at full size (2x at most)", both.sum(axis=1)); print("  ", green(both.sum(axis=1)), yearly(both.sum(axis=1)))
        for nm, s in (("west_mix", y), ("china_picks", c), ("world_half_half", wd)): s.rename("ret").rename_axis("date").to_csv(Path(__file__).parent / f"returns_{nm}.csv")
