"""Reviewer's own rebuild of reverse_carry from the claim text: sell a borrowed coin on spot, long the perp, decide and fill at 00:00 UTC.
Borrow cost: the lab uses lendingRate / 0.85. OKX's own borrowing rate is the field `rate` (its daily form is the `rate` of interest-rate-loan-quota)."""
import glob
import itertools
import os
import sys

sys.path.insert(0, "scripts/research/round20/review_carry")
import numpy as np
import pandas as pd

D, O = "scripts/research/round20/carry/data/", "scripts/research/round20/review_carry/data/"
IDX = pd.date_range("2024-06-01", "2026-12-21", tz="UTC")
CAP = 2 / 3
rd = lambda v, f: pd.read_parquet(D + f"p_{v}_{f}.parquet")["2024-04":]
t = pd.read_parquet(D + "tbill.parquet").tbill
TB = t.set_axis(pd.DatetimeIndex(t.index).tz_localize("UTC")).shift(1).reindex(IDX, method="ffill").to_numpy() / 36500
F = pd.read_parquet(O + "okx_f.parquet")
QUOTA = pd.read_csv(D + "okx_quota.csv").set_index("coin").quota


def lend_table(extra=True):
    """coin -> hourly frame: lend (paid to lenders), rate (paid by borrowers; NaN where the lab's file has only lend)"""
    L = {}
    for f in glob.glob(D + "borrow/*.parquet"):
        x = pd.read_parquet(f)
        L[os.path.basename(f)[:-8]] = [pd.DataFrame({"lend": x.lend, "rate": np.nan})]
    if extra and os.path.exists(O + "lend_extra.pkl"):
        for (c, a), v in pd.read_pickle(O + "lend_extra.pkl").items():
            if isinstance(v, list) and v:
                y = pd.DataFrame(v, columns=["t", "lend", "rate"])
                L.setdefault(c, []).insert(0, y.set_index(pd.to_datetime(y.pop("t"), unit="ms", utc=True)))
    out = {}
    for c, v in L.items():
        x = pd.concat(v)
        out[c] = x[~x.index.duplicated()].sort_index()
    return out


def build(L, coins, true_rate=True, fresh=2, mult=1.0, floor=.06):
    """Panels day x coin: known borrow, charged borrow, loan market open, prices, volume."""
    A = {}
    pick = {}
    for f in "ocq":
        bn, by, sp, bs, gs = (rd(v, f) for v in ("bn", "by", "spot", "bs", "gs"))
        P, S = {}, {}
        for c in coins:
            if c not in pick:
                n = {v: (x[c].notna().sum() if c in x else 0) for v, x in (("bn", bn), ("by", by))}
                m = {v: (x[c].notna().sum() if c in x else 0) for v, x in (("spot", sp), ("bs", bs), ("gs", gs))}
                pick[c] = ("bn" if n["bn"] >= n["by"] else "by", "spot" if m["spot"] > 200 else max(m, key=m.get))
            p, s = dict(bn=bn, by=by)[pick[c][0]], dict(spot=sp, bs=bs, gs=gs)[pick[c][1]]
            if c in p and c in s:
                P[c], S[c] = p[c], s[c]
        P, S = pd.DataFrame(P), pd.DataFrame(S)
        if f == "q":
            P, S = (x.rolling(30, min_periods=20).median().shift(1) for x in (P, S))
        A["P" + f], A["S" + f] = P.reindex(IDX), S.reindex(IDX)
    C = list(A["Po"].columns)
    kn, ch, op, fr = {}, {}, {}, {}
    for c in C:
        x = L[c]
        new = x.rate.notna() & (x.index >= pd.Timestamp("2026-04-14", tz="UTC")) if true_rate else pd.Series(False, x.index)
        b = (x.lend / .85).where(~new, x.rate) * mult
        d = b.groupby(b.index.floor("D")).mean().reindex(IDX)
        kn[c] = d.rolling(3, min_periods=1).mean().shift(1)
        ch[c] = d.ffill(limit=10)
        last = pd.DataFrame({"b": b, "lend": x.lend, "util": (x.lend / x.rate).where(new)}).groupby(x.index.floor("D")).last().reindex(IDX).ffill(limit=fresh - 1).shift(1)
        ceil = np.abs(last.lend.to_numpy()[:, None] - np.array([1., 2., 3.65])).min(1) < .003
        op[c] = (last.b > floor) & ~ceil
        fr[c] = last.util
    A.update(known=pd.DataFrame(kn), charge=pd.DataFrame(ch), open=pd.DataFrame(op), util=pd.DataFrame(fr), F=F.reindex(columns=C))
    A = {k: v[C].to_numpy(float) for k, v in A.items()}
    A["C"], A["Q"], A["pick"] = C, np.array([QUOTA.get(c, 0.) for c in C]), pick
    return A


def signal(A, N):
    f = pd.DataFrame(-A["F"])
    m = lambda n: f.rolling(n, min_periods=n).mean().shift(1)
    s = m(1) if N == 1 else m(3) if N == 3 else np.minimum(m(3), m(N))
    return s.to_numpy()


