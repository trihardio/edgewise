"""Accounts from a trade list with its own exits. 1x: every trade is 1/slots of the account, marked at each midnight."""
import heapq
from common import *
mk = pd.read_parquet(DATA / "market.parquet"); idx = mk.index; N = len(idx)
px, cf, end = np.load(DATA / "px.npy", mmap_mode="r"), np.load(DATA / "cf.npy", mmap_mode="r"), np.load(DATA / "end.npy")
KEYS = list(pd.read_parquet(DATA / "events_all.parquet", columns=["key"])["key"].cat.categories); KI = {k: i for i, k in enumerate(KEYS)}
btc = np.concatenate([[1], np.cumprod(1 + mk["btc"].to_numpy())])[:N]
days = pd.date_range("2020-01-01", "2026-11-30", freq="D", tz="UTC"); ND = len(days)
hr = lambda t: ((t - idx[0]).dt.total_seconds() // 3600).astype(int).to_numpy()


def prep(x):
    x = x.copy(); x["e"], x["w"], x["k"] = hr(x.t0), np.minimum(hr(x.t1), N - 1), x["key"].map(KI)
    x = x[x.k.notna() & (x.w > x.e)]; x["k"] = x.k.astype(int)
    return x.sort_values(["e", "rank"])


def slots(x, sl):
    out, busy, act = np.zeros(len(x), bool), [], set()
    for i, (a, w, b) in enumerate(zip(x.e.tolist(), x.w.tolist(), x.k.tolist())):
        while busy and busy[0][0] <= a:
            act.discard(heapq.heappop(busy)[1])
        if len(busy) < sl and b not in act:
            heapq.heappush(busy, (w, b)); act.add(b); out[i] = True
    return x[out]


def account(x, sl, sd, hedge, cost=1.0, detail=False):
    """sd: +1 / -1 per trade (array or number); hedge: BTC notional against each trade as a share of it"""
    e, w, k, fin = x.e.to_numpy(), x.w.to_numpy(), x.k.to_numpy(), x.ret.to_numpy()
    sd = np.broadcast_to(np.asarray(sd, float), len(x)); g = np.zeros(ND + 1); ex = np.zeros(ND + 1); net = np.zeros(ND + 1)
    p0, b0, d0, d1 = px[k, e].astype(float), btc[e], e // 24, (w - 1) // 24
    for j in range(int((d1 - d0).max()) + 1):
        a, b = np.maximum(e, (d0 + j) * 24), np.minimum(w, (d0 + j + 1) * 24); m = b > a
        a, b, kk, dd = a[m], np.minimum(b[m], N - 1), k[m], np.minimum((d0 + j)[m], ND)
        ra = px[kk, a] / p0[m] - 1; ra = np.where(a == e[m], 0, ra)
        rb = np.where(b >= w[m], fin[m], px[kk, b] / p0[m] - 1)
        fu = (cf[kk, b + 1].astype(float) - cf[kk, a + 1]) * (1 + ra)
        np.add.at(g, dd, sd[m] * (rb - ra - fu) - sd[m] * hedge * (btc[b] - btc[a]) / b0[m])
        np.add.at(ex, dd, 1); np.add.at(net, dd, sd[m] * (1 - hedge))
    c = np.array([side_cost(s.split(":")[1]) for s in KEYS])[k] * cost + 7e-4 * hedge * cost
    np.add.at(g, np.minimum(d0, ND), -c); np.add.at(g, np.minimum(d1, ND), -c)
    r = pd.Series(g[:ND] / sl, days)
    return (r, pd.Series(ex[:ND] / sl, days)) if detail else r


def stat(r, a="2021"):
    r = r[a:]; eq = (1 + r).cumprod(); y = r.groupby(r.index.year).apply(lambda v: ((1 + v).prod() - 1) * 100)
    return dict(cagr=(eq.iloc[-1] ** (365 / len(r)) - 1) * 100, sr=r.mean() / (r.std() + 1e-12) * 365 ** .5, dd=-(eq / eq.cummax() - 1).min() * 100, yrs=" ".join(f"{v:+.0f}" for v in y))


if __name__ == "__main__":
    x = prep(pd.read_parquet(DATA / "yaml_trades.parquet")); rows = []
    T = {"1-40": (1, 40), "41-100": (41, 100), "101-250": (101, 250), "41-250": (41, 250)}
    for (ru, o), g in x.groupby(["rule", "orig"]):
        for ti, (a, b) in T.items():
            h = slots(g[(g["rank"] >= a) & (g["rank"] <= b)], 20); sd = g.side.iloc[0] * (1 if o else -1)
            for hd in (0, 1):
                r = account(h, 20, sd, hd); rows.append(dict(rule=ru, side="orig" if o else "MIRROR", tier=ti, hedge=hd, n=len(h), **stat(r), sr2=stat(account(h, 20, sd, hd, 2))["sr"]))
    t = pd.DataFrame(rows); t.to_csv(HERE / "yaml_accounts.csv", index=False); pd.set_option("display.width", 220)
    for s in ("MIRROR", "orig"):
        print(t[t.side == s].sort_values("sr", ascending=False).head(13).round(2).to_string(index=False))
