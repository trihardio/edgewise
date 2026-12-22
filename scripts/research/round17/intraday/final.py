"""Frozen candidate "Crowded Flush": python final.py d (design) | s (sealed, once, after FREEZE.md) | causal (truncation proof on design)."""
import json
import sys

import flush as F
import flush3 as F3
import hx
import numpy as np
import pandas as pd

K, TOP, Q, H, T, STOP_ATR, RISK = 3.0, 100, .2, 24, 3, 5.0, .10
SP = {"d": (hx.START, 3.5), "s": (pd.Timestamp("2024-01-01", tz="UTC"), 35 / 12)}


def events(D):
    ev = F.signal(D, TOP, K)[1]
    return ev[F3.crowd(D, TOP)[ev] > 0]


def paths(D, tag, tr):
    """15m bars of each coin trade, 24h ATR at the decision, funding over the hold."""
    b = pd.Timestamp("2024-01-01", tz="UTC") if tag == "d" else pd.Timestamp("2026-12-01", tz="UTC")
    A, atr = np.full((len(tr), 97, 4), np.nan), np.full(len(tr), np.nan)
    M = hx.load(tag, ("high", "low", "close"))
    pc = M["close"].shift(1)
    AT = (np.maximum(M["high"], pc) - np.minimum(M["low"], pc)).rolling(24, min_periods=20).mean().to_numpy()
    for j, g in tr.groupby("j"):
        ex, sym = D.cols[j].split(":")
        d = pd.read_parquet(hx.HERE.parents[1] / f"round16/p2_data/{ex}/15m/{sym}.parquet", columns=["open", "high", "low", "close"],
                            filters=[("time", ">=", D.T[0]), ("time", "<", b)])
        d = d[~d.index.duplicated()]
        w = pd.DatetimeIndex(np.concatenate([(D.T[t] + pd.Timedelta(hours=1) + pd.timedelta_range("0min", periods=97, freq="15min")).values for t in g.t])).tz_localize("UTC")
        A[g.index] = d.reindex(w).to_numpy().reshape(len(g), 97, 4)
        atr[g.index] = AT[g.t, j]
    return A, atr


def trade(D, tag, tr, kc=1.0):
    """Buy limit one tick under the open for 1h, then market; stop 5 ATR; out after 24h. Returns net %, R."""
    A, atr = paths(D, tag, tr)
    o = A[:, 0, 0]
    q = np.sort(A.reshape(len(A), -1), axis=1)
    dq = np.diff(q, axis=1)
    dq[~(dq > q[:, 1:] * 1e-9)] = np.nan
    tick = np.nanmin(np.where(np.isfinite(dq), dq, np.nan), axis=1)
    L = o - tick
    f = A[:, :4, 2] <= (L - tick)[:, None] + 1e-12
    fb = np.where(f.any(1), f.argmax(1), 4)
    ent = np.where(f.any(1), L, A[:, 4, 0])
    slip = kc * (D.side[tr.j] - 5e-4)
    st = ent - STOP_ATR * atr
    bars = np.arange(97)[None, :]
    hit = (A[:, :, 2] <= st[:, None]) & (bars >= fb[:, None]) & (bars < 96)
    lastc = pd.DataFrame(A[:, :, 3]).ffill(axis=1).to_numpy()[:, 95]
    ex = np.where(np.isfinite(A[:, 96, 0]), A[:, 96, 0], lastc)
    si = hit.argmax(1)
    ex = np.where(hit.any(1), np.minimum(st, A[np.arange(len(A)), si, 0]), ex)
    fu = D.cf[tr.t + H, tr.j] - D.cf[tr.t, tr.j]
    cost = np.where(f.any(1), 2e-4 * kc, 5e-4 * kc + slip) + 5e-4 * kc + slip
    net = ex / ent - 1 - cost - fu
    return tr.assign(net=net * 100, R=net / (STOP_ATR * atr / ent), stopped=hit.any(1), filled=f.any(1),
                     entry_t=[D.T[t] + pd.Timedelta(hours=1) for t in tr.t], exit_t=[D.T[t] + pd.Timedelta(hours=1 + H) for t in tr.t], inst=[D.cols[j] for j in tr.j])


def control(D, x, n=500):
    rng = np.random.default_rng(17)
    mon = np.asarray(D.T.year * 12 + D.T.month)
    by = {m: np.nonzero(mon == m)[0] for m in np.unique(mon)}
    ti = D.T.get_indexer(x.index) - 1
    js = [F.pick(D, t, TOP, Q) for t in ti]
    return np.array([np.nanmean([F.basket(D, min(int(rng.choice(by[mon[t]])), len(D.T) - H - 2), j, H, False)[0] for t, j in zip(ti, js)]) * 100 for _ in range(n)])


