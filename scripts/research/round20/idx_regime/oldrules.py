"""The house IDX rules (every signal of the YAML strategies, round 19 rescue_stocks/data/idx_sig.parquet): what does a trade earn when each switch is on and off?
Same trade for all: buy the next open (one tick, 0.15%), first stop 3 ATR, trail 3 ATR under the 22-session high close, at most 60 sessions, sell next open (one tick, 0.25%)."""
import sys; sys.path.insert(0, "."); from sprint import *
import rot; rot.SETS["all"] = SETS["all"]; mkd = rot.dials
g = pd.read_parquet(R19 / "rescue_stocks/data/idx_sig.parquet"); cols = {c: i for i, c in enumerate(F["cols"])}; g["j"] = g.sym.map(cols); g["t"] = idx.get_indexer(pd.to_datetime(g.day)); g = g[g.j.notna() & (g.t > 300) & (g.t < len(idx) - 3)].copy(); g["j"] = g.j.astype(int); g = g.drop_duplicates(["j", "t", "rule"])
u = g.drop_duplicates(["j", "t"])[["j", "t"]]; O, H_, L_, tk, A = P["O"], P["H"], P["L"], P["tick"], F["a14"]; TR = F["h22"] - 3 * F["a22"]; res = {}
for j, t in u.itertuples(index=False):
    e = t + 1; o = O[e, j]
    if not np.isfinite(o) or P["ara"][e, j] or not np.isfinite(A[t, j]) or A[t, j] <= 0: continue
    stop = o - 3 * A[t, j]; end = min(e + 60, len(idx) - 2); x = None
    for s in range(e, end):
        if np.isfinite(L_[s, j]) and L_[s, j] <= stop and not P["nosell"][s, j] and s > e: x = min(stop, O[s, j] if np.isfinite(O[s, j]) else stop); break
        if C[s, j] < TR[s, j]:
            q = s + 1
            while q < end and (not np.isfinite(O[q, j]) or P["nosell"][q, j]): q += 1
            x = O[q, j] if np.isfinite(O[q, j]) else C[q, j]; break
    if x is None: x = C[end, j]
    n = x * (1 - tk[min(s, len(idx) - 1), j]) * (1 - .0025) / (o * (1 + tk[e, j]) * 1.0015) - 1; res[(j, t)] = (n, n / (3 * A[t, j] / o))
g[["ret", "R"]] = [res.get((j, t), (np.nan, np.nan)) for j, t in zip(g.j, g.t)]; g = g.dropna(subset=["R"]); g["R"] = g.R.clip(-3, 20); g["date"] = idx[g.t]; g = g[g.date >= "2008"]; g.drop(columns=["sym", "day"]).to_parquet(MYD / "oldrules.parquet")
W = mkd(FF, RK); SW = {"200-day": X200, "breadth>40%": B4, "breadth>50%": FF.br50 > .5, "smooth breadth>50%": FF.br50.ewm(span=10).mean() > .5, "dial local 6/4": W["local|h6/4"] > .5, "dial br+y 6/4": W["br+y|h6/4"] > .5, "dial br+y+i 6/4": W["br+y+i|h6/4"] > .5, "dial mix5 6/4": W["mix5|h6/4"] > .5}
early = g.date < "2017"
def day_t(x): d = x.groupby("date").R.mean(); m = d.groupby(d.index.to_period("M")).mean(); return m.mean() / m.std() * len(m) ** .5
print("signals", len(g), "rules", g.rule.nunique(), "days", g.date.nunique(), "| all: mean R", round(g.R.mean(), 3), "win", round((g.R > 0).mean(), 2))
for k, s in SW.items():
    on = s.reindex(idx).fillna(False).to_numpy()[g.t]; a, z = g[on], g[~on]; dm = lambda x: x.groupby("date").R.mean().mean()
    print(f"{k:20s} on {on.mean():.2f} | R a trade on {a.R.mean():+.3f} off {z.R.mean():+.3f} | per entry day on {dm(a):+.3f} off {dm(z):+.3f} | early on {a.R[a.date < '2017'].mean():+.3f} off {z.R[z.date < '2017'].mean():+.3f}, late on {a.R[a.date >= '2017'].mean():+.3f} off {z.R[z.date >= '2017'].mean():+.3f} | win {(a.R > 0).mean():.2f}/{(z.R > 0).mean():.2f} | month t {day_t(a):.1f}/{day_t(z):.1f}")
q = np.ceil(rank(RK[SETS["local"]].mean(axis=1)).reindex(idx) * 5).to_numpy()[g.t]; print("by fifth of the local score", g.groupby(q).R.agg(["mean", "size"]).round(3).T.to_string())
r = g[g.rule.map(g.rule.value_counts()) > 300]; on = SW["dial local 6/4"].reindex(idx).fillna(False).to_numpy()[r.t]; T = r.assign(on=on).groupby(["rule", "on"]).R.agg(["mean", "size"]).unstack().round(2); T.columns = ["off", "on", "n_off", "n_on"]; print("rules", len(T), "better when on:", int((T.on > T.off).sum()), "off mean below zero:", int((T.off < 0).sum()), "on above zero:", int((T.on > 0).sum())); print(T.sort_values("n_on", ascending=False).head(12).to_string())
