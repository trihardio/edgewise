"""Alt decay: short a broad alt basket, long bitcoin, with ways to step aside in alt seasons. Perps Sep 2020 on (real funding), ALT/BTC spot pairs 2018 to Aug 2020 as earlier years."""
import importlib.util, io, contextlib, warnings; warnings.filterwarnings("ignore")
from lib import *
with contextlib.redirect_stdout(io.StringIO()): import fr1
sp = importlib.util.spec_from_file_location("fl", R19 / "flowbook/lib.py"); fl = importlib.util.module_from_spec(sp); sp.loader.exec_module(fl)
from itertools import product
def make(P, btc, minqv):
    r = P.c.pct_change(fill_method=None).clip(-.6, 1.5); u80 = P.uni(80, minqv); mk = r.where(u80).mean(axis=1); b60 = r.rolling(60, min_periods=30).cov(mk).div(mk.rolling(60, min_periods=30).var(), axis=0).clip(0, 3); bb = b60[btc].clip(lower=.3)
    rel = lambda n: (P.c / P.c.shift(n)).where(u80).div(P.c[btc] / P.c[btc].shift(n), axis=0); beat = {n: (rel(n) > 1).sum(axis=1) / rel(n).notna().sum(axis=1) for n in (30, 90)}; z = mk / mk.rolling(60).std(); G = {"none": 1. + 0 * mk}
    for n in (30, 90): G[f"beat{n}<.5"] = (beat[n] < .5).astype(float); G[f"beat{n} ramp"] = (1.5 - 2 * beat[n]).clip(0, 1)
    G["no pop 5d"] = (z.rolling(5).max() < 2).astype(float); G["beat30 ramp, no pop"] = G["beat30 ramp"] * G["no pop 5d"]; o = {}
    for top, neu in product((40, 100), ("dollar", "beta")):
        w = P.uni(top, minqv).astype(float); w[btc] = 0
        for k in P.cols:
            if "USDC" in k or "PAXG" in k or "TUSD" in k or "XAUT" in k: w[k] = 0
        w = w.div(w.sum(axis=1).replace(0, np.nan), axis=0).fillna(0).rolling(7).mean(); T = -.5 * w; T[btc] = .5 if neu == "dollar" else (.5 * (w * b60).sum(axis=1) / bb).clip(0, 1.2)
        raw = fl.pnl(P, T, 0); v = (.15 / (raw.rolling(45, min_periods=20).std() * 365 ** .5)).clip(upper=2).fillna(0)                              # 15% yearly risk, at most 2x of a half-half book
        for g in G: o[f"{top} {neu} {g}"] = fl.pnl(P, T.mul(v * G[g].rolling(3).mean().fillna(0), axis=0))
    o = pd.DataFrame(o); o.index = pd.DatetimeIndex(o.index).tz_localize(None).normalize(); return o
A = make(fr1.P, "BTC", 2e5)["2018-02":"2020-08"]; B = make(fl.Panel(), "binance:BTCUSDT", 2e6)["2020-09":"2026-11-30"]; X = pd.concat([A, B]); X.to_parquet(D / "ad1.parquet"); m = pd.read_csv(D / "mix_base.csv", index_col=0, parse_dates=True).ret
for c in X: log("alt_decay", c, X[c], quiet="beta" in c and "100" in c)
o = []
for y in range(2021, 2027): s = X[:f"{y - 1}-12-29"]; z = s.mean() / s.std(); t = z.nlargest(5).index; o.append(X.loc[str(y), t].mean(axis=1)); print(y, t[0], end=" | ")
print(); r = pd.concat(o); log("alt_decay", "rolling, best five", r); d = pd.concat([m, r, books()], axis=1).dropna(subset=["ret"]); print("corr with mix and books", d.corr().iloc[:, 1].round(2).to_dict())
