"""Hourly high and low markets of Bitcoin against the chance learned from price bars. touch.py"""
from lib import *
from scipy.interpolate import RegularGridInterpolator as RG
T = np.load(D / "data/touch_tab.npz"); lt = lambda a: lg(np.clip(a, .002, .998)); F = {k: RG((np.log(T["N"]), T["X"]), lt(T[k]), bounds_error=False, fill_value=None) for k in ("up", "dn")}
p = grid(pd.read_parquet(D / "data/perp_BTCUSDT.parquet")); C = p.close; m = (p.open + p.high + p.low + p.close) / 4; r = np.log(C).diff(); S = np.sqrt((r ** 2).rolling(60, min_periods=30).mean() * .5 + (r ** 2).rolling(1440, min_periods=600).mean() * .5)
b = lists("KXBTC15M"); b = pd.Series(np.log(b.strike.to_numpy() / m.reindex(b.o).to_numpy()), index=b.o).dropna(); b = b[~b.index.duplicated()].reindex(C.index).ffill(limit=60); A = []
for s, d in (("KXBTCMAXH", 1), ("KXBTCMINH", -1)):
    l = lists(s); q = pd.read_parquet(D / f"data/touch_{s}.parquet"); q = q[q.t.isin(l.index)].drop_duplicates(["t", "ts"]); q["at"] = pd.to_datetime(q.ts, unit="s").astype("datetime64[ns]"); q = q.join(l[["yes", "c", "o", "vol"]].rename(columns={"vol": "V"}), on="t"); q["K"] = q.t.str.split("-").str[-1].astype(float) / 100
    q["H"] = (q.o + pd.Timedelta(minutes=5)).dt.floor("h") + pd.Timedelta(hours=1); q["n"] = ((q.H - q["at"]).dt.total_seconds() / 60).round(); q = q[(q.n >= 1) & (q.n <= 59)]; q["S"] = C.reindex(q["at"]).to_numpy() * np.exp(b.reindex(q["at"]).to_numpy()); q["sg"] = S.reindex(q["at"]).to_numpy(); q["x"] = d * np.log(q.K / q.S) / (q.sg * q.n ** .5); q["d"] = d
    q = q.sort_values(["t", "ts"]); g = q.groupby("t"); same = g.ts.shift(-1) == q.ts + 60; q["bid1"], q["ask1"] = g.bid.shift(-1).where(same), g.ask.shift(-1).where(same); q["dd"] = q.S * d; A.append(q)
j = pd.concat(A, ignore_index=True); j = j[j.c < "2026-12-24"]; print("markets", j.t.nunique(), "rows", len(j), j.c.min(), j.c.max()); j = j[(j.x > 0) & (j.x < 6)].dropna(subset=["x"]); j["P"] = np.nan
for d, k in ((1, "up"), (-1, "dn")): i = j.d == d; j.loc[i, "P"] = 1 / (1 + np.exp(-F[k](np.c_[np.log(j.n[i]), j.x[i].clip(upper=4)])))
j = j[(j.ask < 1) | (j.bid > 0)].copy(); j["mid"] = (j.bid + j.ask) / 2; j["sp"] = j.ask - j.bid; j["k"] = 60 - j.n; j["coin"] = np.where(j.d > 0, "high", "low"); two = j[(j.bid > 0) & (j.ask < 1)]
print("two-sided rows", len(two), "spread", round(100 * two.sp.mean(), 1), "loss quote", round(loss(two.mid, two.yes).mean(), 4), "bars", round(loss(two.P, two.yes).mean(), 4)); j.to_parquet(D / f"data/touch_panel.parquet")
z = two.assign(b=pd.cut(two.mid, [0, .05, .1, .2, .35, .5, .65, .8, .9, .95, 1])); print(z.groupby("b", observed=True).agg(n=("yes", "size"), mk=("t", "nunique"), mid=("mid", "mean"), P=("P", "mean"), yes=("yes", "mean"), sp=("sp", "mean")).round(3).to_string())
for ed in (.02, .05, .1): line(f"bars alone, edge {ed}", bets(j, ed, p="P"), "coin")
line("bars alone, edge 0.05 a minute later", bets(j, .05, p="P", late=True))
ye, no = j.yes - j.ask - fee(j.ask), j.bid - j.yes - fee(j.bid)
for k in (5, 20, 40): 
    for n, x, ok in (("YES", ye, j.ask < .99), ("NO", no, j.bid > .01)): h = j[(j.k == k) & ok]; line(f"blind {n} at minute {k}", h.assign(pl=x[h.index], cost=0.))
