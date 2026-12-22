"""Fresh read A: the frozen failed-bounce short on Binance spot ALT/BTC pairs, 2017-08 to 2020-08 (no funding exists there)."""
import rally as Q
from common import *
import trades_book as T
from edgewise.ta import indicators as ind
STABLE = {"TUSDBTC", "PAXBTC", "USDCBTC", "USDSBTC", "WBTCBTC", "BUSDBTC", "USDSBBTC", "RENBTCBTC", "DAIBTC", "SUSDBTC"}
fs = [p for p in sorted((DATA / "btcpairs").glob("*.parquet")) if p.stem not in STABLE and p.stem != "BTCUSDT"]
b = pd.read_parquet(DATA / "btcpairs/BTCUSDT.parquet")
idx = pd.date_range("2017-08-17", "2020-08-31 23:00", freq="h", tz="UTC"); g4 = idx[::4]; b = b.reindex(g4).ffill()
raw = {p.stem: pd.read_parquet(p).reindex(g4) for p in fs}
raw = {k: d for k, d in raw.items() if d["close"].notna().sum() > 300}
KEYS = [f"spot:{k[:-3]}USDT" for k in raw]
qd = pd.DataFrame({k: (d["quote_volume"] * b["close"]).groupby(g4.floor("D")).sum(min_count=1) for k, d in zip(KEYS, raw.values())})
med = qd.rolling(30, min_periods=15).median(); age = qd.notna().cumsum()
rank = med.rank(axis=1, ascending=False).where((med >= 2e6) & (age >= 30))
N = len(idx); px = np.full((len(KEYS), N), np.nan, np.float32); end, BARS = [], {}
for j, (k, d) in enumerate(zip(KEYS, raw.values())):
    o, c = d["open"] * b["open"], d["close"] * b["close"]; last = np.flatnonzero(c.notna())[-1]
    p = o.ffill().to_numpy(copy=True); p[last + 1:] = c.iloc[last]; px[j] = np.repeat(p, 4)[:N]; end.append(last * 4 + 3)
    v = c.dropna(); e = ((v.index - idx[0]).total_seconds() // 3600).astype(int).to_numpy() + 4
    rk = rank[k].reindex(idx[np.minimum(e, N - 1)].floor("D") - pd.Timedelta(days=1)).to_numpy(np.float32)
    BARS[k] = dict(e=e, rk=rk, rsi=ind.rsi(v, 14).to_numpy(np.float32), dist={n: (v / ind.ema(v, n) - 1).to_numpy(np.float32) for n in (100, 200, 300)})
days = pd.date_range(idx[0], idx[-1].floor("D"), freq="D")
T.px, T.cf, T.end, T.idx, T.N, T.KEYS, T.KI = px, np.zeros((len(KEYS), N + 1), np.float32), np.array(end), idx, N, KEYS, {k: i for i, k in enumerate(KEYS)}
T.btc, T.days, T.ND = np.repeat(b["open"].to_numpy(), 4)[:N], days, len(days); Q.N, Q.BARS = N, BARS
if __name__ == "__main__":
    print("pairs", len(KEYS), "ranked coins by year", rank.notna().sum(axis=1).groupby(rank.index.year).median().to_dict())
    f = lambda r, a="2018-01": {k: v if isinstance(v, str) else round(float(v), 2) for k, v in T.stat(r * .5, a).items()}
    m = Q.signals(60, 200, 40); r, ex = Q.book(m, 336, detail=True)
    print("FROZEN 1x", f(r), "| signals", len(m), "avg slots used", round(ex["2018-01":].mean(), 2)); r.mul(.5).to_frame("ret").to_parquet(DATA / "fresh_spot.parquet")
    print("2x costs", f(Q.book(m, 336, cost=2))); print("minus 10% a year borrow on the short", f(r - ex * .10 / 365))
    print("no hedge", f(Q.book(m, 336, hedge=0)))
    z = [T.stat(Q.book(Q.signals(l, e, 40), h) * .5, "2018-01")["sr"] for l in (55, 60, 65) for e in (100, 200, 300) for h in (168, 336, 504)]
    print("27 neighbours: median SR", round(np.median(z), 2), "min", round(min(z), 2), "max", round(max(z), 2))
    rng = np.random.default_rng(0)
    for nm, x in (("downtrend any bar", Q.signals(60, 200, 40, trig=False)), ("any coin any bar", pd.concat([Q.signals(60, 200, 40, trig=False), Q.signals(60, 200, 40, "L", trig=False)]))):
        s = []
        for i in range(20):
            y = x.sample(len(m), random_state=i); y["o"] = rng.random(len(y)); s.append(T.stat(Q.book(y.sort_values(["e", "o"]), 336) * .5, "2018-01")["sr"])
        print("random", nm, "mean", round(np.mean(s), 2), "max", round(max(s), 2))
