"""Is the open real? Gap at the open after a shock, the day that follows, and the same with the first hour's worst price as the fill."""
from ln import *
import glob
p = load("2006-01-01", ("O", "Cf", "H", "L", "U", "v20", "tick", "tr")); idx, pos, U, tk = p["idx"], p["pos"], p["U"], p["tick"]; T = len(idx); O, C, H, L_ = p["O"], p["Cf"], p["H"], p["L"]
RES = ME.parents[1]; x = pd.concat([pd.read_parquet(f, columns=["date", "code", "open", "prev"]) for f in sorted(glob.glob(str(RES / "round18/idx_new/cache/ss_2*.parquet")))] + [pd.read_parquet(ME.parents[3] / "data/cache/brief/idx_official.parquet", columns=["date", "code", "open", "prev"])]); x["date"] = pd.to_datetime(x.date); print("share of official opens present by year", (x.open > 0).groupby(x.date.dt.year).mean().round(2).to_dict())
gap = np.vstack([np.full((1, C.shape[1]), np.nan), O[1:] / C[:-1] - 1]); liq = U & (p["v20"] > 1e10); same = (np.abs(gap) < 1e-5); print("liquid names: open equals the last close, by year", pd.Series(np.nanmean(np.where(liq, same, np.nan), 1), idx).groupby(idx.year).mean().round(2).to_dict())
print("open = day's high or low", pd.Series(np.nanmean(np.where(liq, (O >= H * .9999) | (O <= L_ * 1.0001), np.nan), 1), idx).groupby(idx.year).mean().round(2).to_dict())
def drv(t):
    d = pd.read_parquet(D / "world" / (t.replace("=", "_") + ".parquet")).set_index("date").adj; d.index = d.index.astype("datetime64[ns]"); return d[d > 0]
exec((ME / "b6_shock.py").read_text().split("\n")[6])                                                                      # P, the same baskets
rows = []
for nm, (ds, fs) in P.items():
    z = 0
    for t in ds: s = np.log(drv(t)); q = s.reindex(s.index.union(idx)).ffill(limit=7).reindex(idx).diff(); z = z + (q / q.rolling(120, min_periods=60).std().shift(1)).fillna(0).to_numpy()
    z = z / len(ds) ** .5
    for t in np.where(z > 2.2)[0]:
        if t > T - 12: continue
        for c in fs.split():
            j = pos.get(c)
            if j is None or not U[t, j] or not tk[t, j] < .006 or not np.isfinite(O[t + 1, j]): continue
            m = lambda a, b: np.nanmean(np.where(U[t], a / b - 1, np.nan)); rows.append((nm, idx[t].year, gap[t + 1, j], C[t + 1, j] / O[t + 1, j] - 1, H[t + 1, j] / O[t + 1, j] - 1, C[t + 1, j] / C[t, j] - 1 - m(C[t + 1], C[t]), C[t + 5, j] / C[t + 1, j] - 1 - m(C[t + 5], C[t + 1]), C[t + 10, j] / C[t + 1, j] - 1 - m(C[t + 10], C[t + 1]), O[t + 1, j] == H[t + 1, j]))
R = pd.DataFrame(rows, columns="k y gap day hi first c1_5 c1_10 ophigh".split()); R["era"] = pd.cut(R.y, [2005, 2010, 2015, 2019, 2022, 2026]); a = R[R.k != "oil"]; print((100 * a.groupby("era")[["gap", "day", "first", "c1_5", "c1_10"]].mean()).round(2).assign(n=a.groupby("era").size()).to_string()); print((100 * R.groupby("k")[["gap", "day", "first", "c1_5", "c1_10"]].mean()).round(2).to_string()); print("zero gap share", (a.gap.abs() < 1e-5).groupby(a.era).mean().round(2).to_dict(), "day move when gap is zero / not", (100 * a.groupby(a.gap.abs() < 1e-5).day.mean()).round(2).to_dict())
