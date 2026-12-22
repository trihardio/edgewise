"""Controls on design. A: random tier stocks above their 200-day average, same days. B: the same leader filter on random gate-open days, as many days.
Causality: 20 random signals and 20 random non-signals recomputed on data cut at the decision bar."""
from rule import *
m, f, P = setup(); S = signals(m, f, P); C = m["C"]; rng = np.random.default_rng(3); on = m["bull"].to_numpy() & np.asarray(P["idx"] >= START); u = m["liq"] | m["mid"]
def ev(R): d = run(P, fills_open(P, R, START, END), **EXIT); return len(d), 100 * (d.pct > 0).mean(), d.pct.mean()
pool = ((f["ma200"] > 0) & u).to_numpy() & ~S["A"]; z = []
for _ in range(30):
    R = np.zeros_like(S["A"])
    for t in np.where(S["A"].any(1) & on)[0]: c = np.where(pool[t])[0]; R[t, rng.choice(c, min(S["A"][t].sum(), len(c)), replace=False)] = True
    z.append(ev(R))
print("A", np.round(ev(S["A"]), 2), "| random stock same day, median", np.median(z, 0).round(2), "best net", round(max(x[2] for x in z), 2), "best win", round(max(x[1] for x in z), 1))
pr = pd.DataFrame(P["a14"], C.index, C.columns).rolling(250, min_periods=200).rank(pct=True); pays = 2 * P["a14"] > .004 + 2 * P["tick"]; L = ((rk(f["smooth"], u) > .8) & (pr < .67)).to_numpy() & pays
days = np.where(S["B"].any(1) & on)[0]; cand = np.where(on & L.any(1))[0]; z = []
for _ in range(200): R = np.zeros_like(L); q = rng.choice(cand, len(days), replace=False); R[q] = L[q]; z.append(ev(R))
z = np.array(z); b = ev(S["B"]); print("B", np.round(b, 2), "event days", len(days), "| same leaders, random days, median", np.median(z, 0).round(2), "share of draws with net >= B", (z[:, 2] >= b[2]).mean(), "win >= B", (z[:, 1] >= b[1]).mean())
def cut(t):
    mm = {k: v.iloc[:t + 1] for k, v in m.items() if k in ("O", "H", "L", "C", "V", "R", "D", "X")}; ff = feats(mm); Q = {k: mm[k].to_numpy(float) for k in "OHLC"}; Q["Cf"] = mm["C"].ffill().to_numpy(float); Q["tick"] = tick(mm["R"].ffill().to_numpy()) / mm["R"].ffill().to_numpy(float)
    h, l = Q["H"], Q["L"]; pc = np.vstack([np.full(h.shape[1], np.nan), Q["Cf"][:-1]]); tr = pd.DataFrame(np.fmax(h - l, np.fmax(abs(h - pc), abs(l - pc)))); Q["a14"] = tr.ewm(alpha=1 / 14, min_periods=14, ignore_na=True).mean().to_numpy(float) / Q["Cf"]; return signals(mm, ff, Q)
bad = 0; ts = np.r_[rng.choice(np.where(S["A"].any(1) & on)[0], 12, replace=False), rng.choice(days, 8, replace=False)]
for t in ts: s = cut(t); bad += sum((s[n][-1] != S[n][t]).sum() for n in s)
print("causality:", len(ts), "days, every stock, mismatches", bad)
