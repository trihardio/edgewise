"""Attacks on the lean chain: costs, delay, coins, regime, sameness, the paper book beside it, average of all nine sets, shuffle."""
import sys; sys.path.insert(0, "scripts/research/round21/review_more_venues")
from v1_lean import *
w = np.load(H / "data/w.npz"); q = np.load(H / "data/rf.npz"); r, f, can, L = q["r"], q["f"], q["can"], q["L"]; R = pd.read_parquet(H / "data/R.parquet"); D1 = days + pd.Timedelta(days=1)
c, pick = chain(R); z = (D1 >= "2025-01-01") & (D1 <= "2026-12-21")
W = np.zeros(r.shape)
for a, k in zip(pd.date_range("2025-01-01", periods=4, freq="6MS"), pick): m = (D1 >= a) & (D1 < a + pd.DateOffset(months=6)); W[m] = w[k][m]
s, t = pnl(W, r, f); s = s["2025":"2026-12-21"]; print("chain, one account", pick, stat(s)); s.rename("ret").rename_axis("date").to_csv(H / "returns_lean_okx_listed_rebuilt.csv")
print("no drift charge  ", stat(pnl(W, r, f, drift=False)[0]["2025":"2026-12-21"])); print("2x costs", stat(pnl(W, r, f, .003)[0]["2025":"2026-12-21"])); print("4x costs", stat(pnl(W, r, f, .006)[0]["2025":"2026-12-21"]))
for h in (0, 8, 12, 20):
    a, b, _ = price(h); print(f"fill {h:02d}:00 same day", stat(pnl(W, a, b)[0]["2025":"2026-12-21"]))
for d in (1, 2, 3): print(f"{d} day(s) late", stat(pnl(np.roll(W, d, 0), r, f)[0]["2025":"2026-12-21"]))
W9 = sum(w[k] for k in w.files) / 9; s9 = pnl(W9, r, f)[0]; print("all nine sets in one account", stat(s9["2025":"2026-12-21"]))
print("mean of 6 OKX sets", stat(pnl(sum(w[k] for k in ("B.okx", "G.okx", "BG.okx", "GX", "BGX", "BX")) / 6, r, f)[0]["2025":"2026-12-21"]))
k = (W * (r - f))[z].sum(0); o = np.argsort(-k); print("points", round(100 * k.sum(), 1), "best", [(C[j][:-4], round(100 * k[j], 1)) for j in o[:10]], "worst", [(C[j][:-4], round(100 * k[j], 1)) for j in o[-5:]])
for n in (3, 10, 20):
    V = W.copy(); V[:, o[:n]] = 0; print(f"without the best {n} coins", stat(pnl(V, r, f)[0]["2025":"2026-12-21"]))
V = W.copy(); V[:, o[:10]] = 0; V[:, o[-10:]] = 0; print("without best and worst 10", stat(pnl(V, r, f)[0]["2025":"2026-12-21"]))
G = pnl(w["G.okx"], r, f)[0]["2024-04":"2026-12-21"]
for a, b in (("2024-04", "2024-12"), ("2025-01", "2025-09"), ("2025-10", "2026-12-21")):
    x = G[a:b]; v = x.resample("W").sum(); print("G.okx", a, b, stat(x), "weekly t", round(v.mean() / v.std() * len(v) ** .5, 2))
lp = (W * (W > 0) * (r - f))[z].sum(1); sp = (W * (W < 0) * (r - f))[z].sum(1); print("longs, shorts points", round(100 * lp.sum(), 1), round(100 * sp.sum(), 1), "funding points", round(-100 * (W * f)[z].sum(), 1), "beta to BTC", round(np.polyfit(r[z, C.index("BTCUSDT")], s.values, 1)[0], 3), "worst day", round(100 * s.min(), 1), "largest weight", round(np.abs(W[z]).max(), 3), "best 10 days points", round(100 * s.nlargest(10).sum(), 1))
print("held coin-days that could not be traded at 04:00", round(float((np.abs(W[z]) * ~can[z]).sum() / np.abs(W[z]).sum()), 5))
b = pnl(w["BG"], r, f)[0]["2025":"2026-12-21"]; p = pd.read_csv(RS / "round20/review_insider_crypto/returns_big_money_lean_average_rebuilt.csv", parse_dates=[0]); p = p.set_index(p.columns[0]).iloc[:, 0]; p.index = p.index.tz_localize(None) if p.index.tz else p.index
lab = pd.read_csv(LAB.parent / "returns_lean_okx_listed.csv", parse_dates=["date"]).set_index("date").ret
print("lab file", stat(lab), "| corr of mine with lab", round(s.corr(lab), 3)); print("paper average, mine", stat(b), "| r20 file", stat(p["2025":"2026-12-21"]))
for n, x in (("r20 paper csv", p), ("my BG", b)): print("corr of the claim with", n, {d: round(lab.corr(x.shift(d)), 2) for d in (-1, 0, 1)}, "weekly", round(lab.resample("W").sum().corr(x["2025":].resample("W").sum()), 2))
for n, x in (("chain", s), ("G.okx", G["2025":]), ("lab", lab)): d = (x * b.std() / x.std() - b).resample("W").sum(); print(n, "minus paper average at equal risk: weekly t", round(d.mean() / d.std() * len(d) ** .5, 2))
mix = (s + b) / 2; print("half and half with paper average", stat(mix))
# shuffle: every month the same weights given to other coins of the filtered list
rng = np.random.default_rng(1); mo = np.array(days.year * 12 + days.month); ml = M & L; res = []
for _ in range(300):
    V = np.zeros_like(W)
    for m in np.unique(mo[z]):
        t = np.where((mo == m) & z)[0]; j = np.where(ml[t].any(0) | (W[t] != 0).any(0))[0]; V[np.ix_(t, j)] = W[np.ix_(t, rng.permutation(j))]
    x = pd.Series((V * (r - f)).sum(1) - .0015 * np.abs(np.diff(W, axis=0, prepend=W[:1])).sum(1), D1)["2025":"2026-12-21"]; res.append((x.mean() / x.std() * 365 ** .5, 100 * ((1 + x).prod() ** (365 / len(x)) - 1)))
res = np.array(res); print("shuffle 300: Sharpe as good", int((res[:, 0] >= s.mean() / s.std() * 365 ** .5).sum()), "best", res.max(0).round(2), "median", np.median(res, 0).round(2))
