"""Fresh years for the state finding: Binance ALT/BTC pairs, July 2017 to August 2020, dead pairs in, priced in dollars. Prediction written first:
illiquid minus liquid coins earn when coins move as one (>2/3) and lose otherwise; the same for alts minus bitcoin."""
import importlib.util, warnings; warnings.filterwarnings("ignore")
from lib import *
sp = importlib.util.spec_from_file_location("fl", R19 / "flowbook/lib.py"); fl = importlib.util.module_from_spec(sp); sp.loader.exec_module(fl)
f = D / "fr_panel.pkl"
if not f.exists():
    b = pd.read_parquet(R19 / "trend/data/spot_close.parquet"); k = [c for c in b if c.endswith("BTCUSDT") and "WBTC" not in c][0]; bc = b[k].astype(float); bo = pd.read_parquet(R19 / "trend/data/spot_open.parquet")[k].astype(float)
    for s in (bc, bo): s.index = pd.DatetimeIndex(s.index).tz_localize(None).normalize()
    O = {}
    for p in sorted((R19 / "rescue_crypto/data/btcpairs").glob("*BTC.parquet")):
        d = pd.read_parquet(p); g = d.groupby(d.index.tz_localize(None).normalize()); O[p.stem] = pd.DataFrame(dict(open=g.open.first(), close=g.close.last(), high=g.high.max(), qv=g.quote_volume.sum()))
    P = {x: pd.DataFrame({s: v[x] for s, v in O.items()}).asfreq("D") for x in ("open", "close", "high", "qv")}
    for x, m in (("open", bo), ("close", bc), ("high", bc), ("qv", bc)): P[x] = P[x].mul(m.reindex(P[x].index), axis=0)
    P["open"]["BTC"], P["close"]["BTC"], P["high"]["BTC"] = (s.reindex(P["open"].index) for s in (bo, bc, bc)); P["qv"]["BTC"] = 1e9; pd.to_pickle(P, f)
Q = pd.read_pickle(f)
class Pn:
    def __init__(s):
        s.o, s.c, s.h, s.qv = Q["open"], Q["close"], Q["high"], Q["qv"]; s.idx, s.cols = s.c.index, list(s.c); s.ret = (s.o.shift(-1) / s.o - 1).fillna(s.c / s.o - 1); s.net = s.ret.fillna(0)
        s.med = s.qv.rolling(30, min_periods=15).median(); s.age = s.c.notna().cumsum().where(s.c.notna()); s.vol = s.c.pct_change(fill_method=None).rolling(30, min_periods=20).std(); s.side = np.array([7e-4 if k == "BTC" else 2e-3 for k in s.cols]); s.rank = s.med.rank(axis=1, ascending=False)
    def uni(s, top, min_qv=2e5, age=30): return (s.rank <= top) & (s.med >= min_qv) & (s.age >= age)
P = Pn(); r = P.c.pct_change(fill_method=None).clip(-.6, 1.5); u = P.uni(100); u80 = P.uni(80); mk = r.where(u80).mean(axis=1); print("coins a day", u.sum(axis=1).groupby(u.index.year).median().to_dict(), "flat days %", (100 * (P.c == P.o).where(u).mean(axis=1)).groupby(u.index.year).mean().round(1).to_dict())
zz = (r / r.rolling(30, min_periods=20).std()).where(u80); c90 = (zz.mean(axis=1) ** 2).rolling(90, min_periods=60).mean(); st = c90.rolling(730, min_periods=120).rank(pct=True)
b60 = r.rolling(60, min_periods=30).cov(mk).div(mk.rolling(60, min_periods=30).var(), axis=0).clip(0, 3); X = {}
S = dict(illiq=((r.abs() / P.qv).rolling(30, min_periods=20).mean(), 14), small=(-P.med, 14)); 
def hedge(T): bt = (T * b60).sum(axis=1); T = T.copy(); T["BTC"] = T["BTC"] - bt.fillna(0); return T
for k, (s, H) in S.items(): T = hedge(fl.hold(fl.fifths(P, s.where(u).drop(columns=["BTC"]).reindex(columns=P.cols)), H)); X[k] = fl.pnl(P, T); X[k + " no cost"] = fl.pnl(P, T, 0)
w = P.uni(40).astype(float); w["BTC"] = 0; w = w.div(w.sum(axis=1), axis=0).fillna(0).rolling(7).mean(); X["alt-btc"] = fl.pnl(P, hedge(w)); v = (.4 / (r["BTC"].rolling(30).std() * 365 ** .5)).clip(upper=1.5); z = mk / mk.rolling(60).std(); X["buydrop"] = fl.pnl(P, w.mul((v * (z < -1.5).astype(float).rolling(3).max()).fillna(0), axis=0))
X = pd.DataFrame(X)["2018-02":"2020-08-30"]; h = st.shift(1).reindex(X.index)
for k in X:
    x = X[k]; a, b = x[h > 2 / 3], x[h <= 2 / 3]; print(f"{k:14} high: sr {stat(a)['sr']:5.2f} sum {100 * a.sum():6.1f}% n {len(a)} {a.groupby(a.index.year).sum().mul(100).round(0).to_dict()} | rest: sr {stat(b)['sr']:5.2f} sum {100 * b.sum():6.1f}% n {len(b)} {b.groupby(b.index.year).sum().mul(100).round(0).to_dict()}")
