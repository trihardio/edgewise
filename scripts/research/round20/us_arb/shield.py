"""Discount Snapback with a shield: gate + hedge + size control, then the yearly walk-forward choice."""
from overlay import *
import itertools
o = pd.read_pickle(D / "overlay.pkl"); x, W = o["x"], o["W"]; BIL = pd.read_parquet(D / "yh/BIL.parquet").adj.reindex(ix).ffill().pct_change(fill_method=None).fillna(0)
irx = pd.read_parquet(R19 / "us_leverage/data/fred.parquet") if False else None
def sized(x, W, hs, B, g, tgt, n, cap, fund_cost=.0025, fin=.015):
    """book return with scale s_t (set at close t from data to t-1) and gated hedge scaled alike; cash earns BIL, borrowing pays BIL + fin"""
    y = hedge(x, B, hs, g) if hs else x
    v = np.sqrt(np.maximum((y ** 2).rolling(n).mean(), (y ** 2).ewm(halflife=8).mean())).shift(1) * 252 ** .5 if tgt else None
    s = (tgt / v).clip(upper=cap).fillna(1) if tgt else pd.Series(float(cap), ix)
    k = s.copy(); h = k.iloc[0]; z = s.to_numpy(); out = np.empty(T)      # move only when off by more than a tenth
    for t in range(T):
        if abs(z[t] / h - 1) > .1: h = z[t]
        out[t] = h
    s = pd.Series(out, ix); e = s.shift(1).fillna(1)
    return e * y - s.diff().abs().fillna(0) * fund_cost + (1 - e).clip(lower=0) * BIL - (e - 1).clip(lower=0) * (BIL + fin / 252), s
if __name__ == "__main__":
    A = {}; HS = {"0": [], "S": ["SPY"], "STC": ["SPY", "TLT", "CR"]}; BB = {k: betas(W, v, 250, 60) for k, v in HS.items() if v}
    G2 = {k: G[k] for k in ("spy200", "avg100", "avg50", "cr50", "vol20")}; G2["any2"] = ((G["spy200"] + G["avg50"] + G["cr50"] + G["vol20"]) >= 2).astype(float); G2["mean"] = (G["spy200"] + G["avg100"] + G["avg50"] + G["cr50"] + G["vol20"]) / 5; G2["always"] = pd.Series(1., ix)
    for h in HS:
        for g in (G2 if h != "0" else ["none"]):
            for tg, n in ((None, 0), (.10, 40), (.125, 40), (.15, 40), (.15, 20)):
                A[(h, g, tg or 0, n)] = sized(x, W, HS[h], BB.get(h), G2.get(g), tg, n, 1.0)[0]
    A = pd.DataFrame(A); print(A.shape[1], "versions"); pd.to_pickle(A, D / "shield_grid.pkl"); a = A["2006":]
    S = pd.DataFrame({c: st(a[c]) for c in a}).T; S["dd16"] = [st(a[c]["2016":])["dd"] for c in a]; S["ret/dd"] = S.cagr / S.dd
    print(S.sort_values("ret/dd", ascending=False).head(12).to_string()); print(S.groupby(level=[0, 1])[["cagr", "sr", "dd"]].mean().round(2).to_string())
