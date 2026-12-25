"""The flag "dear or losing by its latest quarter": quarter profit times four over market value, as filed, ranked against the liquid reports of the 243 sessions before -> data/ey.parquet (code, d0, r, end, liq). end = session at which the next readable report arrives, at most 140
sessions later. mask(days, names, q, n): flagged at the close of row t. twins(): each flag dealt to another liquid filer (rank over 0.3) of the same five sessions."""
import pathlib
import numpy as np, pandas as pd
ME = pathlib.Path(__file__).resolve().parent; RR = ME.parents[1]
VERS = [(q, n) for q in (.1, .2, .3) for n in (20, 40, 60, 90, 0)]          # 0 = until the next report
def build():
    e = pd.read_parquet(RR / "round21/idx_reports/data/events.parquet", columns=["code", "t", "v20", "q4_p", "year", "per"]); e = e[e.t >= 0].sort_values(["t", "code"], kind="stable").reset_index(drop=True); d = pd.DatetimeIndex(np.load(RR / "round20/idx_improve/data/np/idx.npy"))
    e["d0"] = d[e.t.to_numpy()]; e["next"] = e.groupby("code").t.shift(-1); e["end"] = np.minimum(e.next.fillna(1e6), e.t + 140); L = e[(e.v20 >= 1.5e9) & e.q4_p.notna()].reset_index(drop=True); t = L.t.to_numpy(); lo, hi = np.searchsorted(t, t - 243), np.searchsorted(t, t, "right"); v = L.q4_p.to_numpy()
    L["r"] = [(v[a:b] < x).mean() if b - a >= 60 else np.nan for a, b, x in zip(lo, hi, v)]; L["left"] = (L.end - L.t).astype(int); L = L.dropna(subset="r")[["code", "d0", "t", "r", "left", "q4_p", "v20"]]; L.to_parquet(ME / "data/ey.parquet"); return L
def mask(L, days, names, q, n, lag=0):
    days = pd.DatetimeIndex(days); pos = {str(c)[-4:] if ":" in str(c) or str(c).endswith(".JK") is False and len(str(c)) > 4 else str(c)[:4]: i for i, c in enumerate(names)}; m = np.zeros((len(days), len(names)), bool); x = L[L.r < q]
    for c, d0, left in zip(x.code, x.d0, x.left):
        j = pos.get(c)
        if j is None: continue
        a = days.searchsorted(d0) + lag; m[a:max(a, a - lag + (min(n, 140) if n else left)), j] = True
    if n:                                                 # a better report ends the flag at once
        for c, d0 in zip(L.code[L.r >= q], L.d0[L.r >= q]):
            j = pos.get(c)
            if j is not None: a = days.searchsorted(d0); m[a:a + n, j] = m[a:a + n, j] & False
        for c, d0, left in zip(x.code, x.d0, x.left):     # and a later bad one starts it again
            j = pos.get(c)
            if j is not None: a = days.searchsorted(d0) + lag; m[a:a - lag + min(n, left), j] = True
    return m
def vote(L, days, names, lag=0): return sum(mask(L, days, names, q, n, lag).astype("int8") for q, n in VERS) >= 8            # flagged when most of the 15 versions flag it: one list, no choice
def twins(L, rng):
    G = L.copy(); g = L.t.to_numpy(); r = L.r.to_numpy(); c = L.code.to_numpy(); out = c.copy(); ok = np.flatnonzero(r >= .3); k = np.flatnonzero(r < .3)
    for i in k:
        a, b = np.searchsorted(g, g[i] - 5), np.searchsorted(g, g[i] + 5, "right"); o = ok[(ok >= a) & (ok < b)]
        if len(o): j = o[rng.integers(len(o))]; out[i], out[j] = c[j], c[i]
    G["code"] = out; return G
if __name__ == "__main__":
    L = build(); print(len(L), "reports", L.groupby(L.d0.dt.year).size().to_dict(), "cut between losers and the rest: 20% yield by year", L.groupby(L.d0.dt.year).q4_p.quantile(.2).round(3).to_dict(), "share of losses in the lowest fifth", round((L.q4_p[L.r < .2] < 0).mean(), 2))
