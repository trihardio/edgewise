"""Crowd panel: all-accounts and top-trader ratios of Binance, Bybit, Gate and OKX, one clock (row D = value at the end of UTC day D), prices 04:00 D+1 to 04:00 D+2, members = 100 most traded perps of the calendar month before."""
from sim import *
sys.path.insert(0, str(RR / "round21/more_venues")); import p3lib as p3, re, glob
rl = p3.rl; z = np.load(RR / "round21/one_account/data/g4.npz", allow_pickle=True); C = [str(s) for s in z["syms"]]; J = {c: j for j, c in enumerate(C)}; extra = [c for c in rl.C if c not in J]; print("lean coins missing from the 4-hour table", extra[:8], len(extra))
C += extra; J = {c: j for j, c in enumerate(C)}; days = pd.date_range("2021-12-01", "2026-12-22"); N = len(C); T = len(days); g0 = pd.Timestamp("2020-01-01"); R4 = z["ret"].astype(np.float64); F4 = z["fund"].astype(np.float64); L4 = z["live"]
i = ((days + pd.Timedelta(days=1, hours=4) - g0) / pd.Timedelta(hours=4)).astype(int); ret, net, al = np.zeros((T, N)), np.zeros((T, N)), np.zeros((T, N), bool); n0 = R4.shape[1]
for t in range(T):
    a = i[t]
    if a + 6 <= len(R4): q = R4[a:a + 6]; ret[t, :n0] = np.prod(1 + q, 0) - 1; net[t, :n0] = ret[t, :n0] - F4[a:a + 6].sum(0); al[t, :n0] = L4[a]
lr, lf, lc = rl.returns(); jj = np.array([J[c] for c in rl.C]); ld = pd.DatetimeIndex(rl.days); o = days.get_indexer(ld); k = (o >= 0)
# check on the days both have, then the reviewer's table where the 4-hour table ends
m = k & (o < T) & (ld >= "2023-01-01") & (ld < "2026-11-25"); print("largest median gap of daily returns between the two tables", np.nanmedian(np.abs(ret[o[m]][:, jj] - lr[m])), "corr", np.corrcoef(ret[o[m]][:, jj].ravel(), lr[m].ravel())[0, 1])
late = k & (ld >= "2026-11-28"); ret[np.ix_(o[late], jj)] = lr[late]; net[np.ix_(o[late], jj)] = (lr - lf)[late]; al[np.ix_(o[late], jj)] = lc[late]
# members
qv = pd.read_parquet(RR / "round17/data/qv.parquet"); qv.index = qv.index.tz_localize(None); qv.columns = [c.split(":")[1] if c.startswith("binance:") else "x" + c for c in qv]; mv = qv.reindex(columns=C)["2021-10":].resample("MS").sum(min_count=1); M = np.zeros((T, N), bool)
for t, d in enumerate(days):
    p = d.to_period("M").to_timestamp() - pd.offsets.MonthBegin()
    if p in mv.index and p < pd.Timestamp("2026-11-01"): M[t, [J[c] for c in mv.loc[p].nlargest(100).index]] = True
RM = np.zeros((T, N), bool); RM[np.ix_(o[k], jj)] = rl.M[k]; w = days >= "2022-11-01"; y = w & (days < "2026-12-01"); print("members equal to the reviewer's", (M[y] & RM[y]).sum() / RM[y].sum()); M[w] = RM[w]
V = {}
B = {q: {} for q in ("ttp", "tta", "ls")}
for p in (ROOT / "data/cache/round11_positioning/binance_daily").glob("*USDT.parquet"):
    if p.stem in J:
        x = pd.read_parquet(p, columns=["day", "ttp_last", "tta_last", "ls_last"]).set_index("day"); x.index = pd.to_datetime(x.index)
        for q in B: B[q][p.stem] = x[q + "_last"].reindex(days)
for q in B: V["B_" + q] = pd.DataFrame(B[q]).reindex(columns=C)
for e, src in (("B", None), ("G", None)):
    for q in ("ttp", "tta", "ls"):
        x = pd.DataFrame(np.full((T, N), np.nan), days, C); v = rl.Z[f"{e}_{q}"]; x.iloc[o[k], jj] = v[k]; V[f"{e}_{q}"] = x if e == "G" else x.combine_first(V["B_" + q])
X = p3.okx(rl.C, rl.days)
for q, v in X.items(): x = pd.DataFrame(np.full((T, N), np.nan), days, C); x.iloc[o[k], jj] = np.asarray(v)[k]; V["O_" + q] = x
Y = {}
for p in glob.glob(str(ROOT / "data/cache/round11_positioning/bybit/*USDT.parquet")):
    s = Path(p).stem
    if s in J: x = pd.read_parquet(p); x.index = x.index.tz_localize(None); x = x[~x.index.duplicated()]; Y[s] = (x.buy / x.sell).replace([np.inf, 0], np.nan).reindex(days.union([days[-1] + pd.Timedelta(days=1)]))
Y = pd.DataFrame(Y).reindex(columns=C); b = np.log(V["B_ls"]).diff()["2022":"2026-10"]
for s in (-1, 0, 1, 2): q = np.log(Y.shift(-s)).diff().reindex(b.index); print("Bybit stamp minus", s, "days: rank corr of daily changes with Binance", round(q.where(b.notna()).rank(axis=1).corrwith(b.where(q.notna()).rank(axis=1), axis=1)[:"2024"].mean(), 3))
Y.to_parquet(ME / "data/bybit_ls.parquet"); np.savez(ME / "data/crowd.npz", days=days.to_numpy(), C=np.array(C), ret=ret.astype(np.float32), net=net.astype(np.float32), alive=al, M=M, side=sides(C), **{k_: v.to_numpy(np.float32) for k_, v in V.items()})
for y_ in range(2022, 2027): w = days.year == y_; print(y_, {k_: round(float((v.notna().to_numpy() & M)[w].sum() / M[w].sum()), 2) for k_, v in V.items()}, "Y", round(float((Y.reindex(days).notna().to_numpy() & M)[w].sum() / M[w].sum()), 2))
