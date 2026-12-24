"""Stress of the delivered ranking: the blind family score (data/blind_score.npy), 10 a side, 7 days, stop 1-in-50 weeks, target 1-in-20 weeks, size by range, ban list on longs."""
import sys

from f1_book import *

TAG = "_clean" if "clean" in sys.argv else ""
sc = np.load(H / f"data/blind_score{TAG}.npy")
KW = dict(stop=.98, target=.95, size="range", sc=sc)
show = lambda n, r: print(f"{n:32s}", st(r["2022":]), flush=True)
base, t = run(**KW)
show("the rule", base)
base["2022":].rename("ret").rename_axis("date").to_csv(H / f"data/final{TAG}.csv")
show("2x costs", run(**KW, cost=2.)[0])
show("one day late", run(**KW, late=1)[0])
show("no ban list", run(**{**KW, "ban": None})[0])
show("no stop, no target", run(**{**KW, "stop": None, "target": None})[0])
show("14 days", run(**{**KW, "h": 14})[0])
show("5 a side", run(**{**KW, "n": 5})[0])
show("equal size", run(**{**KW, "size": "equal"})[0])
show("causal top 100", run(**{**KW, "sc": pct(np.where(TOP[100], sc, np.nan))})[0])
show("no memecoins", run(**{**KW, "sc": np.where(coins.cls.eq("meme").to_numpy(), np.nan, sc)})[0])
LV = level(np.repeat(np.arange(len(days))[days >= "2021-02-01"], len(coins)), np.tile(np.arange(len(coins)), int((days >= "2021-02-01").sum())), -1, "stop", .98).reshape(-1, len(coins))
wild = np.zeros(sc.shape, bool)
wild[days >= "2021-02-01"] = LV > 1.
show("no short whose stop is over 100%", run(**{**KW, "sc": np.where(wild & (sc < .5), .5, sc)})[0])
top = t.groupby("i").net.sum().sort_values(ascending=False).index[:10]
x = sc.copy()
x[:, top] = np.nan
show("without its 10 best coins", run(**{**KW, "sc": x})[0])
b = base["2022":]
wk, mo = b.resample("W").sum(), b.resample("ME").sum()
print("green days/weeks/months %", [round(100 * float((v > 0).mean()), 1) for v in (b, wk, mo)], "worst day/week/month %", [round(100 * float(v.min()), 1) for v in (b, wk, mo)], "weeks", len(wk))
print("without 2025", st(b[b.index.year != 2025]))
print("December 1 to 20, 2026:", round(100 * float((1 + base["2026-12":]).prod() - 1), 1), "% | half years", {f"{a.year}H{1 + (a.month > 6)}": round(100 * float((1 + v).prod() - 1), 1) for a, v in b.groupby(pd.Grouper(freq="6MS"))})
B = pd.read_parquet(H / f"data/blind16{TAG}.parquet")["2022":].mean(axis=1)
print("16 blind versions averaged: green days/weeks/months", [round(100 * float((v > 0).mean()), 1) for v in (B, B.resample("W").sum(), B.resample("ME").sum())], "worst", [round(100 * float(v.min()), 1) for v in (B, B.resample("W").sum(), B.resample("ME").sum())], "Dec", round(100 * float((1 + B["2026-12":]).prod() - 1), 1), "without 2025", st(B[B.index.year != 2025]))
rng = np.random.default_rng(2)
q = []
bi = np.flatnonzero(isbin)
for k in range(int(sys.argv[1])):
    z = np.full_like(sc, np.nan)
    z[:, bi] = sc[:, rng.permutation(bi)]
    z = np.where(np.isfinite(sc), np.where(np.isfinite(z), z, rng.random(sc.shape[1])[None, :]), np.nan)
    q.append(st(run(**{**KW, "sc": z})[0]["2022":]))
q = pd.DataFrame(q)
print(len(q), "random twins: a year mean %.1f, 95%% %.1f, best %.1f | Sharpe mean %.2f, best %.2f" % (q.cagr.mean(), q.cagr.quantile(.95), q.cagr.max(), q.sharpe.mean(), q.sharpe.max()))
