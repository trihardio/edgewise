"""The one sealed read of FREEZE_blend.md. `check` proves the full panel gives the design weights and prints no 2024+ result.
`read` runs once and refuses a second run."""
import sys

import numpy as np
import pandas as pd

import facts as X
import score as S

mode = sys.argv[1]
out = X.HERE / "out/sealed_blend.txt"
assert mode == "check" or not out.exists(), "already read once"
A, Z = "2024-01-01", "2026-11-30"
FS = {"spot_taker7": 1, "skew14": 1, "rmom30_7": 1}


def three(B, m):
    """The three facts of facts.features(), same formulas, without the other 55 (memory)."""
    P, idx, cols = B.P, B.P["close"].index, B.P["close"].columns
    R = {k: pd.read_parquet(X.HERE / f"cache/facts_{m}/{k}.parquet").reindex(index=idx, columns=cols).astype(float) for k in ("r2", "r3")}
    s = lambda k, n: R[k].rolling(n, min_periods=int(n * .8)).sum()  # noqa: E731
    sp = X.spot(m, idx, cols)
    r = P["close"].pct_change(fill_method=None).clip(-.5, 1)
    btc = r["binance:BTCUSDT"]
    beta = (r.rolling(60, min_periods=30).cov(btc)).div(btc.rolling(60, min_periods=30).var(), axis=0)
    e = r - beta.shift(1).mul(btc, axis=0)
    e = e.sub(e.where(B.med.rank(axis=1, ascending=False) <= 100).mean(axis=1), axis=0)
    x = e.shift(7).rolling(23, min_periods=18)
    return {"spot_taker7": (sp["tbq"] / sp["qv"]).rolling(7, min_periods=4).mean(), "skew14": s("r3", 14) / s("r2", 14)**1.5,
            "rmom30_7": x.mean() / x.std()}


def ens(B, f):
    return sum(B.weights(f, t, h) for t in (40, 80) for h in (7, 14)) / 4


B, WF = X.flow_book(seal=None)
B.F |= three(B, "full")
W = ens(B, FS)
if mode == "check":
    D, WD = X.flow_book()
    F = X.features(D, "design")
    D.F |= {k: F[k] for k in FS}
    V = ens(D, FS)["2020-09":"2023-12-31"]
    print("largest weight gap, full panel against design:", (W.reindex(index=V.index, columns=V.columns) - V).abs().max().max())
    n = (W[A:Z] != 0).sum(axis=1)
    print("names held 2024+: mean", round(n.mean()), "min", n.min(), "| gross mean", round(W[A:Z].abs().sum(axis=1).mean(), 2))
    U = (B.med.rank(axis=1, ascending=False) <= 80)[A:Z]
    print("share of the top 80 with each fact, 2024+:", {k: round(float((B.F[k][A:Z].notna() & U).sum().sum() / U.sum().sum()), 2) for k in FS})
    print("last day with bars", B.P["close"].dropna(how="all").index[-1].date())
    sys.exit()
fb, alt = B.pnl(WF)[A:Z], S.alts(B)[A:Z]
rows = []
for nm, f in {"PRIMARY blend": FS, **{f"part: {k}": {k: 1} for k in FS}}.items():
    w = ens(B, f)
    rows.append(dict(name=nm, **S.judge(B.pnl(w)[A:Z], fb, alt, B.pnl(w, 2)[A:Z])))
for nm, w in (("primary long leg", W.clip(lower=0)), ("primary short leg", W.clip(upper=0))):
    rows.append(dict(name=nm, **S.judge(B.pnl(w)[A:Z], fb, alt, B.pnl(w, 2)[A:Z])))
d = pd.DataFrame(rows)
d.to_csv(X.HERE / "out/sealed_blend.csv", index=False)
p = d.iloc[0]
yrs = B.pnl(W)[A:Z].groupby(B.pnl(W)[A:Z].index.year).sum()
items = {"Sharpe >= 0.8": p.sr >= .8, "2x cost above 0": p.sr2x > 0, "2 of 3 years up": (yrs > 0).sum() >= 2, "drawdown <= 25%": p.dd <= 25,
         "above 0 without best 10 days": p.no10 > 0}
txt = d["name sr sr2x odd even yr dd mwin no10 t rho rho_m fbworst20 altup altdn fb_altup fb mix by".split()].round(2).T.to_string()
txt += "\n" + "\n".join(f"{'PASS' if v else 'FAIL'}  {k}" for k, v in items.items()) + f"\nVERDICT: {'PASS' if all(items.values()) else 'FAIL'}\n"
out.write_text(txt)
print(txt)
