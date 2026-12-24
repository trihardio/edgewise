"""36 facts at the close of UTC day d, my reading of the claim's text; the 200-coin slice; ranks. data/ranks.npy (fact, day, coin) float16, 0 = missing."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent; RS = H.parents[1]; ROOT = RS.parents[1]; D = H / "data"
z = np.load(D / "panel.npz"); days = pd.DatetimeIndex(z["days"]); co = pd.read_parquet(D / "coins.parquet"); S = co.sym.tolist(); j_ = {s: i for i, s in enumerate(S)}
W = lambda k: pd.DataFrame(z[k].astype("float64"), days, range(len(S)))
C, HI, LO, qv, tb, fund = (W(k) for k in ("close", "high", "low", "qv", "tbuy", "fund"))
# --- open interest and long/short: archive to Oct 2026, the live module's store after that
oi, ls, tta, cnt = (pd.DataFrame(np.nan, days, range(len(S))) for _ in range(4))
old = {}
for p in sorted((ROOT / "data/cache/round11_positioning/binance_daily").glob("*.parquet")):
    if p.stem not in j_: continue
    d = pd.read_parquet(p, columns=["day", "oi_last", "oiv_last", "ls_last", "ls_mean", "tta_last", "tta_mean"]); d.index = pd.DatetimeIndex(d.day); d = d[~d.index.duplicated()]; d = d[d.index.isin(days)]
    old[p.stem] = d; j = j_[p.stem]
    for T, k in ((oi, "oiv_last"), (cnt, "oi_last"), (ls, "ls_mean"), (tta, "tta_mean")): T.loc[d.index, j] = d[k].where(d[k] > 0).to_numpy()
n = pd.read_parquet(ROOT / "data/cache/flow_v2/metrics.parquet"); n["day"] = n.day.dt.tz_localize(None).astype(days.dtype); n = n[n.sym.isin(j_)]
q = n[n.day < "2026-11-01"]; e = pd.concat([old[s].reindex(g.day).assign(v=g.set_index("day").ls, o=g.set_index("day").oiv) for s, g in q.groupby("sym") if s in old]).dropna()
print("live store against archive, median abs pct gap: ls_last %.3f ls_mean %.3f oiv_last %.3f" % tuple(100 * (e[a] / e[b] - 1).abs().median() for a, b in (("ls_last", "v"), ("ls_mean", "v"), ("oiv_last", "o"))), len(e))
for T, k in ((oi, "oiv"), (cnt, "oi"), (ls, "ls"), (tta, "tta")):
    x = n[n.day >= "2026-11-01"].pivot_table(index="day", columns="sym", values=k); x = x[x.index.isin(days)].rename(columns=j_); T.loc[x.index, x.columns] = x.where(x > 0).to_numpy()
# --- slices
mon = days.to_period("M"); mv = qv.groupby(mon).sum(min_count=1); age = C.notna().cumsum(); med30 = qv.rolling(30, min_periods=20).median()
def top(n):
    rk = mv.rank(axis=1, ascending=False).shift(1); return (rk.reindex(mon) <= n).to_numpy()
U = top(200) & (age >= 30).to_numpy() & (med30 >= 2e6).to_numpy() & C.notna().to_numpy()
M100 = json.load(open(ROOT / "data/cache/binance_vision/perp_members_100.json")); K = np.zeros_like(U); mine = top(100); ov = []
for i, m in enumerate(mon.astype(str)):
    if m in M100: K[i, [j_[s] for s in M100[m] if s in j_]] = True
    else: K[i] = mine[i]
for m in ("2022-01", "2024-06", "2026-11"): a = set(M100[m]); i = np.flatnonzero(mon.astype(str) == m)[0]; b = {S[j] for j in np.flatnonzero(mine[i])}; ov.append((m, len(a), len(a & b)))
print("known top 100 against last month's volume top 100:", ov, "coins without a panel row", len({s for m in M100 for s in M100[m]} - set(j_)))
OI, CN, LS, TT = (x.where(K) for x in (oi, cnt, ls, tta))
r = C / C.shift(1) - 1; tk = tb / qv.where(qv > 0); net = 2 * tb - qv; lr = np.log1p(r)
R = lambda x, n: x.rolling(n, min_periods=max(1, int(np.ceil(n * .7)))).mean()
v30, v7 = lr.rolling(30, min_periods=20).std(), lr.rolling(7, min_periods=5).std()
F = {}
for k in (3, 7, 14, 28): F[f"tk{k}"] = ("taker", lambda k=k: R(tk, k))
F["tk7-28"] = ("taker", lambda: R(tk, 7) - R(tk, 28))
for k in (1, 3, 7, 14): F[f"fu{k}"] = ("funding", lambda k=k: R(fund.where(C.notna()), k))
F["fu3-14"] = ("funding", lambda: R(fund, 3) - R(fund, 14))
for k in (7, 28): F[f"nt{k}"] = ("buyoi", lambda k=k: R(net, k) * k / OI)
for k in (7, 30): F[f"doi{k}"] = ("oi", lambda k=k: CN / CN.shift(k) - 1)
F["oi/v"] = ("oi", lambda: OI / med30)
F["ls7"] = ("crowd", lambda: R(LS, 7)); F["ls/30"] = ("crowd", lambda: LS / R(LS, 30)); F["tta7"] = ("crowd", lambda: R(TT, 7))
for k in (1, 3, 7, 14, 30, 90): F[f"r{k}"] = ("returns", lambda k=k: C / C.shift(k) - 1)
for k in (20, 90): F[f"hi{k}"] = ("returns", lambda k=k: C / C.rolling(k, min_periods=int(k * .7)).max())
F["v30"] = ("swings", lambda: v30); F["v7"] = ("swings", lambda: v7); F["v7/30"] = ("swings", lambda: v7 / v30)
F["max30"] = ("swings", lambda: r.rolling(30, min_periods=20).max()); F["skew30"] = ("swings", lambda: r.rolling(30, min_periods=20).skew())
F["rng7"] = ("swings", lambda: HI.rolling(7, min_periods=5).max() / LO.rolling(7, min_periods=5).min() - 1)
F["age"] = ("size", lambda: age.where(C.notna()).astype(float)); F["med"] = ("size", lambda: med30); F["v7/30v"] = ("size", lambda: R(qv, 7) / med30); F["ami"] = ("size", lambda: R(r.abs() / qv.where(qv > 0), 30))
RK = np.zeros((len(F),) + U.shape, "float16"); V = []
for i, (k, (fam, f)) in enumerate(F.items()):
    x = f().replace([np.inf, -np.inf], np.nan).where(U); V.append(int(np.isfinite(x.to_numpy()).sum()))
    p = x.rank(axis=1); RK[i] = ((p.sub(1)).div(x.notna().sum(axis=1).sub(1).clip(lower=1), axis=0) - .5).fillna(0).to_numpy("float32")
np.save(D / "ranks.npy", RK); json.dump([[k, v[0]] for k, v in F.items()], open(D / "facts.json", "w"))
# usual 7-day move
v2 = lr.fillna(0).where(C.notna()) ** 2; a = v2.ewm(alpha=.06, ignore_na=True, min_periods=10).mean(); b = v2.ewm(halflife=756, ignore_na=True, min_periods=10).mean()
um = np.sqrt(7 * (.35 * a + .65 * b))
np.savez_compressed(D / "slice.npz", U=U, K=K, um=um.to_numpy("float32"))
y = days.year; print(len(F), "facts; slice size by year", {int(k): round(float(U[y == k].sum(1).mean()), 1) for k in range(2020, 2027)}, "of them with open interest", {int(k): round(float((U & OI.notna().to_numpy())[y == k].sum(1).mean()), 1) for k in range(2020, 2027)})
print("usual move median by year", {int(k): round(float(np.nanmedian(um.to_numpy()[y == k][U[y == k]])), 3) for k in range(2020, 2027)})
