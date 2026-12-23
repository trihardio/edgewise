"""Reviewer's own account for Team & Fund Exit: units held bar by bar, real funding, hedge, 1x limit. Works on any list of (t, coin, usd, team)."""
import itertools, re, sys
from pathlib import Path

import numpy as np
import pandas as pd

H = Path(__file__).resolve().parent
Z = np.load(H / "data/full.npz", allow_pickle=True)
G = pd.DatetimeIndex(Z["grid"])
name = [re.sub(r"^1(?:000)+", "", str(c)[:-4]) for c in Z["coins"]]
use = [i for i, n in enumerate(name) if n not in name[:i]]
C = [name[i] for i in use]
O, Q, F = (Z[k][:, use].astype("float64") for k in ("O", "Q", "F"))
P = pd.DataFrame(O).ffill().to_numpy()                       # a coin that stopped trading keeps its last price
O[pd.DataFrame(Q).rolling(6, min_periods=1).sum().to_numpy() == 0] = np.nan   # flat bars after a delisting are not a market
DV = pd.DataFrame(Q).fillna(0).rolling(180, min_periods=60).mean().shift(1).to_numpy() * 6
R7 = P / np.roll(P, 42, 0) - 1
R7[:42] = np.nan
J = {c: i for i, c in enumerate(C)}
BE = (J["BTC"], J["ETH"])
NOT = {"BTC", "ETH", "SOL", "USDC", "FDUSD", "TUSD", "BUSD", "USDE", "USD1"}


def prep(E, wait=10, minv=2e6):
    E = E[E.coin.isin(J) & ~E.coin.isin(NOT)].copy()
    E["j"] = E.coin.map(J)
    E["i"] = G.searchsorted((E.t + pd.Timedelta(minutes=wait)).to_numpy())
    E = E[E.i < len(G) - 1]
    ok = np.isfinite(O[E.i, E.j]) & (DV[E.i, E.j] > minv)
    return E[ok].sort_values("t")


def hedge(i, j, kind):
    if kind == "btceth":
        return [(BE[0], .5), (BE[1], .5)]
    q = np.where(np.isfinite(O[i]) & (DV[i] > 5e6), DV[i], np.nan)
    q[j] = np.nan
    if kind == "top30":
        k = np.argsort(-np.nan_to_num(q))[:30]
    else:
        d = np.where(np.isfinite(q), np.abs(R7[i] - R7[j]), np.inf)
        k = np.argsort(d)[:10]
    return [(int(a), 1 / len(k)) for a in k]


def run(E, hold=(42,), kind="btceth", side=-1, size=.1, cost=.0015, cheap=.0007, late=0, stop=None, slow=1):
    """hold: bars, the trade is split equally over them. Returns the equity at each bar open and the trade list."""
    n = len(G)
    eq, hist = 1.0, np.ones(n)
    fee = np.full(len(C), cost)
    fee[list(BE)] = cheap
    U = np.zeros(len(C))                                      # units by coin
    ends, busy, gross, tr = {}, {}, [], []
    ev = {}
    for e in E.itertuples():
        ev.setdefault(e.i + late, []).append(e)
    for i in range(n):
        if i:
            eq += float(np.nansum(U * (P[i] - P[i - 1]))) - float(np.nansum(U * P[i - 1] * F[i - 1]))
        if stop:                                              # seen at one 4-hour open, closed `slow` opens later
            for b_ in list(ends):
                for leg in list(ends[b_]):
                    if not leg.get("out") and b_ > i + slow and side * (P[i, leg["j"]] / leg["p"] - 1) < -stop:
                        leg["out"] = True
                        ends[b_].remove(leg)
                        ends.setdefault(i + slow, []).append(leg)
        for leg in ends.pop(i, []):
            for a, u in leg["u"]:
                U[a] -= u
                eq -= abs(u) * P[i, a] * fee[a]
            gross.remove(leg)
        for e in ev.get(i, []):
            if busy.get(e.j, -1) > i or not np.isfinite(O[i, e.j]):
                continue
            if sum(g["n"] for g in gross) / eq + size > 1.0001:
                continue
            hd = hedge(i, e.j, kind)
            for b in hold:
                m = size * eq / len(hold)
                u = [(e.j, side * m / P[i, e.j])] + [(a, -side * m * w / P[i, a]) for a, w in hd]
                for a, x in u:
                    U[a] += x
                    eq -= abs(x) * P[i, a] * fee[a]
                leg = {"u": u, "n": m, "j": e.j, "p": P[i, e.j]}
                gross.append(leg)
                ends.setdefault(min(i + b, n - 1), []).append(leg)
            busy[e.j] = i + max(hold)
            k = slice(i, min(i + max(hold), n - 1))
            z = min(i + max(hold), n - 1)
            ret = lambda a: P[z, a] / P[i, a] - 1 - np.nansum(P[k, a] / P[i, a] * F[k, a])
            tr.append((G[i], C[e.j], side * (ret(e.j) - sum(w * ret(a) for a, w in hd)) - 2 * cost - 2 * sum(w * fee[a] for a, w in hd)))
        hist[i] = eq
    return pd.Series(hist, G), pd.DataFrame(tr, columns=["t", "coin", "r"])


