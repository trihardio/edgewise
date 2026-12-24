"""Bitcoin four-year cycle rebuilt: skip windows learned from earlier halving cycles."""
from lib import *
import pandas as pd
b = pd.read_parquet(RS / "round20/onchain/data/cm/btc.parquet"); col = "PriceUSD" if "PriceUSD" in b else [c for c in b if "price" in c.lower()][0]
if not isinstance(b.index, pd.DatetimeIndex): b.index = pd.to_datetime(b[[c for c in b if c.lower() in ("time", "date", "day")][0]]).dt.tz_localize(None)
p = b[col].astype(float).dropna(); print(p.index[0], p.index[-1], len(p)); r = p.pct_change().dropna(); r = r[r.index >= "2010-07-19"]
F = pd.read_parquet(RS / "round19/us_leverage/data/fred.parquet", columns=["DTB3"]).DTB3.ffill() / 36500; cash = F.reindex(r.index, method="ffill").ffill()
H = [pd.Timestamp(x) for x in ("2012-11-28", "2016-07-09", "2020-05-11", "2024-04-20", "2028-04-20")]
WIN = [(s, l) for s in range(0, 48, 2) for l in (6, 9, 12, 15, 18) if s + l <= 48]; print("windows", len(WIN))
def phase(scaled):
    o = pd.Series(np.nan, r.index)
    for a, z in zip(H, H[1:]):
        m = (r.index > a) & (r.index <= z); d = (r.index[m] - a).days; o[m] = d / ((z - a).days if scaled else 1461) * 48
    m = r.index <= H[0]; o[m] = 48 - (H[0] - r.index[m]).days / 1461 * 48
    return o.to_numpy()
def run(scaled=True, n=5, delay=1, cost=.0012, pre=False, wins=WIN):
    ph = phase(scaled); R = r.to_numpy(); C = cash.to_numpy(); held = np.array([~((ph >= s) & (ph < s + l)) for s, l in wins]).T.astype(float)
    pos = np.vstack([np.ones((delay, len(wins)))] + [held[:-delay]]); pr = np.vstack([pos[:1], pos[:-1]])
    net = pos * R[:, None] + (1 - pos) * C[:, None] - abs(pos - pr) * cost; out = np.zeros(len(r)); picks = {}
    for i in range(1, 4):
        q = (r.index > H[i]) & (r.index <= H[i + 1]); past = (r.index <= H[i]) & ((r.index > H[0]) | pre); g = np.log1p(net[past]).sum(0)
        top = np.argsort(-g, kind="stable")[:n]; picks[str(H[i])[:10]] = [wins[j] for j in top]; v = np.cumprod(1 + net[q][:, top], 0).mean(1); out[q] = v / np.r_[1, v[:-1]] - 1
    o = pd.Series(out, r.index)[r.index > H[1]]; return o[:END], picks, net
if __name__ == "__main__":
    o, pk, net = run(); hold = r[(r.index > H[1]) & (r.index <= END)]
    def st(x): y = len(x) / 365.25; z = x - cash.reindex(x.index); return dict(cagr=round(((1 + x).prod() ** (1 / y) - 1) * 100, 1), sharpe=round(z.mean() / z.std() * 365 ** .5, 2), dd=round(float(dd(x)) * 100, 1))
    print("base", st(o), pk); print(years(o)); print("hold", st(hold)); o.rename("ret").rename_axis("date").to_csv(ME / "data/btc.csv")
    lab = pd.read_csv(LAB / "returns_btc_cycle.csv", index_col=0, parse_dates=True).ret; d = pd.concat([o, lab], axis=1).dropna(); print("corr", round(d.corr().iloc[0, 1], 4), "lab", st(lab))
    for kw in (dict(scaled=False), dict(pre=True), dict(n=1), dict(n=10), dict(n=20), dict(cost=.0024), dict(delay=8), dict(delay=30)): x, k, _ = run(**kw); print(kw, st(x), list(k.values())[0][:3])
    for i in (1, 2, 3):
        q = slice(H[i] + pd.Timedelta(days=1), min(H[i + 1], END)); print("cycle", i, "rule x", round((1 + o[q]).prod(), 2), "hold x", round((1 + hold[q]).prod(), 2))
    # random windows: one window per cycle drawn at random (independent), 5 parts
    rng = np.random.default_rng(1); lg = np.log1p(net); M = [(r.index > H[i]) & (r.index <= H[i + 1]) & (r.index <= END) for i in (1, 2, 3)]; g = np.array([lg[m].sum(0) for m in M]); mine = np.log1p(o).sum()
    same = g.sum(0); print("fixed window share beating rule", round((same > mine).mean(), 3)); ind = g[np.arange(3)[:, None], rng.integers(0, len(WIN), (3, 5000))].sum(0); print("independent random window share", round((ind > mine).mean(), 3), "median cagr", round((np.exp(np.median(ind) / (len(o) / 365.25)) - 1) * 100, 1))
    five = np.log(np.exp(g[np.arange(3)[:, None, None], rng.integers(0, len(WIN), (3, 5000, 5))]).mean(2)).sum(0); print("five random parts share", round((five > mine).mean(), 4), "median", round((np.exp(np.median(five) / (len(o) / 365.25)) - 1) * 100, 1))
    print("without 2017", st(o[o.index.year != 2017]), "hold w/o 2017", st(hold[hold.index.year != 2017])); print("2018+", st(o["2018":]), st(hold["2018":]))
    v = (1 + o).cumprod(); print("days in btc share", round(float((abs(o - hold) < 1e-9).mean()), 2))
