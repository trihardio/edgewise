"""(1) rolling clock at 2x in the real TQQQ/UPRO, (2) all-market flow book, sign of each market from earlier years only, (3) coins."""
from clock3 import *  # runs clock3's prints too (harmless)
print("=====")
lev_ = pd.read_parquet(Path(__file__).resolve().parents[2] / "round19/us_leverage/data/yahoo.parquet", columns=[f"('{a}', '{s}')" for a in ("Open", "Close", "Adj Close") for s in ("TQQQ", "UPRO")]); lev_.columns = pd.MultiIndex.from_tuples([eval(c) if isinstance(c, str) else c for c in lev_.columns])
tq = (lev_["Open"] * lev_["Adj Close"] / lev_["Close"]).reindex(IX).ffill(limit=3); t3 = tq.shift(-2) / tq.shift(-1) - 1
w = pd.read_pickle(D / "clock_w.pkl"); rng = np.random.default_rng(3)
def boot(r, k=20, n=2000):  # chance of losing half within 5 years, 20-day blocks
    x = np.log1p(r.dropna().values); i = rng.integers(0, len(x) - k, (n, 1260 // k)); y = np.concatenate([x[i[:, j][:, None] + np.arange(k)] for j in range(i.shape[1])], axis=1).cumsum(axis=1); return round(float((( y - np.maximum.accumulate(y, axis=1)).min(axis=1) < np.log(.5)).mean()), 3), round(float((y.min(axis=1) < np.log(.5)).mean()), 3)
for m_ in (1, 1.5, 2, 3):
    for c in ((5e-4, 1e-3) if m_ == 2 else (5e-4,)):
        a, b = (w.NDX * m_ / 3), (w.SPX * m_ / 3); s = (a + b); a, b = a / s.clip(lower=1), b / s.clip(lower=1); x = a * t3.TQQQ.reindex(a.index) + b * t3.UPRO.reindex(a.index) + (1 - a - b) * rf.reindex(a.index) - (a.diff().abs() + b.diff().abs()) * c; x = x.dropna(); k, k2 = a.mean(), b.mean(); h = k * t3.TQQQ + k2 * t3.UPRO + (1 - k - k2) * rf; h = h.reindex(x.index)
        print("clock x", m_, "in 3x funds, cost", c, st(x), "| same average held", st(h), "| chance of a 50% drawdown / of losing half in 5 years", boot(x), "held", boot(h), "\n   ", (((1 + x).groupby(x.index.year).prod() - 1) * 100).round(0).astype(int).to_dict())
        if m_ == 2 and c == 5e-4: e = pd.DataFrame(dict(date=IX.to_series().shift(-1).reindex(x.index).values, ret=x.values)).dropna(); e["date"] = pd.to_datetime(e.date).dt.strftime("%Y-%m-%d"); e.to_csv(Path(__file__).parent / "returns_crowd_clock_2x.csv", index=False)
# all-market book: the timing part only (position minus its own past average), unit risk, sign by past alpha t
tim, tot_ = {}, {}
for u in U:
    q = avgpos(lambda n: z_own(u, n)); q = q - q.rolling(500, min_periods=120).mean(); s = (.10 / 252 ** .5 / vol[u]).clip(upper=3); y = (q * s * 2); tim[u] = (y * (oo[u] - rf)); tot_[u] = y.diff().abs()
tim, tot_ = pd.DataFrame(tim)["2008":"2026-12-18"], pd.DataFrame(tot_)["2008":"2026-12-18"]
def bk(cols, rule):
    out = []
    for y in range(2012, 2027):
        p_ = tim.loc[:f"{y-1}", cols]; t = p_.mean() / p_.std() * p_.count() ** .5; sg = {"sign": np.sign(t), "strong": np.sign(t) * (t.abs() > 1), "fade": pd.Series(1., cols), "group": t.groupby(GROUP).transform("mean").pipe(np.sign)}[rule].where(p_.count() > 500, 0); n = max(1, (sg != 0).sum()); out.append((tim.loc[str(y), cols] * sg - tot_.loc[str(y), cols] * sg.abs() * 5e-4).sum(axis=1) / n ** .5)
    return pd.concat(out)
non = [u for u in U if GROUP[u] in ("bond", "fx", "cmd", "vix")]; stk = [u for u in U if u not in non]
for nm, c in (("all", U), ("non-stock", non), ("stock", stk)):
    for rule in ("sign", "strong", "group", "fade"): x = bk(c, rule); print("book", nm, rule, st(x), "alpha to SPY", nw(x, oo.SPX.reindex(x.index)), "2012-18 / 2019-26 Sharpe", st(x[:"2018"])["sharpe"], st(x["2019":])["sharpe"])
pn = pd.read_pickle(D / "panel.pkl")
for u in ("BTC", "ETH"):
    f = pn["flow"][u]; g = pn["gross"][u].shift(1); r = pn["ret"][u]
    for n in (5, 10, 20, 40): z = (f.rolling(n).sum() / g); z = (z - z.rolling(250, min_periods=60).mean()) / z.rolling(250, min_periods=60).std(); q = (-z).clip(-1, 1).rolling(5, min_periods=1).mean(); x = (q.shift(2) * r - q.diff().abs().shift(2) * 1e-3).dropna(); print(u, n, "fade", st(x), nw(x, r.reindex(x.index)), "days", len(x))
