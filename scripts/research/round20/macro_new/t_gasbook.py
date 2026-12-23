"""Gas tightness book on one account: front gas future (or UNG) plus gas producers less the share index (US, Canada, coal). Each January earlier years choose signals and sleeves."""
import itertools, numpy as np, pandas as pd, base as B, net
from t_gasstk import trade, SG, BK, days, yv, st as st0, K
from t_ng3 import money, Z, ST
START = "2012-08-13"; SIG = {k: SG[k] for k in ["mean of 9", *ST]}; TG = .15
cl = lambda t: yv[f"{t}|Close"].reindex(days).ffill(limit=3).pct_change(fill_method=None).fillna(0)
def ung(f, k=None):
    k = K if k is None else k; r = cl("UNG"); vol = r.ewm(span=60, min_periods=40).std() * np.sqrt(252); w = (f * TG / vol).clip(-1, 1).where(days.dayofweek == 3).ffill(limit=6).shift(1).fillna(0)
    return w * r - k * .0008 * w.diff().abs() - .03 * w.clip(upper=0).abs() / 252, w
def sleeve(bk, f, k=None):
    if bk == "FUTURE": y, w = money(f, tgt=TG, k=K if k is None else k)
    elif bk == "UNG": y, w = ung(f, k)
    else: y, w = trade(f, bk, tgt=TG, k=k)
    return y[START:].fillna(0)
SL = ["FUTURE", "UNG", "US", "CANADA", "COAL"]
if __name__ == "__main__":
    print("=== book"); Y = {(s, k): sleeve(s, f) for s in SL for k, f in SIG.items()}; Y2 = {c: sleeve(*c[:1], SIG[c[1]], 2) for c in Y}
    COMB = {"FUTURE+US+CA": ["FUTURE", "US", "CANADA"], "UNG+US+CA": ["UNG", "US", "CANADA"], "US+CA": ["US", "CANADA"], "UNG+US": ["UNG", "US"], "UNG+US+CA+COAL": ["UNG", "US", "CANADA", "COAL"], "FUTURE+US": ["FUTURE", "US"], "UNG": ["UNG"], "US": ["US"], "CANADA": ["CANADA"]}
    def mk(Y):
        o = {}
        for c, S in COMB.items():
            for k in SIG:
                x = pd.concat([Y[s, k].where(Y[s, k].cumsum().abs() > 0) for s in S], axis=1); o[c, k] = x.mean(axis=1).fillna(0)
        return pd.DataFrame(o)
    A, A2 = mk(Y), mk(Y2)
    for c in A: B.log("gas_book", f"{c[0]} {c[1]}", A[c])
    print(pd.DataFrame({c: {k: B.sr(A[c, k]) for k in SIG} for c in COMB}).round(2).to_string())
    print(pd.DataFrame({c: st0(A[c, "mean of 9"]) for c in COMB}, index="CAGR vol SR to15 16-20 21-26 DD".split()).T.round(2).to_string())
    def chain(E, pick, a0=2015):
        o = []; u = {}
        for a in range(a0, 2027): p = A[A.index.year < a]; q = p.mean() / p.std(); ix = pick(q); u[a] = ix[0]; o.append(E.loc[E.index.year == a, ix].mean(axis=1))
        return pd.concat(o), u
    PK = {"best one": lambda q: list(q.nlargest(1).index), "best 10": lambda q: list(q.nlargest(10).index), "all positive": lambda q: list(q[q > 0].index), "all": lambda q: list(q.index), "all, UNG+US+CA": lambda q: [c for c in q.index if c[0] == "UNG+US+CA" and c[1] != "mean of 9"], "mean of 9, UNG+US+CA": lambda q: [("UNG+US+CA", "mean of 9")]}; rows = []; O = {}
    for k, f in PK.items():
        y, u = chain(A, f); y2, _ = chain(A2, f); O[k] = y; yy = (1 + y).groupby(y.index.year).prod() - 1; rows.append([k, *st0(y), B.sr(y2), B.sr(y[y.index.year != yy.idxmax()])]); B.log("gas_book", "rolling " + k, y); print(k, (100 * yy).round(0).astype(int).to_dict(), [f"{a}:{v[0]}/{v[1]}" for a, v in u.items()][::4] if k == "best one" else "")
    print(pd.DataFrame(rows, columns="rolling CAGR vol SR to15 16-20 21-26 DD 2xcost noBest".split()).round(2).to_string(index=False)); pd.DataFrame(O).to_parquet(net.D / "gasbook.parquet")