def main(tag):
    start, yrs = SP[tag]
    D = F.prep(tag, start)
    x = F.run(D, top=TOP, q=Q, H=H, T=T, hedge=False, ev=events(D))
    c = control(D, x)
    s = F.stats(x, T, yrs) | dict(baskets=len(x), days=x.index.floor("D").nunique(), rnd=c.mean(), rnd95=np.percentile(c, 95), pct=(c < x.g.mean()).mean() * 100)
    ti = D.T.get_indexer(x.index) - 1
    tr = pd.DataFrame([(t, j) for t in ti for j in F.pick(D, t, TOP, Q)], columns=["t", "j"])
    z = trade(D, tag, tr).dropna(subset=["net"])
    z2 = trade(D, tag, tr, 2.0).dropna(subset=["net"])
    w, l = z.net[z.net > 0].mean(), -z.net[z.net <= 0].mean()
    d = z.groupby(z.entry_t.dt.floor("D")).net.sum().sort_values()
    o = hx.odd(pd.DatetimeIndex(z.entry_t))
    e = dict(trades=len(z), net=z.net.mean(), net2x=z2.net.mean(), odd=z.net[o].mean(), even=z.net[~o].mean(), win=(z.net > 0).mean() * 100, be_win=l / (w + l) * 100, meanR=z.R.mean(), meanR2x=z2.R.mean(),
             stopped=z.stopped.mean() * 100, limit_filled=z.filled.mean() * 100, ex10=d.iloc[:-10].sum() / len(z), basket=z.groupby("t").net.mean().mean(),
             yr=" ".join(f"{v:+.2f}" for v in z.groupby(z.entry_t.dt.year).net.mean()))
    g0 = F.stats(F.run(D, top=TOP, q=Q, H=H, T=T, hedge=False), T, yrs)
    import lib
    a = lib.demo(z.assign(r=z.R)[["entry_t", "exit_t", "inst", "r"]].assign(entry_t=lambda q: q.entry_t.dt.tz_localize(None), exit_t=lambda q: q.exit_t.dt.tz_localize(None)), RISK)
    a["pct_yr"] = a["total_pct"] / yrs
    res = {"PRIMARY basket, market, 24h": s, "SECONDARY coin trades, bid limit 1h then market, 5 ATR stop": e, "INFO same rule without the crowded gate": g0, f"DEMO {RISK}% risk a coin": a}
    pd.concat([x.assign(net=x.g - x.c)]).to_csv(hx.HERE / f"out/final_{tag}_baskets.csv")
    z.to_csv(hx.HERE / f"out/final_{tag}_trades.csv", index=False)
    json.dump(res, open(hx.HERE / f"out/final_{tag}.json", "w"), indent=1, default=float)
    for k, v in res.items():
        print(k, "|", " ".join(f"{a}={round(b, 2) if isinstance(b, (float, np.floating)) else b}" for a, b in v.items()))


def causal():
    D = F.prep("d")
    ev = events(D)
    t0 = np.random.default_rng(3).choice(ev, 14, replace=False).tolist() + np.random.default_rng(4).choice(np.arange(5000, len(D.T) - 30), 6).tolist()
    full = hx.load("d", ("open", "close", "quote_volume", "fund"))
    ok = 0
    for t in t0:
        a = max(0, t - 24 * 100)                                   # 100 days of past, cut at the decision bar
        cut = {k: v.iloc[a:t + 1] for k, v in full.items()}
        hx_load, hx.load = hx.load, lambda *_a, **_k: cut          # same code, truncated data
        E = F.prep("d")
        hx.load = hx_load
        n = len(E.T) - 1
        fired = n in events(E)
        E.px = np.vstack([E.px, D.px[t + 1][None, :]])             # only so pick() can see that the coin still trades at the entry
        same = (list(F.pick(E, n, TOP)) == list(F.pick(D, t, TOP))) if fired else True
        ok += (fired == (t in set(ev))) and same
    print("signals recomputed on truncated data that match:", ok, "of", len(t0))


if __name__ == "__main__":
    if sys.argv[1] == "causal":
        causal()
    else:
        assert sys.argv[1] == "d" or (hx.HERE / "FREEZE.md").exists()
        main(sys.argv[1])
