"""Whale lean, step 3: honest chain (follow AND fade forms, momentum left out), lower turnover, November and December 2026 as fresh proof."""
import itertools
import json
import re

import numpy as np
import pandas as pd

import b1_whale as b1
from ev import D
from stats import log, st, yr

A, mask, nm, P, R = dict(b1.A), b1.mask, b1.nm, b1.P, b1.R
if (D / "met.jsonl").exists():  # add November and December
    m = pd.DataFrame(map(json.loads, (D / "met.jsonl").open()))
    m["day"] = pd.to_datetime(m.day)
    dec = json.loads((D / "members_dec.json").read_text())
    cols = sorted(set(mask.columns) | set(m.sym))
    for a, c in (("ttp", "ttp_last"), ("tta", "tta_last"), ("ls", "ls_last")):
        x = np.log(m.pivot(index="day", columns="sym", values=a).astype(float))
        A[c] = pd.concat([A[c][A[c].index < "2026-10-31"], x]).reindex(columns=cols)
    mask = mask.reindex(columns=cols).fillna(False)
    mask = pd.concat([mask[mask.index < "2026-10-31"], pd.DataFrame(False, sorted(m.day.unique()), cols)])
    for M, L in (("2026-11", b1.mem["2026-11"]), ("2026-12", dec)):
        k = (mask.index + pd.Timedelta("1D")).strftime("%Y-%m") == M
        mask.loc[k, [s for s in L if s in mask]] = True
    nm = {s: re.sub(r"^1(?:000)+", "", s[:-4]) for s in cols}
    o, f = b1.o, b1.f
    P = o[o.index.hour == 0].reindex(columns=[nm[s] for s in cols]).set_axis(cols, axis=1)
    fd = f.groupby(f.index.normalize()).sum().reindex(P.index).reindex(columns=[nm[s] for s in cols]).set_axis(cols, axis=1).fillna(0)
    R = ((P.shift(-1) / P - 1).clip(-.9, 3) - fd).fillna(0)
rk = lambda x: x.rank(axis=1, pct=True) - .5
sh = lambda x: x.set_axis(x.index + pd.Timedelta("1D")).reindex(P.index)
lean, size = A["ttp_last"] - A["ls_last"], A["ttp_last"] - A["tta_last"]
FACT = {}
for n in (1, 3, 7):  # smoothed over n days, inside the members
    a, b = (rk(sh(x.rolling(n, min_periods=1).mean().where(mask))) for x in (lean, size))
    FACT |= {f"lean{n}": a, f"size{n}": b, f"both{n}": rk(a + b)}
RM = R.to_numpy()


def weights(x, cut, band):
    """equal weights; a coin enters inside the best `cut` and stays until it leaves the best `cut + band`"""
    r = x.rank(axis=1, pct=True).to_numpy()
    W = np.zeros_like(r)
    L = S = np.zeros(r.shape[1], bool)
    for i in range(len(r)):
        if np.isfinite(r[i]).sum() < 15:
            L = S = np.zeros(r.shape[1], bool)
            continue
        with np.errstate(invalid="ignore"):
            L = (r[i] > 1 - cut) | (L & (r[i] > 1 - cut - band))
            S = (r[i] <= cut) | (S & (r[i] <= cut + band))
        W[i] = L / max(L.sum(), 1) / 2 - S / max(S.sum(), 1) / 2
    return W


def pay(W, cost=.0015):
    return pd.Series((W * RM).sum(1) - np.abs(np.diff(W, axis=0, prepend=0)).sum(1) * cost, P.index)


def sleeves(W, h):
    return pd.DataFrame(W).rolling(h, min_periods=1).mean().to_numpy()


if __name__ == "__main__":
    V, V2, TO = {}, {}, {}
    for k, c, b, h in itertools.product(FACT, (.1, .2, .3), (0, .1, .2), (1, 3, 7)):
        w = sleeves(weights(FACT[k], c, b), h)
        for s in (1, -1):
            n = f"{k}|{c}|{b}|{h}|{'follow' if s > 0 else 'fade'}"
            V[n], V2[n], TO[n] = pay(s * w), pay(s * w, .003), np.abs(np.diff(w, axis=0)).sum(1)[1100:].mean()
    V, V2 = (pd.DataFrame(x)[lambda x: (x.index >= "2022-12-01") & (x.index < "2026-12-23")] for x in (V, V2))
    V.astype("float32").to_parquet(D / "whale3_versions.parquet")
    V2.astype("float32").to_parquet(D / "whale3_versions2x.parquet")
    T = pd.DataFrame({k: st(V[k][V.index < "2026-11-01"]) for k in V}).T
    log("binance_whales3", [dict(name=k, **T.loc[k]) for k in T.index])
    T["to"] = pd.Series(TO)
    Q = pd.DataFrame([k.split("|") for k in T.index], T.index, ["fact", "cut", "band", "h", "side"])
    F = T[Q.side == "follow"]
    for a in ("fact", "cut", "band", "h"):
        print(a, F.groupby(Q[a]).agg(sh=("sh", "median"), cagr=("cagr", "median"), dd=("dd", "median"), to=("to", "median")).round(2).T.to_dict("list"), sorted(F.groupby(Q[a]).groups))
    print("fade median Sharpe", T[Q.side == "fade"].sh.median())
    for k in (5, 20):
        r, r2 = [], []
        for a in pd.date_range("2024-01-01", "2026-07-01", freq="6MS"):
            h = V[V.index < a]
            b = (h.mean() / h.std()).nlargest(k).index
            w = (V.index >= a) & (V.index < a + pd.DateOffset(months=6))
            r.append(V.loc[w, b].mean(axis=1))
            r2.append(V2.loc[w, b].mean(axis=1))
            if k == 5:
                print("  ", a.date(), list(b)[:3])
        r, r2 = pd.concat(r), pd.concat(r2)
        print("rolling best", k, "of", V.shape[1], st(r), yr(r), "| 2x cost", st(r2), "| Nov", round(((1 + r["2026-11"]).prod() - 1) * 100, 1), "Dec", round(((1 + r["2026-12"]).prod() - 1) * 100, 1))
        r.rename("ret").rename_axis("date").to_csv(D / f"whale3_roll{k}.csv")
    av = V[[k for k in V if k.endswith("follow")]].mean(axis=1)
    print("average of all 243 follow forms", st(av), yr(av), "Nov", round(((1 + av["2026-11"]).prod() - 1) * 100, 1), "Dec", round(((1 + av["2026-12"]).prod() - 1) * 100, 1))
