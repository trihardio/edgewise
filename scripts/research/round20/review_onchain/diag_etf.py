import sys, time
import numpy as np, pandas as pd
import etf as X
from etf import *
t0 = time.time(); px = Px(); x = flows(); sig = signals(x); A0, B0 = "2024-03-20", "2024-01-12"
sh = lambda v: st(v)["sh"]; line = lambda n, v, a=A0: print(f"{n:44s}", *(f"{k} {z}" for k, z in st(v, a).items()), flush=True)
simple = lambda g, h=8, delay=0, book="third", mode="ls": np.outer(MODE[mode](pos_line(g, px.G, h, "next", delay)), BOOK[book])
part = sys.argv[1]
if part == "a":
    V = grid(px, sig); A = np.mean(list(V.values()), 0); a = px.run(A)[0]; S = simple(sig["vote"]); s = px.run(S)[0]; c, W, picks, M = chain(px, V)
    late = {k: v for k, v in V.items() if k[1] != 4}; c8, W8, p8, _ = chain(px, late); A8 = np.mean(list(late.values()), 0); a8 = px.run(A8)[0]
    for n, v, w in (("chain", c, W), ("chain, no 04:00 entry", c8, W8)): line(n, v, "2025-01-01"); line(n + ", 2x cost", px.run(w, .0014)[0], "2025-01-01"); b = v["2025-01-01":]; line(n + ", without best 10 days", b.drop(b.nlargest(10).index), "2025-01-01")
    c8["2025-01-01":].rename_axis("date").rename("ret").to_csv(H / "data/my_etf_chain_no04.csv")
    for n, v, w in (("average of all", a, A), ("average of all, no 04:00", a8, A8), ("simple", s, S)): line(n, v); line(n + ", 2x cost", px.run(w, .0014)[0]); b = v[A0:]; line(n + ", without best 10 days", b.drop(b.nlargest(10).index))
    for f, v in (("returns_etf_flow_follow", c), ("returns_etf_flow_average", a)):
        l = pd.read_csv(H.parent / f"onchain/{f}.csv", index_col=0, parse_dates=True)["ret"]; j = l.index.intersection(v.index); j = j[j >= ("2025-01-01" if "follow" in f else A0)]; print(f, st(l), "corr with mine", round(np.corrcoef(l[j], v[j])[0, 1], 3))
    for h in (0, 4, 8, 12, 16, 20): line(f"simple, entry {h:02d}:00", px.run(simple(sig["vote"], h))[0])
    line("simple, a full day later", px.run(simple(sig["vote"], delay=1))[0])
    for b in ("BTC", "ETH", "SOL"): line(f"simple, {b} only", px.run(simple(sig["vote"], book=b))[0])
    for m in ("long", "short"): line(f"simple, {m} side", px.run(simple(sig["vote"], mode=m))[0])
if part == "b":
    S = simple(sig["vote"]); s = px.run(S)[0]; o = px.O["BTC"]; D = x.index
    at = lambda h: np.array([o.get(d + pd.Timedelta(hours=h), np.nan) for d in D])
    p24, p08, p_ = at(24), at(32), at(0); R = {"BTC move over US day d (00-24)": p24 / p_ - 1, "BTC move to 08:00 of d+1": p08 / at(8) - 1}
    for n, v in R.items():
        v = pd.Series(v, D).fillna(0); print(n, "corr with flow", round(np.corrcoef(v, x)[0, 1], 2)); line("  same votes on that price move", px.run(simple(signals(v)["vote"]))[0])
    r0 = pd.Series(R["BTC move over US day d (00-24)"], D).fillna(0); lag = pd.concat([r0, r0.shift(1), r0.shift(2)], axis=1).fillna(0); res = x.copy()
    for k in range(60, len(x)): Z = np.column_stack([np.ones(k), lag.iloc[:k]]); b = np.linalg.lstsq(Z, x.iloc[:k], rcond=None)[0]; res.iloc[k] = x.iloc[k] - b @ np.r_[1, lag.iloc[k]]
    line("votes on flow not explained by price", px.run(simple(signals(res)["vote"]))[0])
    n1 = np.array([o.get(d + pd.Timedelta(hours=32), np.nan) for d in D]); nx = pd.Series(np.r_[n1[1:] / n1[:-1] - 1, np.nan], D); v = sig["vote"]
    T = pd.DataFrame({"y": nx, "vote": v, "ret": r0, "flowz": (x - x.rolling(60, min_periods=20).mean()) / x.rolling(60, min_periods=20).std(), "yr": D.year}).loc["2024-03-20":].dropna()
    for nme, cols in (("vote", ["vote"]), ("vote + same-day move", ["vote", "ret"]), ("z + same-day move", ["flowz", "ret"])):
        Z = np.column_stack([np.ones(len(T)), T[cols]]); b = np.linalg.lstsq(Z, T["y"], rcond=None)[0]; e = (T["y"] - Z @ b).to_numpy(); iA = np.linalg.inv(Z.T @ Z); se = np.sqrt(np.diag(iA @ ((Z * e[:, None]).T @ (Z * e[:, None])) @ iA)); print("next hold BTC move on", nme, "| t", (b[1:] / se[1:]).round(2).tolist(), "n", len(T))
    print("mean next move % by vote", (100 * T.groupby("vote")["y"].agg(["mean", "count"])).assign(count=lambda d: d["count"] / 100).round(2).T.to_dict()); print("t of vote x move by year", {int(k): round((g.vote * g.y).mean() / (g.vote * g.y).std() * len(g) ** .5, 2) for k, g in T.groupby("yr")})
    b1 = np.zeros_like(S); b1[:, 0] = 1; m = px.run(b1, 0)[0]; d = pd.concat([s, m], axis=1)[A0:]; z = np.polyfit(d[1] if 1 in d else d.iloc[:, 1], d.iloc[:, 0], 1); print("simple on BTC: beta", round(z[0], 2), "alpha a year", round(z[1] * 36500, 1)); q = s[A0:]; print("quarters", {str(k): round(100 * ((1 + v).prod() - 1), 1) for k, v in q.groupby(pd.PeriodIndex(q.index, freq="Q"))}); print("months of 2026", {k: round(100 * ((1 + v).prod() - 1), 1) for k, v in q["2026":].groupby(q["2026":].index.month)})
if part == "luck":
    rng = np.random.default_rng(11); N = int(sys.argv[2]); keep = (4, 8, 12); V = grid(px, sig); base = [st(chain(px, V)[0], "2025-01-01")["sh"], st(px.run(np.mean(list(V.values()), 0))[0], A0)["sh"], st(px.run(simple(sig["vote"]))[0], A0)["sh"]]; o = []
    for k in range(N):
        g = signals(pd.Series(np.roll(x.to_numpy(), int(rng.integers(30, len(x) - 30))), x.index)); Z = grid(px, g); o.append([st(chain(px, Z)[0], "2025-01-01")["sh"], st(px.run(np.mean(list(Z.values()), 0))[0], A0)["sh"], st(px.run(simple(g["vote"]))[0], A0)["sh"]])
    o = np.array(o, float); print("shifted runs", N, "chain/all/simple base", base, "mean", o.mean(0).round(2), "95th", np.quantile(o, .95, 0).round(2), "as good", (o >= np.array(base, float)).mean(0).round(3))
print(round(time.time() - t0), "s")
