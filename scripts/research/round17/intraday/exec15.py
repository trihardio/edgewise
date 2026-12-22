"""R-F execution: market vs limit on 15m bars. python exec15.py cache | study
Fill: a buy limit fills when a bar's low is at least one tick BELOW it (sell: high one tick above). Maker 0.02%, no slippage on the entry; a bar that opens
beyond the limit fills at the limit. Exit for every variant: market order 24h after the signal, so only the entry differs."""
import sys

import flush as F
import flush3 as F3
import hx
import numpy as np
import pandas as pd

N = 97
TAG = sys.argv[2] if len(sys.argv) > 2 else "d"
OUT = hx.HERE / f"cache/exec_{TAG}.npz"
A0, B0 = (hx.START, "2024-01-01") if TAG == "d" else (pd.Timestamp("2024-01-01", tz="UTC"), "2026-12-01")


def signals(D):
    rng = np.random.default_rng(5)
    ev = F.signal(D, 100, 3.0)[1]
    ev = [t for t in ev[F3.crowd(D)[ev] > 0] if t + 26 < len(D.T)]
    rows = [("flush", t, j, 1) for t in ev for j in F.pick(D, t, 100)]
    mon = np.asarray(D.T.year * 12 + D.T.month)
    for t in ev:
        c = np.nonzero(mon == mon[t])[0]
        s = int(min(rng.choice(c), len(D.T) - 27))
        rows += [("random", s, j, 1) for j in F.pick(D, t, 100) if D.U[100][s, j]]
    if TAG == "s":                       # the flow signal is the lead's route: its sealed years are not read here
        return pd.DataFrame(rows, columns=["sig", "t", "j", "side"])
    P = hx.load(TAG, ("quote_volume", "taker"))
    net = ((2 * P["taker"] - 1) * P["quote_volume"]).rolling(168, min_periods=134).sum() / P["quote_volume"].rolling(168, min_periods=134).sum()
    f3 = pd.DataFrame(np.diff(D.cf, axis=0, prepend=0)).rolling(72).sum().to_numpy()
    for t in np.nonzero((D.T.hour == 23) & (D.T >= D.start) & (D.T.dayofyear % 3 == 0))[0]:
        if t + 26 >= len(D.T):
            continue
        ok = D.U[40][t] & np.isfinite(net.iloc[t].to_numpy()) & (D.cls != "meme")
        j = np.nonzero(ok)[0]
        s = pd.Series(net.iloc[t].to_numpy()[j]).rank(pct=True) - pd.Series(f3[t][j]).rank(pct=True)
        o = j[np.argsort(s.to_numpy(), kind="stable")]
        k = max(3, len(j) // 5)
        rows += [("flow", t, x, 1) for x in o[-k:]] + [("flow", t, x, -1) for x in o[:k]]
    return pd.DataFrame(rows, columns=["sig", "t", "j", "side"])


def cache():
    D = F.prep(TAG, A0)
    s = signals(D)
    A = np.full((len(s), N, 4), np.nan)
    atr = np.full(len(s), np.nan)
    H = hx.load(TAG, ("high", "low", "close"))
    pc = H["close"].shift(1)
    tr = np.maximum(H["high"], pc) - np.minimum(H["low"], pc)
    AT = tr.rolling(24, min_periods=20).mean().to_numpy()
    for j, g in s.groupby("j"):
        ex, sym = D.cols[j].split(":")
        d = pd.read_parquet(F.hx.HERE.parents[1] / f"round16/p2_data/{ex}/15m/{sym}.parquet", columns=["open", "high", "low", "close"], filters=[("time", "<", pd.Timestamp(B0, tz="UTC"))])
        d = d[~d.index.duplicated()]
        want = pd.DatetimeIndex(np.concatenate([(D.T[t] + pd.Timedelta(hours=1) + pd.timedelta_range("0min", periods=N, freq="15min")).values for t in g.t])).tz_localize("UTC")
        A[g.index] = d.reindex(want).to_numpy().reshape(len(g), N, 4)
        atr[g.index] = AT[g.t, j]
    np.savez_compressed(OUT, A=A, atr=atr, sig=s.sig.to_numpy(str), t=s.t, j=s.j, side=s.side, slip=D.side[s.j] - 5e-4, when=D.T[s.t].as_unit("ns").asi8)
    print(s.sig.value_counts().to_dict(), "missing first bar", int(np.isnan(A[:, 0, 0]).sum()))


def study():
    Z = np.load(OUT)
    A, sd, slip = Z["A"], Z["side"], Z["slip"]
    B = np.where(sd[:, None, None] > 0, A, -A[:, :, [0, 2, 1, 3]])          # shorts mirrored: B is a buyer's view in signed prices
    v = np.abs(A.reshape(len(A), -1))
    q = np.sort(v, axis=1)
    dq = np.diff(q, axis=1)
    dq[~(dq > q[:, 1:] * 1e-9)] = np.nan
    tick = np.nanmin(dq, axis=1)                                             # smallest price step seen in the 24h window
    o, ex = B[:, 0, 0], B[:, 96, 0]
    ex = np.where(np.isfinite(ex), ex, np.nanmax(np.where(np.arange(N) == np.isfinite(B[:, :, 3]).sum(1, keepdims=True) - 1, B[:, :, 3], np.nan), axis=1))
    P0 = np.abs(o)
    mk = (ex - o) / P0 - 2 * (5e-4 + slip)
    rows = []
    for s in [k for k in ("flush", "flow", "random") if (Z["sig"] == k).any()]:
        m = (Z["sig"] == s) & np.isfinite(mk) & np.isfinite(Z["atr"])
        rows.append((s, "market", m.sum(), 100, mk[m].mean() * 100, mk[m].mean() * 100, np.nan, mk[m].mean() * 100, 0))
        for nm, k, w in [("bid 1h", 0, 4), ("bid 4h", 0, 16), ("bid 8h", 0, 32), ("0.5 ATR 8h", .5, 32), ("1 ATR 8h", 1, 32), ("2 ATR 8h", 2, 32), ("3 ATR 24h", 3, 96)]:
            L = o - np.where(k, k * Z["atr"], tick)
            fill = (B[:, :w, 2] <= (L - tick)[:, None] + 1e-12).any(1)
            r = (ex - L) / np.abs(L) - (2e-4 + 5e-4 + slip)
            f, u = m & fill, m & ~fill
            tot = np.where(fill, r, 0)[m].mean() * 100
            chase = np.where(fill, r, np.nan)
            late = B[np.arange(len(B)), min(w, 95), 0]
            chase = np.where(fill, r, (ex - late) / np.abs(late) - 2 * (5e-4 + slip))[m]
            rows.append((s, nm, m.sum(), f.sum() / m.sum() * 100, r[f].mean() * 100, mk[f].mean() * 100, mk[u].mean() * 100, tot, np.nanmean(chase) * 100))
    t = pd.DataFrame(rows, columns="signal entry n fill% filled_net same_by_market unfilled_by_market per_signal then_market".split())
    t.to_csv(hx.HERE / f"out/exec_{TAG}.csv", index=False)
    print(t.round(2).to_csv(index=False, sep=";"))


if __name__ == "__main__":
    cache() if sys.argv[1] == "cache" else study()
