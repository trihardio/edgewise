"""The frozen yearly rotation picks, decided and traded at another hour of the day (perps, funding, dead coins). Then all six hours together."""
import os, sys; os.environ["KIND"] = "perp"
import lab
import pandas as pd, numpy as np
P4 = {k: pd.read_parquet(f"data/p4_{k}.parquet") for k in ("open", "close", "qv", "fund")}
import rot_luck as RL
pk = RL.picks()["sharpe"]
def daily(h):
    """Daily bars that start at hour h."""
    i = P4["open"].index; day = (i - pd.Timedelta(hours=h)).floor("D"); ok = np.asarray(day >= pd.Timestamp("2020-01-02", tz="UTC"))
    g = lambda k: P4[k][ok].groupby(day[ok]).agg({"open": "first", "close": "last", "qv": "sum", "fund": "sum"}[k])  # noqa: E731
    d = {k: g(k).reindex(columns=[x for x in RL.M.cols if "#" not in x]).astype(np.float32) for k in ("open", "close", "qv", "fund")}
    for k in ("qv", "fund"): d[k] = d[k].where(d["close"].notna())
    d["high"], d["low"] = d["close"], d["close"]; return d
def rebuild(d):
    M = RL.M; c = d["close"]; M.P = d; M.idx, M.cols = c.index, c.columns; pc = c.shift(1); M.ret = c / pc - 1; M.med = d["qv"].rolling(30, min_periods=20).median(); M.rank = M.med.rank(axis=1, ascending=False); M.age = c.notna().cumsum()
    M.btc = c["binance:BTCUSDT"]; ex = np.array([x.split(":")[1] in ("BTCUSDT", "ETHUSDT") for x in M.cols]); M.altret = M.ret.where((M.rank.shift(1) <= 50) & ~ex).clip(-.9, 3).mean(axis=1).fillna(0); M.alt = (1 + M.altret).cumprod()
    M.regime.cache_clear() if hasattr(M.regime, "cache_clear") else None; lab.Mkt.regime.cache_clear(); M.side = np.array([5e-4 + (2e-4 if x.split(":")[1] in lab.MAJ else 1e-3) for x in M.cols], np.float32)
    import rot, rot_check as RC
    o = d["open"]; lc = np.log(c); vol = lc.diff().rolling(30, min_periods=20).std(); R = ((o.shift(-1) / o - 1).fillna(c / o - 1).fillna(0) - d["fund"].fillna(0)).to_numpy(np.float32)
    for m in (rot, RC, RL): m.c, m.lc, m.vol, m.RET, m.SIDE, m.OP, m.YR, m.P = c, lc, vol, R, M.side, o.to_numpy(), M.idx.year, d
    rot.MOM.clear(); RC.exact.__defaults__ = (1.0, 1, R)
if __name__ == "__main__":
    xs = {}
    for h in (0, 4, 8, 12, 16, 20):
        rebuild(daily(h)); x, _, g = RL.exact(RL.bookr(pk)); xs[h] = x; RL.line(f"day starts {h:02d}:00 UTC", x); sys.stdout.flush()
    z = pd.DataFrame(xs).fillna(0).mean(axis=1); RL.line("a sixth at each hour (approx.)", z); pd.DataFrame(xs).to_pickle("data/off.pkl")
