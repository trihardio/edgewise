"""Books picked each January from the past, eight ways, old pool and new pool; random menus. Own loader, picker and chain; the lab's list of book files only."""
import sys
from panel import *
sys.path.insert(0, str(R21 / "portfolio")); import mix21 as L
from s7_pick import pool
Rc = pd.read_parquet(H / "Rc.parquet"); e = pd.read_csv(R19 / "portfolio/data/ecb.csv", usecols=["CURRENCY", "TIME_PERIOD", "OBS_VALUE"]).pivot(index="TIME_PERIOD", columns="CURRENCY", values="OBS_VALUE"); e.index = pd.to_datetime(e.index); days = pd.date_range(e.index[0], "2026-12-23"); o = {}
for n, v in L.ALL.items():
    if v[0].startswith("SPLICE") or v[7 if len(v) > 7 else -1] == "TWD": continue
    p = RS / f"round18/portfolio/cache/{v[0][4:]}.parquet" if v[0].startswith("R18:") else R19 / v[0]; s = one(p) - (v[5] or 0) / 365; c = v[7]
    if c in e and c != "USD": s = (1 + s) * (1 + (e.USD / e[c]).reindex(days).ffill().pct_change().reindex(s.index).fillna(0)) - 1
    o[n] = s
A = pd.DataFrame(o).sort_index(); d = R21 / "vetoes/data"; x = pd.read_parquet(d / "coinf_picker.parquet"); x.index = pd.DatetimeIndex(x.index).tz_localize(None).normalize(); l = one(R21 / "vetoes/returns_winner_picker_with_do_not_hold_list.csv")
cc = {k: l.corr(x["base|1"].shift(k)) for k in (0, 1)}; sh = max(cc, key=cc.get); g = (l - x["base|1"].shift(sh)).dropna()["2024":]; print("picker shift", sh, round(cc[sh], 3), "gain by year", (100 * g.groupby(g.index.year).sum()).round(1).tolist())
A["pickerv"] = A.picker.add(g, fill_value=0).where(A.picker.notna()); A["flowv"], A["leanv"] = Rc.flowc, Rc.leanc; PLACE.update({n: L.PL[n] for n in A}); A = A.astype("f4")
chk = [n for n in A if n not in ("flowv", "leanv", "pickerv")]; lab = pd.read_parquet(R21 / "portfolio/data/R.parquet"); print("books", len(A.columns), "largest gap to the lab's panel", max(float((A[n] - lab[n]).abs().max()) for n in chk if n in lab))
def pick(y, k, P, by):
    h = A.loc[:f"{y-1}-12-31", P]; h = h.loc[:, h.notna().sum() >= 364]; W = h.rolling(5).sum(); v = np.maximum(W.std() * 73 ** .5, .08); T = h.notna().sum() / 365; ex = (h.mean() * 365 - .04) * T / (T + 2); s = (ex / v if by == "sharpe" else ex).sort_values(ascending=False); C = W.corr(min_periods=200); out = []
    for b in s.index[s > 0]:
        if sum(PLACE[b] == PLACE[q] for q in out) < k and not any(C.loc[b, q] >= .7 for q in out): out.append(b)
    return out
OLDP = [n for n in pool if n in A and not n.startswith("tw")]; NEWP = OLDP + [n for n in L.NEW21 if n in A and not n.startswith("tw") and n not in ("grain", "farm")]; print("pools", len(OLDP), len(NEWP))
def chainm(menu, cap, fc, fu): return run(A, None, cap, fc, fu, W=lambda R, y, _, *c: weights(R, y, menu[y] if isinstance(menu, dict) else menu, *c))
f = lambda s: (float(s["yr"]), float(s["sr"]), float(s["dd"])); rng = np.random.default_rng(5)
for a, (_, cap, fc, fu) in ACC.items():
    print("==", a)
    for by in ("sharpe", "return"):
        for k in (2, 3): z = [f(stats(chainm({y: pick(y, k, P, by) for y in range(2022, 2027)}, cap, fc, fu))) for P in (OLDP, NEWP)]; print(f"  {k} a place by {by}: old pool", z[0], "new pool", z[1])
    print("  every book with a year of history: old", f(stats(chainm(OLDP, cap, fc, fu))), "new", f(stats(chainm(NEWP, cap, fc, fu))))
    G = {p: [n for n in NEWP if PLACE[n] == p] for p in ("cr", "id", "us")}; z = np.array([f(stats(chainm([str(q) for p in G for q in rng.choice(G[p], 2, replace=False)], cap, fc, fu))) for _ in range(100)]); print("  100 random menus, median", np.median(z, 0).round(1).tolist(), "95% return", np.percentile(z[:, 0], 95).round(1), flush=True)
print({y: pick(y, 2, NEWP, "sharpe") for y in range(2022, 2028)})
