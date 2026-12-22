"""Round 17 flow book: long the coins being bought (taker flow, near highs) that are cheap to hold, short the opposite.

Weights for day d use bars closed by the end of day d-1 and trade at d's open (00:00 UTC). A book held H days is H
overlapping daily tranches. P&L = weight x open-to-open return, minus funding stamped in (d 00:00, d+1 00:00], minus
costs on every change of weight (taker 0.05% + slippage 2 bps majors / 10 bps the rest, a side).
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "round16/p2_crypto"))
import edge_map as E  # noqa: E402

MAJ = {"BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "XRPUSDT"}
SEAL = pd.Timestamp("2024-01-01", tz="UTC")


def fund_pnl(P):
    p = HERE / "data/fund_pnl.parquet"
    if not p.exists():
        import lib
        d = {}
        for key in P["close"].columns:
            f = lib.funding(*key.split(":"))
            if f is not None and len(f):
                i = pd.DatetimeIndex(f.index)
                i = i.tz_localize("UTC") if i.tz is None else i
                # stamps carry a few ms of jitter: round first, then 00:00 belongs to the day that just ended
                d[key] = pd.Series(f.to_numpy(float), idx := (i.round("min") - pd.Timedelta(minutes=1)).floor("D")).groupby(idx).sum()
        pd.DataFrame(d).sort_index().astype(np.float32).to_parquet(p)
    return pd.read_parquet(p).reindex(index=P["close"].index, columns=P["close"].columns).astype(float)


class Book:
    def __init__(self, seal=SEAL):
        P = E.load()
        fp = fund_pnl(P)
        if seal is not None:                      # nothing at or after the seal is even in memory
            P = {k: v[v.index < seal] for k, v in P.items()}
            fp = fp[fp.index < seal]
        self.P, self.F = P, E.features(P)[0]
        o, c = P["open"], P["close"]
        self.ret = (o.shift(-1) / o - 1).fillna(c / o - 1)
        self.net = self.ret.fillna(0) - fp.fillna(0)
        self.med = P["qv"].rolling(30, min_periods=15).median()
        self.side = pd.Series([5e-4 + (2e-4 if k.split(":")[1] in MAJ else 1e-3) for k in c.columns], c.columns)

    def weights(self, facs, top=40, H=7, q=.2, min_qv=2e6, iv=True, legs="both"):
        U = (self.med.rank(axis=1, ascending=False) <= top) & (self.med >= min_qv) & (self.F["age"] >= 30)
        S, n = 0, 0
        for f, sg in facs.items():
            S, n = S + sg * (self.F[f].where(U).rank(axis=1, pct=True) - .5).fillna(0), n + self.F[f].where(U).notna()
        S = S.where(U & (n == len(facs)))
        rk = S.rank(axis=1, pct=True)
        w = 1 / self.F["vol30"].clip(lower=.01) if iv else S.notna().astype(float)
        L, K = w.where(rk > 1 - q), w.where(rk <= q)
        L, K = L.div(L.sum(axis=1), axis=0).fillna(0), K.div(K.sum(axis=1), axis=0).fillna(0)
        ok = (S.notna().sum(axis=1) >= 15).astype(float)
        T = {"both": .5 * L - .5 * K, "long": L, "short": -K}[legs].mul(ok, axis=0)
        return T.rolling(H, min_periods=1).mean().shift(1).fillna(0)

    def pnl(self, W, k=1.0):
        dW = W.diff().abs().fillna(W.abs())
        return (W * self.net).sum(axis=1) - k * (dW * self.side).sum(axis=1)


def stat(x):
    x = x[x.ne(0).cummax()]
    if len(x) < 60:
        return dict(sr=np.nan)
    eq = (1 + x).cumprod()
    m = x.resample("ME").sum()
    return dict(sr=x.mean() / x.std() * np.sqrt(365), yr=x.mean() * 36500, dd=-(eq / eq.cummax() - 1).min() * 100, mwin=(m > 0).mean() * 100)


def odd(i):
    return i.quarter % 2 == 1


if __name__ == "__main__":
    B = Book()
    base = {"taker7": 1, "fund3": -1, "high90": 1, "clv": 1}
    sets = {"flow4": base, "taker+fund": {"taker7": 1, "fund3": -1}, "taker": {"taker7": 1}, "fund": {"fund3": -1},
            "high+clv": {"high90": 1, "clv": 1}, "no_taker": {"fund3": -1, "high90": 1, "clv": 1}}
    rows = []
    for nm, fs in sets.items():
        for top in (40, 80, 150):
            for H in (3, 7, 14):
                W = B.weights(fs, top, H)
                x = B.pnl(W)["2020-09":]
                a, b, g = stat(x[odd(x.index)]), stat(x[~odd(x.index)]), stat(x)
                g2 = stat(B.pnl(W, 2)["2020-09":])
                ys = " ".join(f"{v:+.0f}" for v in x.groupby(x.index.year).sum() * 100)
                rows.append((nm, top, H, a["sr"], b["sr"], g["sr"], g2["sr"], g["yr"], g["dd"], g["mwin"], W.diff().abs().sum(axis=1)["2020-09":].mean() * 100, ys))
    t = pd.DataFrame(rows, columns="set top H sr_odd sr_even sr sr_2x yr% dd% mwin% turn%/d by_year".split())
    t.to_csv(HERE / "out/book_v1.csv", index=False)
    print(t.round(2).to_string(index=False))
