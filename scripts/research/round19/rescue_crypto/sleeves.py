"""Turn every rule x liquidity tier x holding time into a real account: 20 slots of 5%, biggest coins first when more fire,
one position a coin, marked at every midnight. Saves parts so any side, hedge or cost can be put on later:
gross long price P&L, funding a long pays, BTC P&L over the same exposure, and round-trip cost (taker + slippage)."""
import heapq, time
from common import *
SL = 20
mk = pd.read_parquet(DATA / "market.parquet"); idx = mk.index; N = len(idx)
x = pd.read_parquet(DATA / "events_all.parquet", columns=["rule", "side", "e", "rank", "key", "tier"])
keys = list(x["key"].cat.categories)
P = DATA / "px.npy"
if not P.exists():
    px = np.full((len(keys), N), np.nan, np.float32); cf = np.zeros((len(keys), N + 1), np.float32); end = []
    for j, k in enumerate(keys):
        h = hourly(k); c = h["close"].reindex(idx).to_numpy(float); last = np.flatnonzero(np.isfinite(c))[-1]
        p = h["open"].reindex(idx).ffill().to_numpy(float).copy(); p[last + 1:] = c[last]; px[j] = p
        cf[j, 1:] = np.cumsum(funding(k).reindex(idx).fillna(0).to_numpy(float)); end.append(last)
    np.save(P, px); np.save(DATA / "cf.npy", cf); np.save(DATA / "end.npy", np.array(end))
px, cf, end = np.load(P, mmap_mode="r"), np.load(DATA / "cf.npy", mmap_mode="r"), np.load(DATA / "end.npy")
btc = np.concatenate([[1], np.cumprod(1 + mk["btc"].to_numpy())])[:N]
cost = np.array([2 * side_cost(k.split(":")[1]) for k in keys])
ND = (N + 23) // 24


def allocate(e, k, h):
    """indices of the trades that get a slot"""
    out, busy, act = [], [], set()
    for i, (a, b) in enumerate(zip(e.tolist(), k.tolist())):
        while busy and busy[0][0] <= a:
            act.discard(heapq.heappop(busy)[1])
        if len(busy) < SL and b not in act:
            heapq.heappush(busy, (a + h, b)); act.add(b); out.append(i)
    return np.array(out, int)


def account(e, k, h):
    x1 = np.minimum(np.minimum(e + h, N - 1), np.maximum(end[k] + 1, e))
    g, fu, bh = np.zeros(ND), np.zeros(ND), np.zeros(ND)
    d0 = e // 24; p0 = px[k, e].astype(float); b0 = btc[e]
    for j in range(h // 24 + 1):
        a, b = np.maximum(e, (d0 + j) * 24), np.minimum(x1, (d0 + j + 1) * 24)
        m = b > a
        if not m.any():
            continue
        a, b, kk, dd = a[m], b[m], k[m], (d0 + j)[m]
        rel = (px[kk, b].astype(float) - px[kk, a]) / p0[m]
        np.add.at(g, dd, rel); np.add.at(bh, dd, (btc[b] - btc[a]) / b0[m])
        np.add.at(fu, dd, (cf[kk, b + 1].astype(float) - cf[kk, a + 1]) * px[kk, a] / p0[m])
    cst, act = np.zeros(ND), np.zeros(ND)
    np.add.at(cst, d0, cost[k]); np.add.at(act, d0, 1)
    return np.stack([g, fu, bh, cst, act]) / SL


if __name__ == "__main__":
    t = time.time(); names, res = [], []
    x["k"] = x["key"].cat.codes.astype(np.int32)
    x = x[["rule", "e", "rank", "k", "tier"]].sort_values(["rule", "e", "rank"])
    for (ru, ti), g in x.groupby(["rule", "tier"], observed=True):
        e0, k0 = g["e"].to_numpy(np.int64), g["k"].to_numpy(np.int64)
        ok = np.isfinite(px[k0, e0]); e0, k0 = e0[ok], k0[ok]
        for h in (24, 72, 168, 336):
            i = allocate(e0, k0, h)
            if len(i) < 50:
                continue
            names.append(f"{ru}|{ti}|{h}"); res.append(account(e0[i], k0[i], h).astype(np.float32))
    np.save(DATA / "sleeves.npy", np.stack(res)); pd.Series(names).to_csv(DATA / "sleeves.csv", index=False)
    print(len(names), round(time.time() - t))
