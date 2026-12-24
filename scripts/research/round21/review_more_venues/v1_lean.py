"""Reviewer's own rebuild of lean_okx_listed from the claim text. Binance and Gate ratios, members, opens, funding: the round 20 reviewer's panel.
OKX ratios: the raw rubik files the lab fetched. OKX listing dates: first and last stamp of OKX's funding archive. Written before the lab's code was opened."""
import json, re, sys
from pathlib import Path
import numpy as np, pandas as pd

H = Path(__file__).resolve().parent
RS = H.parents[1]
Z = np.load(RS / "round20/review_insider_crypto/data/panel.npz", allow_pickle=True)
grid, days, C = pd.DatetimeIndex(Z["grid"]), pd.DatetimeIndex(Z["days"]), [str(c) for c in Z["coins"]]
O, F, M = Z["O"].astype("float64"), Z["F"].astype("float64"), Z["M"]
i0 = int(np.searchsorted(days, pd.Timestamp("2024-03-01")))
strip = {c: re.sub(r"^1(?:000)+", "", c[:-4]) for c in C}
LAB = RS / "round21/more_venues/data"


def raw_okx():
    out = {k: {} for k in ("ttp", "tta", "ls")}
    for c in C:
        p = next((q for q in (RS / f"round20/insider_crypto/data/okx/{strip[c]}.parquet", LAB / f"okx/{strip[c]}.parquet") if q.exists()), None)
        if p is not None:
            x = pd.read_parquet(p); x["v"] = pd.to_numeric(x.v, errors="coerce")
            for k, g in x.groupby("col"):
                out[k][c] = g.drop_duplicates("t").set_index("t").v
    return {k: pd.DataFrame(v).sort_index() for k, v in out.items()}


def okx_shift(R, cut):
    """Stamps up to `cut` are the end of the day: move them back one day. Result is on `days` x C."""
    out = {}
    for k, x in R.items():
        a, b = x[x.index <= cut].copy(), x[x.index > cut]
        a.index = a.index - pd.Timedelta(days=1)
        y = pd.concat([a, b]); y = y[~y.index.duplicated(keep="last")]
        out[k] = y.reindex(index=days, columns=C).to_numpy("float64")
    return out


def listed():
    """day x coin: OKX had a USDT swap at the fill (04:00 UTC of D+1)."""
    fill = (days + pd.Timedelta(days=1, hours=4)).as_unit("ms").asi8
    L, live = np.zeros((len(days), len(C)), bool), json.loads((LAB / "lists/okx.json").read_text())
    live = live.get("data", live) if isinstance(live, dict) else live
    now = {x["instId"].split("-")[0]: int(x["listTime"]) for x in live if x["instId"].endswith("-USDT-SWAP")}
    n = dict(arch=0, live_only=0)
    for j, c in enumerate(C):
        s = strip[c]; p = RS / f"round20/carry/data/okx_fund/{s}.parquet"
        a = b = None
        if p.exists():
            t = pd.read_parquet(p, columns=["funding_time"]).funding_time.astype("int64"); a, b = int(t.min()), int(t.max()); n["arch"] += 1
        if s in now:
            b = 2**62
            if a is None: a = now[s]; n["live_only"] += 1
        if a is not None: L[:, j] = (fill >= a) & (fill <= b)
    print("okx listing", n, "live swaps", len(now), "| members on OKX by year", {y: round(float((L & M)[days.year == y].sum() / M[days.year == y].sum()), 2) for y in (2024, 2025, 2026)})
    return L


rk = lambda x: pd.DataFrame(x).rank(axis=1, pct=True).to_numpy()


def facts(d, mask, late=0):
    a, b, c = (pd.DataFrame(np.where(d[k] > 0, d[k], np.nan)).shift(late) for k in ("ttp", "tta", "ls"))
    lean, size, o = np.log(a) - np.log(c), np.log(a) - np.log(b), {}
    for n in (1, 3, 7):
        l, s = (rk(np.where(mask, x.rolling(n, min_periods=1).mean(), np.nan)) for x in (lean, size))
        o |= {("lean", n): l, ("size", n): s, ("both", n): rk(l + s)}
    return o


def price(hour=4):
    P = pd.DataFrame(O).ffill().to_numpy(); n = len(days)
    i = pd.Series(range(len(grid)), grid).reindex(days + pd.Timedelta(days=1, hours=hour)).to_numpy()
    r, f, can = np.zeros((n, len(C))), np.zeros((n, len(C))), np.zeros((n, len(C)), bool)
    for t in range(n):
        if np.isfinite(i[t]):
            a = int(i[t]); b = min(a + 6, len(grid) - 1); can[t] = O[a] > 0
            r[t] = np.where(P[a] > 0, P[b] / P[a] - 1, 0); f[t] = np.nansum(F[a:b], 0)
    return np.nan_to_num(r), f, can


