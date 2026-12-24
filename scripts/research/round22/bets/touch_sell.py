"""Offer YES (sell the touch) in the hourly high and low markets, resting one minute above fair, three coins. Post hoc: the side was seen in touch_make.txt."""
from maker import *
from scipy.interpolate import RegularGridInterpolator as RG
T = np.load(D / "data/touch_tab.npz"); lt = lambda a: lg(np.clip(a, .002, .998)); F = {k: RG((np.log(T["N"]), T["X"]), lt(T[k]), bounds_error=False, fill_value=None) for k in ("up", "dn")}
def panel(c, per):
    p = grid(pd.read_parquet(D / f"data/perp_{c}USDT.parquet")); C = p.close; m = (p.open + p.high + p.low + p.close) / 4; r = np.log(C).diff(); S = np.sqrt((r ** 2).rolling(60, min_periods=30).mean() * .5 + (r ** 2).rolling(1440, min_periods=600).mean() * .5)
    b = lists(f"KX{c}15M"); b = pd.Series(np.log(b.strike.to_numpy() / m.reindex(b.o).to_numpy()), index=b.o).dropna(); b = b[~b.index.duplicated()].reindex(C.index).ffill(limit=60); A = []
    for s, d in ((f"KX{c}MAXH", 1), (f"KX{c}MINH", -1)):
        l = lists(s); q = pd.read_parquet(D / f"data/touch_{s}.parquet"); q = q[q.t.isin(l.index)].drop_duplicates(["t", "ts"]).sort_values(["t", "ts"]); at = pd.to_datetime(q.ts, unit="s").astype("datetime64[ns]"); q = q.join(l[["yes", "c", "o"]], on="t"); q["K"] = q.t.str.split("-").str[-1].astype(float) / per
        H = (q.o + pd.Timedelta(minutes=5)).dt.floor("h") + pd.Timedelta(hours=1); q["n"] = ((H - at).dt.total_seconds() / 60).round(); g = q.groupby("t"); same = g.ts.shift(-1) == q.ts + 60
        for x in ("lo", "hi", "vol"): q[x + "1"] = g[x].shift(-1).where(same)
        q["S"] = C.reindex(at).to_numpy() * np.exp(b.reindex(at).to_numpy()); q["x"] = d * np.log(q.K / q.S) / (S.reindex(at).to_numpy() * q.n ** .5); q = q[(q.n >= 2) & (q.n <= 59) & (q.x > 0) & (q.x < 6)].copy(); q["P"] = 1 / (1 + np.exp(-F["up" if d > 0 else "dn"](np.c_[np.log(q.n), q.x.clip(upper=4)]))); q["coin"] = c + (" high" if d > 0 else " low"); A.append(q)
    return pd.concat(A)
if __name__ == "__main__":
    j = pd.concat([panel("BTC", 100), panel("ETH", 100), panel("SOL", 100)], ignore_index=True); j = j[(j.c < "2026-12-24") & ((j.ask < 1) | (j.bid > 0))]; j["mid"] = (j.bid + j.ask) / 2; j["fair"] = j[["P", "mid"]].max(axis=1); j["part"] = np.where(j.c < "2026-12-20", "15-19", "20-23"); j["g"] = j.coin.str[:3]; print("check strikes against price:", j.groupby("coin").x.median().round(2).to_dict())
    for f in ("P", "mid", "fair"):
        for m in (.02, .05, .08, .12):
            b = rest(j, f, m); b = b[b.side < 0]; line(f"sell at {f} + {m}", b[b.g == "BTC"], "part"); line("     ether and sol", b[b.g != "BTC"], "part")
    b = rest(j, "fair", .05); b = b[(b.side < 0) & (b.g == "BTC")]; print("price sold:", b.groupby(pd.cut(1 - b.cost, [0, .1, .2, .35, .5, .7, 1])).pl.agg(["mean", "size"]).round(3).T.to_string()); b["take"] = np.minimum(.1 * b.vol1, 200); print("a day: fills", round(len(b) / 9), "contracts at 10% of the minute", round(b["take"].sum() / 9), "money at risk", round((b["take"] * b.cost).sum() / 9), "profit by day", (b.pl * b["take"]).groupby(b.c.dt.date).sum().round(0).tolist())