def daily(h, a, b="2026-12-23"):
    d = h.resample("D").last().pct_change()
    return d[(d.index >= a) & (d.index < b)]


def stat(x):
    e = (1 + x).cumprod()
    return dict(cagr=round(float(100 * (e.iloc[-1] ** (365 / len(x)) - 1)), 1), sharpe=round(float(x.mean() / x.std() * 365 ** .5), 2), dd=round(float(100 * (1 - e / e.cummax()).max()), 1),
                yr={int(y): round(float(100 * ((1 + g).prod() - 1)), 1) for y, g in x.groupby(x.index.year)})


def tr_stat(t):
    w = t.groupby(t.t.dt.date).r.mean()
    return "n %d coins %d mean %.2f%% median %.2f%% win %.0f%% t %.1f | by year %s | without 10 best %.2f%%" % (len(t), t.coin.nunique(), 100 * t.r.mean(), 100 * t.r.median(), 100 * (t.r > 0).mean(), w.mean() / w.std() * len(w) ** .5, {int(y): (len(g), round(100 * float(g.mean()), 2)) for y, g in t.groupby(t.t.dt.year).r}, 100 * t.r.sort_values().iloc[:-10].mean())


def chain(E, cost=.0015, cheap=.0007, best=5, stop=None):
    V = {}
    for g, z, hold, kind, side in itertools.product(("team", "rest", "all"), (0, 1e6), (18, 42, 84), ("btceth", "top30", "like"), (-1, 1)):
        x = E if g == "all" else E[E.team == (g == "team")]
        x = x[x.usd >= z] if z else x
        V[(g, z, hold, kind, side)] = daily(run(x, (hold,), kind, side, cost=cost, cheap=cheap, stop=stop)[0], "2022-12-01")
    V = pd.DataFrame(V)
    out, pick = [], []
    for a in pd.date_range("2024-01-01", "2026-07-01", freq="6MS"):
        p = V[V.index < a - pd.Timedelta(days=1)]
        top = (p.mean() / p.std()).nlargest(best).index
        out.append(V.loc[(V.index >= a) & (V.index < a + pd.DateOffset(months=6)), top].mean(axis=1))
        pick.append([f"{t[0]}{'+' if t[1] else ''} {t[2] // 6}d {t[3]} {'S' if t[4] < 0 else 'L'}" for t in top])
    return pd.concat(out), pick, V


if __name__ == "__main__":
    E = prep(pd.read_parquet(H / "data/my_events.parquet"))
    T = E[E.team]
    print("events", len(E), "team", len(T))
    h, t = run(T)
    print("7 days", stat(daily(h, "2022-12-01")), "\n  ", tr_stat(t))
    h, t = run(T, (84,))
    print("14 days", stat(daily(h, "2022-12-01")), "\n  ", tr_stat(t))
    h, t = run(T, (42, 84))
    print("half 7, half 14", stat(daily(h, "2022-12-01")))
    print("one day late", stat(daily(run(T, late=6)[0], "2022-12-01")))
    print("2x costs", stat(daily(run(T, cost=.003, cheap=.0014)[0], "2022-12-01")))
    h, t = run(E[~E.team])
    print("other posts", stat(daily(h, "2022-12-01")), "\n  ", tr_stat(t))
    c, p, V = chain(E)
    print("chain", stat(c))
    for x in p:
        print("  ", x)
    c.rename("ret").rename_axis("date").to_csv(H / "data/my_team_chain.csv")
    print("chain 2x", stat(chain(E, .003, .0014)[0]))
