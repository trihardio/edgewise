"""Venue Fade rebuild, step 2: 128 versions, each its own 10%-a-coin book, marked at 00:00 UTC; equal parts of all."""
import itertools, numpy as np, pandas as pd
from vf_build import D, H, R, T, P
E = pd.read_parquet(D / "vf_events.parquet"); E = E[E.t >= "2021-06-01"]; PATH = {int(k): v for k, v in np.load(D / "vf_paths.npz").items()}
S = pd.read_csv(D / "syms.csv").s.tolist(); J = {s: j for j, s in enumerate(S)}
OP = np.load(D / "open.npy", mmap_mode="r")
RK = pd.read_parquet(R / "round16/p2_data/pit_rank.parquet"); RK = RK[RK.exchange == "binance"].copy(); RK["r"] = RK.groupby("month").median_qv_30d.rank(ascending=False)
MEM = {m: [J[s] for s in g.symbol if s in J] for m, g in RK[RK.r.between(41, 100)].groupby("month")}
DAYS = pd.date_range("2020-01-01", "2026-12-01", freq="D", tz="UTC"); N = len(DAYS)
GRID = list(itertools.product(("U", "B", "UB", "UBC"), (3, 7, 14, 30), (0, 1), (0, 1), (0, 1)))   # venues, hold, hedge, stop, jump
_h = {}
def basket(t):
    if t not in _h:
        i = T.get_loc(t); m = MEM[t.normalize().replace(day=1)]; x = np.asarray(OP[i:i + 721, m], float)
        x = x[:, np.isfinite(x[0])]; x = pd.DataFrame(x).ffill().to_numpy() / x[0]
        v = x.mean(1); _h[t] = np.concatenate([v, np.full(721 - len(v), v[-1])])
    return _h[t]
def path(k, hold, hedge, stop, fill=None, c1=.0015, c2=.001, hf=.0003):
    """Profit per $1 short at each hour 0..n after costs. fill = entry price / 00:00 open."""
    o, h, c, f = PATH[k]; n = hold * 24; p0 = o[0] * (1 if fill is None else fill[k])
    px = pd.Series(o[:n + 1]).ffill().to_numpy(); last = np.flatnonzero(np.isfinite(o[:n + 1]))[-1]
    if last < n: n = last + 1; px = np.append(px[:n], c[last])          # stopped trading or data end: out at its last close
    fu = np.concatenate([[0], np.cumsum(f[1:n + 1] * px[1:n + 1] / p0)]); v = 1 - px[:n + 1] / p0 + fu
    if stop:
        w = np.flatnonzero(h[:n] >= 1.3 * p0)
        if len(w): a = w[0]; n = a + 1; v = v[:n + 1]; v[n] = 1 - max(1.3 * p0, o[a]) * 1.01 / p0 + fu[n]
    v = v - c1; v[n] -= c1 * (1 - v[n])
    if hedge: v = v + basket(E.t[k])[:n + 1] - 1 - c2 - hf * np.arange(n + 1) / 24; v[n] -= c2
    return v
def book(g, ev=None, size=.1, slots=10, **kw):
    ven, hold, hedge, stop, jump = g; e = E if ev is None else ev
    e = e[e.ven.isin(list(ven))]; e = e[e.jump > .1] if jump else e
    by = {d: x.sort_values("qv", ascending=False).index for d, x in e.groupby("t")}; pos = []; eq = 1.; out = np.zeros(N); tr = []
    for d, day in enumerate(DAYS):
        for k in by.get(day, []):
            if len(pos) < slots and all(E.sym[p[0]] != E.sym[k] for p in pos):
                v = path(k, hold, hedge, stop, **kw); pos.append((k, d, size * eq, v)); tr.append((k, size, v[-1], (len(v) - 1) / 24))
        pnl = 0; keep = []
        for k, a, z, v in pos:
            i0, i1 = (d - a) * 24, (d - a + 1) * 24; n = len(v) - 1
            pnl += z * (v[min(i1, n)] - (v[min(i0, n)] if d > a else 0))
            if i1 < n: keep.append((k, a, z, v))
        pos = keep; out[d] = pnl / eq; eq += pnl
    return pd.Series(out, DAYS), pd.DataFrame(tr, columns="k size ret days".split()).assign(g=str(g))
def stat(x):
    x = x["2022":"2026-11-30"]; q = (1 + x).cumprod(); y = len(x) / 365.25
    return dict(cagr=round(100 * (q.iloc[-1] ** (1 / y) - 1), 1), sharpe=round(x.mean() / x.std() * 365.25 ** .5, 2), dd=round(100 * (1 - q / q.cummax().clip(lower=1)).max(), 1))
yrs = lambda x: {y: round(100 * ((1 + z).prod() - 1), 1) for y, z in x["2022":"2026-11-30"].groupby(x["2022":"2026-11-30"].index.year)}
def allv(**kw):
    X = {g: book(g, **kw) for g in GRID}; return pd.DataFrame({str(g): x[0] for g, x in X.items()}), pd.concat([x[1] for x in X.values()])
if __name__ == "__main__":
    M, tr = allv(); a = M.mean(1); M.to_parquet(D / "vf_versions.parquet"); tr.to_parquet(D / "vf_trades.parquet")
    print("daily average of 128:", stat(a), yrs(a))
    q = (1 + M["2022":]).cumprod().mean(axis=1); b = q.pct_change().fillna(q.iloc[0] - 1); print("128 pots never evened out:", stat(b), yrs(b))
    print("versions with a profit 2022-26:", sum((1 + M["2022":]).prod() > 1), "of 128; median cagr", np.median([stat(M[c])["cagr"] for c in M]))
    a.loc["2022":"2026-11-30"].rename("ret").rename_axis("date").to_csv(H / "returns_venue_fade_all128_own.csv")
    L = pd.read_csv(R / "round22/paper_gap/returns_venue_fade_average.csv", parse_dates=["date"]).set_index("date").ret; L.index = pd.DatetimeIndex(L.index).tz_localize("UTC") if L.index.tz is None else L.index
    print("lab file:", len(L), str(L.index[0])[:10], str(L.index[-1])[:10], stat(L), yrs(L)); z = pd.concat([a, L], axis=1).dropna()["2022":]; print("daily correlation", round(z.corr().iloc[0, 1], 3))
