"""The untouched season (reports of 1 October to 14 December 2026, scored in round 20 from data.sec.gov): the same picks at the first auction after acceptance against round 20's fill. Acceptance times from data.sec.gov, one request a company."""
import json, time, urllib.request
from early import *
L_ = UF / "data_live"; z = np.load(L_ / "evt2.npz"); g = np.load(L_ / "live_grand.npy"); a, j, mc, px, hs = z["a"].astype(int), z["j"], z["mc"], z["px"], z["hsc"]; s0 = int(np.searchsorted(days, np.datetime64("2026-10-01"))); u = (a >= s0) & (a + 1 < T - 1) & np.isfinite(g) & (mc >= 5e7) & (mc < 3e8) & (hs < .015) & (px >= 2)
R, O, I = arr("R"), arr("O"), etf("IWM"); ret = lambda q, x, y: float(np.prod(1 + np.nan_to_num(np.array(R[x + 1:y + 1, q], "f8")))); iw = lambda x, y: float(np.prod(1 + I[x + 1:y + 1])); op = np.array([O[p + 1, q] for p, q in zip(a, j)], "f8")
b = u & np.isfinite(op); gain = 1 / op - 1; print("band", b.sum(), "open to close on the day after the filing", np.mean(gain[b]).round(4))
for th in (.8, .9, .95, .97): k = b & (g > th); print(f"score > {th}: n {k.sum()} open to close {gain[k].mean() * 100:.2f}% median {np.median(gain[k]) * 100:.2f}% t {gain[k].mean() / gain[k].std() * k.sum() ** .5:.1f}")
o = []
for i in np.flatnonzero(u & (g > .9)):
    try: d = json.load(urllib.request.urlopen(urllib.request.Request(f"https://data.sec.gov/submissions/CIK{int(ciks[j[i]]):010d}.json", headers={"User-Agent": "paper-research-reader"}), timeout=30))["filings"]["recent"]
    except OSError as e: print(e); continue
    time.sleep(.3); c = [(abs((np.datetime64(f) - days[a[i]]).astype(int)), t) for f, t, m in zip(d["filingDate"], d["acceptanceDateTime"], d["form"]) if m in ("10-Q", "10-K")]
    if not c or min(c)[0] > 4: continue
    t = pd.to_datetime(min(c)[1], utc=True).tz_convert("America/New_York").tz_localize(None); s, opn = first(np.array([t], "datetime64[s]")); s = min(int(s[0]), a[i] + 1); opn = bool(opn[0]) or s == a[i] + 1; q = j[i]; x0 = O[s, q] if opn else 1.
    if not np.isfinite(x0): x0 = 1.
    e0, e1 = min(a[i] + 22, T - 1), min(s + 21, T - 1); o.append((g[i], s - a[i] - 1, opn, ret(q, s, a[i] + 1) / x0 / iw(s, a[i] + 1) - 1, ret(q, a[i] + 1, e0) - iw(a[i] + 1, e0), ret(q, s, e1) / x0 - iw(s, e1)))
o = pd.DataFrame(o, columns=["g", "earlier", "open", "move", "old", "new"])
for th in (.9, .95, .97, .98): q = o[o.g > th]; print(f"score > {th}: n {len(q)} moved before round 20's fill {q.move.mean() * 100:.2f}% (t {q.move.mean() / q.move.std() * len(q) ** .5:.1f}) | over IWM in up to 21 sessions, old fill {q.old.mean() * 100:.2f}%, new fill {q.new.mean() * 100:.2f}%")