def run(A, N=1, slots=5, hold=5, leave=0., buf=.005, side=.0052, acct=2e4, t0="2024-07-01", trades=None, maxutil=None, lag=0, gross_cap=1.0):
    C, sg = A["C"], signal(A, N)
    kn, op, ut = A["known"], A["open"], A["util"]
    if lag:
        sg, kn, op, ut = (np.r_[np.full((lag, len(C)), np.nan), x[:-lag]] for x in (sg, kn, op, ut))
    edge = sg - kn / 365
    with np.errstate(all="ignore"):
        ok = (A["Pq"] > 5e6) & (A["Sq"] > 1e6) & (np.abs(np.roll(A["Pc"], 1, 0) / np.roll(A["Sc"], 1, 0) - 1) < .03) & (np.nan_to_num(op) > 0) & (A["Po"] > 0) & (A["So"] > 0)
        if maxutil:
            ok &= ~(ut >= maxutil)
    eq, H, out = 1., [], []
    i0 = IDX.get_loc(pd.Timestamp(t0, tz="UTC"))
    for d in range(i0, len(IDX)):
        if d > i0:
            used = sum(h["q"] * h["S"] * CAP for h in H)
            pnl, keep = max(eq - used, 0) * TB[d - 1], []
            for h in H:
                c = h["c"]
                So, Po = A["So"][d, c], A["Po"][d, c]
                dead = not (So > 0 and Po > 0)
                if dead:
                    So, Po = A["Sc"][d - 1, c], A["Pc"][d - 1, c]
                So, Po = So if So > 0 else h["S"], Po if Po > 0 else h["P"]
                fu, bo = np.nan_to_num(A["F"][d - 1, c]), A["charge"][d - 1, c]
                bo = (h["b"] if np.isnan(bo) else bo)
                h["b"] = bo
                a, b, g = -fu * h["q"] * h["P"], bo / 365 * h["q"] * h["S"], h["q"] * ((Po - h["P"]) - (So - h["S"]))
                pnl += a - b + g
                h["fund"] += a; h["bor"] += b; h["gap"] += g; h["S"], h["P"] = So, Po
                if dead:
                    x = side * h["q"] * So; pnl -= x; h["cost"] += x; h["out"] = d; h["why"] = "dead"
                    if trades is not None: trades.append(h)
                else:
                    keep.append(h)
            H = keep
            out.append(pnl / eq)
            eq += pnl
        if d == len(IDX) - 1:
            break
        fee = 0.
        for h in list(H):
            e = edge[d, h["c"]]
            if np.isnan(e) and not np.isnan(sg[d, h["c"]]): e = sg[d, h["c"]] - h["b"] / 365
            if not e >= leave * TB[d] * CAP:
                x = side * h["q"] * h["S"]; fee += x; h["cost"] += x; h["out"] = d; h["why"] = "leave"; H.remove(h)
                if trades is not None: trades.append(h)
        used = sum(h["q"] * h["S"] * CAP for h in H)
        val = np.where(ok[d], edge[d] * hold - 2 * side - buf - TB[d] * hold * CAP, np.nan)
        held = {h["c"] for h in H}
        for c in np.argsort(-np.nan_to_num(val, nan=-9)):
            if not val[c] > 0 or len(H) >= slots or used > gross_cap * eq * (1 - .3 / slots): break
            if c in held: continue
            v = min(eq / slots, eq - used) / CAP
            v = min(v, A["Q"][c] * A["So"][d, c] / acct) if acct else v
            if v <= 0: continue
            q = v / A["So"][d, c]; x = side * v; fee += x; used += v * CAP
            H.append(dict(c=c, q=q, S=A["So"][d, c], P=A["Po"][d, c], n0=v, d0=d, fund=0., bor=0., gap=0., cost=x, b=kn[d, c], util=ut[d, c]))
        if out: out[-1] = (1 + out[-1]) * (1 - fee / eq) - 1
        eq -= fee
    if trades is not None:
        for h in H: h["out"] = d; h["why"] = "end"; trades.append(h)
    return pd.Series(out, IDX[i0:-1])


def stats(r):
    e = (1 + r).cumprod(); t = pd.Series(TB, IDX).reindex(r.index)
    return dict(cagr=round(float(e.iloc[-1] ** (365 / len(r)) - 1) * 100, 1), sr=round(float((r - t).mean() / (r - t).std() * 365 ** .5), 2), dd=round(float((1 - e / e.cummax().clip(lower=1)).max()) * 100, 2),
                yrs={int(y): round(float((1 + g).prod() - 1) * 100, 1) for y, g in r.groupby(r.index.year)})


def frame(T, A):
    t = pd.DataFrame(T)
    t["coin"] = [A["C"][c] for c in t.c]
    for k in ("fund", "bor", "gap", "cost"): t[k] = t[k] / t.n0 * 100
    t["net"] = t.fund - t.bor + t.gap - t.cost
    t["a"], t["b"] = [IDX[i].date() for i in t.d0], [IDX[i].date() for i in t.out]
    return t.drop(columns=["c", "q", "S", "P", "d0", "out"])


GRID = list(itertools.product((1, 3, 7, 14), (5, 10), (3, 5, 10), (0., .5), (0., .005, .01)))


def chain(A, **k):
    G = {g: run(A, N=g[0], slots=g[1], hold=g[2], leave=g[3], buf=g[4], **k) for g in GRID}
    tb = pd.Series(TB, IDX); r, pick = [], {}
    for y in (2025, 2026):
        b = max(G, key=lambda g: (G[g][:f"{y - 1}-12-31"] - tb.reindex(G[g][:f"{y - 1}-12-31"].index)).mean())
        pick[y] = b; r.append(G[b][str(y)])
    return pd.concat(r), pick, G
