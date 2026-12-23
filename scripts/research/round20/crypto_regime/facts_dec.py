"""The three 'coins move as one' facts carried on to 21 December 2026 -> data/facts_one.parquet; must equal facts.parquet before December."""
import importlib.util
from lib import *
sp = importlib.util.spec_from_file_location("fl", R19 / "flowbook/lib.py"); fl = importlib.util.module_from_spec(sp); sp.loader.exec_module(fl); g = lambda k: pd.read_parquet(fl.R17 / f"{k}.parquet")
c, qv = g("close"), g("qv"); cols = [k for k in c if k.startswith("binance:")]; c, qv = c[cols].astype(float), qv[cols].astype(float)
h = pd.read_parquet(R19 / "ml_crypto/data/dec_h.parquet", columns=["close", "qv"]).reset_index(); h["d"] = h.t.dt.floor("D"); a = h.groupby(["d", "sym"]).agg(close=("close", "last"), qv=("qv", "sum")).reset_index()
for nm, X in (("close", c), ("qv", qv)): 
    w = a.pivot(index="d", columns="sym", values=nm); w.columns = ["binance:" + s for s in w]; Y = pd.concat([X, w[w.index > X.index[-1]].reindex(columns=X.columns.union(w.columns))]); globals()[{"close": "c", "qv": "qv"}[nm]] = Y
c, qv = c.sort_index(axis=1), qv.sort_index(axis=1); med = qv.rolling(30, min_periods=15).median(); age = c.notna().cumsum().where(c.notna()); u = (med.rank(axis=1, ascending=False) <= 80) & (med >= 2e6) & (age >= 30); r = c.pct_change(fill_method=None)
x = r.where(u); m = x.mean(axis=1); F = pd.DataFrame({"corr30": m.rolling(30).var() / x.rolling(30, min_periods=20).var().mean(axis=1)}); zz = (r / r.rolling(30, min_periods=20).std()).where(u); z2 = zz.mean(axis=1) ** 2; F["corrz"] = z2.rolling(20).mean(); F["corr90"] = z2.rolling(90, min_periods=60).mean()
F.index = F.index.tz_localize(None).normalize(); o = pd.read_parquet(D / "facts.parquet")[F.columns]; print("largest difference before December", (F.reindex(o.index) - o).abs().max().round(6).to_dict()); print("coins in December", u.sum(axis=1).tail(21).median()); print(F.tail(3).round(3).to_string()); F.to_parquet(D / "facts_one.parquet")
