"""Step 9: markets at the same risk, return beyond the markets, random menus of the same shape, positions in Big Money Lean, stress sums; gathers every try in trials.csv."""
from mix import *
import json, yfinance as yf
from s7_pick import pool
R = pd.read_parquet(H / "data/R.parquet"); A = json.load(open(H / "accounts.json")); C40 = dict(cr=.5, id=.4, us=.4)
f = H / "data/px.csv"
if not f.exists(): yf.download(["SPY", "BTC-USD", "^JKSE"], start="2021-12-30", end="2026-12-01", auto_adjust=True, progress=False)["Close"].to_csv(f)
px = pd.read_csv(f, index_col=0, parse_dates=True); q = px.ffill().pct_change()["2022":END].fillna(0); q["^JKSE"] = (1 + q["^JKSE"]) * (1 + fx().pct_change().reindex(q.index)) - 1; mix = q.mean(axis=1); print("SPY, BTC, IHSG a third each:", summ(mix))
for a in A:
    r = pd.read_csv(H / f"returns_{a}.csv", index_col=0, parse_dates=True).ret; z = pd.concat([r, q.reindex(r.index).fillna(0)], axis=1).rolling(5).sum().dropna().iloc[::5]; X = np.column_stack([np.ones(len(z)), z.iloc[:, 1:]]); be = np.linalg.lstsq(X, z.ret, rcond=None)[0]; e = z.ret - X @ be; se = (e.var() * np.linalg.inv(X.T @ X)[0, 0]) ** .5
    m, u = A[a]["money"], A[a]["units"]; bad = {"steady": (-6.1, -4.4), "aggressive": (-5.6, -4.1), "moonshot": (-7.4, -3.4)}[a]; cr = -100 * sum(u[n] * CRASH[n] for n in u if PL[n] == "cr")
    print(a, "| third-each at the same risk", summ(mix * r.std() / mix.std())["yr"], "| beyond the three markets %.1f%% a year (t %.1f), betas" % (7300 * be[0], be[0] / se), dict(zip(q.columns, be[1:].round(2))), "| red months %.0f%%" % (100 * (((1 + r).groupby([r.index.year, r.index.month]).prod() - 1) < 0).mean()), "| March 2020 and the crash day together %.0f" % (sum(bad) + cr), "| rupiah down 20%%: %.1f" % (-20 * m["id"]), "| one of two exchanges gone: %.1f" % (-50 * m["cr"]))
rng = np.random.default_rng(2); g = []
for _ in range(200): menu = [b for p in PLACES for b in rng.choice([n for n in pool if PL[n] == p], 2, replace=False)]; s = summ(chain(R, menu, C40, 2.)); g.append((s["yr"], s["sr"], s["dd"]))
g = np.array(g); s = A["aggressive"]["tested"]; print("200 random menus, two a place: median", np.median(g, 0).round(2), "90th", np.percentile(g, 90, axis=0).round(2), "| aggressive beats on return, Sharpe:", (g[:, 0] < s["yr"]).mean(), (g[:, 1] < s["sr"]).mean())
Z = np.load(R20 / "review_insider_crypto/data/my_weights.npz")["W"]; v = np.abs(Z[-2]); v = v[v > 0]; print("Big Money Lean holds", len(v), "coins, median share %.2f%%" % (100 * np.median(v)), "smallest tenth %.2f%%" % (100 * np.percentile(v, 10)))
T = [pd.read_csv(H / f"{k}.csv").assign(step=k) for k in ("add_one", "steps", "menu", "leverage")]; t = pd.concat(T, ignore_index=True); t.to_csv(H / "trials.csv", index=False); print("tries logged", len(t), "+ 400 random menus, about 110 planned-only cuts (out_s6*.txt), 13 rolling menus and 6 volatility targets (out_s7.txt)")
