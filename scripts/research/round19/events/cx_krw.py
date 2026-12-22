"""Korean listing fade: a coin that already trades as a Binance perp gets its first KRW market. Short the perp at 00:00 UTC after the first trading day
(day after for Upbit; Bithumb's day runs 15:00-15:00 UTC, so one more day), hedge with a basket of ranks 41-100, real funding on both... shorts pay or
receive the coin's funding; the hedge basket is charged 0.03% a day. Cost 0.15% a side on the coin, 0.10% a side on the hedge. 1h bars, stop by touch plus 1%."""
import itertools, pathlib, sys, numpy as np, pandas as pd
H = pathlib.Path(__file__).parent; P = H.parents[1] / "round16/p2_data"; sys.path.insert(0, str(P)); import panel
R = pd.read_parquet(H / "data/basket_1h.parquet").fillna(0); t = R.index; mk = R["41-100"].values; mk = np.where(np.arange(len(t)) > 0, mk, 0); K = 24 * 30
def paths():
    v = pd.read_csv(H / "data/venue_first.csv", parse_dates=["first"]).dropna(); u = panel.universe(); sy = set(u[(u.exchange == "binance") & ~u.not_a_coin].symbol); out = []
    for r in v.itertuples():
        s = next((c for c in (f"{r.coin}USDT", f"1000{r.coin}USDT", f"1000000{r.coin}USDT") if c in sy), None)
        if s is None: continue
        d = r.first.tz_localize("UTC").normalize() + pd.Timedelta(days=2 if r.venue == "bithumb" else 1)
        if d < t[100] or d + pd.Timedelta("1D") > t[-1]: continue
        b = panel.load(s, "1h", "binance")
        if (d - b.index[0]).days < 21 or b.index[-1] <= d: continue
        b = b.reindex(t[t.get_loc(d) - 72:t.get_loc(d) + K + 1]); f = P / f"binance/funding/{s}.parquet"; fu = np.zeros(len(b))
        if f.exists(): z = pd.read_parquet(f).rate; z.index = z.index.floor("h"); fu = z.groupby(level=0).sum().reindex(b.index).fillna(0).values
        o = b.open.ffill().values; 
        if not np.isfinite(o[72]) or not np.isfinite(o[0]) or b.quote_volume.values[:72].sum() < 3e6: continue
        out.append(dict(venue=r.venue, sym=s, i=t.get_loc(d), pre=o[72] / o[0] - 1, o=o[72:] / o[72], h=b.high.fillna(b.open).ffill().values[72:] / o[72], f=fu[72:]))
    return out
def trade(e, hold, hedge, stop):
    """hourly P&L per $1 of short; fees inside"""
    n = min(hold * 24, len(e["o"]) - 1); r = np.zeros(n + 1); px = e["o"][:n + 1]; x = n
    if stop: 
        w = np.where(e["h"][:n] >= 1 + stop)[0]
        if len(w): x = w[0] + 1; px = px.copy(); px[x] = max((1 + stop) * 1.01, e["o"][w[0]])
    r[1:x + 1] = -np.diff(px[:x + 1]) + e["f"][1:x + 1] * px[1:x + 1]; r[0] -= .0015; r[x] -= .0015 * px[x]
    if hedge: g = np.cumprod(1 + mk[e["i"]:e["i"] + x]); r[1:x + 1] += np.diff(np.concatenate([[1], g])) - .0003 / 24; r[0] -= .001; r[x] -= .001
    return r[:x + 1]
def book(E, ven, hold, hedge, stop, pre, size=.1, cost=1):
    pnl = np.zeros(len(t) + 1); act = np.zeros(len(t) + 1); T = []; last = {}
    for e in sorted(E, key=lambda e: e["i"]):
        if e["venue"] not in ven or e["pre"] < pre or e["i"] < last.get(e["sym"], 0) or act[e["i"]] >= .999: continue
        r = trade(e, hold, hedge, stop); r = r - (cost - 1) * np.where((np.arange(len(r)) == 0) | (np.arange(len(r)) == len(r) - 1), .0025 if hedge else .0015, 0); m = min(len(r), len(t) - e["i"]); pnl[e["i"]:e["i"] + m] += r[:m] * size; act[e["i"]:e["i"] + m] += size; last[e["sym"]] = e["i"] + m; T.append((t[e["i"]], e["sym"], e["venue"], r.sum()))
    return pd.Series(pnl[:-1], index=t).resample("D").sum(), T            # P&L on equity at the start of each day
def st(d): e = (1 + d).cumprod(); y = len(d) / 365; return dict(cagr=round(float(e.iloc[-1] ** (1 / y) - 1) * 100, 1), sh=round(float(d.mean() / (d.std() + 1e-12)) * 365 ** .5, 2), dd=round(float((1 - e / e.cummax()).max()) * 100, 1), y={int(a): round(float(b), 1) for a, b in ((1 + d).groupby(d.index.year).prod().sub(1) * 100).items()})
VS = {"U": ("upbit",), "B": ("bithumb",), "UB": ("upbit", "bithumb"), "UBC": ("upbit", "bithumb", "coinbase")}; grid = list(itertools.product(VS, (3, 7, 14, 30), (False, True), (None, .3), (-9, .1)))
if __name__ == "__main__":
    E = paths(); print(len(E), pd.Series([e["venue"] for e in E]).value_counts().to_dict()); S, rows = {}, []
    for k in grid: d, T = book(E, VS[k[0]], *k[1:]); S[k] = d; z = st(d[d.index >= "2021"]); r = np.array([x[3] for x in T]); rows.append((*k, len(T), round(r.mean() * 100, 1), round(np.median(r) * 100, 1), round((r > 0).mean() * 100), z["cagr"], z["sh"], z["dd"], *[z["y"][y] for y in range(2021, 2027)]))
    d = pd.DataFrame(rows, columns="ven hold hedge stop pre n avg med win cagr sh dd 2021 2022 2023 2024 2025 2026".split()); d.to_csv(H / "out/krw_grid.csv", index=False); print(len(d), "positive", (d.cagr > 0).sum(), "median", d.cagr.median(), d.sh.median())
    for g in ("ven", "hold", "hedge", "stop", "pre"): print(d.groupby(g, dropna=False)[["n", "avg", "med", "win", "cagr", "sh", "dd", "2021", "2022", "2023", "2024", "2025", "2026"]].median().round(1).to_csv(sep=" "))
    ch = {}; 
    for y in range(2022, 2027): ch[y] = max(S, key=lambda k: S[k][S[k].index.year < y].mean() / (S[k][S[k].index.year < y].std() + 1e-9))
    f = lambda c: pd.concat([book(E, VS[k[0]], *k[1:], cost=c)[0].loc[str(y)] for y, k in ch.items()]); c = f(1); print(ch); print("CHAIN", st(c)); print("2x cost", st(f(2))); c.index = c.index.tz_localize(None); c.rename("ret").rename_axis("date").to_csv(H / "out/chain_krw.csv")
