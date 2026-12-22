"""Try to break the taker + funding book on design years (2020-09 to 2023-12). Usage: audit_book.py causal|break|sizes"""
import sys

import numpy as np
import pandas as pd

import book as K

FS = {"taker7": 1, "fund3": -1}
CELLS = [(t, h) for t in (40, 80) for h in (7, 14)]     # averaged, so no best cell is picked


def ens(B, facs=FS, cells=CELLS, **kw):
    return sum(B.weights(facs, t, h, **kw) for t, h in cells) / len(cells)


def line(nm, x):
    x = x["2020-09":]
    s = K.stat(x)
    print(f"{nm:34} sr{s['sr']:5.2f} yr{s['yr']:6.1f}% dd{s['dd']:5.1f}% months+{s['mwin']:3.0f}%  " +
          " ".join(f"{y}:{v:+.0f}" for y, v in (x.groupby(x.index.year).sum() * 100).items()))


if __name__ == "__main__":
    mode = sys.argv[1]
    B = K.Book()
    W = ens(B)
    if mode == "causal":
        rng = np.random.default_rng(1)
        full = K.E.load()
        bad = 0
        for d in rng.choice(W["2021-01":].index, 6, replace=False):
            d = pd.Timestamp(d, tz="UTC") if pd.Timestamp(d).tz is None else pd.Timestamp(d)
            b = K.Book(seal=d)                                     # bars before day d only
            idx = b.P["close"].index.append(pd.DatetimeIndex([d]))  # the weight FOR day d needs one empty row
            b.F = {k: v.reindex(idx) for k, v in b.F.items()}
            b.med = b.med.reindex(idx)
            gap = (ens(b).loc[d] - W.loc[d]).abs().max()
            bad += gap > 1e-9
            print(d.date(), f"names {int((W.loc[d] != 0).sum())}, largest weight gap {gap:.1e}")
        print("CAUSAL" if not bad else "LOOKAHEAD FOUND")
    elif mode == "break":
        line("ensemble, 1x cost", B.pnl(W)); line("2x cost", B.pnl(W, 2)); line("3x cost", B.pnl(W, 3))
        line("one more day late", B.pnl(W.shift(1).fillna(0))); line("three more days late", B.pnl(W.shift(3).fillna(0)))
        line("long leg only", B.pnl(W.clip(lower=0))); line("short leg only", B.pnl(W.clip(upper=0)))
        keep = B.net
        B.net = B.ret.fillna(0); line("price only, no funding", B.pnl(W)); B.net = keep
        x = B.pnl(W)["2020-09":]
        line("without best 10 days", x.drop(x.nlargest(10).index))
        c = (W * B.net)["2020-09":].sum().sort_values(ascending=False)
        print("total %.0f%%, best 5 coins:" % (c.sum() * 100), ", ".join(f"{k.split(':')[1]} {v*100:+.0f}" for k, v in c.head(5).items()))
        line("without best 5 coins", B.pnl(W.drop(columns=c.index[:5]).reindex(columns=W.columns).fillna(0)))
    elif mode == "sizes":
        rng = np.random.default_rng(7)
        real = K.stat(B.pnl(W)["2020-09":])["sr"]
        keep, sr = {k: B.F[k] for k in FS}, []
        for _ in range(40):                                        # same coins, same turnover: swap identities
            p = rng.permutation(W.shape[1])
            for k in FS:
                B.F[k] = pd.DataFrame(keep[k].to_numpy()[:, p], keep[k].index, keep[k].columns)
            sr.append(K.stat(B.pnl(ens(B, cells=[(80, 7)]))["2020-09":])["sr"])
        B.F.update(keep)
        print(f"real {real:.2f} | shuffled identities: mean {np.nanmean(sr):.2f}, 95th pct {np.nanpercentile(sr, 95):.2f}, max {np.nanmax(sr):.2f}")
        for q in (.1, .2, .3, .5):
            line(f"slice q={q}", B.pnl(ens(B, q=q)))
        line("equal weight", B.pnl(ens(B, iv=False)))
