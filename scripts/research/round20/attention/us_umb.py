"""US: DNS traffic to the company's own domains (Cisco Umbrella, weeks Monday-Sunday, used from the Wednesday after) as a sales thermometer."""
from us_lib import *
r = oo(); u0 = universe(); a = pd.read_parquet(ME / "data/umb_us.parquet"); mp = pd.read_csv(ME / "data/umb_us_map.csv"); a = a.merge(mp[["id", "b"]], on="b"); pos = {int(j): k for k, j in enumerate(cols.j)}; a["k"] = a.id.map(pos); a["s"] /= a.nd.clip(lower=1)
wk = pd.date_range("2017-01-16", days[-1], freq="W-MON"); grid = lambda v, f: a.pivot_table(index="d", columns="k", values=v, aggfunc=f).reindex(index=wk, columns=range(N)); S, Q = np.log(grid("s", "sum").fillna(0) + .5), grid("mr", "min")
seen = grid("nd", "max").fillna(0) >= 3; cnt = seen.sum(axis=1); print("listed names by year", cnt.groupby(cnt.index.year).median().astype(int).to_dict()); S = S.where(cnt > 100, axis=0); ok52 = seen.rolling(60, min_periods=60).mean() > .9; ok13 = seen.rolling(26).mean() > .9
m = lambda n, s=0: S.shift(s).rolling(n, min_periods=max(2, n // 2)).mean(); X = {"yoy4": (m(4) - m(4, 52)).where(ok52), "yoy13": (m(13) - m(13, 52)).where(ok52), "g4_13": (m(4) - m(13, 4)).where(ok13), "g13_26": (m(13) - m(26, 13)).where(ok52), "acc": ((m(13) - m(13, 52)) - (m(13, 13) - m(13, 65))).where(ok52), "lvl": m(8).where(ok13)}
i = wk.searchsorted(days - pd.Timedelta(days=8), side="right") - 1                     # the week that starts on wk[i] ended wk[i]+6; used from wk[i]+8
R = np.array(ld("R")); lr = np.log1p(np.clip(R, -.95, None)); r21, r126, r252 = roll(lr, 21), roll(lr, 126), roll(lr, 252); mc = np.log(np.where(np.array(ld("MC")) > 0, np.array(ld("MC")), np.nan))
for k, x in X.items():
    y = np.full((T, N), np.nan, "f4"); g = i >= 0; y[g] = x.to_numpy("f4")[i[g]]; u = u0 & np.isfinite(y); u &= u.sum(1, keepdims=True) > 100; np.save(O / f"F_umb_{k}.npy", y)
    if k == "yoy13": print("names", {t: int(u[days.year == t].sum(1).mean()) for t in range(2018, 2027)})
    evaluate("us_dns", k, y, u, r, y0="2018-06-01", half="2022-07-01"); evaluate("us_dns", k + "_res", resid(y, u, [r21, r126, r252, mc]), u, r, y0="2018-06-01", half="2022-07-01")