def avg_book(sig, can):
    """Average target weights of the 27 versions of one fact: share 10/20/30, band 0/10/20, hold 1/3/7. sig: day x coin."""
    q = rk(np.where(can, sig, np.nan)); n, k = q.shape; tot = np.zeros((n, k))
    for c in (.1, .2, .3):
        for band in (0, .1, .2):
            W = np.zeros((n, k)); L = S = np.zeros(k, bool)
            for t in range(i0, n):
                x = q[t]; ok = x == x
                if ok.sum() < 20: L = S = np.zeros(k, bool); continue
                L = ok & ((x > 1 - c) | (L & (x > 1 - c - band))); S = ok & ((x <= c) | (S & (x <= c + band)))
                W[t] = L / max(L.sum(), 1) / 2 - S / max(S.sum(), 1) / 2
            for h in (1, 3, 7):
                tot += pd.DataFrame(W).rolling(h, min_periods=1).mean().to_numpy() / 27
    return tot


def weights(venues, mask, can, late=0):
    """venues: list of ratio dicts. Rank of a venue that has no value for a coin is replaced by the mean rank of the others."""
    fs = [facts(v, mask, late) for v in venues]; W = 0
    for key in fs[0]:
        with np.errstate(all="ignore"):
            import warnings; warnings.simplefilter("ignore")
            W = W + avg_book(np.nanmean([f[key] for f in fs], 0), can) / 9
    return W


def pnl(W, r, f, cost=.0015, drift=True):
    n = len(days); out = np.zeros(n); prev = np.zeros(W.shape[1]); turn = np.zeros(n)
    for t in range(i0, n):
        turn[t] = np.abs(W[t] - prev).sum(); g = (W[t] * (r[t] - f[t])).sum(); out[t] = g - turn[t] * cost
        prev = W[t] * (1 + r[t]) / (1 + out[t]) if drift else W[t]
    s = pd.Series(out, days + pd.Timedelta(days=1)); return s[i0:], turn[i0:]


def stat(x):
    e = (1 + x).cumprod()
    return f"cagr {100*(e.iloc[-1]**(365/len(x))-1):6.1f} sr {x.mean()/x.std()*365**.5:5.2f} dd {100*(1-e/e.cummax().clip(lower=1)).max():5.1f} win {100*(x>0).mean():.0f} | " + " ".join(f"{y} {100*((1+g).prod()-1):+.1f}" for y, g in x.groupby(x.index.year)) + f" | Q4 {100*((1+x['2026-10':]).prod()-1):+.1f} Dec {100*((1+x['2026-12':]).prod()-1):+.1f}"


def chain(R, first="2024-04-01", pts=("2025-01-01", "2025-07-01", "2026-01-01", "2026-07-01")):
    pts = [pd.Timestamp(p) for p in pts]; out, pick = [], []
    for a, b in zip(pts, pts[1:] + [R.index[-1] + pd.Timedelta(days=1)]):
        p = R[(R.index >= first) & (R.index < a - pd.Timedelta(days=1))]; k = (p.mean() / p.std()).idxmax()
        out.append(R.loc[(R.index >= a) & (R.index < b), k]); pick.append(k)
    return pd.concat(out), pick


if __name__ == "__main__":
    r, f, can = price(); X0 = raw_okx(); L = listed()
    X = okx_shift(X0, pd.Timestamp("2026-08-07"))
    B, G = ({k: Z[f"{e}_{k}"].astype("float64") for k in ("ttp", "tta", "ls")} for e in "BG")
    print("filtered member days with Gate / OKX values, 2025-26", [round(float((np.isfinite(v["ttp"]) & L & M)[days.year >= 2025].sum() / (L & M)[days.year >= 2025].sum()), 3) for v in (G, X)])
    ML = M & L
    sets = {"B": ([B], M), "G": ([G], M), "BG": ([B, G], M), "B.okx": ([B], ML), "G.okx": ([G], ML), "BG.okx": ([B, G], ML), "GX": ([G, X], ML), "BGX": ([B, G, X], ML), "BX": ([B, X], ML)}
    W = {k: weights(*v, can) for k, v in sets.items()}
    np.savez_compressed(H / "data/w.npz", **{k: v.astype("float32") for k, v in W.items()})
    np.savez_compressed(H / "data/rf.npz", r=r, f=f, can=can, L=L)
    R = pd.DataFrame({k: pnl(w, r, f)[0] for k, w in W.items()}); R.to_parquet(H / "data/R.parquet")
    for k in R: print(f"{k:7s}", stat(R.loc["2025":"2026-12-21", k]), "| 2024 Apr-Dec %+.1f" % (100 * ((1 + R.loc["2024-04":"2024-12", k]).prod() - 1)))
    c, pick = chain(R); print("CHAIN", pick, stat(c[:"2026-12-21"])); c.to_csv(H / "data/chain.csv")
