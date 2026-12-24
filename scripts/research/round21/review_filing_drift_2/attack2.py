"""Opening prices, leaks through same-day data, a few big trades, the clock against data.sec.gov."""
from attack import *; import json, urllib.request, time
z = np.load("data/attack.npz"); G2 = z["G"]; L2 = {k[2:]: z[k] for k in z.files if k.startswith("L_")}; i, eo = tab(L2, G2); a, j = L2["a"].astype(int), L2["j"].astype(int); C = pick(z["M"])
pk = np.flatnonzero((G2 > .97) & (L2["mc"] >= 5e7) & (L2["mc"] < 2e9) & (L2["px"] >= 2) & (L2["hs"] < .015) & (i >= 0) & (yr[np.maximum(i, 0)] >= 2016)); op = pk[np.isfinite(eo[pk])]; print("picks over .97", len(pk), "bought at an open", len(op))
c = duckdb.connect(); c.execute("set memory_limit='600MB'; set threads=2"); c.register("w", pd.DataFrame({"k": op, "sym": YS[j[op]].astype(str), "d": days[i[op]]}))
y = c.execute(f"select w.k, y.o, y.h, y.l, y.c, y.v from '{R19}/yh.parquet' y join w on y.sym=w.sym and y.d=w.d::date").df().drop_duplicates("k").set_index("k"); print("found in Yahoo", len(y), "open outside the day's range", ((y.o > y.h * 1.001) | (y.o < y.l * .999)).sum(), "open at the day's low", (y.o <= y.l).mean().round(3), "at the high", (y.o >= y.h).mean().round(3), "open=high=low=close", ((y.h == y.l)).sum())
pc = np.array([P[x - 1, q] for x, q in zip(i[op], j[op])], "f8"); cl = np.array([P[x, q] for x, q in zip(i[op], j[op])], "f8"); opx = cl * eo[op]; g_on = opx / pc - 1; g_day = 1 / eo[op] - 1; ok = np.isfinite(pc)
print("overnight gap (missed)", np.mean(g_on[ok]).round(4), "open to close (earned)", g_day.mean().round(4), "median", np.median(g_day).round(4), "without 1% at each end", np.sort(g_day)[len(op) // 100:-len(op) // 100].mean().round(4)); s = ok & (g_on < -.12) & (cl / pc > .95); print("suspect opens (down 12%+, back by the close)", s.sum(), "best open-to-close", np.sort(g_day)[-8:].round(2))
tp = ((y.o + y.h + y.l + y.c) / 4 / y.c); e2 = eo.copy(); e2[tp.index.values] = tp.values; m1 = ((y.o + y.h) / 2 / y.c); e3 = eo.copy(); e3[m1.index.values] = m1.values; b0 = go("as repaired", L2, G2)
go("bought at the average of the day's open, high, low, close", L2, G2, fill=(i, e2)); go("bought halfway between open and high", L2, G2, fill=(i, e3)); bad = np.ones(len(G2), bool); bad[op[s]] = False; go("without the suspect opens", L2, G2, keep=bad)
mv = L2["a"] != L2["a0"]
R_ = np.load(R19 / "R.npy", mmap_mode="r"); LI = np.r_[0, np.cumsum(np.log1p(iwm))]
def x21(k): e_ = i[k] + 21; w = e_ < T; k = k[w]; e_ = e_[w]; f = np.array([np.prod(1 + R[p + 1:q + 1, n]) for p, q, n in zip(i[k], e_, j[k])]) * np.where(np.isfinite(eo[k]), 1 / eo[k], 1); return f - np.exp(LI[e_ + 1] - LI[i[k] + 1])
for t, w in (("same-day fills (could carry facts of that day)", mv), ("evening reports (no such leak)", ~mv)): x = x21(pk[w[pk]]); print(t, len(x), "over IWM 21 sessions", x.mean().round(4), "t", (x.mean() / x.std() * len(x) ** .5).round(1), "median", np.median(x).round(4))
go("evening reports only", L2, G2, keep=~mv)
x = go("simple", L2, G2)[5][SIMPLE]; w = np.array([t[1] for t in x]); ks = np.array([t[0] for t in x]); top = ks[np.argsort(-w)[:20]]; print("top trades", np.sort(w)[-8:].round(2)); keep = np.ones(len(G2), bool)
for n in (5, 10, 20): keep[:] = True; keep[top[:n]] = False; go(f"without the {n} best trades of the simple form", L2, G2, keep=keep)
go("without dead names (Yahoo only)", L2, G2, keep=SRC[j] == 1)
rng = np.random.default_rng(3); A = np.load("../../round20/review_us_fundamentals/data/evL_a.npz", allow_pickle=True); q_ = np.load("data/ev.npz"); hit = 0; n = 0
ta = pd.to_datetime(A["ta"], unit="s", utc=True).tz_convert("America/New_York").tz_localize(None); by = {(int(q_["j"][x]), int(q_["f0"][x]) - 1): x for x in range(len(q_["j"]))}; same = tot = 0
for x in pk: 
    r = by.get((j[x], a[x]))
    if r is not None: tot += 1; same += int(q_["e0"][r] == i[x] and (np.isfinite(q_["eo"][r]) == np.isfinite(eo[x])))
print("lab picks found at the same evening in my table", tot, "of", len(pk), "same day and same kind of fill", same)
for x in rng.permutation(pk)[:40]:
    r = by.get((j[x], a[x]))
    if r is None: continue
    acc = str(A["acc"][q_["ix"][r]])
    try: d = json.load(urllib.request.urlopen(urllib.request.Request(f"https://data.sec.gov/submissions/CIK{int(ciks[j[x]]):010d}.json", headers={"User-Agent": "research-reader"}), timeout=30))["filings"]["recent"]
    except OSError as ex: print("sec", ex); break
    time.sleep(.3); m = {u.replace("-", ""): v for u, v in zip(d["accessionNumber"], d["acceptanceDateTime"])}; v = m.get(acc.replace("-", ""))
    if v: n += 1; dt = abs((pd.to_datetime(v, utc=True).tz_convert("America/New_York").tz_localize(None) - ta[q_["ix"][r]]).total_seconds()); hit += dt < 90; dt >= 90 and print("differs", acc, v, ta[q_["ix"][r]])
print("acceptance times against data.sec.gov: checked", n, "agree", hit)
