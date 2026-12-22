"""Shared daily panel for the shorts lab. Day d row: weights known at close of d-1, traded at d's open (00:00 UTC).
P&L of a short with constant weight: -(open-to-open return) + funding received - costs on weight changes."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent
R = HERE.parents[1]; ROOT = HERE.parents[3]
sys.path[:0] = [str(R/"round17/listing")]
import lib, listing  # noqa: E402
D17 = R/"round17/data"

def load(fields=("open","high","low","close","qv","fund_pnl")):
    P = {f: pd.read_parquet(D17/f"{f}.parquet") for f in fields}
    i, c = P["close"].index, P["close"].columns
    u = lib.universe(); u["key"] = u.exchange+":"+u.symbol; u = u.set_index("key").loc[c]
    # drop symbols excluded for tests, keep the preferred series of a coin listed on both
    ok = (u.use_series.astype(str) == "True") & ~(u.exclude_suggested.astype(str) == "True") & ~(u.not_a_coin.astype(str) == "True")
    keep = c[ok.to_numpy()]
    return {f: v.reindex(index=i, columns=keep).astype(np.float64) for f, v in P.items()}, u.loc[keep]

def first_dates(u):
    """perp0 = first traded perp bar on Binance or Bybit; spot0 = first Binance spot bar; born = the earliest of them."""
    a = pd.to_datetime(u.first_traded_bar, utc=True, format="ISO8601"); b = pd.to_datetime(u.bybit_launch, utc=True, format="ISO8601", errors="coerce")
    perp0 = pd.concat([a, b], axis=1).min(axis=1).dt.floor("D")
    s = {}
    for k, r in u.iterrows():
        s[k] = listing.binance_listing(r.symbol)[0] if r.exchange == "binance" else None
    spot0 = pd.to_datetime(pd.Series(s), utc=True).dt.floor("D")
    return pd.DataFrame({"perp0": perp0, "spot0": spot0, "own0": a.dt.floor("D"), "born": pd.concat([perp0, spot0], axis=1).min(axis=1)})

def side_cost(cols, k=1.0):
    return pd.Series([k*((5e-4 if c.startswith("binance") else 5.5e-4)+lib.slip_of(c.split(":")[1])) for c in cols], cols)

def stat(x, a=None):
    x = x[a:] if a else x[x.ne(0).cummax()]
    eq = (1+x).cumprod(); n = len(x)/365
    return dict(cagr=(eq.iloc[-1]**(1/n)-1)*100, sr=x.mean()/x.std()*np.sqrt(365), dd=(1-eq/eq.cummax()).max()*100)

def years(x):
    return " ".join(f"{y}:{((1+g).prod()-1)*100:+.0f}" for y, g in x.groupby(x.index.year))

class Lab:
    """Panel + features. Every feature in row d uses bars closed by the end of d-1 (already shifted)."""
    def __init__(self):
        self.P, self.u = load(); P = self.P
        self.f = pd.read_csv(HERE/"out/first_dates.csv", index_col=0)
        for k in self.f: self.f[k] = pd.to_datetime(self.f[k], utc=True, format="ISO8601")
        o, h, l, c, q = (P[k] for k in ("open", "high", "low", "close", "qv")); self.o = o
        self.ret = (o.shift(-1)/o-1).fillna(c/o-1); self.fp = P["fund_pnl"]; self.net = self.ret.fillna(0)-self.fp.fillna(0)
        self.live = o.notna()
        self.cost = side_cost(o.columns)
        d = lambda s: pd.DataFrame(np.subtract.outer(o.index.values.astype("datetime64[D]"), s.reindex(o.columns).dt.tz_localize(None).values.astype("datetime64[D]")).astype("timedelta64[D]").astype(float), o.index, o.columns)
        self.age = d(self.f.born).where(self.live); self.age_own = d(self.f.own0).where(self.live); self.age_spot = d(self.f.spot0).where(self.live)
        lr = np.log(c/c.shift(1)); rng = np.log(h/l)/1.665
        s = lambda x: x.shift(1).where(self.live)
        self.vol = s((rng.pow(2).rolling(14, min_periods=4).mean()**.5)).clip(lower=.02)
        self.qv = s(q.rolling(14, min_periods=4).median())
        self.F = dict(r1=s(lr), r3=s(np.log(c/c.shift(3))), r7=s(np.log(c/c.shift(7))), r14=s(np.log(c/c.shift(14))), r30=s(np.log(c/c.shift(30))),
            dd=s(np.log(c/h.cummax())), ddlo=s(np.log(c/l.cummin())), hi20=s(np.log(c/h.rolling(20, min_periods=5).max())),
            fund3=s(self.fp.rolling(3).mean()), fund7=s(self.fp.rolling(7, min_periods=4).mean()), vol=self.vol, qv=self.qv,
            qdec=s(np.log(q.rolling(3).mean()/q.rolling(14, min_periods=7).mean())), qdec0=s(np.log(q.rolling(5).mean()/q.expanding(5).max())),
            clv=s(((c-l)/(h-l)).rolling(5, min_periods=3).mean()), age=self.age)
        self.F["ma20"] = s(np.log(c/c.rolling(20, min_periods=8).mean()))
        self.big = self.qv.rank(axis=1, ascending=False) <= 100
        self.alt = self.ret.where(self.big & (self.age > 180)).mean(axis=1).fillna(0)
        self.btc = self.ret["binance:BTCUSDT"].fillna(0); self.btcf = self.fp["binance:BTCUSDT"].fillna(0)

    def pnl(self, W, k=1.0):
        """W: weights at the open of each day (negative = short)."""
        W = W.reindex(columns=self.o.columns).fillna(0)
        return (W*self.net).sum(axis=1)-k*(W.diff().abs().fillna(W.abs())*self.cost).sum(axis=1)
